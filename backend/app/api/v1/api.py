from fastapi import APIRouter
from app.api.v1.endpoints import auth, reports, analytics, smart_bins

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(smart_bins.router, prefix="/smart-bins", tags=["smart-bins"])

