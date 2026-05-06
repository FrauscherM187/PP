"""
Sensor-Endpoints.

GET /api/sensors/temperature?from=-1h
GET /api/sensors/power/current
GET /api/sensors/camera/snapshot
"""
from datetime import timedelta
from fastapi import APIRouter, Response, HTTPException

from app.db.influx import query_range
from app.collectors import camera

router = APIRouter()


def _parse_since(s: str) -> timedelta:
    """'-1h' / '-30m' / '-2d' -> timedelta. Tolerant gegenüber Müll."""
    if not s or not s.startswith("-"):
        return timedelta(hours=1)
    unit = s[-1]
    try:
        n = int(s[1:-1])
    except ValueError:
        return timedelta(hours=1)
    return {"s": timedelta(seconds=n), "m": timedelta(minutes=n),
            "h": timedelta(hours=n), "d": timedelta(days=n)}.get(unit, timedelta(hours=1))


@router.get("/temperature")
def temperature_history(**kwargs):
    """Verlaufsdaten Temperatur (Default: letzte Stunde)."""
    since = _parse_since(kwargs.get("from", "-1h"))
    return query_range("temperature", since)


@router.get("/power/current")
def power_current():
    data = query_range("power", timedelta(seconds=30))
    if not data:
        return {"value": None, "unit": "W"}
    return {"value": data[-1]["value"], "unit": "W"}


@router.get("/camera/snapshot")
def camera_snapshot():
    img = camera.snapshot()
    if img is None:
        raise HTTPException(503, "Kamera nicht verfügbar")
    return Response(content=img, media_type="image/jpeg")
