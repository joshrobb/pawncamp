#!/usr/bin/env python3
"""Manual solenoid test: fires the spray for a configurable duration."""

from __future__ import annotations

import argparse
import logging
import time

from pawncamp.config import load_config
from pawncamp.deterrent import Deterrent


def main() -> None:
    parser = argparse.ArgumentParser(description="Test the solenoid spray")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--duration", type=float, default=0.3, help="Spray duration in seconds")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    config = load_config(args.config)
    config.deterrent.spray_duration = args.duration

    deterrent = Deterrent(config.deterrent, dry_run=args.dry_run)
    deterrent.setup()

    print(f"Spraying for {args.duration}s in 3 seconds...")
    time.sleep(3)

    fired = deterrent.spray()
    if fired:
        print("Spray fired!")
        time.sleep(args.duration + 1)
    else:
        print("Spray did NOT fire (check config/cooldown)")

    deterrent.cleanup()
    print("Done.")


if __name__ == "__main__":
    main()
