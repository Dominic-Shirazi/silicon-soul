# Silicon Soul settings

Every control in the panel (`H` toggles it), what it changes, and which layers it touches, checked against
`sphere.html`. Every control also has a hover tooltip. The top of the panel has a **preset** dropdown with the built-in
looks (see Presets below).

Layers, from the centre outward: **core** (the eye), **outer core** (a small routed board), **inner floaters**
(inner arcs, panels, grown floaters), **surface** (the routed board with chips on it), **outer arcs** (the bands and
gyro rings), plus **links** (lights jumping between layers) and **lightning**.

## Look

| Control | Default | Range | What it does | Layers |
|---|---|---|---|---|
| palette | Gold | 8 palettes | The global hot, mid and deep colours. | Every layer set to "global" under Colour per layer |
| brightness | 1.0 | 0.05-9 | Multiplies the brightness of every line, glow and light. It sits on top of auto exposure. | All |
| auto exposure | on | on/off | Scales brightness and glow with the sphere's size on screen. A small sphere is not blown out and a full-screen one is not dim. Off = the sliders alone. | All |
| glow (px) | 7 | 0-60 | Width of the soft halo around each line, in pixels at 1080p. | All |
| line width | 1.0 | 0.3-8 | Thickness of each line's bright core. | All |
| far side brightness | 1.0 | 0-2 | Brightness of the half of the scene away from you, relative to the near half. 1 = no fade; above 1 the far side is brighter. | Surface, outer core, core, chips on the skin, links, lightning, inner glass. Not the floating boards (inner arcs, outer arcs, grown floaters), which have their own fixed depth fade. |
| packet light | 1.9 | 0.5-8 | Peak brightness of every travelling light. Lights that jump between parts are 1.25x this. | All moving lights |

## Surface board

| Control | Default | Range | What it does | Layers |
|---|---|---|---|---|
| board strokes | 500 | 500-40000 | Stroke budget for the surface. The router designs about 15k strokes. Under budget it drops fine detail first (hatch, unused pads), then ordinary nets. Buses, differential pairs and seam/dock nets are always kept, so at 500 you see only those (about 4.6k strokes on PC). Rebuilds the board. **Note:** 500 is the slider's minimum, so this default may not have been intended. | Surface |
| routing grid | 55 | 40-120 | Cells per cube face for the surface router (PC only; TV is fixed at 48). Higher gives finer, denser routing with smaller parts; lower gives coarse, chunky traces. Rebuilds (slower when high). | Surface |
| board line brightness (face) (was "front haze") | 0.16 | 0-1 | Brightness of board lines that face you head-on. The rim (silhouette) is always full brightness; this sets the middle of the disc. | Surface, outer core |
| rim sharpness k | 4 | 0.5-10 | How fast the board goes from rim brightness down to the face brightness. High k = a thin bright rim; low k = a wide bright band. | Surface, outer core |
| board line brightness (back) | 0.035 | 0-1 | Same as the face control, but for board lines on the far hemisphere, seen through the sphere. | Surface, outer core |
| via flash | off | on/off | A bright lamp with an expanding ring where a light lands: link ends, lightning strikes, and a grown floater starting to grow. Via pads on the board also blink as a light passes through them. Rebuilds the board. | Links, surface |
| seed | 1 | 1-999 | Seed for the layouts: surface and outer-core routing, and where the chips sit on the skin. Same seed = same board. Rebuilds. | Surface, outer core, chips |

**Overlaps.** *board line brightness (back)* and *far side brightness* both dim the far half of the surface. A
far-side board line gets both, multiplied (back x far side). Use *back* for the board alone and *far side* for
everything. *Rim sharpness k* works only with the two board-brightness controls. It does not overlap with far side.

**Via flash, checked.** Before v9 the landing lamp was a 5 px dot lasting 0.15 s, which was hard to notice. It is now
a brighter 6-12 px lamp lasting 0.32 s, with an 8-spoke ring that expands around it.

## Motion and life

| Control | Default | Range | What it does | Layers |
|---|---|---|---|---|
| inner floaters | 7 (TV 3) | 2-14 | Number of small inner arcs = value - 3. The 2-4 big inner arcs are separate and always there. | Inner arcs |
| rotation | 3 | 0-4 | Spin speed of the surface (with its chips). The outer core spins 1.7x as fast, the other way. | Surface, outer core |
| activity | 4 | 0.1-4 | How fast and how often the inner arcs move between levels: move speed ~ sqrt(activity), rest time ~ 1/activity. Live CPU, network and voice add to it. | Inner arcs |
| random life | on | on/off | The idle driver. It starts light chains between layers, grown floaters and outer arcs, and sends arcs swinging. Off = only real events and metrics. | Links, floaters, outer arcs |
| grow speed | 2.2 | 0.2-3 | How often grown floaters appear and how fast they grow and ungrow. | Grown floaters |
| electron count | 1 | 0.25-10 | Multiplies how many between-layer light chains start, and how many lights ride each link (up to 2.5x per link). | Links |
| outer core | on | on/off | Shows or hides the outer core board. | Outer core |
| outer core size | 1.15 | 0.9-2.78 | Outer core radius, x 0.36. 2.78 = the surface radius. The inner floaters always sit just outside it, so above about 1.9 they ride outside the surface. | Outer core, inner floaters, lightning |
| gyro spokes | off | on/off | The lines that run from the gyro rings down to the outer core (see below). | Outer arcs (gyros) |
| auto orbit | off | on/off | The camera slowly circles the sphere; the mouse still works. Unlike *rotation*, the sphere itself does not spin. | Camera |

**The "new lines down to the core".** These are the **gyro spokes**. On PC (not TV), a spoked gyro ring is spawned
every 40-90 s and lives for 8-12 s. It draws spokes from the ring down to 30-60% of its radius, which lands on or
inside the outer core, and lights run inward along them. Gyros have existed since v4. Next to the v8 maze bands,
which no longer have rails, they now stand out. The *gyro spokes* checkbox (default off, `?spokes=1`) shows them.

## Lightning

| Control | Default | Range | What it does |
|---|---|---|---|
| lightning | branching | off / single / branching | Discharges from the core to the outer core, and from the outer core to the surface. Branching bolts fork into branches and twigs. |
| lightning strikes/s | 1.2 | 0.1-20 | Average strikes per second. A burst is 1-5 bolts. |

## Speaking

What the boards and outer arcs do while the voice speaks (a `speak` event, `/voice`, or the postMessage `voice` API).
Ripples and patches are done in the stroke shader, so they add no strokes; the TV build is unchanged in stroke count.

| Control | Default | Range | What it does | Layers |
|---|---|---|---|---|
| board effect | both | none / ripples / patches / both | **Ripples:** rings of light that start on the point of the sphere directly behind it (as seen from the camera) and run toward you along great circles: round the limb, across the face, fading at the near pole, so their start is never seen. A new ring on each voice onset and every 0.42 s while the voice is up; overlapping rings add up (capped). **Patches:** noise-shaped clusters of the board, each tied to one of the 4 voice bands, flicker with that band. | Surface, outer core, chips on the skin |
| ripple speed | 1.9 | 0.3-5 | Radians per second along the sphere (back pole to front in about 1.7 s). | |
| ripple width | 0.22 | 0.05-0.8 | Ring width in radians: a soft leading edge of about half of it, a trailing decay of about all of it. | |
| ripple strength | 1.0 | 0-3 | How much a ring brightens the board lines it passes. 0 = off. | |
| ripple max count | 6 | 1-8 | Most rings running at once. | |
| patch size | 1.0 | 0.3-3 | Size of the noise cells. | |
| patch strength | 1.0 | 0-3 | How much a patch brightens its lines at full band level. 0 = off. | |
| arc reaction | 1.0 | 0-3 | Each outer arc (band or gyro) listens to one voice band, picked at random: a short brightness flash on its chips and data lines at each attack of that band, a small radial bob (a soft spring), a slight tilt/wobble, and up to 1.4x orbit speed. 0 = the old behaviour (only the overall level). | Outer arcs |

URL: `?speak_fx=none|ripples|patches|both`, `rip_speed`, `rip_width`, `rip_str`, `rip_max`, `patch_size`, `patch_str`, `arc_react`.
All are saved in presets; the built-in presets use the defaults.

## Skins and arcs (dropdowns; also `?skin_x=`)

| Slot | Skins (first = default) |
|---|---|
| outer arcs (`skin_arc`) | **v8 maze** (`maze`): the shape is made only by wandering 3-layer data lines · **v7 wireframe + chips** (`wire`): the v7 band, restored · **fiber bundle** (`bundle`): a twisted cable of lit lanes with cable ties · **truss girder** (`truss`): a triangular lattice girder carrying chips · **armour plates** (`plates`): chamfered plates on a lit spine, each with a chip, hatch, dot grid or bus |
| inner arcs (`skin_inner`) | **current** (`classic`) · **lattice (b)** (`lattice`): a tapered blade of 45-degree data lines that hop layers, with memory-cell grids; no rails, no glass · **monolithic (c)** (`mono`): the board wraps round both sides of embedded dies, mirrored front and back, with vias tying each die to both faces; no heat sink |
| grown floaters (`skin_floater`) | **chip** (`chip`) · **glass panel** (`panel`) · **crystal shard** (`shard`) · **ring stack** (`rings`) · **data cube** (`cube`) |
| surface board (`skin_surface`), outer core board (`skin_oc`) | **routed PCB** (`routed`) · **manhattan** (`manhattan`): the same router with 90-degree moves only · **maze** (`maze`): the v8 maze shape on every face · **orbital buses** (`orbital`): great-circle bus bundles that hop layers, with stubs · **hex lattice** (`hex`): a honeycomb with lit paths |

Board skins rebuild at once. A new outer-arcs skin dissolves the current bands and new ones use it. A new inner-arcs
skin applies at once. A new floater skin applies to the next floater, a few seconds later.

## Colour per layer

Each layer can have its own palette: outer arcs, surface (including its chips), outer core, inner floaters/arcs
(including the glass and grown floaters), core, lightning, and electrons. "global" follows the global palette. For
**electrons**, "global" keeps the default look: a light takes the colour of the line it rides, and link packets use the
global palette. Picking a palette recolours every travelling light. URL: `?pal_surface=Ice` and so on. The outer core
defaults to Ice; the other layers to global.

## Performance (v10, closed by default)

**halo resolution** full / half / quarter: the glow halo drawn into a smaller buffer and added back; **near halo (px)** keeps
the first px of halo at full resolution (keeps the fine chip detail); **halo upsampling** linear / cubic; **glow method**
stroke (default) / mip / jfa (approximations, change the look); **render scale**; **frame cap**. Same as the URL keys;
measurements in [`docs/PERF-NOTES.md`](docs/PERF-NOTES.md).

## Presets

**Built-in** (the *preset* dropdown at the top of the panel, or `?preset=<id>`): each is the defaults plus a few changes.

| Preset | id | What changes |
|---|---|---|
| Default | `default` | The start-up look: Gold, outer core in Ice, v8 maze arcs, routed boards. |
| Retro pixel | `retro-pixel` | Glow from a quarter-resolution jump-flood distance field with no near halo (`halo=quarter&glow=jfa&near=0`): a blocky, pixelated, retro-futuristic glow. Also cheap on weak GPUs. |
| Ice lattice | `ice-lattice` | Ice palette (outer core White); fiber-bundle arcs, lattice inner arcs, crystal-shard floaters, hex-lattice surface. |
| Violet orbit | `violet-orbit` | Violet palette (core Ice, electrons White); truss arcs, monolithic inner arcs, ring-stack floaters, orbital-bus surface, maze outer core; single lightning bolts. |
| Emerald grid | `emerald-grid` | Green palette (lightning White); armour-plate arcs, data-cube floaters, manhattan surface, hex outer core; slower rotation. |

*Presets* folder (your own): type a name and click **save preset**. Every setting is stored in this browser: sliders, toggles,
skins and colours. **load preset** applies a saved one; "defaults" restores the start-up settings. **copy JSON** puts
the settings on the clipboard, and **paste JSON** applies a pasted set. `?preset=name` loads a saved preset at start (a preset saved in this browser wins over a built-in of the same name).
Saved presets now also store the Performance settings (`rq`); older saved presets still load and leave them alone.
