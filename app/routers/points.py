"""
接口 5：用户积分明细列表
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import and_, func

from app.db import get_db
from app.models import PointsLog, User
from app.schemas import PointsLogRequest, PointsLogResponse, PointsLogItem
from app.utils.auth import get_current_user
from app.utils.helpers import logger, format_datetime

router = APIRouter(prefix="/api/points", tags=["积分明细"])


@router.post("/logs", response_model=PointsLogResponse)
def points_logs(
    req: PointsLogRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """
    分页查询当前用户积分变动明细。
    - source_type: order_reward（下单奖励） / redemption_deduct（兑换扣除）
    - log_type: income（收入，即 change_points > 0） / expense（支出，即 change_points < 0）
    """
    # 根据类型筛选
    if req.log_type == "income":
        filters = and_(
            PointsLog.user_id == user.id,
            PointsLog.change_points > 0,
        )
    else:
        filters = and_(
            PointsLog.user_id == user.id,
            PointsLog.change_points < 0,
        )

    # 总数
    total = db.query(func.count(PointsLog.id)).filter(filters).scalar()

    # 分页
    offset = (req.page - 1) * req.page_size
    logs = (
        db.query(PointsLog)
        .filter(filters)
        .order_by(PointsLog.created_at.desc())
        .limit(req.page_size)
        .offset(offset)
        .all()
    )

    items = [
        PointsLogItem(
            id=o.id,
            change_points=o.change_points,
            source_type=o.source_type,
            source_id=o.source_id,
            balance_after=o.balance_after or 0,
            remark=o.remark or "",
            created_at=format_datetime(o.created_at),
        )
        for o in logs
    ]

    logger.info(
        "积分明细查询: user_id=%s, type=%s, page=%d, total=%d",
        user.id, req.log_type, req.page, total,
    )

    return PointsLogResponse(
        total=total,
        page=req.page,
        page_size=req.page_size,
        items=items,
    )
