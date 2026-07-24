"""
MiniTrack — a minimalist team task tracker (FastAPI + SQLite).

This is the Day 3 practice repository for K21 Academy Course 2606.

Run it:
    pip install -r requirements.txt
    uvicorn app.main:app --reload
Then open http://127.0.0.1:8000/docs

See ARCHITECTURE.md for the layered design (api -> services -> data).
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.deps import get_repository
from app.api.routers import health, tasks
from app.core.logging import configure_logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    # Resolve through dependency_overrides (if set) so tests that override
    # get_repository with a tmp-path instance don't touch the real DB file.
    repository_factory = app.dependency_overrides.get(get_repository, get_repository)
    repository_factory().init()
    yield


def create_app() -> FastAPI:
    application = FastAPI(
        title="MiniTrack",
        description="A minimalist team task tracker — K21 Academy Day 3 practice repo.",
        version="0.2.0",
        lifespan=lifespan,
    )
    application.include_router(health.router)
    application.include_router(tasks.router)
    return application


app = create_app()
