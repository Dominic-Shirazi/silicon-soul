# PERF notes (v10): rendering cost of sphere.html

Rule: the look must not change. Every option is scored by a pixel diff against the reference renderer, at the same seed
and frozen time (`?freeze=20`, which implies `?rseed=1`), 1920x1080, Chrome 159, ANGLE D3D11.

## Test hooks (new)
- `?rseed=N` seeds `Math.random` (the life replays identically) and skips live metrics. `?freeze=T` = `holo.ff(T)` at start-up, then pause.
- `holo.bench(sec)` -> frame interval, JS step ms, render-call ms, GPU ms (`EXT_disjoint_timer_query_webgl2`, works in Chrome), stroke count.
- Harness: playwright-core + pngjs (not included).
- GPUs: `--force_high_performance_gpu` = RTX 2070 SUPER; without it, headless Chrome picks the **Intel UHD 630** (the iGPU). Both were measured.
- The modes did not change the PC default: it is pixel-identical (0 diff) to the HEAD renderer, checked with a copy of HEAD that has only the freeze hooks added.

## Where the cost is
Each stroke is a quad `hw + glow` px wide (glow 7 px at 1080p, decay k = 2.1 px), so ~90% of the fragments are halo.
The PC scene has 43.3k strokes (TV build 8.6k).
- RTX 2070S: 0.38 ms GPU per frame. It is not limited by fill, so nothing here makes it faster: the split adds a pass and costs +0.15 ms.
- UHD 630: 12.7 ms GPU (PC build), 3.6 ms (TV build). Fill-bound, so this is the proxy for phones and the Fire TV (Mali).
- JS per frame: 1.0 ms (PC) / 0.52 ms (TV); `updateArcs` -> `drawPattern` is ~half of it.

## Results
"Whole" = whole frame at full screen (sphere ~670 px). "380 px" = the whole sphere at a typical viewing size
(camera pulled back until `exposure().d` = 380; v7 defaults, auto exposure on). 
- patch = mean abs diff of 6 px box-blurred images: measures the blotchy glow patches.
- detail = high-pass energy relative to baseline (1 = same; below 1 = softer).
- chip p99 = 99th-percentile error over crops of sockets, footprint chips and arc chips (17 crops).
- Diffs are in 8-bit levels (0-255).

| mode (URL) | Intel GPU ms PC / TV | 2070S ms | whole MAE / p99 | 380 px MAE / p99 | 380 px patch | 380 px detail | chip p99 380 px (PC / TV) |
|---|---|---|---|---|---|---|---|
| reference (`halo=full`) | 12.7 / 3.6 | 0.38 | 0 / 0 | 0 / 0 | 0 | 1.00 | 0 / 0 |
| `halo=half` | 8.6 / - | 0.56 | 0.42 / 19 | 1.30 / 15 | 0.34 | **0.91** | 17 / 14 |
| `halo=half&up=cubic` | 9.9 / 3.8 | 0.62 | 0.34 / 17 | - | - | 0.94 (chips) | 14 / - |
| **`halo=half&near=2`** | **9.9 / 3.0** | 0.58 | 0.52 / 27 | 1.16 / 14 | 0.39 | 1.03 | 16 / 9 |
| `halo=quarter` | 5.8 / 1.9 | 0.52 | 0.97 / 38 | 2.88 / 35 | 0.92 | **0.83** | 39 / 28 |
| `halo=quarter&near=2` | 7.4 / 2.3 | - | 0.90 / 42 | 1.82 / 23 | 0.61 | 1.08 | 26 / 16 |
| **`halo=quarter&near=3`** (TV default) | 8.9 / **2.7** | 0.54 | 0.69 / 32 | 1.47 / 19 | 0.73 | 1.03 | 21 / 11 |
| `glow=mip` (half) | 8.3 / 5.0 | 0.73 | 1.15 / 49 | 3.55 / 38 | **2.57** | 1.02 | 42 / 26 |
| `glow=mip&halo=quarter` | 5.8 / - | 0.53 | 1.77 / 73 | - | - | - | - |
| `glow=jfa` (half) | 6.9 / - | 0.54 | 4.72 / 185 | 5.94 / 87 | **4.62** | 1.17 | 86 / - |
| `glow=jfa&halo=quarter` | 5.4 / - | 0.54 | 3.02 / 124 | - | - | - | - |
| `scale=0.75` | 7.9 / 2.2 | 0.26 | 1.11 / 47 | 2.69 / 34 | 0.51 | **0.77** | 40 / 34 |
| `scale=0.5` | 4.4 / - | 0.14 | 1.83 / 64 | 4.62 / 49 | 1.89 | **0.62** | - |
| `fps=30` | frame cap only: halves the GPU load per second, and the motion is visibly less smooth | | | | | | |

TV-build diffs are against `tv=1&halo=full`; whole-frame TV diffs: `half&near=2` 0.39 / 26, `quarter&near=3` 0.48 / 30.

### Findings
- **A (halo split) wins**, as expected, but the plain version fails the look test. A half- or quarter-res halo
  softens the tight inner halo: detail drops to 0.91 and 0.83, and the fine grain inside the chip dies smooths out
  (visible in the 5x chip crops).
- The fix is the **near halo** (`?near=px`): the first N px of each stroke's halo stay in the full-res core pass, and
  only the far falloff goes to the low-res buffer (a smoothstep hand-over, so the two parts sum exactly to the
  per-stroke exponential). Detail goes back to ~1.0. The blotchy patches (socket dies, arc bloom clusters with dark
  gaps, the dim band) survive. In the side-by-side comparison (not included), row 1 was the whole sphere at 1:1 (reference | half+near2 |
  quarter+near3); rows 2-4 were 3x crops of the same regions for each.
- The remaining error floor is 8-bit rounding: the reference rounds core+halo once per fragment, the split rounds twice.
  Even a full-resolution split gives p99 10. A half-float halo target is worse (`halofmt=16`: +0.4 bias), because the
  reference itself drops sub-LSB glow.
- Cubic upsampling helps a little but costs ~1.1 ms at 1080p on the UHD 630. Not worth it.
- **B (mip bloom)**: a sum of 3 Gaussians on mip levels, weights fitted by NNLS to the exponential cross profile, with
  seed energy corrected for the cap overlap at polyline joints (without that correction it was 1.5 levels too dark).
  It evens out the blotches: patch error is 3.5x that of the halo split. It also isn't cheaper than A at the same resolution. Rejected.
- **C (JFA)**: blocky, and the nearest-seed rule drops the additive pile-up where lines overlap, which is the patchy glow
  itself (patch error 4.6, -4.5 levels darker). It is cheap (cost is independent of stroke count), but it is a different look. Rejected.
- **D (render scale)**: the biggest GPU saving, but it also softens the cores (detail 0.77 at 0.75). It changes the
  look; keep it as a last resort. (Fixed along the way: auto exposure now measures the sphere in CSS px, so
  `scale` no longer darkens the image.)
- **E (JS)**: `Strokes.add` no longer allocates 4 temp arrays per stroke; `commit()` and the glass ribbon upload only
  the used range (was the full max-size buffer every frame); `drawPattern` reuses the shared end of consecutive
  segments. The result is pixel-identical (0 diff). JS per frame: PC 1.0 -> 0.69 ms, TV 0.52 -> 0.38 ms (~30% less).
  Reveal, flow (packets) and bob were already GPU-side (uniform `uReveal`, `uTime`, the tile texture). The remaining
  per-frame rebuild is the inner arcs, whose geometry really moves (r, th, q). Moving those to the shader would need
  per-arc meshes, and the packet phase there is built from world arc length, which changes with r, so it would not be exact. Not done.

## Recommendations
- **PC (RTX 2070S)**: leave the default (single-pass reference). It is already 0.4 ms; every option is slower or changes the look.
  On a weak PC GPU (iGPU): `?halo=half&near=2` (-22% GPU, indistinguishable at 380 px).
- **Phone**: `?halo=half&near=2`. Add `&fps=30` only if it runs hot. Avoid `scale` (it loses detail).
- **Fire TV (1 GB, Mali, 1080p)**: `?tv=1`, whose **default is now `halo=quarter&near=3`**. On the UHD 630 it cuts the TV
  build 3.6 -> 2.7 ms (-25%). On a fill-bound tiler like Mali the gain should be larger, but it was not measured on the device
  (nothing was sent to the TV). At 380 px it is indistinguishable: patch 0.28, detail 1.02, chip p99 11.
  The extra memory is one 480x270 RGBA8 target. `?tv=1&halo=full` restores the reference renderer exactly (verified 0 diff).
  If the TV is still slow: `halo=quarter&near=2` (2.3 ms; slight 4 px blockiness in dense die glow at 5x zoom).

## Panel
Folder "Performance" (closed by default): halo resolution, halo upsampling, near halo (px), glow method, render scale,
frame cap. Same keys as the URL.
