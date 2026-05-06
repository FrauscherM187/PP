# Edge-Datacenter Backend

Backend für das Monitoring-Portal des Edge-Datacenter-Projekts (3eITS).
Python 3.11 · FastAPI · InfluxDB · SQLite.

> **Owner:** Michael (Backend + CheckMK + Monitoring)

---

## Schnellstart (lokal, mit Docker)

Voraussetzung: **Docker Desktop** installiert.

```bash
# 1. ins backend/ wechseln
cd backend

# 2. .env aus Template kopieren
cp .env.example .env       # Windows: copy .env.example .env

# 3. starten
docker-compose up --build
```

Das war's. Im Browser:

| URL | Was |
|---|---|
| http://localhost:8000          | Root-Endpoint, Status |
| http://localhost:8000/docs     | **Swagger UI** – alle Endpoints klickbar testen |
| http://localhost:8000/health   | Healthcheck |
| http://localhost:8086          | InfluxDB Web-UI (admin / admin12345) |

Im **Fake-Modus** (Default in `.env`) werden Sensorwerte zufällig generiert –
du brauchst keine Hardware zum Entwickeln.

Stoppen: `Ctrl+C`, dann `docker-compose down`.

---

## Schnellstart (lokal, ohne Docker)

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate              # Windows
# source .venv/bin/activate         # Linux/Mac
pip install -r requirements.txt
cp .env.example .env

uvicorn app.main:app --reload
```

⚠ Ohne InfluxDB scheitern die `query_range`-Aufrufe still –
für richtigen Test InfluxDB lokal/Docker laufen lassen.

---

## Projektstruktur

```
backend/
├── app/
│   ├── main.py          → FastAPI Entry, CORS, Router, Lifespan
│   ├── config.py        → .env → settings-Objekt
│   ├── scheduler.py     → APScheduler: WANN welcher Collector läuft
│   ├── db/
│   │   ├── influx.py    → write_point() + query_range() für Time-Series
│   │   └── sqlite.py    → SQLAlchemy-Models: AlertRule, Alert, User
│   ├── collectors/      → PULL-Module (Hardware/VMs/Network → Influx)
│   │   ├── usb_temp.py
│   │   ├── usb_power.py
│   │   ├── camera.py
│   │   ├── vm_monitor.py
│   │   └── net_monitor.py
│   ├── api/             → HTTP-Endpoints für Frontend + CheckMK
│   │   ├── sensors.py
│   │   ├── vms.py
│   │   ├── alerts.py
│   │   ├── checkmk.py
│   │   └── ws.py        → /ws/live WebSocket
│   └── services/        → Business-Logik
│       ├── alert_engine.py
│       └── mailer.py
├── tests/               → pytest
├── requirements.txt
├── docker-compose.yml   → Backend + InfluxDB
├── Dockerfile
├── .env.example
└── README.md
```

---

## Konventionen

- **Sauber trennen:** `collectors/` holen Daten, `services/` Logik, `api/` nur Routen.
- **Alle Collectors sind async** und müssen in `scheduler.py` registriert werden.
- **Config nur via `.env`**, keine Hardcodes.
- **Influx für Metriken, SQLite für Zustand** – niemals Time-Series in SQLite.
- **Frontend redet ausschließlich mit `/api/*` und `/ws/live`** – kein direkter DB-Zugriff.
- **CheckMK ist nur Konsument**: scrapt `/api/checkmk`, hat keine eigenen Collectors.

---

## Neuen Sensor hinzufügen (Rezept)

1. Neue Datei `app/collectors/foo.py` anlegen, `async def collect():` schreiben.
2. In `scheduler.py` registrieren:
   ```python
   scheduler.add_job(foo.collect, "interval", seconds=10, id="foo")
   ```
3. Falls Frontend ihn anzeigen soll: Endpoint in `api/sensors.py` ergänzen.

---

## Tests

```bash
pip install pytest
pytest
```

---

## Deployment auf Server-VM (Ubuntu Server)

```bash
# Auf der VM:
git clone <repo-url>
cd backend
cp .env.example .env
nano .env                           # echte SMTP-/Proxmox-Werte eintragen
                                    # USE_FAKE_SENSORS=false setzen!

# In docker-compose.yml die 'devices:'-Sektion einkommentieren
docker-compose up -d --build
```

Erreichbar dann unter `http://<VM-IP>:8000`.

---

## Team-Schnittstellen

| Rolle | Kollege | Schnittstelle zu mir |
|---|---|---|
| Frontend | Mate | `GET /api/*`, `WS /ws/live` |
| Virtualisierung | Flo | Proxmox-API-Creds in `.env`, USB-Passthrough zur VM |
| Hardware | Leon | `/dev/ttyUSB*` müssen in der VM sichtbar sein |
| Netzwerk | Simon | Ziele in `net_monitor._TARGETS` (später aus DB) |
