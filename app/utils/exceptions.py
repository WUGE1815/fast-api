"""
全局异常处理器 —— 禁止原生报错泄露到前端
"""

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from pydantic import ValidationError

from app.config import RESP_SERVER_ERROR, RESP_BAD_REQUEST
from app.utils.helpers import logger


def register_exception_handlers(app: FastAPI):
    """注册全局异常拦截"""

    # 422 Pydantic 参数校验错误 → 400
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        logger.warning(f"参数校验失败: {exc.errors()}")
        first_msg = exc.errors()[0].get("msg", "参数错误") if exc.errors() else "参数错误"
        return JSONResponse(
            status_code=RESP_BAD_REQUEST,
            content={"code": RESP_BAD_REQUEST, "msg": first_msg, "data": None},
        )

    # 通用 500
    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
        logger.error(f"数据库异常: {exc}", exc_info=True)
        return JSONResponse(
            status_code=RESP_SERVER_ERROR,
            content={"code": RESP_SERVER_ERROR, "msg": "服务异常，请稍后重试", "data": None},
        )

    # 兜底
    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        logger.error(f"未预期异常: {exc}", exc_info=True)
        return JSONResponse(
            status_code=RESP_SERVER_ERROR,
            content={"code": RESP_SERVER_ERROR, "msg": "服务异常，请稍后重试", "data": None},
        )
