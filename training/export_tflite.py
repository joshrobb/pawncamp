#!/usr/bin/env python3
"""Convert trained Keras model to TFLite with dynamic range quantization."""

from __future__ import annotations

import argparse
from pathlib import Path

import tensorflow as tf


def main() -> None:
    parser = argparse.ArgumentParser(description="Export model to TFLite")
    parser.add_argument("--model", default="models/pawncamp.keras", help="Input Keras model")
    parser.add_argument("--output", default="models/pawncamp.tflite", help="Output TFLite path")
    parser.add_argument(
        "--quantize",
        choices=["none", "dynamic", "float16"],
        default="dynamic",
        help="Quantization mode",
    )
    args = parser.parse_args()

    model_path = Path(args.model)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    print(f"Loading model from {model_path}")
    model = tf.keras.models.load_model(str(model_path))

    converter = tf.lite.TFLiteConverter.from_keras_model(model)

    if args.quantize == "dynamic":
        print("Applying dynamic range quantization")
        converter.optimizations = [tf.lite.Optimize.DEFAULT]
    elif args.quantize == "float16":
        print("Applying float16 quantization")
        converter.optimizations = [tf.lite.Optimize.DEFAULT]
        converter.target_spec.supported_types = [tf.float16]

    tflite_model = converter.convert()

    with open(output_path, "wb") as f:
        f.write(tflite_model)

    size_mb = len(tflite_model) / (1024 * 1024)
    print(f"TFLite model saved to {output_path} ({size_mb:.1f} MB)")


if __name__ == "__main__":
    main()
