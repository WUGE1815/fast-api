"""
接口 3：用户积分兑换订单分页查询
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import and_, func

from app.db import get_db
from app.models import RedemptionOrder, User, Product
from app.schemas import OrderListRequest, OrderListResponse, OrderItem
from app.utils.auth import get_current_user
from app.utils.helpers import logger, format_datetime

router = APIRouter(prefix="/api/orders", tags=["兑换订单"])


@router.post("/list", response_model=OrderListResponse)
def order_list(
    req: OrderListRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """
    分页查询当前用户的积分兑换订单。
    - 仅返回已完成订单
    - 附带商品封面等快照信息（实际已从订单表获取，无需 JOIN）
    """
    filters = and_(
        RedemptionOrder.user_id == user.id,
        RedemptionOrder.status == 1,
    )

    # 总数
    total = db.query(func.count(RedemptionOrder.id)).filter(filters).scalar()

    # 分页
    offset = (req.page - 1) * req.page_size
    orders = (
        db.query(RedemptionOrder)
        .filter(filters)
        .order_by(RedemptionOrder.created_at.desc())
        .limit(req.page_size)
        .offset(offset)
        .all()
    )

    items = [
        OrderItem(
            order_no=o.order_no,
            product_name=o.product_name,
            product_cover=o.product_cover,
            quantity=o.quantity,
            points_deducted=int(o.points_deducted),
            cash_paid=float(o.cash_paid),
            status=o.status,
            created_at=format_datetime(o.created_at),
        )
        for o in orders
    ]

    logger.info(
        "订单列表查询: user_id=%s, page=%d, total=%d",
        user.id, req.page, total,
    )

    return OrderListResponse(
        total=total,
        page=req.page,
        page_size=req.page_size,
        items=items,
    )
