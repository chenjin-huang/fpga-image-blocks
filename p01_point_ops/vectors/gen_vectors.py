#!/usr/bin/env python3
"""Generate P01 test images (128x128) as PNG + hex. Deterministic (fixed seed)."""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))
from imgtool import write_hex  # noqa: E402

W = H = 128
OUT = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(1234)


def pcb_pattern():
    """Synthetic PCB-like image: dark substrate, bright traces and pads, mild noise."""
    img = np.full((H, W), 40, np.int16)
    for y in range(10, H - 10, 16):           # horizontal traces, varying width
        img[y:y + 2 + (y // 16) % 3, 8:W - 8] = 190
    for x in range(20, W - 20, 24):           # vertical traces
        img[16:H - 16, x:x + 2] = 175
    for cy, cx in [(30, 30), (30, 96), (96, 30), (96, 96), (64, 64)]:  # pads
        yy, xx = np.ogrid[:H, :W]
        img[(yy - cy) ** 2 + (xx - cx) ** 2 <= 36] = 225
    img[70:73, 50:53] = 40                    # a small "open" defect
    img += rng.integers(-6, 7, (H, W))
    return np.clip(img, 0, 255).astype(np.uint8)


def images():
    ramp = np.tile(np.arange(256, dtype=np.uint8), H * W // 256).reshape(H, W)
    single = np.zeros((H, W), np.uint8)
    single[64, 64] = 255
    lines = np.zeros((H, W), np.uint8)
    lines[::8, :] = 200
    lines[:, ::8] = 100
    return {
        "black": np.zeros((H, W), np.uint8),
        "white": np.full((H, W), 255, np.uint8),
        "ramp": ramp,            # every value 0..255 appears; the key test for point ops
        "single": single,
        "lines": lines,
        "noise": rng.integers(0, 256, (H, W), dtype=np.uint8),
        "pcb": pcb_pattern(),
    }


if __name__ == "__main__":
    for name, img in images().items():
        Image.fromarray(img).save(os.path.join(OUT, f"{name}.png"))
        write_hex(os.path.join(OUT, f"{name}.hex"), img)
    print("generated:", ", ".join(images().keys()))
