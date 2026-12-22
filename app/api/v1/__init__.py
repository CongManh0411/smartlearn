from fastapi import APIRouter

from app.api.v1 import admin, assessment, auth, instructor, learning

router = APIRouter(prefix="/api/v1")
router.include_router(auth.router)
router.include_router(learning.router)
router.include_router(assessment.router)
router.include_router(instructor.router)
router.include_router(admin.router)
