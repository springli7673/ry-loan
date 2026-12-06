# FastAPI 应用入口，类似 Java 的启动类
import sys
from contextlib import asynccontextmanager
from urllib.request import Request

import uvicorn
from fastapi import FastAPI
from starlette.responses import JSONResponse

from app.agents.orchestrator import init_insurance_orchestrator
from app.core.config import settings
from app.core.exceptions import ApplicationError
from app.core.logging import configure_logging, get_logger
from app.modules.chat.router import router as chat_router
from app.modules.chat_threads.router import router as chat_thread_router
from app.modules.product.router import router as product_router

# 日志配置
configure_logging(settings.logging.level)
logger=get_logger(__name__)


# 启动时检查数据库，关闭时释放连接池
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"【{settings.app.name}】应用启动中...")
    from app.infra.database import check_database, close_database
    from app.infra.checkpointer import init_checkpointer,close_checkpointer
    from app.rag import close_rag   
    try:
        #初始化数据库连接池
        await check_database()
        #初始化检查点
        checkpointer=await init_checkpointer()
        #初始化保险顾问Agent
        app.state.agent = await init_insurance_orchestrator(checkpointer)
        yield
    finally:
        #关闭RAG资源
        close_rag()
        logger.info("应用关闭中... ")
        #关闭数据库连接池
        await close_database()
        #关闭检查点连接池
        await close_checkpointer()

# 初始化 FastAPI
app=FastAPI(
    title=settings.app.name,
    debug=settings.app.debug,
    lifespan=lifespan,
)

# 注册路由
app.include_router(product_router)
app.include_router(chat_thread_router)
app.include_router(chat_router)

# 测试接口
@app.get("/healthy",summary="健康检测接口")
async def healthy()->dict[str,str]:
    logger.info("健康检测接口正常")
    return {"status":"ok"}

# 统一处理异常信息，发现是ChatThreadNotFoundError，返回对应的错误状态码和错误信息
@app.exception_handler(ApplicationError)
def handle_exception(request: Request, exc: ApplicationError):
    logger.error(f"处理异常, 请求路径: {request.url}, 异常信息: {exc}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.code,
            "message": exc.message
        }
    )




if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=False,
        loop= "asyncio:SelectorEventLoop" if sys.platform == "win32" else "auto",
    )
