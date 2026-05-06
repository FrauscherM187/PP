"""
FastAPI Entry Point.

Startet die App, registriert alle Router, konfiguriert CORS und startet
beim Hochfahren den APScheduler (periodische Sensor-/VM-Abfragen).

Lokal starten:
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

API-Docs dann unter:  http://localhost:8000/docs
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.scheduler import start_scheduler, stop_scheduler
from app.api import sensors, vms, alerts, checkmk, ws


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    start_scheduler()
    yield
    # Shutdown
    stop_scheduler()


app = FastAPI(
    title=settings.app_name,
    description="Backend für Edge-Datacenter-Monitoring (3eITS Projekt)",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS: Frontend (Mate) darf von überall im LAN aus zugreifen.
# In Produktion nicht "*" sondern z.B. "http://10.0.0.50".
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Router registrieren
app.include_router(sensors.router, prefix="/api/sensors", tags=["sensors"])
app.include_router(vms.router, prefix="/api/vms", tags=["vms"])
app.include_router(alerts.router, prefix="/api/alerts", tags=["alerts"])
app.include_router(checkmk.router, prefix="/api/checkmk", tags=["checkmk"])
app.include_router(ws.router, tags=["websocket"])


@app.get("/")
def root():
    return {"app": settings.app_name, "status": "ok", "docs": "/docs"}


@app.get("/health")
def health():
    """Healthcheck für Docker / CheckMK."""
    return {"status": "healthy"}
