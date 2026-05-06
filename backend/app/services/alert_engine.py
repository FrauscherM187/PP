"""
Alert-Logik.

Wird von Collectors aufgerufen: 'check(metric, value)'.
Vergleicht Wert gegen alle aktiven Regeln. Bei Verletzung:
  1. Eintrag in 'alerts'-Tabelle
  2. Mail rausschicken
"""
import logging
from app.db.sqlite import SessionLocal, AlertRule, Alert
from app.services import mailer

logger = logging.getLogger(__name__)


def _violates(value: float, op: str, threshold: float) -> bool:
    return {
        ">":  value >  threshold,
        ">=": value >= threshold,
        "<":  value <  threshold,
        "<=": value <= threshold,
    }.get(op, False)


async def check(metric: str, value: float) -> None:
    db = SessionLocal()
    try:
        rules = db.query(AlertRule).filter(
            AlertRule.metric == metric, AlertRule.enabled == True
        ).all()
        for r in rules:
            if _violates(value, r.op, r.threshold):
                alert = Alert(rule_id=r.id, metric=metric, value=value)
                db.add(alert)
                db.commit()
                logger.warning("ALERT %s %s %.2f (Regel #%d)", metric, r.op, value, r.id)
                mailer.send_alert(r.email, metric, value, r.threshold)
    finally:
        db.close()
