from __future__ import annotations

import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session

from app.api.routes import auth, dashboard, history, portal, stats, users
from app.core.config import get_settings
from app.core.exceptions import AppError
from app.core.response import success
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.services.seed import seed_database

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(__name__)

settings = get_settings()
Path("data").mkdir(parents=True, exist_ok=True)

app = FastAPI(title=settings.app_name, version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://127.0.0.1:3000", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError):
    return JSONResponse(status_code=exc.status_code, content={"code": exc.code, "message": exc.message, "data": None})


@app.exception_handler(HTTPException)
async def http_error_handler(_: Request, exc: HTTPException):
    message = exc.detail if isinstance(exc.detail, str) else "请求处理失败"
    return JSONResponse(status_code=exc.status_code, content={"code": exc.status_code, "message": message, "data": None})


@app.exception_handler(RequestValidationError)
async def validation_error_handler(_: Request, exc: RequestValidationError):
    message = "提交内容格式不正确"
    if exc.errors():
        first_error = exc.errors()[0]
        raw_message = first_error.get("msg", "")
        if raw_message.startswith("Value error, "):
            message = raw_message.replace("Value error, ", "", 1)
        elif first_error.get("type") == "missing":
            message = "请完整填写必填项"
    return JSONResponse(status_code=422, content={"code": 422, "message": message, "data": None})


@app.exception_handler(Exception)
async def unexpected_error_handler(_: Request, exc: Exception):
    logger.exception("未处理异常: %s", exc)
    return JSONResponse(status_code=500, content={"code": 500, "message": "服务器错误，请稍后重试", "data": None})


@app.get("/api/health")
def health():
    return success({"status": "ok"})


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()


app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(portal.router)
app.include_router(history.router)
app.include_router(stats.router)
app.include_router(users.router)
