"""YAML config → dataclasses."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path

import yaml


@dataclass
class CameraConfig:
    backend: str = "opencv"
    width: int = 640
    height: int = 480
    framerate: int = 15


@dataclass
class MotionConfig:
    blur_size: int = 21
    threshold: int = 30
    min_area: int = 3000
    background_alpha: float = 0.05


@dataclass
class ClassifierConfig:
    model_path: str = "models/pawncamp.tflite"
    input_size: int = 160
    labels: list[str] = field(default_factory=lambda: ["migloo", "rewi", "no_cat"])
    confidence_threshold: float = 0.85


@dataclass
class DeterrentConfig:
    gpio_pin: int = 17
    spray_duration: float = 0.5
    max_spray_duration: float = 2.0
    cooldown: float = 10.0
    enabled: bool = True


@dataclass
class NotificationConfig:
    enabled: bool = False
    pushover_token: str = ""
    pushover_user: str = ""
    send_snapshot: bool = True


@dataclass
class LoggingConfig:
    level: str = "INFO"
    snapshot_dir: str = "snapshots"


@dataclass
class Config:
    camera: CameraConfig = field(default_factory=CameraConfig)
    motion: MotionConfig = field(default_factory=MotionConfig)
    classifier: ClassifierConfig = field(default_factory=ClassifierConfig)
    deterrent: DeterrentConfig = field(default_factory=DeterrentConfig)
    notifications: NotificationConfig = field(default_factory=NotificationConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)


_SECTION_MAP: dict[str, type] = {
    "camera": CameraConfig,
    "motion": MotionConfig,
    "classifier": ClassifierConfig,
    "deterrent": DeterrentConfig,
    "notifications": NotificationConfig,
    "logging": LoggingConfig,
}


def load_config(path: str | Path) -> Config:
    """Load config from a YAML file, falling back to defaults for missing keys."""
    path = Path(path)
    if not path.exists():
        logging.warning("Config file %s not found, using defaults", path)
        return Config()

    with open(path) as f:
        raw = yaml.safe_load(f) or {}

    sections = {}
    for key, cls in _SECTION_MAP.items():
        section_data = raw.get(key, {})
        if section_data is None:
            section_data = {}
        sections[key] = cls(**section_data)

    return Config(**sections)
