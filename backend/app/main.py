import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import get_settings
from app.database.connection import close_db
from app.middleware.error_handler import RequestLoggingMiddleware, register_exception_handlers
from app.routers import (
    admin,
    ai,
    auth,
    community,
    dashboard,
    flashcards,
    games,
    leaderboard,
    learning,
    mascots,
    quiz,
    review,
    users,
    vocabulary,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    yield
    await close_db()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        description="Nền tảng Web học tiếng Anh giao tiếp tích hợp AI Gemini (A1 → B2).",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RequestLoggingMiddleware)
    register_exception_handlers(app)

    # Register API routers
    app.include_router(auth.router)
    app.include_router(users.router)
    app.include_router(mascots.router)
    app.include_router(dashboard.router)
    app.include_router(learning.router)
    app.include_router(vocabulary.router)
    app.include_router(quiz.router)
    app.include_router(review.router)
    app.include_router(flashcards.router)
    app.include_router(games.router)
    app.include_router(ai.router)
    app.include_router(community.router)
    app.include_router(leaderboard.router)
    app.include_router(admin.router)

    @app.get("/api/health", tags=["System"])
    async def health_check():
        return {"status": "ok", "app": settings.APP_NAME, "env": settings.APP_ENV}

    # Serve frontend static files when directory exists
    frontend_dir = Path(__file__).resolve().parents[2] / "frontend"
    if frontend_dir.exists():
        app.mount("/", StaticFiles(directory=str(frontend_dir), html=True), name="frontend")

    return app


app = create_app()
