from fastapi import APIRouter

from app.api import activity, auth, brands, campaigns, leads, orgs, tasks

router = APIRouter()
router.include_router(auth.router)
router.include_router(orgs.router)
router.include_router(brands.router)
router.include_router(tasks.router)
router.include_router(campaigns.router)
router.include_router(leads.router)
router.include_router(activity.router)
