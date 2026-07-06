"""
数据库模型层
"""

from datetime import datetime

from sqlalchemy import (
    Column, Integer, String, DECIMAL, BigInteger, TIMESTAMP, Boolean, Text, func
)

from ..db import Base


class User(Base):
    """用户表"""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="用户ID")
    openid = Column(String(64), unique=True, nullable=False, index=True, comment="微信openid")
    nickname = Column(String(64), default="", comment="昵称")
    avatar_url = Column(String(256), default="", comment="头像")
    balance_points = Column(BigInteger, default=0, comment="当前可用积分")
    created_at = Column(TIMESTAMP, default=func.now(), comment="注册时间")
    updated_at = Column(TIMESTAMP, default=func.now(), onupdate=func.now(), comment="更新时间")


class Product(Base):
    """积分商品表"""

    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="商品ID")
    name = Column(String(128), nullable=False, comment="商品名称")
    cover_image = Column(String(256), default="", comment="封面图URL")
    category_id = Column(Integer, default=0, comment="分类ID")
    points_cost = Column(BigInteger, nullable=False, comment="所需积分（固定抵扣积分）")
    cash_price = Column(DECIMAL(10, 2), default=0.00, comment="现金差价（元）")
    total_stock = Column(Integer, nullable=False, default=0, comment="总库存")
    remaining_stock = Column(Integer, nullable=False, default=0, comment="剩余库存")
    is_on_sale = Column(Boolean, default=False, comment="是否上架: 0-下架 1-上架")
    description = Column(Text, default="", comment="商品描述")
    sort_order = Column(Integer, default=0, comment="排序权重")
    created_at = Column(TIMESTAMP, default=func.now(), comment="创建时间")
    updated_at = Column(TIMESTAMP, default=func.now(), onupdate=func.now(), comment="更新时间")


class PointsLog(Base):
    """积分明细表"""

    __tablename__ = "points_logs"

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment="记录ID")
    user_id = Column(Integer, nullable=False, index=True, comment="用户ID")
    change_points = Column(BigInteger, nullable=False, comment="变动积分数（正=收入，负=支出）")
    source_type = Column(String(32), nullable=False, comment="来源类型: order_reward / redemption_deduct")
    source_id = Column(String(64), default="", comment="关联业务ID: 订单号")
    balance_after = Column(BigInteger, comment="变动后余额")
    remark = Column(String(256), default="", comment="备注")
    created_at = Column(TIMESTAMP, default=func.now(), comment="记录时间")


class RedemptionOrder(Base):
    """积分兑换订单表"""

    __tablename__ = "redemption_orders"

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment="订单ID")
    order_no = Column(String(64), unique=True, nullable=False, index=True, comment="订单号")
    user_id = Column(Integer, nullable=False, index=True, comment="用户ID")
    product_id = Column(Integer, nullable=False, comment="商品ID")
    product_name = Column(String(128), default="", comment="商品名称快照")
    product_cover = Column(String(256), default="", comment="商品封面快照")
    quantity = Column(Integer, nullable=False, default=1, comment="兑换数量")
    points_deducted = Column(BigInteger, nullable=False, comment="扣除积分总数")
    cash_paid = Column(DECIMAL(10, 2), default=0.00, comment="支付现金总数")
    status = Column(Integer, default=1, comment="订单状态: 1-已完成")
    created_at = Column(TIMESTAMP, default=func.now(), comment="兑换时间")
