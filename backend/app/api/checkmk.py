"""
Single Endpoint für CheckMK Special Agent.

Liefert *einen* JSON-Blob mit allen aktuellen Werten, den CheckMK
periodisch scrapen kann.
"""
from datetime import timedelta
from fastapi import APIRouter

from app.db.influx import query_range
from app.collectors import vm_monitor, net_monitor

router = APIRouter()


@router.get("")
def checkmk_dump():
    temp = query_range("temperature", timedelta(seconds=30))
    power = query_range("power", timedelta(seconds=30))
    return {
        "temperature": temp[-1]["value"] if temp else None,
        "power_w": power[-1]["value"] if power else None,
        "vms": vm_monitor.list_vms(),
        "network": net_monitor.get_status(),
    }
