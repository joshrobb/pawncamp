"""TFLite MobileNetV2 inference for cat classification."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from pawncamp.config import ClassifierConfig

logger = logging.getLogger(__name__)


@dataclass
class Classification:
    label: str
    confidence: float
    all_scores: dict[str, float]


class Classifier:
    """Runs TFLite inference on cropped frames."""

    def __init__(self, config: ClassifierConfig) -> None:
        self._config = config
        self._interpreter = None

    def load(self) -> None:
        """Load the TFLite model."""
        model_path = Path(self._config.model_path)
        if not model_path.exists():
            raise FileNotFoundError(f"Model not found: {model_path}")

        try:
            from tflite_runtime.interpreter import Interpreter
        except ImportError:
            from tensorflow.lite.python.interpreter import Interpreter

        self._interpreter = Interpreter(model_path=str(model_path))
        self._interpreter.allocate_tensors()

        input_details = self._interpreter.get_input_details()
        output_details = self._interpreter.get_output_details()
        logger.info(
            "Model loaded: input=%s, output=%s",
            input_details[0]["shape"],
            output_details[0]["shape"],
        )

    def classify(self, frame: np.ndarray) -> Classification:
        """Classify a single RGB frame. Returns Classification with label, confidence, scores."""
        if self._interpreter is None:
            raise RuntimeError("Model not loaded -- call load() first")

        input_details = self._interpreter.get_input_details()
        output_details = self._interpreter.get_output_details()

        # Preprocess: resize to input_size x input_size, normalize to [-1, 1]
        import cv2

        resized = cv2.resize(frame, (self._config.input_size, self._config.input_size))
        normalized = (resized.astype(np.float32) / 127.5) - 1.0
        input_data = np.expand_dims(normalized, axis=0)

        self._interpreter.set_tensor(input_details[0]["index"], input_data)
        self._interpreter.invoke()

        output = self._interpreter.get_tensor(output_details[0]["index"])[0]
        scores = {label: float(score) for label, score in zip(self._config.labels, output)}

        best_idx = int(np.argmax(output))
        best_label = self._config.labels[best_idx]
        best_confidence = float(output[best_idx])

        logger.debug("Classification: %s (%.3f) -- %s", best_label, best_confidence, scores)
        return Classification(label=best_label, confidence=best_confidence, all_scores=scores)

    def is_intruder(self, classification: Classification) -> bool:
        """Return True only if the classification is 'rewi' with high confidence."""
        return (
            classification.label == "rewi"
            and classification.confidence >= self._config.confidence_threshold
        )
