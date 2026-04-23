from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from app.api.routes import admin, films
from app.core.db import async_engine
from app.domain.models import Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up...")
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created")
    yield
    logger.info("Shutting down...")
    await async_engine.dispose()


app = FastAPI(
    title="Subtitles2Words",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(films.router)
app.include_router(admin.router)


@app.get("/health")
async def health():
    return {"status": "ok"}
