import sys
import asyncio
import logging

if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from app.core.config import settings
from app.core.exceptions import AppError, ConfigurationError, ExternalServiceError, ResourceNotFoundError
from app.api.routes_health import router as health_router
from app.api.routes_analysis import router as analysis_router
from app.api.routes_topics import router as topics_router
from app.api.routes_content import router as content_router
from app.api.routes_agent import router as agent_router
from app.api.routes_local_site_crawler import router as local_crawl_router
from app.api.routes_publish import router as publish_router
from app.api.routes_feishu import router as feishu_router
from app.api.routes_xhs_service import router as xhs_service_router

logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    description="AI-powered content mining and generation system for social media."
)

app.include_router(health_router)
app.include_router(analysis_router)
app.include_router(topics_router)
app.include_router(content_router)
app.include_router(agent_router)
app.include_router(local_crawl_router)
app.include_router(publish_router)
app.include_router(feishu_router)
app.include_router(xhs_service_router)

settings.image_output_path.mkdir(parents=True, exist_ok=True)
app.mount("/images", StaticFiles(directory=str(settings.image_output_path)), name="images")
app.mount("/static", StaticFiles(directory=str(settings.static_path)), name="static")


@app.exception_handler(ConfigurationError)
async def configuration_error_handler(_: Request, exc: ConfigurationError) -> JSONResponse:
    return JSONResponse(status_code=503, content={"detail": str(exc)})


@app.exception_handler(ResourceNotFoundError)
async def resource_not_found_handler(_: Request, exc: ResourceNotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(ExternalServiceError)
async def external_service_error_handler(_: Request, exc: ExternalServiceError) -> JSONResponse:
    return JSONResponse(status_code=502, content={"detail": str(exc)})


@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(ValueError)
async def value_error_handler(_: Request, exc: ValueError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})

@app.get("/", tags=["Root"])
def root():
    return RedirectResponse(url="/static/index.html")
