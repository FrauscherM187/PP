"""
Netzwerk-Monitoring.

- Ping
- Port-Check (TCP)
- HTTP-Healthcheck
"""
import asyncio
import logging
import socket

logger = logging.getLogger(__name__)

# Hier später aus DB laden -- erstmal hardcoded zum Testen.
_TARGETS = [
    {"name": "Gateway",   "host": "192.168.1.1",  "port": None},
    {"name": "DNS",       "host": "8.8.8.8",       "port": 53},
    {"name": "Webserver", "host": "vm-1.local",    "port": 80},
]
_last_status: list[dict] = []


def _check_port(host: str, port: int, timeout: float = 1.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


async def _ping(host: str) -> bool:
    proc = await asyncio.create_subprocess_exec(
        "ping", "-c", "1", "-W", "1", host,
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.DEVNULL,
    )
    return await proc.wait() == 0


async def collect() -> None:
    global _last_status
    results = []
    for t in _TARGETS:
        if t["port"]:
            ok = await asyncio.to_thread(_check_port, t["host"], t["port"])
        else:
            ok = await _ping(t["host"])
        results.append({**t, "ok": ok})
    _last_status = results
    logger.debug("Net-Status: %s", [(r["name"], r["ok"]) for r in results])


def get_status() -> list[dict]:
    """Wird von /api/network/services aufgerufen."""
    return _last_status
