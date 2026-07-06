"""
接口 2：兑换商品提交订单（核心事务接口）
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import and_, func

from app.db import get_db
from app.models import Product, User, RedemptionOrder, PointsLog
from app.schemas import RedeemRequest, RedeemResponse
from app.utils.auth import get_current_user
from app.utils.helpers import logger, generate_order_no
from app.config import (
    MAX_REDEMPTION_PER_DAY,
    REDEMPTION_ORDER_STATUS_COMPLETED,
)

router = APIRouter(prefix="/api/redeem", tags=["兑换"])


@router.post("/submit", response_model=RedeemResponse)
def redeem_submit(
    req: RedeemRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """
    积分兑换提交订单 —— 事务操作：
    1. 校验商品存在 & 上架 & 库存充足
    2. 校验今日兑换次数未超限
    3. 校验用户积分充足
    4. 扣积分 + 减库存 + 生成兑换订单 + 记录积分明细
    5. 任一失败则全部回滚
    """
    product_id = req.product_id
    quantity = req.quantity

    # ---------- ① 查询商品（FOR UPDATE 行锁防并发超卖）----------
    product = (
        db.query(Product)
        .filter(Product.id == product_id)
        .with_for_update(nowait=False)
        .first()
    )

    if not product:
        return {"code": 400, "msg": "商品不存在", "data": None}

    if not product.is_on_sale:
        return {"code": 400, "msg": "商品已下架，无法兑换", "data": None}

    # ---------- ② 库存校验 ----------
    if product.remaining_stock < quantity:
        return {"code": 400, "msg": "库存不足", "data": None}

    # ---------- ③ 今日兑换次数校验（在行锁内完成，防止并发超卖）----------
    today_total = _get_user_product_today_total(db, user.id, product_id)
    if today_total + quantity > MAX_REDEMPTION_PER_DAY:
        return {
            "code": 400,
            "msg": f"今日该商品最多兑换 {MAX_REDEMPTION_PER_DAY} 次，已达到上限",
            "data": None,
        }

    # ---------- ④ 积分余额校验 ----------
    points_required = int(product.points_cost) * quantity
    if user.balance_points < points_required:
        return {"code": 400, "msg": "积分不足，无法兑换", "data": None}

    # ---------- ⑤ 事务操作 ----------
    try:
        order_no = generate_order_no()
        cash_total = float(product.cash_price * quantity)

        # 1) 扣用户积分
        user.balance_points -= points_required

        # 2) 扣商品库存
        product.remaining_stock -= quantity

        # 3) 生成兑换订单
        order = RedemptionOrder(
            order_no=order_no,
            user_id=user.id,
            product_id=product_id,
            product_name=product.name,
            product_cover=product.cover_image,
            quantity=quantity,
            points_deducted=points_required,
            cash_paid=cash_total,
            status=REDEMPTION_ORDER_STATUS_COMPLETED,
        )
        db.add(order)

        # 4) 记录积分支出明细
        points_log = PointsLog(
            user_id=user.id,
            change_points=-points_required,
            source_type="redemption_deduct",
            source_id=order_no,
            balance_after=user.balance_points,
            remark=f"兑换商品《{product.name}》扣除 {points_required} 积分",
        )
        db.add(points_log)

        # 提交事务
        db.commit()
        db.refresh(order)
        db.refresh(user)

        logger.info(
            "兑换成功: user_id=%s, product_id=%s, order_no=%s, "
            "points=%d, cash=%.2f, stock_remaining=%d",
            user.id, product_id, order_no,
            points_required, cash_total, product.remaining_stock,
        )

        return {
            "code": 200,
            "msg": "兑换成功",
            "data": {
                "order_no": order_no,
                "points_deducted": points_required,
                "cash_paid": cash_total,
                "remaining_points": user.balance_points,
            },
        }

    except Exception as e:
        db.rollback()
        logger.error("兑换事务失败: user_id=%s, product_id=%s", user.id, product_id, exc_info=True)
        return {
            "code": 500,
            "msg": "兑换失败，请稍后重试",
            "data": None,
        }


# ==================== 私有辅助方法 ====================

def _get_user_product_today_total(db: Session, user_id: int, product_id: int) -> int:
    """查询用户某商品今日已兑换的总件数"""
    ts = _today_start()
    result = (
        db.query(func.sum(RedemptionOrder.quantity))
        .filter(
            and_(
                RedemptionOrder.user_id == user_id,
                RedemptionOrder.product_id == product_id,
                RedemptionOrder.created_at >= ts,
            )
        )
        .scalar()
    )
    return int(result) if result else 0


def _today_start():
    """今天 00:00:00 UTC"""
    from datetime import datetime, timezone

    utc_now = datetime.now(timezone.utc)
    return utc_now.replace(hour=0, minute=0, second=0, microsecond=0)
