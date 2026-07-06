"""
通用工具函数
"""

import logging
import uuid
from datetime import datetime, timezone, timedelta

from decimal import Decimal

# ---------- 日志配置 ----------
logger = logging.getLogger("points_mall")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)


# ---------- 业务工具 ----------

def generate_order_no() -> str:
    """生成唯一订单号：RD + yyyyMMddHHmmss + 6位随机数"""
    now = datetime.now()
    timestamp = now.strftime("%Y%m%d%H%M%S")
    rand = uuid.uuid4().hex[:6].upper()
    return f"RD{timestamp}{rand}"


def format_datetime(dt: datetime) -> str:
    """datetime → ISO 格式字符串"""
    if dt is None:
        return ""
    # 假设服务器时区为 UTC，转为本地显示
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def today_start_utc() -> datetime:
    """今天 00:00:00 UTC（用于数据库按日查询）"""
    return datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)


def today_end_utc() -> datetime:
    """明天 00:00:00 UTC（左闭右开区间右边界）"""
    return today_start_utc() + timedelta(days=1)
