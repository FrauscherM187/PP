"""
Alert-Endpoints.

GET    /api/alerts?active=true    -> aktive / vergangene Alarme
POST   /api/alerts/rules          -> neue Regel anlegen
GET    /api/alerts/rules          -> alle Regeln
DELETE /api/alerts/rules/{id}     -> Regel löschen
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.sqlite import AlertRule, Alert, get_session

router = APIRouter()


class RuleIn(BaseModel):
    metric: str
    op: str
    threshold: float
    email: str
    enabled: bool = True


@router.get("")
def list_alerts(active: bool = False, db: Session = Depends(get_session)):
    q = db.query(Alert)
    if active:
        q = q.filter(Alert.resolved == False)
    return [{"id": a.id, "metric": a.metric, "value": a.value,
             "ts": a.ts.isoformat(), "resolved": a.resolved}
            for a in q.order_by(Alert.ts.desc()).limit(100)]


@router.get("/rules")
def list_rules(db: Session = Depends(get_session)):
    return [{"id": r.id, "metric": r.metric, "op": r.op,
             "threshold": r.threshold, "email": r.email, "enabled": r.enabled}
            for r in db.query(AlertRule).all()]


@router.post("/rules")
def create_rule(rule: RuleIn, db: Session = Depends(get_session)):
    r = AlertRule(**rule.model_dump())
    db.add(r)
    db.commit()
    db.refresh(r)
    return {"id": r.id}


@router.delete("/rules/{rule_id}")
def delete_rule(rule_id: int, db: Session = Depends(get_session)):
    r = db.query(AlertRule).get(rule_id)
    if not r:
        raise HTTPException(404, "Regel nicht gefunden")
    db.delete(r)
    db.commit()
    return {"ok": True}
