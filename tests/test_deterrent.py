"""Tests for the deterrent (solenoid control)."""

from __future__ import annotations

import time

from pawncamp.config import DeterrentConfig
from pawncamp.deterrent import Deterrent


def test_dry_run_spray() -> None:
    """Dry run should report spray fired but not touch GPIO."""
    config = DeterrentConfig(spray_duration=0.1, cooldown=0.0)
    deterrent = Deterrent(config, dry_run=True)
    deterrent.setup()

    assert deterrent.spray() is True
    time.sleep(0.2)  # let spray thread finish
    deterrent.cleanup()


def test_cooldown() -> None:
    """Second spray within cooldown should be rejected."""
    config = DeterrentConfig(spray_duration=0.05, cooldown=5.0)
    deterrent = Deterrent(config, dry_run=True)
    deterrent.setup()

    assert deterrent.spray() is True
    time.sleep(0.1)
    assert deterrent.spray() is False  # still in cooldown

    deterrent.cleanup()


def test_disabled() -> None:
    """Spray should not fire when enabled=False."""
    config = DeterrentConfig(enabled=False)
    deterrent = Deterrent(config, dry_run=True)
    deterrent.setup()

    assert deterrent.spray() is False
    deterrent.cleanup()


def test_emergency_stop() -> None:
    """Emergency stop should disable further sprays."""
    config = DeterrentConfig(spray_duration=0.05, cooldown=0.0)
    deterrent = Deterrent(config, dry_run=True)
    deterrent.setup()

    deterrent.emergency_stop()
    assert deterrent.spray() is False
    deterrent.cleanup()


def test_max_duration_cap() -> None:
    """Spray duration should be capped at max_spray_duration."""
    config = DeterrentConfig(spray_duration=10.0, max_spray_duration=0.1, cooldown=0.0)
    deterrent = Deterrent(config, dry_run=True)
    deterrent.setup()

    start = time.monotonic()
    assert deterrent.spray() is True
    time.sleep(0.3)  # wait for spray + safety margin
    elapsed = time.monotonic() - start

    # Spray should have finished well before 10s (the uncapped duration)
    assert elapsed < 1.0
    deterrent.cleanup()
