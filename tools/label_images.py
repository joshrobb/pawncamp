#!/usr/bin/env python3
"""CLI tool to sort unlabelled images into class folders.

Press m=migloo, r=rewi, n=no_cat, s=skip, q=quit.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Label images into class folders")
    parser.add_argument("--input", default="data/unlabelled", help="Directory of unlabelled images")
    parser.add_argument("--output", default="data", help="Base output directory")
    args = parser.parse_args()

    input_dir = Path(args.input)
    output_base = Path(args.output)

    images = sorted(input_dir.glob("*.jpg"))
    if not images:
        print(f"No .jpg files found in {input_dir}")
        return

    key_map = {
        "m": "migloo",
        "r": "rewi",
        "n": "no_cat",
    }

    for class_name in key_map.values():
        (output_base / class_name).mkdir(parents=True, exist_ok=True)

    # Try to show images with OpenCV, fall back to terminal-only
    try:
        import cv2

        has_gui = True
    except ImportError:
        has_gui = False

    print(f"\nLabelling {len(images)} images from {input_dir}")
    print("Keys: m=migloo, r=rewi, n=no_cat, s=skip, q=quit\n")

    labelled = 0
    for i, img_path in enumerate(images):
        print(f"[{i + 1}/{len(images)}] {img_path.name}")

        if has_gui:
            img = cv2.imread(str(img_path))
            if img is not None:
                cv2.imshow("Label Image", img)
                key = chr(cv2.waitKey(0) & 0xFF)
            else:
                key = input("  (image unreadable) Label [m/r/n/s/q]: ").strip().lower()
        else:
            key = input("  Label [m/r/n/s/q]: ").strip().lower()

        if key == "q":
            break
        elif key == "s":
            continue
        elif key in key_map:
            dest = output_base / key_map[key] / img_path.name
            shutil.move(str(img_path), str(dest))
            labelled += 1
            print(f"  → {key_map[key]}")
        else:
            print(f"  Unknown key '{key}', skipping")

    if has_gui:
        cv2.destroyAllWindows()

    print(f"\nDone. Labelled {labelled} images.")


if __name__ == "__main__":
    main()
