# Effects (the Effects tabs of the editor)

This page catalogues the **36 effect tiles** on the three *Effects* tabs of the
Picasa 3 editor (tabs 3, 4 and 5 of the left panel): their order, their labels, the
`filters=` token each one writes, the controls of its parameter panel with ranges and
defaults, the algorithm as far as it is known, and the extra "legacy" effects that
are reachable only with the **Shift** key or only through old `.picasa.ini` files.
The other editor tools (Crop, Straighten, Fill Light, Tuning …) are on
[`editing-tools.md`](editing-tools.md); token grammar and exact ini examples are in
[`../storage/filters-reference.md`](../storage/filters-reference.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY], [WEB]
```

Confidence tags: `V` verified (decoded from the binary and/or measured against real
Picasa output), `S` supported, `I` inferred, `?` unknown or disputed (see
[`../00-conventions-and-sources.md`](../00-conventions-and-sources.md)). Almost all
facts come from `PPY:ui-audit-editor.md`, `PPY:filterdesc-registry.md`,
`PPY:filters-decoded.md`, `PPY:picasa-native-filter-workers.md`,
`PPY:picasa-effekt-nevek.md` and `PPY:picasa-effekt-feliratok.md`. English labels are
the original ones (resource key `filter_<Id>_label0`); the sources are Hungarian, so
the descriptions are paraphrases.

## 1. How the Effects tabs work

### 1.1 Grid

* Three tabs, **12 tiles each**, in a fixed **3 columns × 4 rows** grid. There is no
  section header, the page does not scroll and the order cannot be changed.
* Tile pitch 88×71 px (drawn 86×69); the thumbnail is 78×48 px and the label strip
  below it is 18 px high. Tile label origins (x) 9 / 97 / 185 and rows (y) 158 / 229 / 300 /
  371 in panel coordinates (the full geometry is in
  [`../gui/editor-layout.md`](../gui/editor-layout.md)).
* Label: 11 px bold, colour `#333333`, one line, white while hovered. Tooltip text
  comes from `filter_<Id>_tooltip0`.
* States: hover border `#9E6757`, pressed fill `#E0BBAF`.
* The history row (Undo / Redo) sits below the grid (§1.4).
* There are 36 tile records, so exactly the 36 effects of §3; the filter descriptor
  file knows 84 filters in total (§5, §7).

### 1.2 Thumbnails

The 78×48 previews are rendered **on top of the current edit chain**, not on the
original: after *B&W* is applied every other tile turns grey, while effects that
replace colour anyway (Heat Map, Duo-Tone, Neon, Pencil Sketch) look unchanged.
[V – compared screenshots, PPY:ui-audit-editor.md]
Tiles are re-rendered only when the tab is (re)built or when **Shift** is pressed or
released – not while a slider is dragged.

### 1.3 One click or panel

| Kind | Tiles | What a click does |
|---|---|---|
| **One-click** (`mode="oneclick"`) | Sepia, B&W, Warmify | Appends the token (`sepia=1;`, `bw=1;`, `warm=1;`) at once; no panel. |
| **Parametric** (`mode="effect"`) | the other 33 | Opens the **parameter panel** (below). The effect is previewed live on the picture. |

The sources show exactly three one-click tiles; of the 12 `oneclick` filters of the
descriptor only these have a tile. [V]

**Parameter panel.** It is the same control "well" as the Tuning tab (four sliders,
two colour wheels, two check boxes; see [`editing-tools.md`](editing-tools.md) §4):

* title (the effect label, Praxis LT Regular size 18) at the top left, then the
  controls, then **Apply** (green tick) and **Cancel** (dark-red cross);
  tooltips "Apply Changes" / "Cancel Changes"; `Esc` = Cancel;
* while the panel is open the Basic Fixes content and the Undo/Redo row are blurred
  and disabled and tab clicks do nothing;
* the keys `+` `=` `-` `_` step the focused slider (§1.6);
* **Apply** appends one element to the filter chain; **Cancel** discards the preview.

Four tiles carry a *placed* control (a "puck" – a draggable point on the picture whose
position is the first pair of values in the ini): Soft Focus, Focal B&W and Graduated
Tint on tab 3 and Focal Zoom on tab 5; their Shift partners (Radial Tint, Focal Pixelate)
have one too. The other tiles have sliders only. [S – descriptor cursor flag]

### 1.4 History row

`filter_undo` and `filter_redo` (each 132×28 px) read **"Undo: *effect name*"** and
**"Redo: *effect name*"**. After applying B&W the left button says "Undo: Black & White";
after undoing it the right button says "Redo: Black & White". Both are disabled when
nothing is applied. [V – paired screenshots]

### 1.5 The applied badge (`fx%d_adorn`)

A small blue quarter-disc (13×12 px, `#379FFD`, white digit "1") appears in the
**lower-right corner of the tile's thumbnail**. The code shows it exactly when the
tile's filter has `mode="oneclick"` (enum value 1); it is a static graphic, not a
counter. In the sources' screenshots (nothing applied) it is visible on **Sepia, B&W
and Warmify** – the three one-click tiles – and also on **Invert Colors**, which is
`mode="effect"` in the analysed `filterdesc.xml`. The Invert badge is unexplained:
the likeliest reason is that the running install's `filterdesc.xml` differs from the
analysed copy. [V for the rule, `?` for Invert]

### 1.6 The Shift key

Holding **Shift** swaps nine tiles to a second, usually older, filter; the panel is
redrawn when the key state changes (live, checked with the asynchronous key state).
Tile label, tooltip and thumbnail change; the nine partner ids are in the table of
§3 ("Shift"). The other 27 tiles have no partner. Only four partner labels say
"(Old)" (Sharpen, Film Grain, Tint, Glow); the others are independent effects (Radial
Tint, Night Vision, Matte, Focal Pixelate, Rounded Edges). [V]

### 1.7 Chain semantics

* Every applied effect is one element of `filters=`; effects stack and the order
  matters. *Undo* pops the last element (see [`editing-tools.md`](editing-tools.md) §9).
* Parameters are written in the order **puck x, y → up to three numeric sliders →
  colours (`%08x`, no `#`) → the remaining numeric sliders → check boxes (`0`/`1`)**,
  always after the leading `1` that is the filter version. Floats use six decimals
  in real files (`Boost=1,50.000000`).
* A saved picture (*Save*) bakes the chain into the file; the tokens are then kept
  only in `.picasaoriginals/`.

## 2. Parameter controls and their labels

### 2.1 Slider families

| Control | Range | Notes |
|---|---|---|
| **Fade** | 0–100 | present on most effects; BlendAlpha = 1 − Fade/100, i.e. 0 = full effect, 100 = no effect (blend with the input). Default 0 unless the table says otherwise. |
| **Impact / Radius / Hardness / Blur / Strength …** | effect specific | see §3. |
| **Puck** | x, y in 0…1 of the image | centre of the effect; stored first in the ini. |
| **Colour wheel** | colour | stored as `%08x` (`AARRGGBB`, alpha 00); a 225×140 picker with five recent swatches and a dropper. |
| **Check box** | 0 / 1 | stored last as an integer. |

### 2.2 Label overrides

The panel labels come from generic control names and are overridden per effect: [S]

| Generic control | Shown as |
|---|---|
| `_sldrBlur` | "Blur Edges" for Holga-ish and Lomo-ish, otherwise "Size" |
| `_sldrContrast` | "Strength" for HDR-ish and Pencil Sketch, otherwise "Contrast" |
| `_sldrImpact` | "Pixel Size" for Pixelate, "Zoominess" for Focal Zoom, "Softness" for Soften, "Strength" for Boost, otherwise "Impact" |
| `_sldrRadius` | "Focal Size" for Focal Zoom, otherwise "Radius" |
| `_sldrHardness` | "Edge Hardness" |
| colour pickers | "Background Color" (Polaroid, Rounded Edges, 1960's), "Matte Color", "Vignette Color", "Neon Color", "Tint Color", otherwise "Pick Color" |
| `Steps` / `Smoothing` (Posterize) | "Number of Colors" / "Detail" |

The labels shown for Focal Pixelate (the Shift partner of Pixelate) are disputed
between sources (`?`).

## 3. The catalogue

Ranges are *min–max (default)*. "Shift" is the partner filter shown while Shift is
held. Ini samples are from the sources (real or test data). Section numbers lead to
the algorithm notes of §4.

### 3.1 Tab 3

| # | Label | Token | Shift | Controls | Sample | Conf |
|---:|---|---|---|---|---|---|
| 1 | **Sharpen** | `unsharp2` | `unsharp` ("Sharpen (Old)") | Amount 0–3 (0.6) | `unsharp2=1,0.600000` | V |
| 2 | **Sepia** | `sepia` | – | none (one-click) | `sepia=1;` | V |
| 3 | **B&W** | `bw` | – | none (one-click) | `bw=1;` | V |
| 4 | **Warmify** | `warm` | – | none (one-click) | `warm=1;` | V |
| 5 | **Film Grain** | `PicnikGrain` | `grain` ("Film Grain (Old)") | Grain 0–50 (10); check box Lighten (off) | `PicnikGrain=1,10.000000,0;` | V |
| 6 | **Tint** | `PicnikTint` | `tint` ("Tint (Old)") | Tint colour (`#80cfff`); Fade 0–100 (0) | `PicnikTint=1,0.000000,0080cfff;` | V |
| 7 | **Saturation** | `sat` | – | Amount −1…1 (0.1618) | `sat=1,0.161800` | V |
| 8 | **Soft Focus** | `radblur` | – | puck; Size −1…1 (0); Amount −1…1 (0) | `radblur=1,0.500000,0.500000,0.000000,0.000000` | V |
| 9 | **Glow** | `glow2` | `glow` ("Glow (Old)") | Intensity 0–1 (0.65); Radius (3.0) | `glow2=1,0.650000,3.000000` | V |
| 10 | **Filtered B&W** | `ansel` | – | filter colour (wheel) | `ansel=1,ffffffff` | V |
| 11 | **Focal B&W** | `radsat` | – | puck; Size −1…1; Sharpness 0…1 | `radsat=1,0.935702,0.276913,-0.462013,0.789662` | V |
| 12 | **Graduated Tint** | `dir_tint` | `radtint` ("Radial Tint") | puck; Feather; Shade; colour | `dir_tint=1,0.432422,0.554167,0.250000,0.250000,ffffffff` | V |

### 3.2 Tab 4

| # | Label | Token | Shift | Controls | Sample | Conf |
|---:|---|---|---|---|---|---|
| 13 | **Infrared Film** | `IR` | – | Fade 0–100 (0) | `IR=1,0.000000` | S |
| 14 | **Lomo-ish** | `Lomo` | – | Blur Edges 0–100 (50); Fade (0) | `Lomo=1,50.000000,0.000000` | V |
| 15 | **Holga-ish** | `Holga` | – | Blur Edges 0–100 (70); Grain 0–100 (30); Fade (0) | `Holga=1,70.000000,30.000000,0.000000` | S |
| 16 | **HDR-ish** | `HDR` | – | Radius 1.3–80 (20); Strength 1–7 (3); Fade (0) | – | S |
| 17 | **Cinemascope** | `Cinemascope` | – | check box Letterbox | `Cinemascope=1,0` | S |
| 18 | **Orton-ish** | `Orton` | – | Bloom 0–50 (25); Brightness 0–100 (50); Fade (0) | – | S |
| 19 | **1960's** | `Sixties` | – | check box Rounded (on); Background Color (`#fff`); Fade 0–100 (20) | `Sixties=1,20.000000,00ffffff,0` | S |
| 20 | **Invert Colors** | `Invert` | – | none | `Invert=1;` | V |
| 21 | **Heat Map** | `HeatMap` | `NightVision` ("Night Vision") | Hue −180…180 (0); Fade (0) | `HeatMap=1,0.000000,0.000000` | S |
| 22 | **Cross Process** | `CrossProcess` | – | Fade 0–100 (0) | – | S |
| 23 | **Posterize** | `QuantizePalette` | – | Number of Colors 2–30 (8); Detail 0–100 (80); Fade (0) | `QuantizePalette=1,8.0,80.0,0.0` | S |
| 24 | **Duo-Tone** | `TwoTone` | – | Black colour (`#004488`); White colour (`#ffff00`); Brightness −95…95 (0); Contrast 0–100 (20); Fade (0) | `TwoTone=1,0.0,20.0,0.0,00004488,00ffff00` | S |

### 3.3 Tab 5

| # | Label | Token | Shift | Controls | Sample | Conf |
|---:|---|---|---|---|---|---|
| 25 | **Boost** | `Boost` | – | Strength 0–100 (50) | `Boost=1,50.000000` | V |
| 26 | **Soften** | `Soften` | – | Softness 0–100 (50); Fade 0–100 (50) | `Soften=1,50.000000,50.000000` | V |
| 27 | **Vignette** | `Vignette` | `Matte` ("Matte") | Blur 0–50 (35); Strength 1–2 (1.4); Vignette Color (`#000`); Fade (0) | `Vignette=1,35.0,1.4,0.0,00000000` | V |
| 28 | **Pixelate** | `Pixelate` | `PicnikFocalPixelate` ("Focal Pixelate") | Pixel Size 2–150 (20); blend mode 0–9 (9 = Normal); Fade | `Pixelate=1,20.000000,9.000000,0.000000` | S |
| 29 | **Focal Zoom** | `FocalZoom` | – | puck; Zoominess 1–100 (50); Focal Size 10…min(W,H)/2; Edge Hardness 0–100 (50); Fade (0) | `FocalZoom=1,0.5,0.5,50,50,50,0` | S |
| 30 | **Pencil Sketch** | `PencilSketch` | – | Radius 1.3–5 (2); Strength 0–200 (100); Fade (0) | – | S |
| 31 | **Neon** | `Neon` | – | Neon Color (`#f00`); Fade (0) | `Neon=1,0.000000,00ff0000` | S |
| 32 | **Comic Book** | `Comicize` | – | Color Brush 0–100 (20); Dot Contrast 0–100 (50); Dot Fade 0–100 (50) | `Comicize=1,20.000000,50.000000,50.000000` | S |
| 33 | **Border** | `Border` | `RoundedEdges` ("Rounded Edges") | Outer colour (`#000`), Outer Thickness 0–100 (20), Inner colour (`#fff`), Inner Thickness 0–100 (5), Corner Radius 0…min(W,H)/2 (0), Caption Height 0…H/6 (0) | `Border=1,20.000000,5.000000,0.000000,00000000,00ffffff,0.000000` | S |
| 34 | **Drop Shadow** | `DropShadow` | – | Shadow colour (`#000`); Distance 0–30 (4); Angle 0–360 (90); Blur 0–100 (10); Fade 0–100 (30); Background (`#fff`) | `DropShadow=1,4.000000,90.000000,10.000000,00000000,00ffffff,30.000000` | S |
| 35 | **Museum Matte** | `MuseumMatte` | – | Outer colour (`#1a0e03`), Outer Thickness 0–100 (25), Inner colour (`#f0eae4`), Inner Thickness 0–100 (40) | `MuseumMatte=1,25.000000,40.000000,001a0e03,00f0eae4` | S |
| 36 | **Polaroid** | `Polaroid` | – | Background Color (`#E2E2E2`); Rotate −10…10 (5) | `Polaroid=1,5.000000,00e2e2e2` | S |

Notes on the table:

* Defaults of unlabelled generic sliders (Fade 0) follow the descriptor; the effects
  whose descriptor rows are only partly quoted in the sources are tagged `S`.
* The Cinemascope check box defaults to *on* according to the descriptor, while the
  quoted ini sample has `0`: `?`.
* `Matte` (Vignette partner): Blur 0–50 (40), Strength 1–2 (1.2), colour `#fff`, Fade.
  Tooltip "Add a light glow to the edges of your photo".
* Rounded Edges (Border partner): colour `#fff`, Corner Radius 0…min(W,H)/2 (default
  min(W,H)/10); tooltip "Give your photo rounded corners".
* Focal Pixelate (Pixelate partner): Impact 2–100 (20), Radius, Hardness 0–100 (50),
  Fade 0–100 (0), check box Reverse (off), seven ini fields; tooltip "Pixelate
  everything inside or outside a central area". A saved `PicnikFocalPixelate` chain
  measured as a no-op while the live editor applies it (`?`).
* Night Vision (Heat Map partner): Brightness −50…50, Contrast −50…50, Fade; tooltip
  "Mimics infrared night-vision cameras".
* Radial Tint (Graduated Tint partner): tooltip "Tints around a central point".
* Other quoted tooltips: Warmify "Improves skintones by boosting warm tones";
  Graduated Tint "A graduated filter, useful for skies"; Boost "Bring out colors and
  increase contrast"; Polaroid "Give your photo that instant-film look"; 1960's
  "Rounded corners and a warm, aged glow"; HDR-ish "Emulate that 'high dynamic range'
  look"; Holga-ish "Make your photo look like it was taken with a plastic camera";
  Focal B&W "Desaturates around a central point".

## 4. Algorithms (as far as known)

All statements are from the decoded filter workers and were checked by rendering the
same input and comparing with real Picasa output (ΔE in CIE Lab) unless marked.

### 4.1 Luma and the shared helpers

Picasa uses several luma formulas: **(77R + 151G + 28B) >> 8** (Sepia, B&W, Focal
B&W, Film Grain), **(2R + 5G + B + 4) >> 3** (Saturation, negative side) and a
Haeberli-style luma for Tint. Blurs are an IIR approximation of a Gaussian (a
separate fixed-point path is used for Sharpen). Compositing with *Fade* is a plain
alpha blend with the input. [V]

### 4.2 Tab 3

* **Sharpen** – unsharp mask with a **fixed blur radius of 1.5 px** (cubic B-spline
  kernel) and the strength from the slider. With K = trunc(512·s) the result is
  `out = clamp(A + (((A − B)·K) >> 8))`, A = input, B = blurred input, which is a gain
  of 2·s. Verified at ΔE 0.17–0.28 against exports. `unsharp=1` without a value equals
  `unsharp2=1,0.6`; real files also hold `unsharp=1,0.748538` (the old filter has an
  Amount range 0–1). Repeated application is cumulative.
* **Sepia** – gray = (77R + 151G + 28B) >> 8; base = 255 − (((255 − gray)·218) >> 8);
  then an overlay blend with the tint (155, 125, 99): for base < 128 `2·base·tint >> 8`,
  otherwise `255 − (2·(255 − base)·(255 − tint) >> 8)`. Examples gray → RGB: 0 → 46,37,29;
  64 → 112,90,71; 128 → 171,146,124; 192 → 214,202,191; 255 → 255,255,255. About
  82.6 % of the values are within ±1.
* **B&W** – (77R + 151G + 28B) >> 8 for all channels; bit-exact.
* **Warmify** – a fixed 256-entry per-channel lookup table (reproduced exactly from
  the binary). It acts mostly on quarter- and mid-tones (R − B up to +43 around 96);
  white 255 becomes (242, 232, 234).
* **Film Grain** (`PicnikGrain`; the old `grain` is the same callback with a fixed
  strength 0.5) – Mersenne-Twister noise, smoothed in three two-direction passes
  `(3·p + prev) >> 2`, mixed back with a fresh noise share, then applied with a
  mid-tone weight: `out = clamp(c + (((160 − |128 − c|)·(n − 128)) >> 8))`, so the
  grain is strongest in mid-tones (weight 160/256) and weak at black and white
  (32/256). The Lighten check box selects Screen (on) or Multiply (off) blending.
  Measured effect of the default: mean shift −1.97, std 4.65. Both ids are flagged
  `fullres` + `slow`.
* **Tint** (`PicnikTint`) – a brightness-preserving tint towards the chosen colour over
  the **whole image** (it is not paintable); Fade blends back. The old `tint`
  (Shift) has a "Color Preservation" slider −1…255 and normalises the colour to its
  largest component; its sample `tint=1,79.842102,ffff` appears only in test data –
  real lines use eight hex digits (the hex length is a known discrepancy).
* **Saturation** – Amount a ∈ [−1, 1]. Positive: a power-law lookup with exponents
  R 1 + 0.9a, G 1 + 2.1a, B 1 + 2.7a (the resulting HSV saturation gain saturates:
  a = 0.25 → ×1.232, 0.5 → ×1.390, 1.0 → ×1.583). Negative: L = (2R + 5G + B + 4) >> 3,
  k = trunc(256·(a + 1)), `out = L + (((c − L)·k) >> 8)`; at −1 every pixel becomes L.
* **Soft Focus** (`radblur`) – a radial blur mask around the puck: radius
  r = W·0.01·(Amount + 1) + 0.001 on both axes (verified ΔE 0.33); the mask is a
  smoothstep table and the blur an IIR. Sharpness is hard-wired to 0, and Amount = 0
  is **not** an identity. Ini: `x,y,Size,Amount`.
* **Glow** – the input is multiplied with itself (in² / 255), blurred with an IIR of
  radius R (the stored parameter is log-mapped), and screened back:
  `out = in + Intensity·(255 − in)·blur / 255`. Mid-grey 128 becomes about 141.9
  (old filter) / 148.9 (`glow2`). `glow2=1,0.65,3.0` is the descriptor default;
  `glow1=1,0.432749,2.469705` also occurs.
* **Filtered B&W** (`ansel`) – the colour wheel gives r, g, b / 255 weights, normalised
  by their sum, for a weighted greyscale (16-bit fixed point); a 256-bin histogram of
  the result feeds an image-dependent S-curve. Think "colour filter in front of the
  lens" (red filter darkens skies).
* **Focal B&W** (`radsat`) – radius r = min(W, H)/2·(Size + 1); a 1024-entry table
  with k = 1 / (1 − 0.99·√Sharpness), v = clamp(0.5 + k(t − 0.5), 0, 1) and a smoothstep
  3v² − 2v³ (with v := 1 − v); per pixel weight w = 256 − table[idx], idx =
  (dx² + dy²) >> shift; luma Y = (77R + 151G + 28B) >> 8; outside the circle the
  pixel is fully grey. Centre = round(W·x), round(H·y); Size −1 gives an empty circle.
  Verified at ΔE 0.03–0.13.
* **Graduated Tint** (`dir_tint`) – a puck defines the position, the angle follows
  (pos − 0.5)·30° (±15°) with four direction codes corrected for the image
  orientation (flag `rotate`); a 384-entry piecewise-cubic S-curve forms the
  gradient; Feather (width, ≥ 0.001) and Shade (strength) shape it, the colour tints
  the region. Tooltip: "A graduated filter, useful for skies".

### 4.3 Tab 4

* **Infrared Film** – a greyscale matrix (red-weighted) followed by an isotropic blur
  that makes the green glow; Fade blends back.
* **Lomo-ish** – a masked edge blur whose radius scales with the picture
  (σ ≈ 0.35·max(W, H) at the default) plus a colour curve; Fade blends back.
* **Holga-ish** – masked edge blurs (σ ≈ 0.25·max(W, H) and 0.2·max(W, H)), grain (Grain
  slider) and a darkened frame.
* **HDR-ish** – a local-contrast operation `LocalContrast(Radius, Strength)`; the
  same primitive exists as an unlisted effect (§7).
* **Cinemascope** – with Letterbox on: crop to a 1.7:1 band, a 95 % vertical shrink,
  auto-fix, saturation −25, a master curve, grain and 15 % + 15 % black bars.
* **Orton-ish** – an overlay-blended bloom (Bloom) plus a mid-tone lift
  `128 + (Brightness − 50)·75/50`.
* **1960's** – auto-fix, master curve `(0,0) (150,104) (243,255)`, grain and (Rounded)
  corner radius min(W, H)/14 with the chosen background colour.
* **Invert Colors** – master curve 0 → 255, 255 → 0.
* **Heat Map** – desaturate and map the grey ramp through an HSV gradient
  240° → 240° → 120° → 0° → 0° (blue → green → red), the Hue slider rotating it.
  **Night Vision** – auto-fix → black-to-`#57cc29` gradient map → inner glow → noise →
  brightness / contrast.
* **Cross Process** – fixed curves (R `(0,0) (60,30) (210,255) (255,255)`,
  B `(0,32) (255,216)`), contrast +10, brightness +10 and a `#fcff00` multiply tint at
  alpha 0.2.
* **Posterize** – a palette of `Number of Colors` entries (octree); the shipped output
  is close to a uniform per-channel grid; `Detail` is the smoothing.
* **Duo-Tone** – grey ramp mapped between the Black and White colours; Brightness and
  Contrast adjust the ramp.

### 4.4 Tab 5

* **Boost** – increases colour and contrast by Strength (an S-curve with a
  saturation lift).
* **Soften** – a soft-focus blend of the whole image (blur radius Softness·20/50
  scaled to the picture; not paintable).
* **Vignette** – radius = Blur·0.02·max(W, H)/4; measured mask value at the centre
  1.000, r ≈ 0.25 → 0.994, 0.45 → 0.729, 0.65 → 0.328, corner 0.250 (Strength 1.4).
  The edges are darkened to the Vignette colour (default black).
* **Pixelate** – a mosaic of size Pixel Size, a blend mode selector (0–9, 9 = Normal).
* **Focal Zoom** – a radial zoom blur around the puck: Zoominess, Focal Size (the sharp
  radius), Edge Hardness.
* **Pencil Sketch** – edge detection (Radius, Strength as contrast 0–200) blended with
  white.
* **Neon** – edges are tinted with the Neon colour on black.
* **Comic Book** – posterised colour (Color Brush) with halftone dots whose size is
  W/70 + 1 (half-pixel-offset tiled masks); Dot Contrast and Dot Fade control the dots.
* **Border**, **Museum Matte**, **Drop Shadow**, **Polaroid** – frame effects. They
  change the canvas (flag `resize`, §5). Polaroid: centred square crop → white border
  (6.45 % sides, 9.68 % top, 25.8 % bottom) → drop shadow (distance 3, blur 8,
  alpha 0.4, angle 90 − Rotate) → rotation by Rotate degrees with the border colour
  filling the corners.

The one-sentence descriptions of the tab-4 and tab-5 effects without numbers above
are summaries (`I`); the sources give the parameters but not every kernel.

## 5. Descriptor flags

Every filter row of `filterdesc.xml` (84 filters, 63,005 bytes in the analysed 3.9.141
install; 32 filters have an inline `<effect>` pipeline) has a `mode`:

| `mode` | Count | Value | Meaning |
|---|---:|---:|---|
| `effect` | 56 | 4 | parametric effect (the tiles) |
| `oneclick` | 12 | 1 | parameterless fix; shows the badge |
| `soft` | 7 | 5 | soft filters |
| `history` | 7 | 7 | history markers |
| `tool` | 2 | 6 | modal tool (e.g. `tilt`) |
| (`hard`) | – | 2 | exists in the parser, no use found |

Flags: `fullres` (needs the full-resolution image, no reduced preview) and `slow`
(an expensive operation, run on a separate thread with a busy indication) – e.g.
Sharpen, Film Grain, Glow, HDR-ish, Lomo-ish, Neon; `resize` – changes
the picture size (Border, Cinemascope, Museum Matte, Polaroid, Drop Shadow);
`rotate` – the effect direction is corrected for image rotation (`dir_tint`);
`persist` – the result cannot be recomputed from the chain (`redeye`, `retouch`,
`picnik`); `zerostate` – the descriptor carries a neutral state value.

## 6. Picnik-derived effects

Picnik was a web photo editor that Google bought and integrated; Picasa 3.9 contains
three effects that came from it, recognisable by the `Picnik` prefix:

| Token | Tile | Notes |
|---|---|---|
| `PicnikGrain` | Film Grain | inline effect, no external `.mxml` |
| `PicnikTint` | Tint | inline effect; whole image only |
| `PicnikFocalPixelate` | Focal Pixelate (Shift partner of Pixelate) | recognised, but a saved chain measures as a no-op |

They are ordinary descriptor entries (the folder `runtime\picnik_effects\` does not
exist in the install). The **Creative Kit** tile of the Basic Fixes tab (`picnik`) is
hidden in 3.9.141 because Picnik was shut down (2012). The chain token `picnik=1;`
is still a recognised marker without pixel effect; the strings "Edit in Creative Kit"
and "by Creative Kit" survive. Creative Kit edits cannot be restored by Redo
(`IDS_CONFIRM_UNDO_Picnik`). [S]

## 7. "Legacy" effects and filters without a tile

Picasa renders tokens from old `.picasa.ini` chains that the user can no longer
create from the Effects tabs. They fall into two groups.

**Reachable with Shift (9 tiles, §1.6):** `unsharp`, `grain`, `tint`, `glow`,
`radtint`, `NightVision`, `Matte`, `PicnikFocalPixelate`, `RoundedEdges`. The tile
shows the older filter while Shift is held and a click applies it. [V]

**Registry only (no tile):** `linblur`, `dir_sat`, `dir_brite`, `dir_sharp` (ini
`=1,left-to-right,top-to-bottom`, no puck), `triple` / `triple2` / `triple3`,
`colorfix`, `shadow`, `gamma`, `contrast`, `colortemp` (Cool-to-Warm −0.5…0.5, White
Shift 0…1), `blur` (an edge-preserving smoothing, Threshold −0.5…0.5), `backlight`,
`fill`, `autobacklight` (fixed 25 % Fill Light), `autocontrast`, `rainbow`, `whitept`,
`focalpixelate` (dead), `debug`, `rot`, `save`, `moviestart` / `movieend`, `picnik`,
plus two effects with a pipeline but no tile: **`ReanimatedEyeColor`** ("Ghoul Eye":
Blur 0–30 (6), Fade 0–100 (20), paintable) and **`LocalContrast`** (Radius 1.3–40
(15), Contrast 1–3 (1.5)). The `finetune*` family belongs to the Tuning tab
(see [`editing-tools.md`](editing-tools.md) §7). [S]

Parameter details of the legacy filters are in
[`../storage/filters-reference.md`](../storage/filters-reference.md). In a real 13,046-picture
database only a few of the tokens of this page occur: `sat` 266, `warm` 330,
`Vignette` 216, plus single digits of `Boost`, `sepia`, `bw`, `dir_tint`, `Lomo` and
`HDR`; `Vignette` appears with a capital V, so token matching must be case-tolerant.
[V – PPY:picasa-ini-format.md]

## Open questions

1. **Invert badge** – why a one-click badge shows on *Invert Colors* although the
   descriptor says `effect`; whether the running `filterdesc.xml` differs.
2. **Tab 3–5 English tooltips** for the tab buttons themselves.
3. **Focal Pixelate** labels (Pixel Size / Focal Size overrides) and the saved-chain
   no-op behaviour.
4. **Cinemascope** Letterbox default (descriptor `true` vs sample `0`).
5. How the **puck** is drawn and dragged in the original (shape, hit area, cursor),
   and whether it is shown for a Shift partner whose tile label is hidden.
6. Exact kernels of the tab-4 / tab-5 effects (Lomo-ish, Holga-ish, Orton-ish, Neon,
   Pencil Sketch, Boost, Border, Drop Shadow) beyond the parameters above.
7. The behaviour of clicking a one-click tile **twice** (does the chain get a second
   `sepia=1;`?) – not stated in the sources.
8. Whether the history row has a third button (`writetodisk`) and what it does.

## Screenshots (planned)

Names under `docs/gui/screenshots/` (see [`../gui/screenshots/README.md`](../gui/screenshots/README.md)):

* `effects-tab-1.png`, `effects-tab-2.png`, `effects-tab-3.png` – the three grids
* `effects-shift-held.png` – tab 3 with Shift pressed (Old labels)
* `effects-badge-oneclick.png` – Sepia / B&W / Warmify badges
* `effects-panel-vignette.png`, `effects-panel-radial.png`, `effects-panel-duotone.png`
* `effects-history-labels.png` – "Undo: …" / "Redo: …" buttons
