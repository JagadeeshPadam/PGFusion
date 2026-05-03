from fastapi import FastAPI
from contextlib import asynccontextmanager
from api_module.routers import router
from db_module.connection import db
from utils_module.logger import logger

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting up PGFusion API...")
    await db.connect()
    yield
    # Shutdown
    logger.info("Shutting down PGFusion API...")
    await db.disconnect()

app = FastAPI(title="PGFusion API", lifespan=lifespan)

app.include_router(router, prefix="/api/v1")

@app.get("/health")
async def health_check():
    return {"status": "ok"}
