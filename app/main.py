from fastapi import FastAPI

from .api.v1.plants import router as plants_router

app = FastAPI(
    title="Plant Selection Assistant",
    version="0.1.0",
    description="Rule-based, explainable plant suitability recommendation API.",
)

app.include_router(plants_router, prefix="/api/v1/plants", tags=["plants"])


@app.get("/health")
async def health_check():
    return {"status": "ok"}
