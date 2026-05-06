"""
Zentrale Konfiguration.

Liest Werte aus Environment-Variablen (bzw. .env-Datei) und stellt sie als
ein einziges importierbares Objekt 'settings' bereit.

Verwendung:
    from app.config import settings
    print(settings.smtp_host)
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- App ---
    app_name: str = "Edge-Datacenter Backend"
    debug: bool = True

    # --- InfluxDB ---
    influx_url: str = "http://influxdb:8086"
    influx_token: str = "dev-token-change-me"
    influx_org: str = "datacenter"
    influx_bucket: str = "metrics"

    # --- SQLite ---
    sqlite_path: str = "./data/alerts.db"

    # --- USB Devices (auf der echten VM gesetzt) ---
    usb_temp_port: str = "/dev/ttyUSB0"
    usb_power_port: str = "/dev/ttyUSB1"
    use_fake_sensors: bool = True   # zum Entwickeln ohne echte Hardware

    # --- SMTP / Mail-Alerts ---
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "monitoring@edge-dc.local"

    # --- Proxmox API ---
    proxmox_host: str = ""
    proxmox_user: str = ""
    proxmox_token: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
