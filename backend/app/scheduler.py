"""
APScheduler-Setup.

Definiert WANN welcher Collector läuft.
Neue Sensoren -> hier registrieren.
"""
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.collectors import usb_temp, usb_power, vm_monitor, net_monitor

logger = logging.getLogger(__name__)
scheduler = AsyncIOScheduler()


def start_scheduler() -> None:
    # Temperatur alle 5s
    scheduler.add_job(usb_temp.collect, "interval", seconds=5, id="usb_temp")
    # Strom alle 10s
    scheduler.add_job(usb_power.collect, "interval", seconds=10, id="usb_power")
    # VMs alle 30s
    scheduler.add_job(vm_monitor.collect, "interval", seconds=30, id="vm_monitor")
    # Netzwerk-Checks alle 60s
    scheduler.add_job(net_monitor.collect, "interval", seconds=60, id="net_monitor")

    scheduler.start()
    logger.info("Scheduler gestartet mit %d Jobs", len(scheduler.get_jobs()))


def stop_scheduler() -> None:
    scheduler.shutdown(wait=False)
    logger.info("Scheduler gestoppt")
