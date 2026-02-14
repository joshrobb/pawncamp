"""Tests for motion detection."""

from __future__ import annotations

import numpy as np

from pawncamp.config import MotionConfig
from pawncamp.motion import MotionDetector


def _make_frame(value: int, height: int = 480, width: int = 640) -> np.ndarray:
    """Create a solid-color RGB frame."""
    return np.full((height, width, 3), value, dtype=np.uint8)


def test_first_frame_no_motion() -> None:
    """First frame should initialize background, not report motion."""
    config = MotionConfig()
    detector = MotionDetector(config)
    frame = _make_frame(128)
    assert detector.detect(frame) is False


def test_no_motion_on_identical_frames() -> None:
    """Identical frames should not trigger motion."""
    config = MotionConfig()
    detector = MotionDetector(config)
    frame = _make_frame(128)
    detector.detect(frame)  # initialize background
    assert detector.detect(frame) is False
    assert detector.detect(frame) is False


def test_motion_on_large_change() -> None:
    """A large change in pixel values should trigger motion."""
    config = MotionConfig(min_area=100, threshold=20)
    detector = MotionDetector(config)

    bg = _make_frame(50)
    detector.detect(bg)  # initialize

    # Create frame with a large bright region
    changed = _make_frame(50)
    changed[100:300, 100:400] = 200  # large bright rectangle

    assert detector.detect(changed) is True


def test_small_change_no_motion() -> None:
    """A small change below min_area should not trigger motion."""
    config = MotionConfig(min_area=5000, threshold=20)
    detector = MotionDetector(config)

    bg = _make_frame(100)
    detector.detect(bg)

    # Tiny change: 10x10 patch = 100 pixels, well below min_area=5000
    changed = bg.copy()
    changed[10:20, 10:20] = 255

    assert detector.detect(changed) is False


def test_reset() -> None:
    """After reset, next frame should be treated as first (no motion)."""
    config = MotionConfig()
    detector = MotionDetector(config)
    detector.detect(_make_frame(100))
    detector.reset()
    assert detector.detect(_make_frame(200)) is False
