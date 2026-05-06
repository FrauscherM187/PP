"""
WebSocket-Endpoint /ws/live.

Frontend verbindet sich, bekommt alle paar Sekunden ein JSON-Update mit
aktuellen Sensorwerten. Push statt Polling.
"""
import asyncio
import json
from datetime import timedelta
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.db.influx import query_range
from app.collectors import vm_monitor, net_monitor

router = APIRouter()


@router.websocket("/ws/live")
async def live(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            temp = query_range("temperature", timedelta(seconds=10))
            power = query_range("power", timedelta(seconds=10))
            payload = {
                "temperature": temp[-1]["value"] if temp else None,
                "power_w": power[-1]["value"] if power else None,
                "vms": vm_monitor.list_vms(),
                "net": net_monitor.get_status(),
            }
            await ws.send_text(json.dumps(payload))
            await asyncio.sleep(2)
    except WebSocketDisconnect:
        return
