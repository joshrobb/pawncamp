"""Integration test for the detection loop with mocked components."""

from __future__ import annotations

import threading
import time
from unittest.mock import MagicMock

import numpy as np

from pawncamp.classifier import Classification, Classifier
from pawncamp.config import Config
from pawncamp.detector import Detector
from pawncamp.deterrent import Deterrent
from pawncamp.motion import MotionDetector
from pawncamp.notifier import Notifier


def _make_frame() -> np.ndarray:
    return np.zeros((480, 640, 3), dtype=np.uint8)


def test_intruder_triggers_spray(tmp_path) -> None:
    """When motion + intruder detected, spray should fire."""
    config = Config()
    config.logging.snapshot_dir = str(tmp_path / "snaps")

    # Mock camera: just returns a frame (stopper thread will end the loop)
    camera = MagicMock()
    camera.capture.return_value = _make_frame()

    # Motion: always detects
    motion = MagicMock(spec=MotionDetector)
    motion.detect.return_value = True

    # Classifier: always says rewi with high confidence
    intruder_result = Classification(
        label="rewi", confidence=0.95,
        all_scores={"rewi": 0.95, "migloo": 0.03, "no_cat": 0.02},
    )
    classifier = MagicMock(spec=Classifier)
    classifier.classify.return_value = intruder_result
    classifier.is_intruder.return_value = True

    # Deterrent: dry run
    deterrent = MagicMock(spec=Deterrent)
    deterrent.spray.return_value = True

    notifier = MagicMock(spec=Notifier)

    detector = Detector(
        config=config,
        camera=camera,
        motion=motion,
        classifier=classifier,
        deterrent=deterrent,
        notifier=notifier,
    )

    # Run in thread and stop after a moment
    def run_and_stop():
        time.sleep(0.3)
        detector.stop()

    stopper = threading.Thread(target=run_and_stop, daemon=True)
    stopper.start()

    # The loop will stop either via StopIteration or the stopper thread
    try:
        detector.run()
    except (StopIteration, StopAsyncIteration, RuntimeError):
        pass

    # Verify spray was called
    assert deterrent.spray.called
    assert classifier.classify.called
    assert notifier.send.called


def test_migloo_no_spray(tmp_path) -> None:
    """When Migloo is detected, spray should NOT fire."""
    config = Config()
    config.logging.snapshot_dir = str(tmp_path / "snaps")

    camera = MagicMock()
    camera.capture.return_value = _make_frame()

    motion = MagicMock(spec=MotionDetector)
    motion.detect.return_value = True

    migloo_result = Classification(
        label="migloo", confidence=0.97,
        all_scores={"migloo": 0.97, "rewi": 0.02, "no_cat": 0.01},
    )
    classifier = MagicMock(spec=Classifier)
    classifier.classify.return_value = migloo_result
    classifier.is_intruder.return_value = False

    deterrent = MagicMock(spec=Deterrent)
    notifier = MagicMock(spec=Notifier)

    detector = Detector(
        config=config,
        camera=camera,
        motion=motion,
        classifier=classifier,
        deterrent=deterrent,
        notifier=notifier,
    )

    def run_and_stop():
        time.sleep(0.2)
        detector.stop()

    stopper = threading.Thread(target=run_and_stop, daemon=True)
    stopper.start()

    try:
        detector.run()
    except (StopIteration, RuntimeError):
        pass

    # Spray should NOT have been called
    deterrent.spray.assert_not_called()
