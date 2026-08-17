from fastapi import APIRouter
from backend.app.api.endpoints import profile, businesses, opportunities, outreach, reports, backup

api_router = APIRouter()

api_router.include_router(profile.router, tags=["Profile & Services"])
api_router.include_router(businesses.router, tags=["Businesses"])
api_router.include_router(opportunities.router, tags=["Opportunities & Leads"])
api_router.include_router(outreach.router, tags=["Outreach & Followups"])
api_router.include_router(reports.router, tags=["Daily Reports"])
api_router.include_router(backup.router, tags=["Backup"])
