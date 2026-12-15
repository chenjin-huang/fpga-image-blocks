#!/usr/bin/env python3
"""Run every P01 test: each block alone, then the full pipeline.

For every (block, image, config, bubble rate): run the golden model, run the
Verilator simulation, compare bit-exactly. Prints a summary; exit 1 on any FAIL.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "..", "scripts"))
from imgtool import read_hex  # noqa: E402

W = 128
IMAGES = ["black", "white", "ramp", "single", "lines", "noise", "pcb"]
BUBBLES = [0, 30]
CONFIGS = {}
for line in open("vectors/configs.txt"):
    if line.strip() and not line.startswith("#"):
        name, *vals = line.split()
        CONFIGS[name] = tuple(int(v) for v in vals)   # gain bias inv thr_en thr

# Each block is tested with configs that leave the other blocks as identity,
# so the full golden model gives the expected output for that block alone.
BLOCKS = {
    "bc":  ("build/bc/Vbc",          [c for c, v in CONFIGS.items() if v[2] == 0 and v[3] == 0]),
    "inv": ("build/inv/Vinv",        ["identity", "invert"]),
    "thr": ("build/thresh/Vthresh",        ["identity", "thr128", "thr0", "thr255"]),
    "top": ("build/top/Vpoint_ops",  list(CONFIGS)),
}


def model_cfg(block, cfg):
    """Config for the golden model: blocks not under test are forced to identity."""
    g, b, i, te, t = CONFIGS[cfg]
    if block == "inv":
        return (16, 0, i, 0, 0)
    if block == "thr":
        return (16, 0, 0, te, t)
    return (g, b, i, te, t)


def main():
    os.makedirs("out", exist_ok=True)
    total = fails = 0
    for block, (sim, cfgs) in BLOCKS.items():
        bpass = bn = 0
        for img in IMAGES:
            for cfg in cfgs:
                for bub in BUBBLES:
                    mc = [str(x) for x in model_cfg(block, cfg)]
                    exp, got = f"out/{block}_{img}_{cfg}_exp.hex", f"out/{block}_{img}_{cfg}_{bub}.hex"
                    subprocess.run(["model/point_ops", f"vectors/{img}.hex", exp, *mc], check=True)
                    r = subprocess.run([sim, f"vectors/{img}.hex", got, *mc, str(bub)],
                                       capture_output=True, text=True)
                    ok = r.returncode == 0
                    if ok:
                        e, g = read_hex(exp), read_hex(got)
                        ok = len(e) == len(g) and (e == g).all()
                        if not ok and len(e) == len(g):
                            i = int((e != g).nonzero()[0][0])
                            r.stdout += f"FAIL  first mismatch (x={i % W}, y={i // W}) expected {e[i]} got {g[i]}\n"
                    bn += 1
                    bpass += ok
                    if not ok:
                        print(f"FAIL  {block} img={img} cfg={cfg} bubbles={bub}%\n{r.stdout}")
        total += bn
        fails += bn - bpass
        print(f"{'PASS' if bpass == bn else 'FAIL'}  {block:4s} {bpass}/{bn} runs bit-exact")
    print(f"\n{'ALL PASS' if fails == 0 else f'{fails} FAILED'}  ({total} runs, {total * W * W:,} pixels)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
