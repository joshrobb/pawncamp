"""Frame-differencing motion detection."""

from __future__ import annotations

import logging

import cv2
import numpy as np

from pawncamp.config import MotionConfig

logger = logging.getLogger(__name__)


class MotionDetector:
    """Detects motion via background subtraction with frame differencing.

    Flow: Gaussian blur → grayscale → frame diff → threshold → dilate → contour filter.
    Background model updated via EMA only when idle (no motion detected).
    """

    def __init__(self, config: MotionConfig) -> None:
        self._config = config
        self._background: np.ndarray | None = None

    def detect(self, frame: np.ndarray) -> bool:
        """Return True if significant motion is detected in the frame (RGB input)."""
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        blurred = cv2.GaussianBlur(gray, (self._config.blur_size, self._config.blur_size), 0)

        if self._background is None:
            self._background = blurred.astype(np.float64)
            return False

        bg_uint8 = self._background.astype(np.uint8)
        diff = cv2.absdiff(blurred, bg_uint8)
        _, thresh = cv2.threshold(diff, self._config.threshold, 255, cv2.THRESH_BINARY)
        thresh = cv2.dilate(thresh, None, iterations=2)

        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        motion = any(cv2.contourArea(c) >= self._config.min_area for c in contours)

        if not motion:
            # Update background model via EMA only when idle
            cv2.accumulateWeighted(blurred, self._background, self._config.background_alpha)

        return motion

    def reset(self) -> None:
        """Reset the background model."""
        self._background = None
