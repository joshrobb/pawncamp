"""GPIO solenoid control with safety limits."""

from __future__ import annotations

import logging
import threading
import time

from pawncamp.config import DeterrentConfig

logger = logging.getLogger(__name__)


class Deterrent:
    """Controls a solenoid valve via GPIO relay/MOSFET with safety limits.

    Safety features:
    - Master enable flag
    - Max spray duration hard cap
    - Cooldown between sprays
    - Secondary safety timer thread forces valve off
    - Emergency stop on SIGTERM/SIGINT
    """

    def __init__(self, config: DeterrentConfig, dry_run: bool = False) -> None:
        self._config = config
        self._dry_run = dry_run
        self._gpio = None
        self._last_spray_time: float = 0.0
        self._lock = threading.Lock()
        self._spraying = False
        self._safety_timer: threading.Timer | None = None

    def setup(self) -> None:
        """Initialize GPIO pin."""
        if self._dry_run:
            logger.info("Deterrent in DRY RUN mode (GPIO pin %d)", self._config.gpio_pin)
            return

        try:
            import RPi.GPIO as GPIO

            self._gpio = GPIO
            GPIO.setmode(GPIO.BCM)
            GPIO.setup(self._config.gpio_pin, GPIO.OUT, initial=GPIO.LOW)
            logger.info("GPIO pin %d configured for solenoid", self._config.gpio_pin)
        except (ImportError, RuntimeError) as e:
            logger.warning("GPIO unavailable (%s), forcing dry-run mode", e)
            self._dry_run = True

    def spray(self) -> bool:
        """Trigger the solenoid spray. Returns True if spray was fired."""
        if not self._config.enabled:
            logger.info("Deterrent disabled by config")
            return False

        with self._lock:
            now = time.monotonic()
            elapsed = now - self._last_spray_time
            if elapsed < self._config.cooldown:
                logger.info("Cooldown active (%.1fs remaining)", self._config.cooldown - elapsed)
                return False

            duration = min(self._config.spray_duration, self._config.max_spray_duration)
            self._last_spray_time = now
            self._spraying = True

        # Start spray in background thread
        thread = threading.Thread(target=self._do_spray, args=(duration,), daemon=True)
        thread.start()

        # Secondary safety timer: force valve off at max_duration + 0.5s
        self._safety_timer = threading.Timer(
            self._config.max_spray_duration + 0.5, self._force_off
        )
        self._safety_timer.daemon = True
        self._safety_timer.start()

        return True

    def _do_spray(self, duration: float) -> None:
        """Execute the spray for the given duration."""
        try:
            logger.info("SPRAY: %.2fs %s", duration, "(dry run)" if self._dry_run else "")
            if not self._dry_run and self._gpio is not None:
                self._gpio.output(self._config.gpio_pin, self._gpio.HIGH)

            time.sleep(duration)
        finally:
            self._valve_off()

    def _valve_off(self) -> None:
        """Turn off the solenoid valve."""
        with self._lock:
            if not self._dry_run and self._gpio is not None:
                self._gpio.output(self._config.gpio_pin, self._gpio.LOW)
            self._spraying = False
            if self._safety_timer is not None:
                self._safety_timer.cancel()
                self._safety_timer = None

    def _force_off(self) -> None:
        """Safety timer callback: force valve off."""
        logger.warning("Safety timer fired -- forcing valve off")
        self._valve_off()

    def emergency_stop(self) -> None:
        """Immediately shut off the valve and disable the deterrent."""
        logger.warning("EMERGENCY STOP")
        self._config.enabled = False
        self._valve_off()

    def cleanup(self) -> None:
        """Clean up GPIO resources."""
        self._valve_off()
        if not self._dry_run and self._gpio is not None:
            self._gpio.cleanup(self._config.gpio_pin)
            logger.info("GPIO cleaned up")
