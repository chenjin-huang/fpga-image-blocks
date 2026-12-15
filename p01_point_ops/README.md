# P01 — Point operations (brightness/contrast → invert → threshold)

**Status:** Simulation: PASS (350/350 runs bit-exact) | Synthesis + P&R: done (GW1NR-9) | FPGA board: not tested

A streaming pixel pipeline in SystemVerilog, 1 pixel per clock, verified bit-exact against a C++ golden model in cycle-accurate simulation (Verilator).

![PCB-like test image through the RTL pipeline under different configurations](docs/img/pcb_configs.png)

*Every panel after the first is RTL simulation output, not the C++ model.*

## What it does

| Block | Operation |
| --- | --- |
| `bc` | `clamp(((p - 128) * gain + 8) >>> 4 + 128 + bias)`: gain is Q4.4, contrast pivots at mid-gray |
| `inv` | `255 - v` when enabled |
| `thresh` | `v >= thr ? 255 : 0` when enabled |

Full definition: [docs/spec.md](docs/spec.md). Block diagram, pipeline stages and bit widths: [docs/architecture.md](docs/architecture.md).

## Results

| Item | Value |
| --- | --- |
| Correctness | 350 runs, 5,734,400 pixels, 0 mismatches (7 images × up to 12 configs × 0% / 30% input bubbles, each block alone and the full pipeline) |
| Latency | 4 clocks (checked by the testbench on every run) |
| Throughput | 1 pixel/clock; 128×128 image = 16,387 clocks |
| Target | Gowin GW1NR-LV9QN88PC6/I5 (Tang Nano 9K chip), synthesis wrapper with registered I/O |
| Resources | 521 LUT4, 86 ALU, 86 DFF, 0 block RAM, 0 hardware multipliers |
| Max clock (estimated, after place-and-route) | 70.4 MHz |
| Frame time at the 27 MHz board clock | ≈ 0.61 ms (≈ 1,650 frames/s at 128×128) |

## How it was verified

1. **Golden model** (`model/point_ops.cpp`): integer only. Cross-checked against an independent Python implementation on every input value 0–255 under 292 configurations: 74,752 checks, 0 mismatches.
2. **Test images** (`vectors/gen_vectors.py`, fixed seed): black, white, a ramp containing all 256 values, a single bright pixel, line grid, random noise, a synthetic PCB pattern.
3. **Block tests first, then the full pipeline**, each compared bit-exactly with the model. The testbench also checks output count and latency, and randomly inserts gaps in `valid_in`.
4. **Checking the tests themselves:** two bugs were injected on purpose and both were caught:
   - rounding constant `+8` → `+7`: caught by 32 runs, but only under 3 of the 12 configs (`contrast_half`, `contrast_max`, `all_on`). Identity and simple configs would have missed it.
   - threshold `>=` → `>`: caught immediately by the `thr0` config on the black image.

## Lessons

- **Name clash:** the threshold module was first called `thr`, with a port also called `thr`. Verilator rejects that; renamed the module to `thresh`.
- **Config coverage matters as much as image coverage.** The rounding bug only appears when the product isn't a multiple of 16.
- **The critical path is the multiplier.** Yosys 0.33 built the 9×8 multiply from LUTs and carry chains instead of the chip's MULT9X9 blocks. Next step: try a newer Yosys with DSP inference, or split the multiply across two stages.

## Run it

Requires Verilator, Yosys, g++, Python 3 with NumPy + Pillow. For place-and-route: `pip install yowasp-nextpnr-himbaechel-gowin` (or a native nextpnr-himbaechel).

```
make test     # build model + sims, run all 350 runs, prints PASS/FAIL
make wave     # VCD of the single-pixel image through the full pipeline (gtkwave out/single.vcd)
make synth    # Yosys + nextpnr for GW1NR-9 -> reports/summary.txt
make clean
```

## Try it yourself

Delete `rtl/bc.sv` and write your own. `make test` tells you if it's right, and where it's wrong.
