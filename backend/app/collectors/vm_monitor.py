"""
VM-Monitoring (Proxmox).

Fragt die Proxmox-API ab und schreibt CPU/RAM/Status pro VM nach Influx.
"""
import logging
import random

from app.config import settings
from app.db.influx import write_point

logger = logging.getLogger(__name__)


def _query_proxmox() -> list[dict]:
    """Echte Proxmox-API-Abfrage. TODO: implementieren wenn Flo die Creds hat."""
    # Beispiel mit proxmoxer-Library:
    #   from proxmoxer import ProxmoxAPI
    #   px = ProxmoxAPI(settings.proxmox_host, user=settings.proxmox_user, ...)
    #   nodes = px.nodes.get()
    return []


def _query_fake() -> list[dict]:
    """Fake: 3 VMs mit zufälligen Werten."""
    return [
        {"name": f"vm-{i}", "status": "running", "cpu": round(random.uniform(0.05, 0.8), 2),
         "ram": round(random.uniform(0.2, 0.9), 2)}
        for i in range(1, 4)
    ]


async def collect() -> None:
    try:
        vms = _query_fake() if settings.use_fake_sensors else _query_proxmox()
        for vm in vms:
            write_point(
                "vm",
                tags={"name": vm["name"]},
                fields={
                    "cpu": vm["cpu"],
                    "ram": vm["ram"],
                    "up": 1 if vm["status"] == "running" else 0,
                },
            )
        logger.debug("VM-Snapshot: %d VMs", len(vms))
    except Exception as e:
        logger.error("VM-Collector failed: %s", e)


def list_vms() -> list[dict]:
    """Wird von /api/vms aufgerufen."""
    return _query_fake() if settings.use_fake_sensors else _query_proxmox()
