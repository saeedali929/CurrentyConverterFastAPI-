from fastapi import FastAPI

from app.api.conversion import router as conversion_router
from app.core.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Currency Conversion API")

app.include_router(conversion_router, tags=["conversion"])


@app.get("/health")
def health_check():
    return {"status": "ok"}
