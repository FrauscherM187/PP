"""
SMTP-Versand mit HTML-Templates.

Im Dev-Modus (kein smtp_user gesetzt) wird die Mail nur geloggt.
"""
import logging
import smtplib
from email.message import EmailMessage

from app.config import settings

logger = logging.getLogger(__name__)


def _html(metric: str, value: float, threshold: float) -> str:
    return f"""
    <html><body style="font-family: sans-serif">
      <h2 style="color:#c00">⚠ Alarm: {metric}</h2>
      <p>Aktueller Wert: <b>{value}</b></p>
      <p>Schwellwert:    <b>{threshold}</b></p>
      <hr>
      <small>Edge-Datacenter Monitoring · 3eITS</small>
    </body></html>
    """


def send_alert(to: str, metric: str, value: float, threshold: float) -> None:
    if not settings.smtp_user:
        logger.info("[Dev] Mail an %s: %s = %s (>%s)", to, metric, value, threshold)
        return

    msg = EmailMessage()
    msg["Subject"] = f"[Edge-DC] Alarm: {metric}"
    msg["From"] = settings.smtp_from
    msg["To"] = to
    msg.set_content(f"{metric} = {value} (Schwellwert {threshold})")
    msg.add_alternative(_html(metric, value, threshold), subtype="html")

    try:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as s:
            s.starttls()
            s.login(settings.smtp_user, settings.smtp_password)
            s.send_message(msg)
        logger.info("Mail an %s geschickt (%s)", to, metric)
    except Exception as e:
        logger.error("Mail-Versand fehlgeschlagen: %s", e)
