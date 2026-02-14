#!/usr/bin/env python3
"""Capture training data on the Pi: saves frames on motion as JPEG."""

from __future__ import annotations

import argparse
import logging
import time
from pathlib import Path

from pawncamp.camera import create_camera
from pawncamp.config import load_config
from pawncamp.motion import MotionDetector


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect training images on motion")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--output", default="data/unlabelled", help="Output directory")
    parser.add_argument("--interval", type=float, default=2.0, help="Min seconds between captures")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    logger = logging.getLogger(__name__)

    config = load_config(args.config)
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    camera = create_camera(config.camera)
    motion = MotionDetector(config.motion)

    camera.start()
    last_capture = 0.0
    count = 0

    logger.info("Collecting images to %s (Ctrl+C to stop)", output_dir)

    try:
        while True:
            frame = camera.capture()
            if motion.detect(frame):
                now = time.monotonic()
                if now - last_capture >= args.interval:
                    import cv2

                    timestamp = time.strftime("%Y%m%d_%H%M%S")
                    path = output_dir / f"{timestamp}_{count:04d}.jpg"
                    cv2.imwrite(str(path), cv2.cvtColor(frame, cv2.COLOR_RGB2BGR))
                    count += 1
                    last_capture = now
                    logger.info("Captured %s (%d total)", path.name, count)
            time.sleep(1.0 / config.camera.framerate)
    except KeyboardInterrupt:
        logger.info("Stopped. Collected %d images.", count)
    finally:
        camera.stop()


if __name__ == "__main__":
    main()
