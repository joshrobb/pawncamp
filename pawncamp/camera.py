"""Camera abstraction: picamera2 on Pi, OpenCV VideoCapture fallback for dev."""

from __future__ import annotations

import logging
from typing import Protocol

import numpy as np

from pawncamp.config import CameraConfig

logger = logging.getLogger(__name__)


class Camera(Protocol):
    def start(self) -> None: ...
    def capture(self) -> np.ndarray: ...
    def stop(self) -> None: ...


class OpenCVCamera:
    """Development camera using OpenCV VideoCapture."""

    def __init__(self, config: CameraConfig) -> None:
        self._config = config
        self._cap = None

    def start(self) -> None:
        import cv2

        self._cap = cv2.VideoCapture(0)
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self._config.width)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self._config.height)
        self._cap.set(cv2.CAP_PROP_FPS, self._config.framerate)
        if not self._cap.isOpened():
            raise RuntimeError("Failed to open camera")
        logger.info("OpenCV camera started (%dx%d)", self._config.width, self._config.height)

    def capture(self) -> np.ndarray:
        import cv2

        if self._cap is None:
            raise RuntimeError("Camera not started")
        ret, frame = self._cap.read()
        if not ret:
            raise RuntimeError("Failed to capture frame")
        # OpenCV returns BGR, convert to RGB
        return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    def stop(self) -> None:
        if self._cap is not None:
            self._cap.release()
            self._cap = None
            logger.info("OpenCV camera stopped")


class PiCamera:
    """Raspberry Pi camera using picamera2."""

    def __init__(self, config: CameraConfig) -> None:
        self._config = config
        self._picam = None

    def start(self) -> None:
        from picamera2 import Picamera2

        self._picam = Picamera2()
        camera_config = self._picam.create_still_configuration(
            main={"size": (self._config.width, self._config.height), "format": "RGB888"}
        )
        self._picam.configure(camera_config)
        self._picam.start()
        logger.info("Pi camera started (%dx%d)", self._config.width, self._config.height)

    def capture(self) -> np.ndarray:
        if self._picam is None:
            raise RuntimeError("Camera not started")
        return self._picam.capture_array()

    def stop(self) -> None:
        if self._picam is not None:
            self._picam.stop()
            self._picam = None
            logger.info("Pi camera stopped")


def create_camera(config: CameraConfig) -> Camera:
    """Factory: create the appropriate camera backend."""
    if config.backend == "picamera2":
        return PiCamera(config)
    elif config.backend == "opencv":
        return OpenCVCamera(config)
    else:
        raise ValueError(f"Unknown camera backend: {config.backend!r}")
