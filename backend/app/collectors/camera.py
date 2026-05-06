"""
USB-Webcam.

- snapshot()  -> aktuellen Frame als JPEG-Bytes zurückgeben
- mjpeg()     -> Generator für MJPEG-Stream
"""
import logging
from typing import Optional

logger = logging.getLogger(__name__)
_camera = None


def _get_camera():
    """Lazy: erst beim ersten Aufruf öffnen."""
    global _camera
    if _camera is None:
        try:
            import cv2
            _camera = cv2.VideoCapture(0)
        except Exception as e:
            logger.warning("Kamera konnte nicht geöffnet werden: %s", e)
            _camera = False  # markiert als "kaputt"
    return _camera


def snapshot() -> Optional[bytes]:
    """Aktuelles JPEG-Bild der Webcam. None wenn keine Kamera da."""
    cam = _get_camera()
    if not cam:
        return None
    try:
        import cv2
        ok, frame = cam.read()
        if not ok:
            return None
        ok, buf = cv2.imencode(".jpg", frame)
        return buf.tobytes() if ok else None
    except Exception as e:
        logger.error("Snapshot failed: %s", e)
        return None
