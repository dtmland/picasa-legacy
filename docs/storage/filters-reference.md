# Filter chains: `filters=` and `redo=`

Reference for the edit recipe Picasa stores per photo in the `.picasa.ini`
(see [`picasa-ini.md`](picasa-ini.md)): the chain grammar, how the original
reads it, and the catalogue of every filter token with spelling, parameters,
ranges, defaults and the UI control that produces it. What the editor tools look
like is in [`../features/editing-tools.md`](../features/editing-tools.md) and
[`../features/effects.md`](../features/effects.md); how an edit becomes a saved
file is in [`non-destructive-editing.md`](non-destructive-editing.md). Number
formats (`rect64`, 6-decimal floats, hex colours) are owned by
[`data-encodings.md`](data-encodings.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141.259 unless stated) / Windows unless stated
Sources: [FBU], [MSV], [OVW], [PPY]
```

Tags: `V` verified, `S` single source, `I` inferred, `?` unknown
([`../00-conventions-and-sources.md`](../00-conventions-and-sources.md)).
`[PPY:x.md]` = `docs/specs/x.md` of PicasaPy; its numbers come from a corpus of
859 real ini files (5,658 chains, 9,147 entries, 28 distinct tokens), the
executable's native filter table and the shipped `runtime/filterdesc.xml`.
UI names are the English strings of Picasa 3.9.

## 1. Where chains live

| Item | Detail | Conf |
|---|---|---|
| `filters=` | the **current** edit chain of the photo, in its `[<file>]` section | V |
| `redo=` | same grammar; the **Redo stack**: steps that Undo took off the end of `filters=`. The editor's history UI builds its Undo list from `filters` and its Redo list from `redo`; Undo moves the last entry across, and appending a new step empties the Redo list. 34 lines in 23 of 807 folder inis. The exact user action that leaves one on disk is not observed (a Save leaves neither key) | S[PPY] (binary reading) |
| database | the chain is also a string field `filters` of the `imagedata` record (the db and the ini agree) | V[MSV: `pmp.filters` == `ini.filters`] |
| `.picasaoriginals/.picasa.ini` | the *pre-Save* chain of a saved picture, restored by Undo Save | V[PPY] |
| video | the trim points are chain entries `moviestart`/`movieend` (§4.9) | S |

## 2. Chain grammar and reading rules

### 2.1 Grammar

```ebnf
chain   = { entry } ;
entry   = name , "=" , flag , { "," , param } , ";" ;
name    = 1*( letter | digit | "_" ) ;      (* case-sensitive: "Vignette", "PicnikTint" *)
flag    = "1" ;                              (* enable flag; the writer always emits 1 *)
param   = number | hex-colour | int ;
number  = ["-"] , digits , "." , 6 digits ;  (* %f, e.g. 0.355140, -1.000000 *)
hex-colour = 1*8 HEX ;                       (* written as %08x, e.g. 0080cfff *)
```

Every entry ends with `;` and there is **no other separator**. A chain is
`name=1[,p1,p2…];name2=1;…` on one physical line. Parameters are positional.
`=1` is the *enable* flag (a disabled `=0` form is never written by Picasa
`I`). In all 9,147 corpus entries the trailing `;` is present; how the original
reader treats a last entry without `;` is `?` (the seed notes in `ini/format.md`
list tokens without it, which is not the written form).

### 2.2 Strict, case-sensitive reader `V[PPY]` (binary reading + measured)

| Rule | Detail |
|---|---|
| **Case** | name lookup is a linear, case-sensitive search of the native filter table (49 records) plus the effect registry. `Tint`, `vignette`, `Sepia` are **silently dropped**. |
| **Unknown name** | the entry is dropped, and so is **everything after it**: the chain walker aborts on the first bad entry; earlier entries survive. |
| **Missing `=`** (`sepia;`) | entry rejected; the walk stops. |
| **Too many parameters** | entry rejected (`grain2=1,0.5;` has an extra field; nothing after it runs). |
| **Too few parameters** | a *flag-only* entry (`name=1;`) is valid and keeps the filter's constructor defaults. A partially supplied *control row* is rejected (e.g. `Vignette=1,35,1.4,0;` without the colour): the chain walk stops there. |
| **Trailing empty field** | tolerated. |
| **Colour digits** | up to 8 hex digits, leading zeros optional (`ffff` ≡ `0000ffff`). |
| **Aliases** | `crop` → `crop64`; `desat` is a separate token with its own class (§4.7). |
| **Load-time translation** | `colorfix`, `triple`, `triple2`, `triple3` are rewritten to `finetune`/`finetune2` when loaded (§4.7). |

Measured effects of malformed chains (each shows which entries run):

| Chain | Entries that run |
|---|---|
| `sepia=1;bw=1;` | `sepia`, `bw` |
| `nincsilyen=1;bw=1;` | none |
| `sepia=1;nincsilyen=1;` | `sepia` |
| `grain2=1,0.5;bw=1;` | none |
| `sepia;bw=1;` | none |

A third-party reader/writer must therefore (a) **never** write a token in the
wrong case or with the wrong arity, and (b) keep the raw string of chains it
cannot fully parse (a rejected entry is lost by Picasa at its next rewrite).

### 2.3 Order and duplicates

* **Chain order is the order the user applied the steps**, and the renderer
  walks the list in that order `I`. There is no canonical ordering: every
  frequent pair of tokens occurs in both orders in the corpus.
* Average relative positions in the corpus (0 = first, 1 = last): `enhance` .13,
  `autolight` .16, `retouch` .24, `crop64` .29, `tilt` .29, `redeye` .30,
  `autocolor` .47, `warm` .49, `sat` .59, `Boost` .67, `Vignette` .68, `fill` .71,
  `finetune2` .81, `unsharp2` .87. The first token is `enhance` in 45% and
  `autolight` in 36% of the chains.
* **Duplicates occur** and are kept as separate entries, e.g. the real chain
  `autocolor=1;autolight=1;enhance=1;autolight=1;autocolor=1;` `S[FBU comment]`.
  Whether Picasa collapses repeated one-click steps when it rewrites is `?`.
* One token is special (next section): `crop64`.

### 2.4 `crop64` and the history tokens

* The crop rectangle lives **twice**: as `crop64=1,<rect64 hex>` in the chain and
  as the separate key `crop=rect64(<hex>)` in the section. `crop=` equals the
  **last** `crop64` of the chain in 761 of 761 cases; there is no `crop=` without a
  `crop64`. 763 chains have `crop64`; 38 have **several**, and the last one is
  effective (38 of 38): the earlier ones are history, not cascaded
  (800×600 image with `crop64=1,0000000080008000;bw=1;crop64=1,c0008000ffffffff;`
  → 200×300). Hex divisor 65535; see [`picasa-ini.md`](picasa-ini.md) §7.1.
* The legacy five-integer `crop=%d,%d,%d,%d,%d;` form (first number discarded,
  then left, top, right, bottom in pixels) is migrated at read time to
  `crop64=1,<rect64>`; no live sample.
* **How the Crop tool's Apply writes the chain** (binary reading of `0x006b4300`,
  not yet confirmed on a live Picasa `S`):

  | End of the list | New rectangle | Effect |
  |---|---|---|
  | last entry is `crop64` | valid | the four coordinates are rewritten **in place**; no new entry; Redo list kept |
  | last entry is `crop64` | empty | that last entry is deleted |
  | empty list, or last entry is anything else | valid | a **new `crop64` is appended** at the end and the Redo list is emptied |
  | empty list, or last entry is anything else | empty | nothing |

  This is why a re-crop separated by another step (`crop64`, `enhance`,
  `crop64`: the common multi-crop shapes in the corpus) leaves two entries,
  while two Applies in a row leave one. Undo removes one entry at a time; if it
  removes a `crop64`, the previous `crop64` still in the list becomes the visible
  crop, otherwise the crop is cleared. Example from a real file:
  `redo=crop64=1,14effffdca5;enhance=1;crop64=1,ffffdca5;`.
* A second chain routine (`FUN_00438820`) removes `crop64`, `retouch`, `redeye`,
  `picnik`, `rot` from a list and appends a fresh `crop64` at the end. It is the
  writer/normaliser path; that the renderer is handed the normalised list is
  unproven `?`.
* One export measurement: the chain `crop64;Vignette` **without** a `crop=` key
  was exported uncropped (1600×1200). With only one measurement, whether `crop=`
  or the chain entry drives rendering is `?` (see
  [`non-destructive-editing.md`](non-destructive-editing.md) §6). `tilt`, by
  contrast, is rendered from the chain on every path `S`.
* `redeye=1;` and `retouch=1;` are **bare flags** with no region data. The
  correction itself is baked into the saved JPEG; Undo Save restores the original.
  113 corpus pictures had a red-eye chain together with a preserved original.
  *Undo All Edits* strips `redeye`, `retouch` and `picnik` first.

### 2.5 Parameter order and slider math

* **Native tokens** (those in the executable's table): slider values in control order,
  colours last; position "pucks" (draggable points) come first as `x,y`.
* **Effect-registry tokens** (shipped as `filterdesc.xml`, 84 filters) are written by
  one native routine (`0x008fac40`, format `"%s=%s%c"` per entry) in this fixed
  order: enable `%c`, puck `,%f` `,%f`, the first (up to) three sliders `,%f`,
  the colours `,%08x`, the **fourth** slider `,%f`, the check boxes `,%d`, and
  last the brush strokes. So `Border` stores `20,5,0` (three sliders), two
  colours, then `0` (its fourth slider, caption height); `Vignette` stores blur,
  strength, **fade**, then the colour. Sliders are always `%f` (6 decimals), check
  boxes are bare integers (`Cinemascope=1,0;`, `PicnikGrain=1,10.000000,0;`).
  Declared order is not stored order: use this rule, not the XML order.
* `dir_sat`, `dir_brite`, `dir_sharp` store `=1,left-to-right,top-to-bottom` and no puck.
* Stored slider value ∈ [−offset, range−offset] from the control's declaration;
  a `<log>` slider stores the *mapped* value (`glow2=1,0.65,3.0`). Checkboxes are
  integers `0`/`1`.
* **Fade** (most effects): `BlendAlpha = 1 − Fade/100`; Fade 0 = full effect.
* **Puck coordinates** `x,y` are normalised 0–1 of the displayed (cropped) image.
  `radblur` radius in pixels = (size + 1) · 0.5 · min(W, H).
* **Colours**: `%08x`, `00RRGGBB` (effect-registry controls) or `ffRRGGBB`
  (the older colour-wheel effects `ansel`, `dir_tint`, `finetune2` neutral colour
  — FBU's examples `ffffffff`, `ff5bfff3`, `fff7f5f3`). The reader accepts any
  value up to 8 digits. An earlier "tint writes 4 digits" claim was a hand-made
  test file; real files always have 8 `V` (11 of 11).
* Registry flags in `filterdesc.xml` (`fullres`, `slow`, `resize`, `rotate`,
  `persist`, `zerostate`) only describe UI/pipeline behaviour: `resize` marks
  effects that change image size (`DropShadow`, `Border`, `Polaroid`,
  `MuseumMatte`, `Cinemascope`, `RoundedEdges`, `Sixties`); `persist` marks
  `redeye`, `retouch`, `picnik`. Modes: `history`, `oneclick`, `soft`, `tool`,
  `effect`, `hard`; effects of mode `oneclick` (`sepia`, `bw`, `warm`) get the
  blue "one-click" badge on their tile.

### 2.6 The two registries

| Registry | Content | Conf |
|---|---|---|
| native table (exe, 16-byte records: name, handler, helper A, helper B) | **49** records: 42 with a pixel handler + 7 history/geometry names without one: `crop64`, `crop`, `rot`, `redeye`, `retouch`, `save`, `picnik`. Handlers are shared: `glow` = `glow2`, `grain` = `grain2`, `unsharp` = `unsharp2`, `backlight` = `fill` (`autobacklight` = fixed 0.25). Two filter classes: generic filter and the `desat` class. | V[PPY] |
| effect registry (`runtime/filterdesc.xml`) | 84 declarative filters (Polaroid, RoundedEdges, Matte, Sixties, Neon, NightVision, Vignette, …) with their controls, ranges, defaults, tile ids | V[PPY] |

## 3. Reading the catalogue

* **Token** is the exact spelling (case!). **Where** names the UI place that creates
  it. **Parameters** lists values *after* the `=1` flag in stored order:
  `name [min..max] default`. `—` = flag only.
* Tab names are the Picasa editor tabs: **Basic Fixes**, **Tuning**, **Effects**
  (three pages of 12 tiles; page 1 = "tabpanel3", 2 = "tabpanel4", 3 = "tabpanel5").
  Holding **Shift** on a tile selects its alternative (older) id, listed as *alt*.
* `Conf` is `V` when the token occurs in real files and its layout was checked,
  `S` for a single source/registry reading.

## 4. Catalogue

### 4.1 History / geometry tokens

| Token | Where | Parameters | Example | Notes | Conf |
|---|---|---|---|---|---|
| `crop64` | Basic Fixes › Crop | `rect64` hex (1–16 digits) | `crop64=1,6fc70000efa0ffff;` | rectangle left, top, right, bottom ×65535; last one wins (§2.4) | V |
| `crop` | (legacy) | five ints | `crop=…` | migrated to `crop64` on read; no live sample | S |
| `rot` | (history) | — | – | recognised, not written; quarter turns are the `rotate=` key | S |
| `redeye` | Basic Fixes › Redeye | — | `redeye=1;` | no region data; baked at Save | V |
| `retouch` | Basic Fixes › Retouch | — | `retouch=1;` | no region data; baked at Save | V |
| `picnik` | Creative Kit | — | – | exe-only, 0 corpus occurrences | S |
| `save` | history marker | — | – | in the table; never in corpus chains | S |

### 4.2 Basic Fixes

| Token | UI name / control | Parameters | Example | Notes | Conf |
|---|---|---|---|---|---|
| `enhance` | I'm Feeling Lucky | — | `enhance=1;` | one-click; first token in 45% of chains | V |
| `autolight` | Auto Contrast | — | `autolight=1;` | one-click | V |
| `autocolor` | Auto Color | — | `autocolor=1;` | one-click | V |
| `tilt` | Straighten | `angle [-1..1]`, `scale` (hidden, always `0`) | `tilt=1,0.280632,0.000000;` | **angle θ = angle × 0.2 rad** (≈ 11.459° per unit), positive = image content turned counter-clockwise; the frame is auto-scaled to hide the corners (`s = 1/(cosθ + (W/H)·sinθ)` for landscape); output size unchanged; the 2nd parameter is not read | V |
| `fill` | Fill Light (slider) | `amount [0..1]` | `fill=1,0.355140;` | `backlight` shares the handler; 1,089 corpus uses | V |
| `autobacklight` | Fill Light one-click button | — | – | fixed 25% (`backlight` 0.25) | S |
| `rainbow` | hidden: **Alt + Straighten** | `0..256` | – | easter-egg tool | S |
| (text tool) | Text | the `text=` key, not a chain token | see [`picasa-ini.md`](picasa-ini.md) §7.5 | | V |

### 4.3 Tuning

| Token | UI | Parameters | Example | Conf |
|---|---|---|---|---|
| `finetune2` | Tuning tab: Fill Light, Highlights, Shadows, Color Temperature, neutral-colour dropper | `fill [0..1]`, `highlights [0..0.48]`, `shadows [0..0.48]`, `neutral colour #` (`00000000` = none, or `ffRRGGBB`), `colortemp [-1..1]` | `finetune2=1,0.333333,0.176842,0.193684,00000000,0.000000;` | V (561 uses) |
| `finetune` | older Tuning | `fill`, `highlights`, `shadows`, `colortemp [-0.5..0.5]` | – | S; a different algorithm from v2, kept for reading |

### 4.4 Effects page 1 (12 tiles, in tile order)

| Token (alt) | UI name | Parameters | Example | Notes | Conf |
|---|---|---|---|---|---|
| `unsharp2` (alt `unsharp`) | Sharpen | `amount [0..3]` d = 0.6 | `unsharp2=1,0.600000;` | radius fixed 1.5; `unsharp` is the old [0..1] form; slow, full-res | V |
| `sepia` | Sepia | — | `sepia=1;` | one-click | V |
| `bw` | B&W | — | `bw=1;` | luma `(77R + 151G + 28B) >> 8`; one-click | V |
| `warm` | Warmify | — | `warm=1;` | one-click | V |
| `PicnikGrain` (alt `grain`) | Film Grain | `grain [0..50]` d 10, `lighten 0/1` d 0 | `PicnikGrain=1,10.000000,0;` | `grain`/`grain2` are the old flag-only forms | S |
| `PicnikTint` (alt `tint`) | Tint | `fade [0..100]` d 0, `colour #` (d `#80cfff`) | `PicnikTint=1,0.000000,0080cfff;` | | V |
| `sat` | Saturation | `amount [-1..1]` d 0.1618 | `sat=1,0.161800;` | corpus range −0.708…+0.848 | V |
| `radblur` | Soft Focus | `x`, `y` (puck), `size [-1..1]`, `amount [-1..1]` | `radblur=1,0.500000,0.500000,0.239766,0.146199;` | radius = (size+1)·0.5·min(W,H) | V |
| `glow2` (alt `glow`) | Glow | `intensity [0..1]` d 0.65, `radius` d 3.0 (log) | `glow2=1,0.650000,3.000000;` | `glow` = old, same layout | V |
| `ansel` | Filtered B&W | `colour #` d `ffffffff` | `ansel=1,ffffffff;` | colour wheel filter; legacy `desat` renders identically | V |
| `radsat` | Focal B&W | `x`, `y` (puck), `size [-1..1]`, `sharpness [0..1]` | `radsat=1,0.421652,0.594697,0.333333,0.309942;` | | V |
| `dir_tint` (alt `radtint`) | Graduated Tint | `x`, `y`, `feather [0..1]` d 0.25, `shade [0..1]` d 0.25, `colour #` | `dir_tint=1,0.306743,0.401515,0.250000,0.250000,ff5bfff3;` | puck + rotate flag; `radtint` = Radial Tint: `x,y,feather[,colour]` | V |

### 4.5 Effects page 2

| Token (alt) | UI name | Parameters (stored order) | Example | Conf |
|---|---|---|---|---|
| `IR` | Infrared Film | `fade` | `IR=1,0.000000;` | S |
| `Lomo` | Lomo-ish | `blur [0..100]` d 50, `fade [0..100]` d 0 | `Lomo=1,50.000000,0.000000;` | V (6 uses) |
| `Holga` | Holga-ish | `blur [0..100]` d 70, `grain [0..100]` d 30, `fade` d 0 | `Holga=1,70.000000,30.000000,0.000000;` | V |
| `HDR` | HDR-ish | `radius [1.3..80]` d 20, `contrast [1..7]` d 3, `fade` d 0 | `HDR=1,20.000000,3.000000,0.000000;` | V |
| `Cinemascope` | Cinemascope | `letterbox` check box (declared default **on**; the sample stores `0` – polarity unchecked) | `Cinemascope=1,0;` | V; resizes image |
| `Orton` | Orton-ish | `bloom [0..50]` d 25, `brightness [0..100]` d 50, `fade` d 0 | `Orton=1,25.000000,50.000000,0.000000;` | S |
| `Sixties` | 1960's | `fade [0..100]` d 20, `colour #` d `ffffff`, `rounded` check box (declared default on; sample stores `0`) | `Sixties=1,20.000000,00ffffff,0;` | S; resizes |
| `Invert` | Invert Colors | — | `Invert=1;` | S |
| `HeatMap` (alt `NightVision`) | Heat Map (alt: Night Vision) | `hue [-180..180]` d 0, `fade` d 0. `NightVision`: `brightness [-50..50]`, `contrast [-50..50]`, `fade` | `HeatMap=1,0.000000,0.000000;` | V |
| `CrossProcess` | Cross Process | `fade` d 0 | `CrossProcess=1,0.000000;` | V |
| `QuantizePalette` | Posterize | `steps [2..30]` d 8, `smoothing [0..100]` d 80, `fade` d 0 | `QuantizePalette=1,8.000000,80.000000,0.000000;` | S |
| `TwoTone` | Duo-Tone | `brightness [-95..95]` d 0, `contrast [0..100]` d 20, `fade` d 0, `black #` d `004488`, `white #` d `ffff00` | `TwoTone=1,0.000000,20.000000,0.000000,00004488,00ffff00;` | S |

### 4.6 Effects page 3

| Token (alt) | UI name | Parameters (stored order) | Example | Conf |
|---|---|---|---|---|
| `Boost` | Boost | `impact [0..100]` d 50 | `Boost=1,50.000000;` | V (23 uses; never painted) |
| `Soften` | Soften | `softness [0..100]` d 50 (the id is `_sldrImpact`, the label is "Softness"), `fade` d 50 | `Soften=1,50.000000,50.000000;` | S; the effect applies to the whole image, no brush strokes are stored |
| `Vignette` (alt `Matte`) | Vignette | stored order **`blur [0..50]` d 35, `strength [1..2]` d 1.4, `fade [0..100]` d 0, `colour #` d `000000`** | `Vignette=1,35.000000,1.400000,0.000000,00000000;` | V (219 uses; corpus blur 4.4–50, strength 1.0–1.573, fade 0–80.7); `Matte` = same layout, defaults blur 40, strength 1.2, colour `ffffff` |
| `Pixelate` (alt `PicnikFocalPixelate`) | Pixelate | `impact [2..150]` d 20, `blendmode [0..9]` d 9 (Normal), `fade` d 0 | `Pixelate=1,20.000000,9.000000,0.000000;` | V (one real line `Pixelate=1,143.076019,9.000000,0.000000;`). Alt form, 8 fields: `PicnikFocalPixelate=1,x,y,impact,radius,hardness,fade,reverse` |
| `FocalZoom` | Focal Zoom | `x`, `y` (puck), `impact [1..100]` d 50, `radius [10..min(W,H)/2]` d mid-range, `hardness [0..100]` d 50, `fade` d 0 | `FocalZoom=1,0.500000,0.500000,50.000000,50.000000,50.000000,0.000000;` | S |
| `PencilSketch` | Pencil Sketch | `radius [1.3..5]` d 2, `contrast [0..200]` d 100, `fade` d 0 | `PencilSketch=1,2.000000,100.000000,0.000000;` | V |
| `Neon` | Neon | `fade` d 0, `colour #` d `ff0000` | `Neon=1,0.000000,00ff0000;` | S |
| `Comicize` | Comic Book | `blurxy [0..100]` d 20, `dotcontrast [0..100]` d 50, `dotfade [0..100]` d 50 | `Comicize=1,20.000000,50.000000,50.000000;` | S |
| `Border` (alt `RoundedEdges`) | Border | `outerthickness [0..100]` d 20, `innerthickness [0..100]` d 5, `cornerradius [0..min(W,H)/2]` d 0, `outer #` d `000000`, `inner #` d `ffffff`, `captionheight [0..H/6]` d 0 | `Border=1,20.000000,5.000000,0.000000,00000000,00ffffff,0.000000;` | S; resizes. `RoundedEdges`: `cornerradius` d min(W,H)/10, then `outer #` d `ffffff` |
| `DropShadow` | Drop Shadow | `distance [0..30]` d 4, `angle [0..360]` d 90, `blur [0..100]` d 10, `shadow #` d `000000`, `background #` d `ffffff`, `fade [0..100]` d 30 | `DropShadow=1,4.000000,90.000000,10.000000,00000000,00ffffff,30.000000;` | S; resizes |
| `MuseumMatte` | Museum Matte | `outerthickness [0..100]` d 25, `innerthickness [0..100]` d 40, `outer #` d `1a0e03`, `inner #` d `f0eae4` | `MuseumMatte=1,25.000000,40.000000,001a0e03,00f0eae4;` | S; resizes |
| `Polaroid` | Polaroid | `rotate [-10..10]` d 5, `colour #` d `e2e2e2` | `Polaroid=1,5.000000,00e2e2e2;` | S; resizes |

### 4.7 Legacy and hidden tokens (readable, rarely or never written)

Of these 21 only `radtint` (Shift on the Graduated Tint tile), `autobacklight` and
`rainbow` can still be reached from the 3.9 UI; the others are recognised **only
when a chain is loaded** – a parser must know them so that old files round-trip.

| Token | Parameters | Notes | Conf |
|---|---|---|---|
| `triple` | `brightness [-1..1]`, `contrast [-0.5..0.5]`, `fill [0..1]` | translated to `finetune` on load | S |
| `triple2` | `fill`, `black point [0..1]`, `white point [0..1]` d 1 | → `finetune2` | S |
| `triple3` | `fill`, `highlights`, `shadows` | → `finetune2` | S |
| `colorfix` | hidden white point, `colortemp [-0.5..0.5]` | → `finetune` | S |
| `whitept` | white point | | S |
| `colortemp` | `cool→warm [-0.5..0.5]` d 0.125, `white shift [0..1]` | | S |
| `shadow` | `radius` (log), `shadow %`, `highlight %` | | S |
| `blur` | `threshold [-0.5..0.5]` d 0.1 | not reachable from UI | S |
| `contrast` | `[-0.5..0.5]` d 0.1 | | S |
| `gamma` | `[-1..1]` d 0.1618 | | S |
| `backlight` | `amount [0..1]` d 0.25 | same handler as `fill` | S |
| `autocontrast` | — | | S |
| `dir_sat`, `dir_brite`, `dir_sharp` | `left-to-right [-1..1]`, `top-to-bottom [-1..1]` | no puck | S |
| `linblur` | `amount [0..10]` d 2.0, puck | | S |
| `debug` | `size [0..100]` | developer tool | S |
| `tint` | `preserve [-1..255]`, `colour #` d `ffffff` | colour wheel v0 (`Tint` Picnik-style is `PicnikTint`) | S |
| `desat` | `%c,%f,%f,%f` (default 0.333 each = R, G, B weights) | own filter class; renders like `ansel` with `round(r·255)<<16 \| round(g·255)<<8 \| round(b·255)`; 0 corpus uses | S |
| `radtint` | `x`, `y`, `feather [0..1]` d 0.25 [, colour] | Radial Tint | S |
| `grain`, `grain2` | — | flag-only film grain | V |
| `focalpixelate` | four sliders | dead in 3.9.141 | S |
| `ReanimatedEyeColor` | `blur [0..30]` d 6, `fade` d 20 + brush strokes | Ghoul Eye; strokes `,<alpha %f>:<spacing %g>:<rotation %g>:<brush-flag %d>[:<size>:<hardness>]:<x0>\|<y0>[\|…]` (5 or 7 parts only) | S |
| `LocalContrast` | `radius [1.3..40]`, `contrast [1..3]` d 1.5 | | S |

### 4.8 Frequency in the 859-file corpus (5,658 chains, 9,147 entries)

`enhance` 3,045 · `autolight` 2,612 · `fill` 1,089 · `crop64` 801 · `finetune2` 561 ·
`redeye` 228 · `Vignette` 219 · `warm` 118 · `sat` 110 · `tilt` 102 · `retouch` 82 ·
`autocolor` 54 · `unsharp2` 27 · `Boost` 22 · `radblur` 18 · `sepia` 14 · `bw` 10 ·
`dir_tint` 10 · `Lomo` 6 · `HDR` 4 · `glow2` 4 · `tint` 2 · `Holga` 2 · `Cinemascope`,
`CrossProcess`, `Sixties` 1 each. Everything else is documented from the
executable or `filterdesc.xml` only.

### 4.9 Video trim

`moviestart=<hex>;` and `movieend=<hex>;` – UI labels *Start Point* / *End Point*.
Format `%I64x` (unpadded hex); `0` = none; order in the chain is free. The 100 ns
`REFERENCE_TIME` unit is probable but unconfirmed. They are the only chain
entries that do not describe pixels. See [`../features/movie.md`](../features/movie.md).

### 4.10 Legacy ↔ current spellings

| Legacy / alternative | Current | What differs |
|---|---|---|
| `glow` | `glow2` | same layout (intensity, radius); one handler |
| `grain` | `grain2` | both flag-only; `PicnikGrain` (grain, lighten) is the Effects-page-1 tile |
| `unsharp` | `unsharp2` | amount range [0..1] vs [0..3]; one handler |
| `tint` | `PicnikTint` | `tint=1,preserve,#colour` (colour wheel v0) vs `PicnikTint=1,fade,#colour` |
| `radtint` | `dir_tint` | radial vs graduated; alt id on Shift |
| `desat` | `ansel` | three channel weights vs one colour |
| `finetune` | `finetune2` | different algorithm; `triple*`, `colorfix` are rewritten to these on load |
| `backlight` | `fill` | same handler; `autobacklight` = fixed 0.25 |
| `crop` | `crop64` | five-int pixel rect vs `rect64` |
| `focalpixelate` | `PicnikFocalPixelate` | the old form no longer works |
| `Matte` | `Vignette` | same operation with a white colour |
| `RoundedEdges` | `Border` | alt id (Shift) |
| `NightVision` | `HeatMap` | alt id (Shift) |

## 5. Worked parses

### 5.1 The examples in `ini/format.md`

| Entry as printed | Parse | Reading |
|---|---|---|
| `autocolor=1` | `autocolor`, flag 1 | Auto Color |
| `autolight=1` | `autolight`, flag 1 | Auto Contrast |
| `enhance=1` | `enhance`, flag 1 | I'm Feeling Lucky |
| `crop64=1,10000000f1ddff49` | `crop64`, flag 1, rect `10000000f1ddff49` → words `0x1000 0x0000 0xf1dd 0xff49` | left 0.062501, top 0, right 0.944793, bottom 0.997223 |
| `finetune2=1,0.333333,0.176842,0.193684,00000000,0.000000` | flag 1; fill 0.333333, highlights 0.176842, shadows 0.193684, neutral colour `00000000` (none), colour temperature 0.0 | Tuning tab |

The seed notes print these without the trailing `;` and call `enhance` a
"sharpness/saturation" step and `redo=` a "step rebuild" list. The written form
has `;` and `enhance` is "I'm Feeling Lucky" (auto contrast + colour); `redo`
holds undone steps.

### 5.2 `ini/sample.ini` (ten real chains)

| Photo | `filters=` | Decoded |
|---|---|---|
| IMG_1281 | `crop64=1,6fc70000efa0ffff;autolight=1;` | crop (0.4366, 0, 0.9360, 1) then Auto Contrast; `crop=` repeats the rect |
| IMG_1286 | `crop64=1,6c4b0000ec38ffff;` | crop only |
| IMG_1282 | `crop64=1,7b8e0000fba0ffff;enhance=1;HeatMap=1,0.000000,0.000000;` | crop, I'm Feeling Lucky, Heat Map (hue 0, fade 0) |
| IMG_1283 | `crop64=1,7fed0000ffffffff;tilt=1,-1.000000,0.000000;PencilSketch=1,2.000000,100.000000,0.000000;Vignette=1,35.000000,1.400000,0.000000,00000000;` | right half of the picture (0.4997…1.0); Straighten −1.0 → θ = −0.2 rad (−11.46°, clockwise); Pencil Sketch radius 2, contrast 100, fade 0; Vignette blur 35, strength 1.4, fade 0, colour black |
| IMG_1284 | `crop64=1,304c501ccc84ffff;autocolor=1;` | crop then Auto Color |
| IMG_1285 | `retouch=1;` | Retouch happened; no region data |
| IMG_1280 | `fill=1,0.355140;` | Fill Light 0.355140 |
| IMG_1277 | `finetune2=1,0.444444,0.000000,0.000000,00000000,0.000000;` | Tuning: fill 0.444444, others 0 |
| IMG_1278 | `sepia=1;` | Sepia |
| IMG_1279 | `PicnikTint=1,0.000000,0080cfff;` | Tint, fade 0, colour `#80cfff` |

Each of those photos with a `crop64` also has `crop=rect64(<same hex>)`.

### 5.3 `fbuchinger.ini` and the `metaSave` sample

| Source line | Decoded |
|---|---|
| `filters=enhance=1;crop64=1,45930000ba03defe;` | Lucky, then crop (0.2718, 0, 0.7266, 0.8711) |
| `filters=crop64=1,105034a0ffffd6d2;finetune2=1,0.333333,0.176842,0.193684,00000000,0.000000;` | crop then Tuning |
| `tilt=1,0.280632,0.000000;` | θ = 0.0561 rad (3.2°), counter-clockwise |
| `unsharp2=1,0.600000;` `sat=1,0.161800;` | Sharpen 0.6 (default); Saturation 0.1618 (default) |
| `radblur=1,0.500000,0.500000,0.239766,0.146199;` | Soft Focus at the centre, size 0.2398, amount 0.1462 |
| `glow2=1,0.650000,3.000000;` | Glow, defaults |
| `ansel=1,ffffffff;` | Filtered B&W, white filter |
| `radsat=1,0.421652,0.594697,0.333333,0.309942;` | Focal B&W |
| `dir_tint=1,0.306743,0.401515,0.250000,0.250000,ff5bfff3;` | Graduated Tint, colour `ff5bfff3` |
| `finetune2=1,0.000000,0.000000,0.000000,fff7f5f3,0.000000;` | neutral colour with alpha `ff` |
| `tint=1,79.842102,ffff` (FBU table) | **hand-written**: Picasa writes 8-digit colours; an old-style `tint` (preserve 79.84) |
| `redo=unsharp=1,0.748538;` | undone legacy Sharpen (old [0..1] amount) |
| `autolight=1;autocolor=1;crop64=1,8c20842f6d7fed1;enhance=1;fill=1,0.289720;` (metaSave) | 15-digit rect → left-pad to `08c20842f6d7fed1`; order is free |
| `redeye=1;` (metaSave) | bare flag |

The FBU table also labels `warm=1` as `bw=1` by a copy error; and
claims its legend "! = float between 0 and 1" for parameters such as `radblur`
size that really span −1…1.

### 5.4 Parse trace for a malformed chain

`filters=sepia=1;Tint=1,79.8,ffff;bw=1;crop64=1,0000000080008000;`

1. `sepia=1` → known, flag-only → runs.
2. `Tint=1,…` → not found (case-sensitive; the token is `tint`/`PicnikTint`) → dropped.
3. the walk **aborts**; `bw` and `crop64` are never reached.

A tolerant tool shows the first entry, flags the second as invalid and **keeps
the raw tail** so that nothing is lost.

## 6. Open questions

1. Is `crop64` in the chain or the `crop=` key what the viewer/renderer uses
   (one export measurement says the key)?
2. Does Picasa collapse repeated one-click entries when rewriting the chain?
3. Which user action leaves a `redo=` line on disk (Undo then leaving the
   photo is the likely cause, but it is not observed), and when is it discarded?
4. Reader behaviour for a last entry without `;`, and for `name=0;`.
5. Unit of `moviestart`/`movieend`.
6. Polarity of the stored value for check boxes (`Cinemascope`, `Sixties`
   "Rounded", `PicnikGrain` "Lighten").
7. Per-token tile order and exact names on pages 2–3 for builds other than
   3.9.141.259.
