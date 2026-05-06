"""
InfluxDB Client + Helper.

write_point() ist der EINZIGE Weg, wie Collectors Daten ablegen.
read_*() Funktionen werden von den API-Routes aufgerufen.
"""
import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS

from app.config import settings

logger = logging.getLogger(__name__)

_client: Optional[InfluxDBClient] = None


def _get_client() -> InfluxDBClient:
    global _client
    if _client is None:
        _client = InfluxDBClient(
            url=settings.influx_url,
            token=settings.influx_token,
            org=settings.influx_org,
        )
    return _client


def write_point(measurement: str, tags: dict, fields: dict) -> None:
    """Schreibt einen Datenpunkt nach InfluxDB. Failt nicht hart."""
    try:
        point = Point(measurement)
        for k, v in tags.items():
            point = point.tag(k, v)
        for k, v in fields.items():
            point = point.field(k, v)
        point = point.time(datetime.now(timezone.utc), WritePrecision.NS)

        write_api = _get_client().write_api(write_options=SYNCHRONOUS)
        write_api.write(bucket=settings.influx_bucket, record=point)
    except Exception as e:
        logger.warning("Influx-Write fehlgeschlagen: %s", e)


def query_range(measurement: str, since: timedelta = timedelta(hours=1)) -> list[dict]:
    """Liest Datenpunkte der letzten X Zeit. Gibt [{ts, value}, ...] zurück."""
    try:
        query_api = _get_client().query_api()
        flux = f'''
            from(bucket: "{settings.influx_bucket}")
              |> range(start: -{int(since.total_seconds())}s)
              |> filter(fn: (r) => r._measurement == "{measurement}")
              |> filter(fn: (r) => r._field == "value")
        '''
        result = query_api.query(flux)
        out = []
        for table in result:
            for record in table.records:
                out.append({"ts": record.get_time().isoformat(), "value": record.get_value()})
        return out
    except Exception as e:
        logger.warning("Influx-Query fehlgeschlagen: %s", e)
        return []
