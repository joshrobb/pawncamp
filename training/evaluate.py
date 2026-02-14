#!/usr/bin/env python3
"""Evaluate model: confusion matrix on test/validation set."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import tensorflow as tf


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate cat classifier")
    parser.add_argument("--model", default="models/pawncamp.keras", help="Keras model path")
    parser.add_argument("--data", default="data", help="Data directory with class subfolders")
    parser.add_argument("--input-size", type=int, default=160)
    parser.add_argument("--batch-size", type=int, default=32)
    args = parser.parse_args()

    print(f"Loading model from {args.model}")
    model = tf.keras.models.load_model(args.model)

    val_ds = tf.keras.utils.image_dataset_from_directory(
        args.data,
        validation_split=0.2,
        subset="validation",
        seed=42,
        image_size=(args.input_size, args.input_size),
        batch_size=args.batch_size,
        label_mode="categorical",
    )

    class_names = val_ds.class_names
    print(f"Classes: {class_names}")

    # Normalize to [-1, 1]
    preprocess = tf.keras.layers.Rescaling(1.0 / 127.5, offset=-1)
    val_ds = val_ds.map(lambda x, y: (preprocess(x), y))

    # Collect predictions
    y_true = []
    y_pred = []
    for images, labels in val_ds:
        preds = model.predict(images, verbose=0)
        y_true.extend(np.argmax(labels.numpy(), axis=1))
        y_pred.extend(np.argmax(preds, axis=1))

    y_true = np.array(y_true)
    y_pred = np.array(y_pred)

    # Confusion matrix
    from sklearn.metrics import classification_report, confusion_matrix

    cm = confusion_matrix(y_true, y_pred)
    print("\nConfusion Matrix:")
    print(f"{'':>12s} " + " ".join(f"{c:>10s}" for c in class_names) + "  (predicted)")
    for i, row in enumerate(cm):
        print(f"{class_names[i]:>12s} " + " ".join(f"{v:>10d}" for v in row))

    print("\nClassification Report:")
    print(classification_report(y_true, y_pred, target_names=class_names))

    # Key metric: false positive rate for "rewi" (spraying when not rewi)
    if "rewi" in class_names:
        rewi_idx = class_names.index("rewi")
        rewi_preds = y_pred == rewi_idx
        rewi_actual = y_true == rewi_idx
        false_positives = np.sum(rewi_preds & ~rewi_actual)
        total_non_rewi = np.sum(~rewi_actual)
        fpr = false_positives / total_non_rewi if total_non_rewi > 0 else 0
        print(f"\nRewi false positive rate: {fpr:.3f} ({false_positives}/{total_non_rewi})")
        if fpr > 0.05:
            print("WARNING: FPR > 5% -- Migloo may get sprayed! Consider more training data.")


if __name__ == "__main__":
    main()
