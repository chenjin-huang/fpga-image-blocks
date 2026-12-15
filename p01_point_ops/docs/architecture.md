# P01 architecture

```
             gain, bias          inv_en            thr_en, thr
                 │                  │                   │
pix_in ──► [ bc: stage A ] ─► [ bc: stage B ] ─► [ inv ] ─► [thresh] ──► pix_out
valid_in ─► ────────────── valid travels alongside the pixel ────────► valid_out
```

| Block | Pipeline stages | What each stage registers | Memory | Notes |
| --- | --- | --- | --- | --- |
| `bc` | 2 | A: `t = (p - 128) * gain` (17-bit signed). B: round, add 128 + bias, clamp → 8-bit | none | One 9×8 multiply; the only arithmetic-heavy block |
| `inv` | 1 | `inv_en ? 255 - v : v` | none | 255 - v is just bitwise NOT for 8-bit values |
| `thresh` | 1 | `thr_en ? (v >= thr ? 255 : 0) : v` | none | One 8-bit comparator |
| **Total** | **4** | | **none** | Latency = 4 clocks; throughput 1 pixel/clock |

Why two stages in `bc`: the multiply and the add-clamp chain are split so neither becomes the critical path. On small FPGAs this roughly doubles achievable Fmax compared with doing it all in one clock.

Why no line buffers: every output pixel depends on exactly one input pixel, so nothing has to be stored. This is the property that makes point ops the right first project; P04 (Sobel) introduces line buffers.

## Valid handling

Each stage registers `valid` together with the data. When `valid_in` is 0 the stage still clocks, and the bubble moves down the pipeline. `rst` clears only the `valid` registers; data registers don't need reset.

## Widths

| Signal | Width | Range |
| --- | --- | --- |
| `d = p - 128` | 9 signed | -128..127 |
| `t = d * gain` | 17 signed | -32640..32385 |
| `r = (t + 8) >>> 4` | 13 signed | -2040..2024 |
| `v = r + 128 + bias` | 13 signed | -2040..2279 |
| after clamp | 8 unsigned | 0..255 |
