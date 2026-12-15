#!/usr/bin/env python3
"""Shared image helpers for all projects.

  imgtool.py png2hex  in.png  out.hex          # grayscale, raster order
  imgtool.py hex2png  in.hex  out.png  W H
  imgtool.py compare  expected.hex got.hex W   # exit 0 = PASS, 1 = FAIL
"""
import sys

import numpy as np
from PIL import Image


def read_hex(path):
    vals = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("//"):
                vals.append(int(line, 16))
    return np.array(vals, dtype=np.uint8)


def write_hex(path, arr):
    with open(path, "w") as f:
        f.write("".join(f"{v:02x}\n" for v in arr.ravel()))


def png2hex(src, dst):
    write_hex(dst, np.asarray(Image.open(src).convert("L")))


def hex2png(src, dst, w, h):
    Image.fromarray(read_hex(src).reshape(h, w)).save(dst)


def compare(exp_path, got_path, w):
    exp, got = read_hex(exp_path), read_hex(got_path)
    if len(exp) != len(got):
        print(f"FAIL  length: expected {len(exp)} pixels, got {len(got)}")
        return 1
    bad = np.nonzero(exp != got)[0]
    if len(bad) == 0:
        print(f"PASS  {len(exp)} pixels, 0 mismatches")
        return 0
    i = bad[0]
    print(f"FAIL  {len(bad)} mismatches; first at (x={i % w}, y={i // w}) "
          f"expected {exp[i]} got {got[i]}")
    return 1


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "png2hex":
        png2hex(*args)
    elif cmd == "hex2png":
        hex2png(args[0], args[1], int(args[2]), int(args[3]))
    elif cmd == "compare":
        sys.exit(compare(args[0], args[1], int(args[2])))
    else:
        sys.exit(__doc__)
