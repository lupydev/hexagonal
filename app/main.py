from fastapi import FastAPI
from fastapi.concurrency import asynccontextmanager

from app.infrastructure.db.sqlite import init_db
from app.interface.api.routes.book_router import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    try:
        init_db()
    except Exception as e:
        print(f"Error during startup: {e}")
        raise
    yield
    # Shutdown


app = FastAPI(
    title="Book API",
    version="1.0.0",
    description="Hexagonal architecture example with FastAPI and SQLModel, SOLID principles, Dependency Injection, and TDD",
    lifespan=lifespan,
)

app.include_router(router)


@app.get("/health")
async def health_check():
    return {"status": "ok"}
