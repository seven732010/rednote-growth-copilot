import logging

from fastapi import APIRouter, HTTPException

from app.models.schemas import SearchCrawlRequest, SearchCrawlResponse
from app.services.local_site_crawler_service import crawl_local_site_notes

router = APIRouter(prefix="/local-crawl", tags=["Local Crawl"])
logger = logging.getLogger(__name__)


@router.post("/search", response_model=SearchCrawlResponse)
async def search_and_crawl_notes(request: SearchCrawlRequest):
    try:
        return await crawl_local_site_notes(request)
    except Exception as e:
        logger.exception("Local crawl failed")
        raise HTTPException(status_code=500, detail=str(e) or "Local crawl failed")
