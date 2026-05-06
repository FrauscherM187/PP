"""
SQLite via SQLAlchemy.

Speichert Stamm-/Stand-Daten:
  - alert_rules: konfigurierte Schwellenwerte
  - alerts:      ausgelöste Alarme + Historie
  - users:       Login (für später)

NICHT für Time-Series benutzen -- das gehört nach Influx!
"""
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, Session

from app.config import settings

engine = create_engine(f"sqlite:///{settings.sqlite_path}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


class AlertRule(Base):
    __tablename__ = "alert_rules"
    id = Column(Integer, primary_key=True)
    metric = Column(String, nullable=False)        # z.B. "temperature"
    op = Column(String, nullable=False)            # ">" "<" ">=" "<="
    threshold = Column(Float, nullable=False)
    email = Column(String, nullable=False)
    enabled = Column(Boolean, default=True)


class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True)
    rule_id = Column(Integer, ForeignKey("alert_rules.id"))
    metric = Column(String)
    value = Column(Float)
    ts = Column(DateTime, default=datetime.utcnow)
    resolved = Column(Boolean, default=False)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)


def init_db() -> None:
    """Tabellen anlegen (idempotent)."""
    import os
    os.makedirs(os.path.dirname(settings.sqlite_path) or ".", exist_ok=True)
    Base.metadata.create_all(bind=engine)


def get_session() -> Session:
    """Dependency-Funktion für FastAPI-Routen."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
