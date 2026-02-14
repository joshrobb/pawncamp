"""Tests for the classifier."""

from __future__ import annotations

import numpy as np
import pytest

from pawncamp.classifier import Classification, Classifier
from pawncamp.config import ClassifierConfig


def test_is_intruder_high_confidence() -> None:
    """High-confidence rewi classification should be flagged as intruder."""
    config = ClassifierConfig(confidence_threshold=0.85)
    classifier = Classifier(config)

    result = Classification(label="rewi", confidence=0.95, all_scores={"rewi": 0.95, "migloo": 0.03, "no_cat": 0.02})
    assert classifier.is_intruder(result) is True


def test_is_not_intruder_low_confidence() -> None:
    """Low-confidence rewi classification should NOT be flagged."""
    config = ClassifierConfig(confidence_threshold=0.85)
    classifier = Classifier(config)

    result = Classification(label="rewi", confidence=0.60, all_scores={"rewi": 0.60, "migloo": 0.30, "no_cat": 0.10})
    assert classifier.is_intruder(result) is False


def test_is_not_intruder_migloo() -> None:
    """Migloo classification should never be an intruder."""
    config = ClassifierConfig(confidence_threshold=0.85)
    classifier = Classifier(config)

    result = Classification(label="migloo", confidence=0.99, all_scores={"migloo": 0.99, "rewi": 0.005, "no_cat": 0.005})
    assert classifier.is_intruder(result) is False


def test_is_not_intruder_no_cat() -> None:
    """no_cat classification should never be an intruder."""
    config = ClassifierConfig(confidence_threshold=0.85)
    classifier = Classifier(config)

    result = Classification(label="no_cat", confidence=0.92, all_scores={"no_cat": 0.92, "migloo": 0.05, "rewi": 0.03})
    assert classifier.is_intruder(result) is False


def test_load_missing_model() -> None:
    """Loading a non-existent model should raise FileNotFoundError."""
    config = ClassifierConfig(model_path="/nonexistent/model.tflite")
    classifier = Classifier(config)
    with pytest.raises(FileNotFoundError):
        classifier.load()


def test_classify_without_load() -> None:
    """Classifying without loading should raise RuntimeError."""
    config = ClassifierConfig()
    classifier = Classifier(config)
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    with pytest.raises(RuntimeError, match="not loaded"):
        classifier.classify(frame)
