#!/usr/bin/env python3
"""MobileNetV2 transfer learning: freeze base → train top → fine-tune last 30 layers."""

from __future__ import annotations

import argparse
from pathlib import Path

import tensorflow as tf


def build_model(num_classes: int, input_size: int) -> tf.keras.Model:
    """Build MobileNetV2 with custom classification head."""
    base = tf.keras.applications.MobileNetV2(
        input_shape=(input_size, input_size, 3),
        include_top=False,
        weights="imagenet",
    )
    base.trainable = False

    model = tf.keras.Sequential([
        base,
        tf.keras.layers.GlobalAveragePooling2D(),
        tf.keras.layers.Dropout(0.3),
        tf.keras.layers.Dense(num_classes, activation="softmax"),
    ])
    return model


def main() -> None:
    parser = argparse.ArgumentParser(description="Train cat classifier")
    parser.add_argument("--data", default="data", help="Data directory with class subfolders")
    parser.add_argument("--output", default="models/pawncamp.keras", help="Output model path")
    parser.add_argument("--input-size", type=int, default=160)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--epochs-head", type=int, default=10, help="Epochs for head-only training")
    parser.add_argument("--epochs-finetune", type=int, default=10, help="Epochs for fine-tuning")
    parser.add_argument("--finetune-layers", type=int, default=30, help="Number of base layers to unfreeze")
    args = parser.parse_args()

    data_dir = Path(args.data)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Data loading with augmentation
    train_ds = tf.keras.utils.image_dataset_from_directory(
        data_dir,
        validation_split=0.2,
        subset="training",
        seed=42,
        image_size=(args.input_size, args.input_size),
        batch_size=args.batch_size,
        label_mode="categorical",
    )

    val_ds = tf.keras.utils.image_dataset_from_directory(
        data_dir,
        validation_split=0.2,
        subset="validation",
        seed=42,
        image_size=(args.input_size, args.input_size),
        batch_size=args.batch_size,
        label_mode="categorical",
    )

    class_names = train_ds.class_names
    print(f"Classes: {class_names}")
    num_classes = len(class_names)

    # Preprocessing: normalize to [-1, 1] for MobileNetV2
    preprocess = tf.keras.layers.Rescaling(1.0 / 127.5, offset=-1)
    augment = tf.keras.Sequential([
        tf.keras.layers.RandomFlip("horizontal"),
        tf.keras.layers.RandomRotation(0.1),
        tf.keras.layers.RandomZoom(0.1),
        tf.keras.layers.RandomBrightness(0.2),
    ])

    train_ds = train_ds.map(lambda x, y: (preprocess(augment(x)), y))
    val_ds = val_ds.map(lambda x, y: (preprocess(x), y))

    train_ds = train_ds.prefetch(tf.data.AUTOTUNE)
    val_ds = val_ds.prefetch(tf.data.AUTOTUNE)

    model = build_model(num_classes, args.input_size)

    # Phase 1: Train classification head only
    print(f"\n--- Phase 1: Training head ({args.epochs_head} epochs) ---")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(1e-3),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )
    model.fit(train_ds, validation_data=val_ds, epochs=args.epochs_head)

    # Phase 2: Fine-tune last N layers of base
    print(f"\n--- Phase 2: Fine-tuning last {args.finetune_layers} layers ({args.epochs_finetune} epochs) ---")
    base = model.layers[0]
    base.trainable = True
    for layer in base.layers[:-args.finetune_layers]:
        layer.trainable = False

    model.compile(
        optimizer=tf.keras.optimizers.Adam(1e-5),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )
    model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=args.epochs_finetune,
    )

    model.save(str(output_path))
    print(f"\nModel saved to {output_path}")
    print(f"Class order: {class_names}")
    print("IMPORTANT: Update config.yaml classifier.labels to match this order!")


if __name__ == "__main__":
    main()
