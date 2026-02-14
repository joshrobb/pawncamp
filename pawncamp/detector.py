"""Main orchestration loop: capture → motion detect → classify → spray/log."""

from __future__ import annotations

import logging
import signal
import time

from pawncamp.camera import Camera
from pawncamp.classifier import Classifier
from pawncamp.config import Config
from pawncamp.deterrent import Deterrent
from pawncamp.motion import MotionDetector
from pawncamp.notifier import Notifier, save_snapshot

logger = logging.getLogger(__name__)


class Detector:
    """Main detection loop orchestrator."""

    def __init__(
        self,
        config: Config,
        camera: Camera,
        motion: MotionDetector,
        classifier: Classifier,
        deterrent: Deterrent,
        notifier: Notifier,
    ) -> None:
        self._config = config
        self._camera = camera
        self._motion = motion
        self._classifier = classifier
        self._deterrent = deterrent
        self._notifier = notifier
        self._running = False

    def run(self) -> None:
        """Start the detection loop. Blocks until stopped."""
        self._running = True
        signal.signal(signal.SIGTERM, self._signal_handler)
        signal.signal(signal.SIGINT, self._signal_handler)

        logger.info("Detection loop starting")
        frame_interval = 1.0 / self._config.camera.framerate

        try:
            self._camera.start()
            self._deterrent.setup()

            while self._running:
                loop_start = time.monotonic()

                frame = self._camera.capture()

                if self._motion.detect(frame):
                    logger.debug("Motion detected")
                    result = self._classifier.classify(frame)
                    logger.info(
                        "Classification: %s (%.3f)", result.label, result.confidence
                    )

                    save_snapshot(frame, self._config.logging.snapshot_dir, result.label)

                    if self._classifier.is_intruder(result):
                        logger.warning(
                            "INTRUDER DETECTED: %s (%.3f)", result.label, result.confidence
                        )
                        sprayed = self._deterrent.spray()
                        self._notifier.send(
                            f"Intruder detected: {result.label} ({result.confidence:.0%})",
                            snapshot=frame,
                        )
                        if sprayed:
                            logger.info("Spray triggered")
                    elif result.label == "migloo":
                        logger.info("Migloo detected -- no action")
                    else:
                        logger.debug("No cat / low confidence -- no action")

                # Maintain target framerate
                elapsed = time.monotonic() - loop_start
                sleep_time = frame_interval - elapsed
                if sleep_time > 0:
                    time.sleep(sleep_time)

        except Exception:
            logger.exception("Detection loop error")
            raise
        finally:
            self.stop()

    def stop(self) -> None:
        """Stop the detection loop and clean up."""
        self._running = False
        self._deterrent.emergency_stop()
        self._deterrent.cleanup()
        self._camera.stop()
        logger.info("Detection loop stopped")

    def _signal_handler(self, signum: int, frame) -> None:
        logger.info("Signal %d received, stopping", signum)
        self._running = False
