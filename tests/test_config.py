"""Tests for config loading."""

from __future__ import annotations

from pathlib import Path
from textwrap import dedent

from pawncamp.config import Config, load_config


def test_load_defaults(tmp_path: Path) -> None:
    """Loading a non-existent file returns all defaults."""
    config = load_config(tmp_path / "nope.yaml")
    assert isinstance(config, Config)
    assert config.camera.width == 640
    assert config.classifier.confidence_threshold == 0.85
    assert config.deterrent.gpio_pin == 17


def test_load_partial(tmp_path: Path) -> None:
    """Loading a partial config fills in defaults for missing sections."""
    yaml_file = tmp_path / "config.yaml"
    yaml_file.write_text(dedent("""\
        camera:
          backend: picamera2
          width: 1280
        deterrent:
          spray_duration: 1.0
    """))

    config = load_config(yaml_file)
    assert config.camera.backend == "picamera2"
    assert config.camera.width == 1280
    assert config.camera.height == 480  # default
    assert config.deterrent.spray_duration == 1.0
    assert config.deterrent.cooldown == 10.0  # default
    assert config.motion.blur_size == 21  # entire section defaults


def test_load_full(tmp_path: Path) -> None:
    """Loading a full config reads all values."""
    yaml_file = tmp_path / "config.yaml"
    yaml_file.write_text(dedent("""\
        camera:
          backend: opencv
          width: 320
          height: 240
          framerate: 30
        motion:
          blur_size: 15
          threshold: 25
          min_area: 2000
          background_alpha: 0.1
        classifier:
          model_path: test.tflite
          input_size: 224
          labels:
            - cat_a
            - cat_b
          confidence_threshold: 0.9
        deterrent:
          gpio_pin: 18
          spray_duration: 0.3
          max_spray_duration: 1.0
          cooldown: 5.0
          enabled: false
        notifications:
          enabled: true
          pushover_token: tok
          pushover_user: usr
          send_snapshot: false
        logging:
          level: DEBUG
          snapshot_dir: /tmp/snaps
    """))

    config = load_config(yaml_file)
    assert config.camera.framerate == 30
    assert config.motion.min_area == 2000
    assert config.classifier.labels == ["cat_a", "cat_b"]
    assert config.deterrent.enabled is False
    assert config.notifications.pushover_token == "tok"
    assert config.logging.level == "DEBUG"
