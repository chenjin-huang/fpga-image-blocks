# P01 — Point operations: brightness/contrast → invert → threshold

Status: Stage 1 (spec) — frozen. Any change here must be mirrored in `model/` and `rtl/`.

## Data

| Item | Value |
| --- | --- |
| Pixel format | 8-bit unsigned grayscale, 0..255 |
| Image size | Any W×H; test images are 128×128. Point ops do not depend on position, so no border rule is needed |
| Order | Raster order (row 0 left→right, then row 1, …) |

## Algorithm (integer only)

Applied per pixel, in this order:

### 1. Brightness / contrast (`bc`)

```
d = p - 128                       // signed, -128..127
t = d * gain                      // gain: unsigned Q4.4 (8 bits), 16 = ×1.0, range 0..15.9375
r = (t + 8) >>> 4                 // round half up; >>> is arithmetic shift (floor)
v = r + 128 + bias                // bias: signed 8-bit, -128..127
v = clamp(v, 0, 255)              // saturate
```

Contrast pivots around mid-gray 128, so changing contrast does not shift overall brightness.

Ranges for width sizing: d·gain ∈ [-128·255, 127·255] = [-32640, 32385] → 17 bits signed.
r ∈ [-2040, 2024]; v before clamp ∈ [-2040, 2407] → 13 bits signed is enough (use 13).

### 2. Invert (`inv`)

```
if inv_en: v = 255 - v
```

### 3. Threshold (`thr`)

```
if thr_en: v = (v >= thr) ? 255 : 0      // thr: unsigned 8-bit
```

Comparison is `>=`. With `thr = 0` every pixel becomes 255.

## Configuration

`gain[7:0]`, `bias[7:0]` (signed), `inv_en`, `thr_en`, `thr[7:0]`.
Configuration is held constant for a whole frame. Changing it mid-frame is undefined (not tested).

Identity setting: `gain=16, bias=0, inv_en=0, thr_en=0` → output equals input.

## Streaming interface (every block and the top level)

| Signal | Dir | Meaning |
| --- | --- | --- |
| `clk` | in | Single clock, all logic on rising edge |
| `rst` | in | Synchronous, active high; clears `valid` registers |
| `pix_in[7:0]`, `valid_in` | in | Input pixel is consumed on every clock where `valid_in = 1` |
| `pix_out[7:0]`, `valid_out` | out | Output pixel is valid on every clock where `valid_out = 1` |

- No back-pressure (no `ready`). The consumer must accept every valid output.
- `valid_in` may have gaps (bubbles). Output order equals input order; bubbles pass through.
- Throughput: 1 pixel per clock. Latency: fixed, listed in `architecture.md`.

## Correctness

The C++ golden model in `model/` is the definition of correct. RTL output must match it bit-exactly (0 mismatched pixels) on every test image and every test configuration.
