"""Pushover push notifications with optional snapshot."""

from __future__ import annotations

import logging
from pathlib import Path

import numpy as np

from pawncamp.config import NotificationConfig

logger = logging.getLogger(__name__)


class Notifier:
    """Sends push notifications via Pushover API."""

    def __init__(self, config: NotificationConfig) -> None:
        self._config = config

    def send(self, message: str, snapshot: np.ndarray | None = None) -> bool:
        """Send a notification. Returns True on success."""
        if not self._config.enabled:
            return False

        if not self._config.pushover_token or not self._config.pushover_user:
            logger.warning("Pushover credentials not configured")
            return False

        try:
            import httpx

            data = {
                "token": self._config.pushover_token,
                "user": self._config.pushover_user,
                "message": message,
                "priority": 1,
                "title": "Pawncamp Alert",
            }

            files = None
            if snapshot is not None and self._config.send_snapshot:
                import cv2

                _, jpeg = cv2.imencode(".jpg", cv2.cvtColor(snapshot, cv2.COLOR_RGB2BGR))
                files = {"attachment": ("snapshot.jpg", jpeg.tobytes(), "image/jpeg")}

            response = httpx.post(
                "https://api.pushover.net/1/messages.json",
                data=data,
                files=files,
                timeout=10,
            )
            response.raise_for_status()
            logger.info("Notification sent: %s", message)
            return True
        except Exception:
            logger.exception("Failed to send notification")
            return False


def save_snapshot(frame: np.ndarray, snapshot_dir: str, label: str) -> Path:
    """Save a snapshot JPEG and return the path."""
    import time

    import cv2

    directory = Path(snapshot_dir)
    directory.mkdir(parents=True, exist_ok=True)
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    path = directory / f"{timestamp}_{label}.jpg"
    cv2.imwrite(str(path), cv2.cvtColor(frame, cv2.COLOR_RGB2BGR))
    logger.info("Snapshot saved: %s", path)
    return path
