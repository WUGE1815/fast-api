"""
接口 1 & 4：积分商品列表 / 商品详情
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import and_, func

from app.db import get_db
from app.models import Product, User, RedemptionOrder
from app.schemas import (
    ProductListRequest,
    ProductListResponse,
    ProductListItem,
    ProductDetailResponse,
)
from app.utils.auth import get_current_user
from app.utils.helpers import logger
from app.config import DEFAULT_PAGE, DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE

router = APIRouter(prefix="/api/products", tags=["积分商品"])


# ==================== 接口1：积分商品分页列表 ====================

@router.post("/list", response_model=ProductListResponse)
def product_list(
    req: ProductListRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """
    分页查询积分商品列表。
    - 仅返回上架商品
    - 附带今日该用户已兑换次数
    """
    filters = [Product.is_on_sale == True]
    if req.category_id is not None:
        filters.append(Product.category_id == req.category_id)

    # 总数
    total = db.query(func.count(Product.id)).filter(and_(*filters)).scalar()

    # 分页
    offset = (req.page - 1) * req.page_size
    products = (
        db.query(Product)
        .filter(and_(*filters))
        .order_by(Product.sort_order.desc(), Product.id.desc())
        .limit(req.page_size)
        .offset(offset)
        .all()
    )

    # 批量查询今日兑换次数（一次 SQL 搞定，避免 N+1）
    product_ids = [p.id for p in products]
    today_count_map = _get_today_redemption_counts(db, user.id, product_ids)

    items = [
        ProductListItem(
            id=p.id,
            name=p.name,
            cover_image=p.cover_image,
            points_cost=int(p.points_cost),
            cash_price=p.cash_price,
            remaining_stock=p.remaining_stock,
            today_redemption_count=today_count_map.get(p.id, 0),
        )
        for p in products
    ]

    logger.info(
        "商品列表查询: user_id=%s, category_id=%s, page=%d, total=%d",
        user.id, req.category_id, req.page, total,
    )

    return ProductListResponse(
        total=total,
        page=req.page,
        page_size=req.page_size,
        items=items,
    )


# ==================== 接口4：单个积分商品详情 ====================

@router.post("/detail")
def product_detail(
    product_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """
    查询单个积分商品详情。
    - 仅返回上架商品（防止未上架/草稿商品信息泄露）
    - 返回用户当前可用积分 & 今日兑换次数
    """
    product = (
        db.query(Product)
        .filter(Product.id == product_id, Product.is_on_sale == True)
        .first()
    )
    if not product:
        return {
            "code": 404,
            "msg": "商品不存在或未上架",
            "data": None,
        }

    # 今日兑换次数
    today_count = _get_user_product_today_count(db, user.id, product.id)

    logger.info(
        "商品详情查询: user_id=%s, product_id=%s, today_count=%d",
        user.id, product_id, today_count,
    )

    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": product.id,
            "name": product.name,
            "cover_image": product.cover_image,
            "description": product.description or "",
            "category_id": product.category_id,
            "points_cost": int(product.points_cost),
            "cash_price": float(product.cash_price),
            "total_stock": product.total_stock,
            "remaining_stock": product.remaining_stock,
            "is_on_sale": product.is_on_sale,
            "today_redemption_count": today_count,
            "user_points": user.balance_points,
        },
    }


# ==================== 私有辅助方法 ====================

def _get_user_product_today_count(db: Session, user_id: int, product_id: int) -> int:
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


def _get_today_redemption_counts(
    db: Session, user_id: int, product_ids: list[int]
) -> dict[int, int]:
    """批量查询用户多个商品今日的兑换次数"""
    if not product_ids:
        return {}

    ts = _today_start()
    rows = (
        db.query(
            RedemptionOrder.product_id,
            func.sum(RedemptionOrder.quantity).label("cnt"),
        )
        .filter(
            and_(
                RedemptionOrder.user_id == user_id,
                RedemptionOrder.product_id.in_(product_ids),
                RedemptionOrder.created_at >= ts,
            )
        )
        .group_by(RedemptionOrder.product_id)
        .all()
    )
    return {r.product_id: int(r.cnt) for r in rows}


def _today_start():
    """今天 00:00:00 UTC"""
    from datetime import datetime, timezone

    utc_now = datetime.now(timezone.utc)
    return utc_now.replace(hour=0, minute=0, second=0, microsecond=0)
