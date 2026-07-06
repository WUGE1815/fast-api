"""
全局配置常量 —— 禁止在业务代码中硬编码魔法值
"""

# ========== 积分规则 ==========
POINTS_PER_YUAN = 1  # 1 元 = 1 积分

# ========== 兑换规则 ==========
MAX_REDEMPTION_PER_DAY = 3  # 单用户单款商品每日最大兑换次数
POINTS_DEDUCT_FIXED = True  # 固定抵扣积分，不支持自定义

# ========== 订单规则 ==========
REDEMPTION_ORDER_STATUS_COMPLETED = 1  # 兑换订单仅一种状态：已完成
REDEMPTION_NON_REFUNDABLE = True  # 不可退款、不可取消

# ========== 分页默认值 ==========
DEFAULT_PAGE = 1
DEFAULT_PAGE_SIZE = 10
MAX_PAGE_SIZE = 50  # 单页最大条数，防拖库

# ========== 通用响应码 ==========
RESP_SUCCESS = 200
RESP_BAD_REQUEST = 400
RESP_UNAUTHORIZED = 401
RESP_NOT_FOUND = 404
RESP_CONFLICT = 409
RESP_SERVER_ERROR = 500
