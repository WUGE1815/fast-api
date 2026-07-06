"""
Token 认证依赖 —— 从请求头 X-User-Token 中解析 openid
小程序场景：前端登录后将 openid 放入请求头，服务端据此识别用户
"""

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.config import RESP_UNAUTHORIZED
from app.db import get_db
from app.models import User


def get_current_user(
    user_token: str = Header(..., alias="X-User-Token"),
    db: Session = Depends(get_db),
) -> User:
    """
    校验用户登录态。
    - token 为空或用户不存在 → 401
    - 成功 → 返回 User 对象
    """
    if not user_token or not user_token.strip():
        raise HTTPException(
            status_code=RESP_UNAUTHORIZED,
            detail={"code": RESP_UNAUTHORIZED, "msg": "请先登录"},
        )

    user = db.query(User).filter(User.openid == user_token.strip()).first()
    if not user:
        raise HTTPException(
            status_code=RESP_UNAUTHORIZED,
            detail={"code": RESP_UNAUTHORIZED, "msg": "登录已过期，请重新登录"},
        )

    return user
