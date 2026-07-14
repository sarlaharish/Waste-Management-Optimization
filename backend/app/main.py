from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.api import api_router
from app.core.config import settings

app = FastAPI(title="AI Waste Management Optimization System", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")

@app.on_event("startup")
def on_startup():
    from app.database import init_db
    init_db()

@app.get("/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "wastewise",
        "environment": "demo",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
