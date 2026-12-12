from fastapi import APIRouter

from app.api import auth, brands, orgs

router = APIRouter()
router.include_router(auth.router)
router.include_router(orgs.router)
router.include_router(brands.router)
