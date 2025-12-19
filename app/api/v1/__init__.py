from fastapi import APIRouter

from . import plants

router = APIRouter()

router.include_router(plants.router, prefix="/plants", tags=["plants"])
