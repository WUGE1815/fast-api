"""
Pydantic schemas —— 请求/响应数据校验
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional
from decimal import Decimal

from app.config import MAX_PAGE_SIZE


# ==================== 统一响应 ====================

class ApiResponse(BaseModel):
    code: int
    msg: str
    data: Optional[object] = None


# ==================== 接口1：商品列表 ====================

class ProductListRequest(BaseModel):
    page: int = Field(default=1, ge=1, le=MAX_PAGE_SIZE, description="页码")
    page_size: int = Field(default=10, ge=1, le=MAX_PAGE_SIZE, description="每页条数")
    category_id: Optional[int] = Field(default=None, description="分类ID，可选")


class ProductListItem(BaseModel):
    id: int
    name: str
    cover_image: str
    points_cost: int
    cash_price: Decimal
    remaining_stock: int
    today_redemption_count: int


class ProductListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[ProductListItem]


# ==================== 接口2：兑换提交 ====================

class RedeemRequest(BaseModel):
    product_id: int = Field(ge=1, description="商品ID")
    quantity: int = Field(ge=1, le=10, description="兑换数量")

    @field_validator("quantity")
    @classmethod
    def quantity_range(cls, v: int) -> int:
        if v < 1:
            raise ValueError("兑换数量必须 >= 1")
        if v > 10:
            raise ValueError("单次兑换数量不能超过 10")
        return v


class RedeemResponse(BaseModel):
    order_no: str
    points_deducted: int
    cash_paid: Decimal
    remaining_points: int


# ==================== 接口3：兑换订单列表 ====================

class OrderListRequest(BaseModel):
    page: int = Field(default=1, ge=1, le=MAX_PAGE_SIZE, description="页码")
    page_size: int = Field(default=10, ge=1, le=MAX_PAGE_SIZE, description="每页条数")


class OrderItem(BaseModel):
    order_no: str
    product_name: str
    product_cover: str
    quantity: int
    points_deducted: int
    cash_paid: Decimal
    status: int
    created_at: str


class OrderListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[OrderItem]


# ==================== 接口4：商品详情 ====================

class ProductDetailResponse(BaseModel):
    id: int
    name: str
    cover_image: str
    description: str
    category_id: int
    points_cost: int
    cash_price: Decimal
    total_stock: int
    remaining_stock: int
    is_on_sale: bool
    today_redemption_count: int
    user_points: int


# ==================== 接口5：积分明细 ====================

class PointsLogRequest(BaseModel):
    page: int = Field(default=1, ge=1, le=MAX_PAGE_SIZE, description="页码")
    page_size: int = Field(default=10, ge=1, le=MAX_PAGE_SIZE, description="每页条数")
    log_type: str = Field(description="类型: income / expense")

    @field_validator("log_type")
    @classmethod
    def validate_type(cls, v: str) -> str:
        if v not in ("income", "expense"):
            raise ValueError("类型只能是 income 或 expense")
        return v


class PointsLogItem(BaseModel):
    id: int
    change_points: int
    source_type: str
    source_id: str
    balance_after: int
    remark: str
    created_at: str


class PointsLogResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[PointsLogItem]
