"""
USB-Temperatur-Sensor.

Liest periodisch den Temperaturwert vom seriellen Port (z.B. /dev/ttyUSB0)
und schreibt ihn nach InfluxDB.

Im Fake-Modus (settings.use_fake_sensors=True) werden Zufallswerte erzeugt,
damit man ohne Hardware entwickeln kann.
"""
import logging
import random

from app.config import settings
from app.db.influx import write_point
from app.services import alert_engine

logger = logging.getLogger(__name__)


def _read_real() -> float:
    """Echter Sensor: serielle Schnittstelle auslesen."""
    import serial
    with serial.Serial(settings.usb_temp_port, 9600, timeout=2) as ser:
        line = ser.readline().decode().strip()
        return float(line)


def _read_fake() -> float:
    """Fake-Wert: schwankt um 25 °C +/- 3."""
    return round(25.0 + random.uniform(-3.0, 3.0), 2)


async def collect() -> None:
    try:
        value = _read_fake() if settings.use_fake_sensors else _read_real()
        write_point("temperature", tags={"sensor": "rack-1"}, fields={"value": value})
        await alert_engine.check("temperature", value)
        logger.debug("Temp: %.2f °C", value)
    except Exception as e:
        logger.error("Temperatur-Collector failed: %s", e)
