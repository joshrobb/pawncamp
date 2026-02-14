"""CLI entry point for pawncamp."""

from __future__ import annotations

import argparse
import logging
import sys

from pawncamp.camera import create_camera
from pawncamp.classifier import Classifier
from pawncamp.config import load_config
from pawncamp.detector import Detector
from pawncamp.deterrent import Deterrent
from pawncamp.motion import MotionDetector
from pawncamp.notifier import Notifier


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="pawncamp",
        description="AI cat recognition + water spray deterrent",
    )
    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Path to YAML config file (default: config.yaml)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Disable solenoid (log only, no spray)",
    )
    args = parser.parse_args()

    config = load_config(args.config)

    logging.basicConfig(
        level=getattr(logging, config.logging.level.upper(), logging.INFO),
        format="%(asctime)s %(name)s %(levelname)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    logger = logging.getLogger("pawncamp")

    if args.dry_run:
        logger.info("DRY RUN mode enabled")

    camera = create_camera(config.camera)
    motion = MotionDetector(config.motion)
    classifier = Classifier(config.classifier)
    deterrent = Deterrent(config.deterrent, dry_run=args.dry_run)
    notifier = Notifier(config.notifications)

    try:
        classifier.load()
    except FileNotFoundError:
        logger.error(
            "Model file not found: %s -- run training first or set classifier.model_path",
            config.classifier.model_path,
        )
        sys.exit(1)

    detector = Detector(
        config=config,
        camera=camera,
        motion=motion,
        classifier=classifier,
        deterrent=deterrent,
        notifier=notifier,
    )
    detector.run()


if __name__ == "__main__":
    main()
