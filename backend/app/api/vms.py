"""VM-Endpoints."""
from fastapi import APIRouter
from app.collectors import vm_monitor, net_monitor

router = APIRouter()


@router.get("")
def list_vms():
    """Liste aller VMs mit Live-Status."""
    return vm_monitor.list_vms()


@router.get("/network")
def network_status():
    return net_monitor.get_status()
