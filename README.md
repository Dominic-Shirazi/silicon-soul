# Silicon Soul

**A living circuit-board planet that reacts to the real world.** Fully customizable, drawn entirely in code.

- **Reactive:** your voice, an assistant's voice, CPU and RAM load, GPU utilization, network traffic, running
  processes, or any event you send it over HTTP or from a web page.
- **Customizable:** 8 palettes with a colour per layer, swappable skins for every part, dozens of settings, and presets
  you can save and share.
- **Drawn in code:** no models, no textures, no bloom pass. One HTML file on Three.js.
- **Scalable:** crisp from a phone or TV stick up to a 4K monitor, with lighter settings for weak hardware.
- **HUD-ready:** add it to your HUD with just 2 lines of HTML. Transparent background, circle or octagon cutouts.

### ▶ [Live demo: open it and press speak, think, alert or spin](https://dominic-shirazi.github.io/silicon-soul/sphere.html)

Runs in any browser, phones included. Open the panel's **Try it** folder for the test buttons, or drop an audio file
on the page to watch it react to real sound.

![Silicon Soul: tasks, speech, thinking, alert and spin](docs/overview.gif)

### Two ways to show speech

| Ripples: rings of light sweep round from behind the sphere | Patches: board clusters flicker with four voice bands |
|---|---|
| ![Speaking with ripples](docs/speak-ripples.gif) | ![Speaking with patches](docs/speak-patches.gif) |

Pick one in the panel (**Speaking → board effect**) or with `?speak_fx=ripples|patches|both`. The test voices are
synthetic; plug in a microphone, a recording or the HTTP voice API for the real thing.

### Same parts, very different look

<table><tr>
<td><video src="https://github.com/user-attachments/assets/337ce504-bab5-49b0-ac89-5ec3b214baf4" width="480" controls muted></video></td>
<td><img src="docs/presets-panel.jpg" height="382" alt="The panel: pick a preset, or name and save your own"></td>
</tr><tr>
<td><video src="https://github.com/user-attachments/assets/74df3f9a-cd85-4396-a989-05d10892cead" width="480" controls muted></video></td>
<td><b>Glacier</b> (<code>?preset=glacier</code>): the Ice palette with no glow, a coarse hex board, crystal shards, fiber-bundle arcs, a white outer core and a swarm of bright electrons, with the camera held still.</td>
</tr></table>

*The **Different** preset (`?preset=different`), recorded on a phone: nothing but settings changed. No glow, 3 px lines, a far side twice as
bright, a violet board on a finer routing grid, the outer core doubled in size, and 13 branching lightning strikes a
second. Make your own the same way: change anything, then name it and **save preset** (or **copy JSON** to share it).*

### Lots of colour options

**8 palettes, and every layer can take its own colour.** Pick them in the panel or the URL (`?palette=Ice`,
`?pal_surface=Gold&pal_outerArcs=Red`).

![The eight palettes](docs/palettes.png)

| Every layer a different colour | Default | Ice palette | Retro pixel preset |
|---|---|---|---|
| ![Every layer a different colour](docs/mixed.png) | ![Default](docs/default.png) | ![Ice palette](docs/ice.png) | ![Retro pixel preset](docs/retro-pixel.png) |

### Skins

![Every skin in the dropdowns](docs/skins.png)

![The settings panel](docs/panel.png)
*The panel: test buttons, presets, and a folder per part. Hover any control for what it does; SETTINGS.md explains them all.*

![HUD embed demo](docs/hud.png)
*`examples/hud.html`: circle and octagon cutouts, a host-side CSS mask, and an overlay frame on a light page.*

## Quick start

The page is static. Serve the folder with anything and open `sphere.html`:

    python -m http.server 8000          # then http://localhost:8000/sphere.html

For live system metrics (CPU, RAM, GPU, network) and the HTTP event API, run the bundled server instead
(needs `pip install psutil`; GPU load uses `nvidia-smi` if present):

    python server.py                    # then http://localhost:8770/

`server.py` listens on all interfaces (port 8770) so that a TV or tablet on your network can show the page. It serves
the folder plus your CPU, RAM, GPU and network load and top process names. Set `HOLOGRAM_HOST=127.0.0.1` to keep it
local, and `HOLOGRAM_PORT` to change the port.

Keys: `H` panel, `F` fullscreen, `Space` pause, `T` task, `S` speak.

## Presets

The panel's **preset** dropdown (top) and `?preset=<id>` pick a built-in look:

| id | Look |
|---|---|
| `default` | Gold, outer core in Ice, maze arcs, routed boards. The start-up look. |
| `retro-pixel` | Quarter-resolution jump-flood glow with no near halo: a blocky, pixelated, retro-futuristic glow (and cheap). |
| `ice-lattice` | Ice palette; fiber-bundle arcs, lattice inner arcs, crystal shards, hex-lattice surface. |
| `violet-orbit` | Violet palette; truss arcs, monolithic inner arcs, ring stacks, orbital-bus surface. |
| `emerald-grid` | Green palette; armour-plate arcs, data cubes, manhattan surface, hex outer core. |
| `different` | The creator's own: no glow, thick crisp lines, violet board on a 120 grid, a double-size amber outer core, red lightning storm (13 strikes/s), quarter-res jump-flood halo. |
| `glacier` | The creator's second: Ice, no glow, a coarse hex board, crystal shards and fiber-bundle arcs, a white outer core, a still camera, and a swarm of bright electrons. |

Your own presets live in the **Presets** folder (save, load, copy and paste as JSON; stored in the browser's
localStorage). `?preset=name` loads those too; a saved preset wins over a built-in with the same name.
Every panel control is explained in [SETTINGS.md](SETTINGS.md).

## Embedding

### The `<silicon-soul>` element

```html
<script src="silicon-soul.js"></script>
<silicon-soul id="soul" shape="circle" preset="retro-pixel" style="width:320px;height:320px"></silicon-soul>
<script>
  const soul = document.getElementById('soul');
  soul.event('speak', { text: 'Hello there.' });
  soul.voice([0.8, 0.5, 0.3, 0.1]);          // or soul.voice(0.6)
  soul.metrics({ cpu: 0.4, ram: 0.6 });
</script>
```

It wraps an iframe of `sphere.html` (transparent, panel hidden). Attributes:

| Attribute | Meaning |
|---|---|
| `src` | URL of `sphere.html` (default: next to `silicon-soul.js`). |
| `shape` | `circle`, `octagon` or `none`: a built-in CSS mask. Optional: you can mask the element yourself (see `examples/hud.html`). |
| `bg` | Present or `1`: keep the black backdrop. Default: transparent. |
| `preset` | A built-in id (above) or a saved preset name. |
| `skin` | Layer skins, e.g. `arc:bundle surface:hex` (layers `arc`, `inner`, `floater`, `surface`, `oc`). |
| `palette` | A palette name, e.g. `Ice`. |
| `params` | Any other URL options, e.g. `dist=5.6&server=0`. |

Methods: `event(type, data)`, `voice(level | [lo, lomid, himid, hi])`, `metrics(obj)`, `preset(name)`. Calls made before
the page is running are queued; the element fires a `ready` event when it is.

### Plain iframe

```html
<iframe src="sphere.html?shape=circle&server=0" style="border:0;width:320px;height:320px" title="Silicon Soul"></iframe>
```

Inside an iframe the page is transparent and hides its panel by default (`?bg=1` restores the backdrop, `?ui=1` the
panel). The glow is additive: over a dark page it adds light, over a light page it tints it. `?alpha=k` (default 1.5,
range 1 and up) sets how much of the host a lit pixel hides; raise it (2-3) for crisper, darker lines on light pages.
Keep the host's `color-scheme` at its default, or Chrome paints an opaque background behind the iframe.

### postMessage API

The host drives the page with `postMessage`, no server needed. The page accepts only plain objects with
`source: 'silicon-soul'`, sent by its parent window (or itself), with a known event type. Values are clamped to 0..1
and strings are cut. Add `?origin=https://your.site` to also require that exact sender origin.

```js
const w = iframe.contentWindow;
w.postMessage({ source: 'silicon-soul', type: 'event', event: 'task_start', data: { id: 'build' } }, '*');
w.postMessage({ source: 'silicon-soul', type: 'voice', level: 0.6 }, '*');                // ~20 times a second
w.postMessage({ source: 'silicon-soul', type: 'voice', bands: [0.8, 0.5, 0.3, 0.1] }, '*');
w.postMessage({ source: 'silicon-soul', type: 'metrics', metrics: { cpu: 0.4, ram: 0.6, gpu: 0.2, net_kbps: 800 } }, '*');
w.postMessage({ source: 'silicon-soul', type: 'preset', name: 'ice-lattice' }, '*');
```

The page posts `{ source: 'silicon-soul', type: 'ready' }` to its parent once it is running. In the same page,
`window.holo.event(type, data)`, `holo.metrics(obj)` and `holo.preset(name)` do the same.

**Metrics** (all optional, 0..1 unless noted): `cpu`, `ram`, `swap`, `gpu`, `vram`, `cores` (array), `gpus`
(`[{ util, vram }]`), `net_kbps` (kB/s) or `net`, `voice`, `voice_bands`. Without metrics the planet runs on its own
"random life", which steps back as real activity rises. Use `?server=0` when there is no `server.py`, so the page does
not poll `/metrics`.

### Events

The same events work through `postMessage`, `holo.event()` and `POST /event` on `server.py`.

| Event (data) | Effect |
|---|---|
| `task` | `task_start`, then `task_end` 4 s later. |
| `task_start` (`id`) | A band assembles, docks onto a CPU socket, and lights run from the outside in to the core. |
| `task_end` (`id`) | Lights run from the core out to that band, which releases and dissolves. |
| `speak` (`text`, `env`, `bands`, `t0`, `level`) | Speech wave. `env` is an amplitude envelope (0..1, 20 ms steps); with only `text` a syllable train of `len(text)/14` s is made up. |
| `voice` (`level`, `bands`) | One live sample; same as the `voice` message. |
| `think` (`dur`, default 30 s) | A slow swell, faster inner floaters and lights between the core and the inner layer. |
| `idle` | Stops speech and think. |
| `alert` | All bands swing out and flash; lightning. |
| `spin` | The core spins. |
| `io` (`level`) | A burst of lights on the newest link. |
| `proc` | A short up-chain and a new inner floater. |
| `grow` (`where`: `inner` or `outer`) | A floater grows now. |
| `bolt` (`where`, `n`) | Lightning between layers. |

**Voice bands.** The voice is split into 4 bands (low, low-mid, high-mid, high). Every chip block and floater listens
to one band, picked at random, so the response is mixed over the sphere while the wave still ripples outward from the
point facing you. Sources, in priority: live bands, band frames in a `speak` event (`bands=f1;f2;...`, 20 ms steps),
else bands derived from the amplitude. The outer arcs listen to a band each too (flash, bob, tilt, orbit speed), and the
boards answer with ripples and band patches (panel folder *Speaking*).

### HTTP API (`server.py`)

    POST /event?type=<type>&level=0..1&text=...&id=...&t0=<epoch ms>    body: env=0.12,0.40,...  (or JSON)
    POST /voice?level=0..1                     live speech level (up to ~20 per second)
    POST /voice?bands=lo,lomid,himid,hi        live band levels
    GET  /metrics?since=N                      what the page polls

## Test voices and real audio

The **Try it** panel speaks with a choice of synthetic voices, or **▶ speak (random voice)**. To drive the sphere from
real sound, drop any audio file onto the page, tick **🎤 microphone** (https or localhost only), or call
`holo.audio.play(url)`. Put your own recordings in a `voices/` folder next to the page and run `server.py`: they
appear in the voice list as `my: <name>` (the folder is git-ignored).

## URL options

| Option | Meaning |
|---|---|
| `preset=id` | A built-in or saved preset (applied over the other options). |
| `bg=0\|1`, `ui=0\|1` | Backdrop and panel. Defaults: on for a top-level page, off inside an iframe. |
| `shape=circle\|octagon\|none` | Built-in CSS mask, centred, as large as the shorter side. |
| `alpha=1.5` | Transparent pages: how much of the host a lit pixel hides (see Embedding). |
| `dist=6` | Camera distance (2.5-14). About 5.6 fills a square embed. |
| `server=0` | Do not poll `/metrics`. |
| `origin=https://...` | Only accept postMessage from this origin. |
| `tv=1` | Lighter build for TV sticks and phones (about 9k strokes instead of 43k), with the far halo at quarter resolution. |
| `palette=Gold` | Gold, Amber, Arc blue, Ice, White, Red, Green, Violet. |
| `pal_<layer>=Ice` | A palette for one layer: `outerArcs`, `surface`, `outerCore`, `inner`, `core`, `lightning`, `electrons`. |
| `skin_arc=maze` | Outer arcs: `maze`, `wire`, `bundle`, `truss`, `plates`. |
| `skin_inner=classic` | Inner arcs: `classic`, `lattice`, `mono`. |
| `skin_floater=chip` | Grown floaters: `chip`, `panel`, `shard`, `rings`, `cube`. |
| `skin_surface=routed`, `skin_oc=routed` | Surface / outer-core board: `routed`, `manhattan`, `maze`, `orbital`, `hex`. |
| `outercore=0`, `ocsize=1.15` | Hide the outer core; its size. |
| `lightning=0\|1\|2`, `boltrate=1.2` | Lightning off / single / branching; strikes per second. |
| `speak_fx=both` | While speaking: `ripples` (rings sweeping from behind the sphere across the boards), `patches` (board clusters lit by voice band), `both` or `none`. Tuning: `rip_speed`, `rip_width`, `rip_str`, `rip_max`, `patch_size`, `patch_str`, `arc_react` (see SETTINGS.md). |
| `voice=calm` | Test voice for `speak` with text: `calm`, `bright`, `fast`, `whisper`, `announcer` (synthetic, built syllable by syllable so the four bands move apart like a real voice) or `simple`. |
| `viaflash=1`, `spokes=1` | Lamps where lights land; spokes on the gyro rings. |
| `grow=2.2`, `electrons=1`, `pk=1.9` | Floater rhythm, between-layer light count, packet brightness. |
| `autoexp=0` | Turn off size-aware exposure. |
| `halo=full\|half\|quarter`, `near=px`, `up=cubic` | Performance: the far part of each line's halo at reduced resolution. |
| `glow=stroke\|mip\|jfa`, `scale=0.5..1`, `fps=30` | Performance: glow method, render scale, frame cap. |
| `rseed=N`, `freeze=T` | Testing: seeded randomness; fast-forward T s and pause. `holo.bench(sec)` times frames. |
| `flat=1`, `limb=0`, `device=gpu` | Debug views: the board unrolled; the near side only; one device large. |

## Performance

The cost is fill: about 90% of the pixels are halo. On a desktop GPU the default renderer takes well under 1 ms a frame.

| Use | Options |
|---|---|
| Desktop GPU | Default. |
| Integrated GPU | `?halo=half&near=2` (about 22% less GPU time, indistinguishable at normal size). |
| Phone | `?halo=half&near=2`, plus `&fps=30` if it runs hot. |
| TV stick (1 GB) | `?tv=1` (defaults to `halo=quarter&near=3`). |
| Cheapest | `?preset=retro-pixel` (changes the look on purpose). |

Measurements are in [docs/PERF-NOTES.md](docs/PERF-NOTES.md); the panel's Performance folder has the same switches.

## How it is built

Layers, from the centre outward:

- **Core:** a small 3D eye with an iris on both sides that moves in beats (turn, stop, roll, stop, spin, stop).
- **Outer core:** a smaller copy of the routed board between the core and the inner floaters, counter-rotating.
- **Inner floaters:** three-layer holo-glass boards and window panels that orbit and move between levels, plus
  chip-style floaters that grow where the core sends a signal, travel, trade lights with the surface, and ungrow.
- **Surface:** the fine copper of a dense multi-layer board on a cube-sphere. Each face is routed by a real router
  (A* over position, layer and heading, 45/90-degree moves, via costs, no crossings, bus bundling), with BGA, QFP and
  SOIC footprints, length-matched buses, differential pairs and plane pours. A view-angle term makes it glow mainly at
  the silhouette. CPU sockets and memory banks sit on it as opened chips (bond wires, a die of bobbing blocks with fine
  routing) that answer CPU load and the voice.
- **Outer arcs:** big circuit bands that assemble, orbit, swing, dock onto a chip and dissolve, and the odd spoked gyro ring.
- **Links:** lights that jump between the parts, routed PCB style; optional lightning between the layers.

Every layer has swappable skins and its own palette; everything is seeded, so the same seed gives the same board.

## Files

| File | |
|---|---|
| `sphere.html` | The whole planet. |
| `silicon-soul.js` | The `<silicon-soul>` custom element. |
| `examples/hud.html` | Embedding demo. |
| `server.py` | Optional metrics and event server. |
| `SETTINGS.md` | Every panel control. |
| `docs/` | Screenshots and performance notes. |
| `vendor/` | three.js r170 and lil-gui (both MIT). |

## Credits and licence

MIT, see [LICENSE](LICENSE). Built on [three.js](https://threejs.org/) (MIT) and
[lil-gui](https://lil-gui.georgealways.com/) (MIT), vendored in `vendor/`. See [.github/CREDITS.md](.github/CREDITS.md).
