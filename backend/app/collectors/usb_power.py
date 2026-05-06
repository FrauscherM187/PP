"""
USB-Strommessgerät.

Liest aktuellen Verbrauch (Watt) und kumulativen Verbrauch (kWh).
"""
import logging
import random

from app.config import settings
from app.db.influx import write_point
from app.services import alert_engine

logger = logging.getLogger(__name__)
_kwh_total = 0.0


def _read_real() -> tuple[float, float]:
    import serial
    with serial.Serial(settings.usb_power_port, 9600, timeout=2) as ser:
        line = ser.readline().decode().strip()
        watt, kwh = line.split(",")
        return float(watt), float(kwh)


def _read_fake() -> tuple[float, float]:
    global _kwh_total
    watt = round(400.0 + random.uniform(-50.0, 50.0), 1)
    _kwh_total += watt / 1000 / 360  # so tun als wäre 10s vergangen
    return watt, round(_kwh_total, 4)


async def collect() -> None:
    try:
        watt, kwh = _read_fake() if settings.use_fake_sensors else _read_real()
        write_point("power", tags={"device": "rack-1"}, fields={"watt": watt, "kwh": kwh})
        await alert_engine.check("power", watt)
        logger.debug("Power: %.1f W (%.4f kWh total)", watt, kwh)
    except Exception as e:
        logger.error("Power-Collector failed: %s", e)
