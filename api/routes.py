from fastapi import APIRouter
from config import settings

router = APIRouter()

@router.get("/info")
async def info():
    return {
        "version": settings.VERSION,
        "service": settings.SERVICE_NAME,
        "author": settings.AUTHOR
    }