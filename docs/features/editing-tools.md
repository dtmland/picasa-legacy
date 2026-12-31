# Editing tools (the Edit view)

This page describes the **photo editor** of Picasa 3 – the "Edit view" that opens
when you open a picture from the library – and every tool in it: Basic Fixes,
Tuning, rotate/flip, the undo/redo model, the histogram, zoom and the 2-up
(before/after) mode. The *Effects* tabs have their own catalogue in
[`effects.md`](effects.md). The exact pixel geometry of the panel lives in
[`../gui/editor-layout.md`](../gui/editor-layout.md); this page repeats only the
numbers that are needed to understand behaviour.

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY], [WEB]
```

Confidence tags follow [`../00-conventions-and-sources.md`](../00-conventions-and-sources.md)
(`V` / `S` / `I` / `?`). Unless a row says otherwise the source is
`PPY:ui-audit-editor.md` or the page named in the section. All UI strings are the
original English ones; where a source only shows a Hungarian label the English
wording is marked `I`. This is reverse-engineered documentation, not an official
specification.

## 1. The big picture

* The editor is **non-destructive**. Most tools do not touch the file; they append
  an element to the per-picture **filter chain** (`filters=` in `.picasa.ini`) and
  the editor re-renders the chain on top of the untouched original. The tokens and
  their parameters are catalogued in
  [`../storage/filters-reference.md`](../storage/filters-reference.md); the file and
  the save/revert life-cycle are in
  [`../storage/non-destructive-editing.md`](../storage/non-destructive-editing.md).
* Exceptions, see §6.3 and §6.5: **Redeye** and **Retouch** leave only a marker
  (`redeye=1;` / `retouch=1;`) in the chain while the corrected pixels are written
  into the image file. **Rotate** and **flip** are separate keys (`rotate=`,
  `flipped=`), and the **Text** overlay is stored in `text=` / `textactive=`.
* The left panel has **five icon tabs**. Tab 1 is *Basic Fixes*, tab 2 is
  *Tuning*, tabs 3–5 are three pages of *Effects* (12 tiles each). A sixth
  "movie" tab exists for videos and replaces the whole tab bar (§12).
* Tools come in three behaviours:

| Kind | Examples | What happens |
|---|---|---|
| **One-click** | I'm Feeling Lucky, Auto Contrast, Auto Color, Sepia, B&W, Warmify | The filter is appended immediately; there is no panel. |
| **Slider / live** | Fill Light, Tuning sliders | The preview follows the slider while you drag. |
| **Modal tool** | Crop, Straighten, Redeye, Retouch, Text, every effect with parameters | A tool panel (or an overlay) replaces the tab content; changes are committed with **Apply** and thrown away with **Cancel**. |

Tool → token map (details in the sections below):

| UI | Where | Writes | Kind | Section |
|---|---|---|---|---|
| Crop | Basic Fixes, row 1 | `crop64=1,<rect64>;` and the `crop=rect64(…)` key | modal | §6.1 |
| Straighten | Basic Fixes, row 1 | `tilt=1,p,…;` | modal (overlay) | §6.2 |
| Redeye | Basic Fixes, row 1 | `redeye=1;` | modal, pixels baked | §6.3 |
| I'm Feeling Lucky | Basic Fixes, row 2 | `enhance=1;` | one-click | §6.4 |
| Auto Contrast | Basic Fixes, row 2 | `autolight=1;` | one-click | §6.4 |
| Auto Color | Basic Fixes, row 2 | `autocolor=1;` | one-click | §6.4 |
| Retouch | Basic Fixes, row 3 | `retouch=1;` | modal, pixels baked | §6.5 |
| Text | Basic Fixes, row 3 | `text=` + `textactive=` keys | modal | §6.6 |
| Fill Light | Basic Fixes, slider row | `fill=1,<0..1>;` | slider | §6.7 |
| Tuning | tab 2 | `finetune2=1,p1..p5;` | sliders | §7 |
| Rotate left/right | bottom toolbar, Picture menu | `rotate=rotate(N)` key | one-click | §8 |
| Flip H/V | keyboard shortcuts (menu command not found) | `flipped=flipped(N)` key | one-click `?` | §8 |
| Effects | tabs 3–5 | see [`effects.md`](effects.md) | one-click / modal | – |

## 2. Entering and leaving the editor

| Action | Behaviour | Conf |
|---|---|---|
| Open a picture from the library | Double-click, `Enter`, `Ctrl+3` (*Edit View*) or the *Picture ▸ View and Edit* menu command. The library is replaced by the editor. | S |
| **Back to Library** | Button in the top bar of the editor (122×22 px, tooltip "Return to organized thumbnails"). Also `Esc` when no tool is open (command `OneUp::ID_VIEWALBUM`). It does **not** ask for confirmation. | V |
| Page to the previous/next picture | Round `prev`/`next` buttons (29×30, auto-repeat), the filmstrip, or the left/right arrow keys. | S |
| Open the file in an external editor | `Ctrl+Shift+O` (`OneUp::ID_FILE_OPENINANEDITOR`). This is not the Edit view; it launches the configured external editor. | S |

Leaving or switching while a tool is open (crop, redeye, retouch, text, tuning,
Creative Kit) goes through the **tool-closing gate**: before the focus changes,
before paging, before entering 2-up and before the program closes, an open tool is
closed with the dialog

* message: "Apply changes to the current image?"
* buttons: **Apply Changes**, **Discard Changes** and (only where cancelling is
  possible) **Cancel**
* check box: "Don't ask me again, always apply changes." – stored in the
  registry value `Preferences/DoNotAskOnEndEditModality` (write-once; no UI to
  undo it).

Choosing *Cancel* while paging keeps you on the current picture. *Back to Library*
bypasses the gate. [S – PPY:ui-audit-editor.md]

### 2.1 Top bar

A 520×37 control strip (`oneup_controls`) at the top of the image area:

| Control | Notes |
|---|---|
| Back to Library | see above |
| Upload buttons | `quickupload` (tooltip "Upload to your Web Albums Drop Box") and `uploadchanges` ("Update online copy with this version") are hidden unless the picture is linked to a web album. |
| Play | 94×22, probably starts the slideshow `I` ([`viewer-and-slideshow.md`](viewer-and-slideshow.md)). |
| Filmstrip | exactly 7 slots (28×28, pitch 31), the current picture is always in the centre slot; selection frame `#009EFF` / `#D4D4D4`. Switching picture goes through the gate above. |
| 2-up group | three toggles, see §11. |
| `editcollage` / `editslideshow` | "Edit collage" / "Edit movie presentation": hidden, shown only when the picture is the output of a collage or movie project. |
| `weblink` | "Go to the web site associated with this photo"; hidden by default. |

The editor has **no application toolbar**. [S – PPY:szerkeszto-felso-sav.md]

## 3. The panel and its tabs

The panel is **280 px** wide; the picture area starts at x = 280. The tab bar is
276×25 px at panel x 3…279 with five tabs 55/55/56/55/55 px wide. Tabs show
**icons only** (no text). [V – resource layout + screenshot]

| Tab | Icon | Content | Tooltip / name |
|---|---|---|---|
| 1 | wrench | **Basic Fixes** – 8 tiles + Fill Light slider | "Basic Fixes" (official help) |
| 2 | sun, left half filled | **Tuning** – 4 sliders, neutral picker | "Tuning" (official help) |
| 3 | brush | Effects page 1 (12 tiles) | "useful photo-editing options" `I` (translated from a Hungarian label) |
| 4 | brush over a green swatch | Effects page 2 (12 tiles) | "more useful photo-editing options" `I` |
| 5 | brush over a blue swatch | Effects page 3 (12 tiles) | "still more useful photo-editing options" `I` |

The official help calls the groups **Basic fixes**, **Tuning** and **Effects**
(<https://support.google.com/picasa/answer/156342>, read via a search snippet only;
the page itself could not be fetched). The English tab tooltips for tabs 3–5 were
not found in any source: `?`.

Below every tab sits the **history row**: `filter_undo` (x 7…139) and `filter_redo`
(x 144…276), each 132×28 px with a 5 px gap, the labels are two lines –
"Undo: *name of the last step*" / "Redo: *name of the next step*" (§9). A third
hidden member of the same container, `writetodisk`, exists in the resource tree; its
visible behaviour is not documented (`?`).

While a parametric tool or effect panel is open:

* all tab clicks are ignored; the content of tab 1 stays visible but **blurred and
  disabled** behind the panel and clicking its tiles does nothing;
* the Undo/Redo row is disabled (also blurred);
* `Esc` acts as **Cancel**.

Straighten differs only in appearance: its left panel is greyed rather than
blurred because the tool lives in an overlay on the image (§6.2). [S]

## 4. Common controls

### 4.1 Sliders

| Family | Where | Overall | Track | Thumb |
|---|---|---|---|---|
| `editslider` | Tuning and parametric effect panels | 191×27 (x 30…221) | 171×27 | 16×26 |
| `scaleslider` | Fill Light, Retouch brush size, Text outline/transparency | 127×27 | 121×9 | 16×22 |
| `toolslider` | Straighten overlay | 267×28 | 253×28 | 16×24 |
| `timeslider` | movie bar | 97×13 | – | 10×13 |

Sliders show **no numeric read-out**; the caption is centred above the track. When an effect tab (3–5) is visible, the keys `+`, `=`, `-` and `_` step the
focused slider. [S – PPY:picasa-gyorsbillentyuk.md]

### 4.2 Buttons and colours

Apply is a green tick (`#4A904E`), Cancel a dark-red cross (`#A14B52`); their
tooltips are "Apply Changes" and "Cancel Changes". The shared control set of the "well" is four sliders, two
checkboxes (14×14), two colour wheels (62×50) with a `slidercircle`, a dropper
toggle (29×24), an eraser button (26×24) and Apply/Cancel. The same well is used by
the Tuning tab and by every effect panel (so no effect needs more than four sliders,
two colours and two check boxes). [S]

## 5. The Basic Fixes tab

Eight tiles, each icon 44×30 px, labels below. Final order (resource pack plus
screenshots):

| | Column 1 (x 37) | Column 2 (x 118) | Column 3 (x 198) |
|---|---|---|---|
| Row 1 (y 91) | **Crop** | **Straighten** | **Redeye** |
| Row 2 (y 155) | **I'm Feeling Lucky** | **Auto Contrast** | **Auto Color** |
| Row 3 (y 223) | **Retouch** | **Text** | *(empty – hidden Creative Kit tile)* |
| Row 4 | **Fill Light** icon (x 37) with caption and slider (x 101…228) | | |

* The slot of the **Creative Kit** tile (`picnik`) is hidden: the online editor
  Picnik was discontinued in 2012. The resources and strings (`Edit in Creative
  Kit`, "by Creative Kit") survive; a `picnik=1;` chain element is a silent marker
  without a pixel handler. [S]
* A **Show text** check box (14×14 at (148, 198), tooltip "Show or hide text on
  photo") appears only when the picture has a text overlay. There is no
  preference for it; it is a session view toggle (the menu has two separate
  commands, show text / hide text). How it relates to the `textactive=` key is
  unknown: `?`.
* The tab-1 panel is 273×277 px at (3, 79).

Tiles use the `af` family (44×30 icon, same image in every state); tile and button
state colours are listed in [`../gui/editor-layout.md`](../gui/editor-layout.md).

## 6. Basic Fixes tools

### 6.1 Crop

Panel `crop_well` (276×312 px), icon 44×30, title **Crop**. Introductory text in the
original (wording not verified, paraphrased): choose a size below, then drag on the
picture to select the area to keep. [I]

**Controls**

| Control | Behaviour |
|---|---|
| Aspect drop-down (`crop_aspect_menu`, 249×21) | Sets the aspect ratio of the crop rectangle (list below). A small bin icon (14×14, x 261) deletes the selected **custom** ratio and is disabled for built-in entries. |
| Three suggestion thumbnails (`cropsug1…3`, 80×50, preview area 77×47) | Previews of three automatically computed crops for the chosen ratio; a click applies that suggestion (indices 1…3). They have **no caption** in the original. Strategies named in the binary: close crop to faces, compose around faces, crop by horizon line, by red/green, by variance, crop border, fake crop. |
| **Rotate** (`croprotatecrop`, 98×28) | Switches the orientation of the crop rectangle (portrait ↔ landscape). |
| **Preview** (`croppreview`, 98×28) | While held, shows the result of the crop. |
| **Reset** (`cropdiscard`, 98×28) | Tooltip "Discards any applied cropping" – drops the crop that was already applied to the picture `I`. |
| **Apply** / **Cancel** (98×28) | Tooltip of Apply: "Apply Crop edits". |

There is **no rule-of-thirds grid** in the original panel. [S]

**Aspect list.** The binary builds the drop-down in this order (a real screenshot
agrees with it for the entries that were visible):

| # | Entry | Notes |
|---|---|---|
| 1 | **Manual** | The row shows the current pixel size of the selection, e.g. "Manual: 504 x 622". |
| 2 | **Current Ratio** / `CurrentDisplay` | "Current Ratio: 928×1232" is the picture's own ratio (screenshot). The binary has two dynamic keys, `CurrentRatio` (the picture) and `CurrentDisplay` (the screen; built only when a valid screen rectangle exists); which of them a user sees, or whether both, is `?`. |
| 3 | print sizes | *Metric branch*: `5x8`, `9x13` (Small print), `10x15` (Large print), `13x18`, `20x25`, `A4` (Full page). *Imperial branch*: `4x6`, `5x7`, `8.5x11` (Letter), `8x10`. A regional/unit switch chooses exactly one branch. |
| 4 | `A4 paper` pair | Only when both switches are false (297×210 mm hard-coded); this is the collage "Page Format" case, which has neither *Manual* nor print sizes. |
| 5 | **Square** (CD cover), **4:3** (Normal screen), **16:10** (Widescreen screen), **16:9** (HDTV), **5:3** (Widescreen photo frame) | The words in brackets are dimmed sub-captions shown at the right edge of the row. |
| 6 | **Custom Aspect Ratios** (bold header), then the user's entries, then **Add Custom Aspect Ratio…** | |

A real metric-locale screenshot shows 13 rows before the custom section: Manual,
Current Ratio, `5x8`, `9x13`, `10x15`, `13x18`, `20x25`, `A4`, Square, 4:3, 16:10,
16:9, 5:3. The binary knows 19 keys (Manual, CurrentRatio, CurrentDisplay, 4x4,
Desktop4x3, 4x6, 5x7, 8x10, 8.5x11, 5x3, 9x13, 10x15, 13x18, 20x25, 5x8, 16x10,
HDTV16x9, Square, FullPage), so the metric/imperial branch is what reconciles the
two numbers. `4x4` appears only as a key name. [S/? – PPY:vagas-eszkoz-allapot.md,
ui-audit-editor.md]

**Custom aspect dialog**: two number fields "`<w>` x `<h>`", a **Name** field, a
static example line "Example: 4 x 6   Small print", **OK** (disabled while empty) and
**Cancel**. The list shows a custom entry as "`<w>` x `<h>`   `<name>`". The last
chosen ratio is remembered across sessions (as a preference in the original; the
registry value name is not known: `?`).

**Applying a crop**

* The result is a chain element `crop64=1,<rect64 hex>;`. The key `crop=rect64(…)` is
  mirrored from the last `crop64`. `rect64` packs left, top, right, bottom as four
  16-bit numbers with divisor 65535 (see
  [`../storage/data-encodings.md`](../storage/data-encodings.md)).
* If the **last element of the chain is already a `crop64`**, Apply updates it in
  place; otherwise a new `crop64` is appended and the redo list is cleared. Two
  consecutive crops therefore form **one** history record – one *Undo* reverts both.
* Straighten followed by Crop produces a warning (`IDS_WARN_CROP_ACCURACY`): crop
  accuracy is reduced after straightening.

Example chain: `filters=enhance=1;crop64=1,45930000ba03defe;finetune2=1,0.333333,0.176842,0.193684,00000000,0.000000;`
[V – real data, PPY:picasa-ini-format.md]

### 6.2 Straighten

`horizonadjust` tile, filter `tilt` (mode "tool", flag `<zoom forcefit="1"/>`).
Opening it does **not** show a left-panel tool page. Instead an overlay
`tool_container` floats centred on the picture, 10 px above its bottom edge:

* a `toolslider` (267×28);
* **APPLY** and **CANCEL** buttons (82×28).

**Slider and maths**

| Item | Value | Conf |
|---|---|---|
| Ini form | `tilt=1,p,s;` – `p` is the slider position, a signed float in **[−1, 1]**, default 0; real data has negative values (`tilt=1,-0.114659,…`) | V |
| Angle | θ = p · 0.2 rad = p · 11.459°, so the slider covers about ±11.5° | V (measured at four positions) |
| Direction | positive p turns the picture content **counter-clockwise** | S |
| Auto-scale | the picture is enlarged so that the rotated frame stays filled: for a landscape picture s = cos θ + (W/H) · sin θ (e.g. 1.0702 at p = 0.2) | V |
| Output size | unchanged (W × H) | V |
| Second ini field | reserved (a disabled legacy slider); the native renderer ignores it | V |
| Resampling | pixel-centre rotation with fixed-point bilinear interpolation | V |

**Straighten grid.** While the tool is open a grid is overlaid on the image *area*:
a 44×44 px tiled bitmap with 1-px dashed lines (3 px on / 2 px off) in mid-grey
(value 128, alpha 128) with a 1-px black shadow (alpha 77) offset by one pixel, so
that it is visible on any image. The cell size is
44 screen pixels and the pattern is anchored at the centre of the **image area**
(not of the photo). The grid stays still while the picture rotates. It is shown
only for this tool and disappears on Apply, Cancel or paging. [V – measured on
screenshots, plus resource data]

**Warnings**: cropping after straightening (`IDS_WARN_CROP_ACCURACY`) and using
red-eye after straightening (`IDS_WARN_REDEYE_ACCURACY`, advice: undo the
straightening, do the red-eye repair, then straighten again). [S]

### 6.3 Redeye

Panel `redeye_well` (276×288 px), title **Redeye Repair**.

**Behaviour**

1. When the tool opens it runs an **automatic detection** on the whole picture `I`.
   Detected eyes get **square outlines**. A message area explains the state (three
   variants: *automatically fixed*; *nothing found – hold the mouse button and drag
   to mark the eyes*; *after Reset – use "Automatic" to re-apply*).
2. You can drag a rectangle around an eye to fix it manually.
3. Clicking **inside an outline** undoes that single correction (session only).

**Buttons** (98×28 px)

| Button | Tooltip | Behaviour |
|---|---|---|
| **Auto** | "Reapply auto redeye corrections" | Disabled after the automatic pass has run once; enabled again by Reset. |
| **Preview** | "Preview changes without square outlines" | Hides the outlines to judge the result. |
| **Reset** | "Undo Red-Eye changes" | Discards the corrections made in this session. |
| **Apply** | "Apply effect and exit Red-Eye repair" | |
| **Cancel** | "Exit Red-Eye repair without applying effect" | |

**Stored result.** Only the bare marker `redeye=1;` is written; in real data it never
has parameters (228 occurrences in 859 sample `.picasa.ini` files, 488 chains in the
13,046-picture database). The coordinates are stored neither in the ini nor in the
database. The corrected pixels are **baked into the saved image**; the untouched
original lives in `.picasaoriginals/`. Consequences observed in real data: the fix
cannot be re-applied from the chain, and an export does not re-run it. Whether the
pixels are written at Apply or at Save time is `?` (the strings mention a refusal on
read-only volumes, which hints at Apply time).

Messages: a confirmation that red-eye corrections cannot be restored by applying
again when you undo the step (`IDS_CONFIRM_UNDO_REDEYE`), the same after *Undo All
Edits* (`IDS_CONFIRM_REVERT_REDEYE`), a refusal on read-only drives
(`IDS_UNABLETOREDEYEREADVOLUME`) and the straighten-accuracy warning of §6.2.

**Measured pixel operation** (113 pictures had both a red-eye edit and a kept
original; three of them were compared in detail): spots are 8–16 px wide on 1280×960
pictures and sit in pairs 40–55 px apart. A pixel is selected when
R / max(G, B) exceeds about 1.67 (94.4 % agreement); the replacement makes
R′ = G′ = B′ ≈ min(G, B). [V for the numbers, `?` for the exact rule]

### 6.4 I'm Feeling Lucky, Auto Contrast, Auto Color

Three **one-click** tiles in row 2. Pressing a tile appends one token to the chain
immediately; *Undo* removes it again.

| Tile | Token | What it does | Conf |
|---|---|---|---|
| **I'm Feeling Lucky** | `enhance=1;` | Per-channel auto-levels with a little extra mid-tone lift. Hidden preference `CarefulEnhance` (default −1) selects an upper ceiling of 252 or 255. Also reachable with `Ctrl+Shift+E` according to the keymap (not confirmed as live). | S/V |
| **Auto Contrast** | `autolight=1;` | One common curve for all three channels: clip about 0.5 % at both ends of the histogram and stretch linearly. The colour balance is unchanged; nothing happens if the range is already full. (`autocontrast=1;` is a second registry id with per-channel stretch and no UI tile.) | V |
| **Auto Color** | `autocolor=1;` | A damped neutral white-balance: a 3×3 colour matrix estimated from a 64×64 chroma histogram, luminance preserving, a no-op on a neutral ramp. Only partial correction. | V (partial) |

The levels analysis looks at rows between 5 % and 95 % of the height (with a
horizontally shifted window); the clip count is `w·h/200` per channel. The official help summarises the
tools as "Auto contrast: Sets brightness and contrast to optimal levels", "Auto
color: Removes color cast and restores balance", "I'm feeling lucky: Adjusts the
photo's color and contrast". [WEB – https://support.google.com/picasa/answer/156342, search snippet]

In real data `enhance` (7,528 chains) and `autolight` (4,707) are the two most
frequent tokens of a 13,046-picture database. [S – PPY:picasa-ini-format.md]

### 6.5 Retouch

Panel `retouch_well` (276×288 px): a title label (256×16), a help text (258×96), a
**Brush size** slider (`scaleslider`, 127×27), **Reset** (118×28), **Undo** and
**Redo** (118×28), **Apply** and **Cancel** (118×29) and an eraser toggle. The
retouch is painted on the picture with the brush; the sources do not describe the
healing algorithm or the brush-size range: `?`.

Like red-eye, Retouch writes only a bare marker `retouch=1;` (82 occurrences in the
sample ini files, never with parameters) and bakes the result into the image file;
the original is kept in `.picasaoriginals/`, so *Undo All Edits* cannot replay it.
[V for the marker, S for the rest]

### 6.6 Text

Panel `edittextpanel` (276×321 px), header **Edit Text** (18 pt).

| Control | Details |
|---|---|
| Font drop-down | 202×21 |
| Size | 48×21 field, default 12 |
| Style | **Bold**, *Italic*, Underline toggles, 27×27 each; Bold lights up when the weight is 700 |
| Alignment | left / centre / right, 27×27 each (internal values 0 / 1 / 2) |
| Text colour, Background (outline) colour | colour circles 19×19, plus `no_fill` and `no_outline` buttons |
| Outline weight | `scaleslider` 127×27, default 0.5; 0 = no outline |
| Transparency | `scaleslider` (`textopacityslider`); default 1.0, clamped to at least 0.1 |
| **Use Caption** | takes the picture caption as text `I` |
| **Clear All** | 98×29, removes the text `I` |
| **Apply** / **Cancel** | |

The geometry stored per text block (position, size, rotation) shows that a block can
be moved, scaled and rotated on the picture; the sources do not describe the mouse
handles `?`.

**Storage.** Text is **not** a `filters=` element. It lives in two keys of the
picture section: `text=` and `textactive=`. A `text=` line is length-prefixed:
`text=<blocks>;<block length>;<text length>;<text>;<font>;<x,y,size,rotation>;<style>;;…`
with seven fields per block and two closing semicolons. The text length is the UTF-8
byte length of the **decoded** text (line breaks are stored as `&#010;`, which itself
ends in a semicolon, so a naive split on `;` breaks). Geometry: `x`, `y` are
normalised 0…1, `size` is relative to the shorter side, the rotation is in
**radians**. The style field is `v1,%u,%u,%f,%f,%f,%f,%u,%u,%u`, i.e. in order: fill
colour and outline colour as decimal `0xAARRGGBB`; `128.0`; `1.0`; outline weight;
opacity; font weight (700 = bold, 400 = normal); an alignment/mode word (bits 8–15 =
alignment 0 left / 1 centre / 2 right, bits 0–7 = 0 fill only, 1 no fill,
2 fill + outline); and a flag word whose default is `0xC000` (bit 0 underline,
bit 3 italic). The full format, including the
`block length` formula, belongs in
[`../storage/picasa-ini.md`](../storage/picasa-ini.md).
[V – 3 real blocks decoded; the style words S/V from the binary]

The overlay is shown or hidden with the *Show text* check box of §5.

### 6.7 Fill Light (slider on the Basic Fixes tab)

A slider `scaleslider` (127×27) with an `af` icon (44×30) and a caption (141×14) above
the track. Range 0…1, default 0 (no change). Writes `fill=1,<value>;` (e.g.
`fill=1,0.308411`); 2,888 corpus chains contain it. The Tuning tab has its own
*Fill Light* slider that is part of `finetune2` (§7).

**Algorithm** (shared worker for `fill`, `autobacklight`, `finetune*`): with
fill f ∈ [0, 1], g = 1 / ((1 − f)·0.7 + 0.3) and a lookup table
LUT[x] = 255 · (x·g/255)^(1 / (g·0.7 + 0.3)); per pixel the luma is
(B + 2G + R) >> 2, the weight w = 0xFF00 − luma·256 and the result
`out = c + ((LUT[c] − c)·w >> 16)`. Dark pixels receive the full lift, bright ones
none. Sample results for an input of 32 / 128 / 224: f = 0.25 → 45.7 / 145.6 / 228.6,
f = 0.5 → 69.7 / 168.6 / 234.6, f = 1 → 162.7 / 218 / 243. [V – measured against
real exports]

The official help: "Fill Light: adds light to the foreground of photos".

## 7. The Tuning tab

The tab shows the shared control well (266×276, 17 children). The visible controls
are four `editslider`s (191×27, pitch about 53 px, caption centred above the track),
the neutral-colour picker and two "magic" buttons.

| Control | Meaning | Range / default | Writes |
|---|---|---|---|
| **Fill Light** | same algorithm as §6.7 | 0…1, 0 | `finetune2` p1 |
| **Highlights** | pulls the white point down: levels with white = max(1 − h, 0.001) | 0…1, 0 (the older `finetune`/`triple3` stored 0…0.48) | p2 |
| **Shadows** | pushes the black point up: levels with black = s, gamma 1 | 0…1, 0 (older: 0…0.48) | p3 |
| **Color Temperature** | cool ↔ warm shift; the `finetune2` value is signed | −1…+1, 0 (the older `finetune` stored −0.5…0.5) | p5 |
| **Neutral color picker** (dropper toggle, 29×24) | click a neutral (grey) spot in the picture `I`; the picked colour is stored as an `AARRGGBB` hex colour and feeds the white-balance matrix | colour, `00000000` = none | p4 |
| `magic_lighting`, `magic_color` (26×24) | two "magic" buttons that correspond to the Auto Contrast and Auto Color computations `I` | – | – |
| eraser (26×24) | exists in the shared well; its role in Tuning is unknown `?` | – | – |

Ini form: `finetune2=1,fill,highlights,shadows,neutralcolor,temperature;`, e.g.
`finetune2=1,0.333333,0.176842,0.193684,00000000,0.000000;` (812 chains in the
database; the older `finetune=1,…` has 482). The colour is written with eight hex
digits; negative temperatures such as `-0.578947` occur. [V – decoded against real chains]

**Behaviour of the sliders**

* Highlights and Shadows are a "levels" step: black point = Shadows, white point =
  max(1 − Highlights, 0.001), gamma 1. With Highlights = 1 the whole ramp clips to
  white, with Shadows = 1 to black.
* Colour Temperature is asymmetric: the full cool setting (−1) changes
  ΔB +91 / ΔR −50, the full warm setting (+1) only ΔB −20 / ΔR +8 (measured).
* The neutral picker uses the same 3×3 matrix mechanism as Auto Color.
* While a slider is dragged the thumbnail grid of the effect tabs is **not**
  rebuilt (they are refreshed only when a tab is built or the Shift key changes).
* Whether the shared Apply/Cancel pair is visible on the Tuning tab is not shown by
  the sources; the sliders are treated as live edits `?`.

## 8. Rotate and flip

* **Rotate**: two buttons on the bottom toolbar (order: star, rotate left, rotate
  right, then the zoom controls), the Picture menu and `Ctrl+R` (clockwise, +90°) /
  `Ctrl+Shift+R` (counter-clockwise, 270°). The result is stored in the picture
  section as `rotate=rotate(N)` with N ∈ {0…3} quarter turns; there are no free
  angles (free rotation is the Straighten tool). A zero rotation is still written:
  the sample files hold `rotate(0)` ×1,735, `rotate(1)` ×451, `rotate(3)` ×213 and
  `rotate(2)` ×27. Rotation runs as a background job; the guards are the strings
  `IDS_MUST_SELECT_TO_ROT` (nothing selected) and `IDS_ROT_TYPEFAILED` (file type
  cannot be rotated). [V – PPY:picasa-ini-format.md, picasa-menu-parancsok-viselkedes.md]
* **Flip**: the official help lists `Ctrl+Shift+H` (horizontal) and `Ctrl+Shift+V`
  (vertical), and the 3.9 key map has two slots for them, but the authors of
  the PPY audit found **no menu command** for flipping in 3.9. The stored key is
  `flipped=flipped(N)` where N is a bitmask: bit 0 (value 1) = horizontal flip, bit 1
  (value 2) = vertical, 3 = both; a zero mask writes an empty value, not `flipped(0)`.
  Whether the keys work in the editor is `?`. [S/? – PPY:picasa-ini-format.md, WEB]

## 9. Undo, redo, undo all, revert

| Operation | Behaviour | Conf |
|---|---|---|
| **Undo** | Button "Undo: *step name*"; removes the last element from the filter chain and puts it on the **redo list**. Disabled (greyed) when there is nothing to undo. | S |
| **Redo** | Button "Redo: *step name*"; restores the next element. Disabled when the list is empty. | S |
| New edit after an undo | Appending any new element clears the redo list. | S |
| Button label is state | On the effect tabs the history buttons read *Undo: <effect>* when that effect is on top of the chain and *Redo: <effect>* when it was undone; the tile thumbnails are computed on top of the **current** top of the chain (so they turn grey once B&W is applied). | V (screenshots) |
| **Undo All Edits** (Picture menu, `ID_PICTURE_REVERT`) | After confirmation removes the whole chain: dialog text "This will remove all edits you have made to the current picture.  Do you want to continue?", button **Remove Edits**. For a movie: "Remove all movie edits?". After confirming, `filters=` is deleted and a `backuphash=` is added; the special tokens `redeye`, `retouch` and `picnik` are removed too. A runtime measurement from the library with one picture selected showed the *multi-picture* wording ("…ALL of the selected pictures…"), title "Confirm", buttons **Remove Edits** and **No** and no "do not ask again" box. | V |
| File-level **Revert** | "Revert to original version of file?" – restores the original file from `.picasaoriginals/` (`ID_FILE_REVERT`); a different operation from Undo All Edits. | S |
| Keyboard | `Ctrl+Z` has no binding in the library key handler; its role in the editor is `?` | ? |
| Creative Kit | `IDS_CONFIRM_UNDO_Picnik`: Creative Kit edits cannot be restored by Redo (obsolete feature). | S |

The official help: "Undo and redo: Deletes or restores changes". [WEB – https://support.google.com/picasa/answer/156342, search snippet]

*Undo All Edits* cannot bring back the pixel changes of `redeye`, `retouch` and
`picnik` by replaying them (see §6.3, §6.5).

## 10. Zoom, fit and 1:1

The bottom toolbar of the editor carries, besides the star, the two rotate buttons
and the people/places/tags icons, a zoom group:

| Control | Details |
|---|---|
| **Fit** (left segment, 37×22) | Tooltip "Fit Photo inside viewing area". Fires on mouse-**down**, animated. |
| **1:1** (right segment, 37×22) | Tooltip "Display Photo at actual size". The two form a glued pair; a hidden `inbetweenzoom` button represents "neither". |
| Magnifier icon + zoom slider (127 px) | Continuous zoom. |

The slider stores a normalised value v ∈ [0, 1]: 0 = fit, **0.5 = 100 % (actual
size)**, 1.0 = **400 %**. With r the ratio actual-size/fit scale, the scale relative to
the fit scale is 1 + (2^(2v) − 1)(r − 1) for v < 0.5 and r · 2^(4(v − 0.5)) for
v ≥ 0.5 (so 100 % → 141 % → 200 % → 283 % → 400 % at v = 0.5, 0.625, 0.75, 0.875, 1).
Zoom cannot go below fit. Mouse-wheel and key steps are clamped to [0, 1], **snap at exactly 0.5**
(an increment crossing 100 % stops there) and are not animated; the Fit/1:1 buttons
animate. The Straighten tool forces fit (`forcefit`). Panning and the cursor shapes
are not described in the sources: `?`. [S/V – PPY:ui-audit-editor.md]

Bottom toolbar order: star, the two rotate buttons, the zoom group above, then the
people / places / tags icons ([`tags-captions-and-stars.md`](tags-captions-and-stars.md),
[`faces-and-people.md`](faces-and-people.md)).

## 11. Before / after: 2-up mode and Preview

* **Segmented 2-up control** right of the filmstrip: `only_1up`, `ab_2up`, `aa_2up`
  (116×24 group, firing on mouse-down; default 1-up). Tooltips:
  "View only one image", "View two different images", "View the same image twice".
* Two helper buttons appear only in 2-up: `swap_2up_focus` ("Swap focus between
  images") and `swap_2up_layout` ("Switch between horizontal and vertical layout").
* A grey (`#666666`) **Selected** badge (86×26) sits next to the focused half.
  Clicking an image or *Swap focus* moves the focus.
* **AA** mode: both halves start from the saved chain of the same picture and can be
  edited independently – the classic before/after workflow.
* **Leaving 2-up**: if both halves are modified and differ, the dialog "Choose Edits"
  asks "The same image has two different edits. Which one would you like to keep?"
  with buttons Left/Right (Top/Bottom in vertical layout), Cancel and the check box
  "Don't ask again, always use the selected image" (registry
  `DoNotAskOnEnd2Up`, write-once). Otherwise the half that changed is kept without
  asking. "Modified" means the chain fingerprint differs from the one at load time.
* A `wipe_2up_toggle` exists in the binary without a UI.
* Crop and Redeye additionally have a **Preview** button (hold to compare), see §6.1
  and §6.3.

[S/V – PPY:ui-audit-editor.md]

## 12. The movie tab

A hidden sixth tab replaces the tab bar and effect tiles when the open
item is a video. It has a trim bar (scrub slider, time text, volume), **Create a new
starting point** (`setin`, writes `moviestart`), **Create a new
ending point** (`setout`, `movieend`), **Play full screen**, and a
`movieeditpanel` with four buttons: *Reset Start and End* (which actually removes all
movie edits after "Remove all movie edits?" / **Remove Edits**), *capture frame* (to
the "Captured Videos" folder), *export movie* ("Exported Videos") and *export to
YouTube*. The preference `AutoPlayMovies` defaults to 1 and has no UI. [S]

## 13. Histogram and camera information

The panel labelled **Histogram & Camera Information** (`nerdview`) is a 238×144 box
docked at the bottom of the left drawer. It has no visible toggle in the release
build.

* **Histogram box**: 213×59, drawn from a 256×70 bitmap; **256 bins per channel**
  computed from the **edited preview** (so it follows every edit).
* **Scale**: the vertical scale factor is 8960/(3N), with N the number of pixels
  counted `I`.
* **Blending**: channels are drawn additively, each covering channel adds `0x55`
  grey, so one channel is 33 %, two 67 %, all three opaque `#555555`.
* **Camera information**, two columns of text with the format strings
  "No EXIF data available.", "Focal Length: x.xmm", "(35mm equivalent: nmm)",
  "1/Ns" or "x.xs", "f/x.x", "ISO: n"; there is no flash line.
* The panel background colour is disputed (one source `#a88974`, a screenshot looks
  grey): `?`.

[S – PPY:picasa-hisztogram.md, histogram-reference.md]

## 14. Keyboard shortcuts in the editor

The full table is in [`../gui/keyboard-shortcuts.md`](../gui/keyboard-shortcuts.md);
the entries relevant to editing:

| Key | Action | Conf |
|---|---|---|
| `Esc` | Cancel an open tool/effect panel; otherwise Back to Library | S |
| `Ctrl+3` | Edit View | S |
| `Ctrl+R` / `Ctrl+Shift+R` | rotate right / left | V |
| `Ctrl+Shift+H` / `Ctrl+Shift+V` | flip horizontally / vertically | ? |
| `Ctrl+S` | Save (`ID_FILE_SAVE`; the 3.9 menu item is "Save", the key-map comment still says "Save a Copy") | S |
| `Ctrl+Shift+O` | open in external editor | S |
| `Ctrl+Shift+E` | I'm Feeling Lucky (key-map slot; no menu label) | ? |
| `+` `=` `-` `_` | step the slider of the visible effect tab | S |
| `Shift` (held) | switches nine effect tiles to their alternative filter (see [`effects.md`](effects.md)) | V |
| ← / → | previous / next picture | S |
| `Alt+Enter` | picture properties | S |

## 15. What each tool writes (summary)

See [`../storage/filters-reference.md`](../storage/filters-reference.md) for the full
token grammar. Tokens of this page:

| Token | Params | Example | Written by |
|---|---|---|---|
| `crop64` | `1,<rect64>` | `crop64=1,45930000ba03defe;` | Crop |
| `tilt` | `1,p,reserved` | `tilt=1,-0.114659,…;` | Straighten |
| `redeye` | – | `redeye=1;` | Redeye |
| `retouch` | – | `retouch=1;` | Retouch |
| `enhance` | `1` | `enhance=1;` | I'm Feeling Lucky |
| `autolight` | `1` | `autolight=1;` | Auto Contrast |
| `autocolor` | `1` | `autocolor=1;` | Auto Color |
| `fill` | `1,f` | `fill=1,0.308411;` | Fill Light (Basic Fixes) |
| `finetune2` | `1,fill,hi,sh,colour,temp` | see §7 | Tuning |
| `moviestart`, `movieend` | – | – | movie tab |
| `picnik` | – | `picnik=1;` | Creative Kit (obsolete) |

Separate keys (not in `filters=`): `rotate=rotate(N)`, `flipped=flipped(N)`,
`crop=rect64(…)`, `text=`, `textactive=`.

## 16. Save and revert, in short

* Edits are kept as the chain until you **Save** (`Ctrl+S`). Saving renders the chain
  into the image file, moves the untouched original into a hidden
  `.picasaoriginals/` sub-folder (older versions: `Originals`) and records the baked
  chain there, in the `.picasa.ini` of that folder together with `moddate`. The
  picture's own section loses `filters=` and `redo=` and gets a fresh `backuphash`.
  The official help describes the same behaviour: Picasa creates a copy of the photo
  with the edits and moves the original into a hidden subfolder. [S –
  PPY:picasa-ini-format.md; WEB https://support.google.com/picasa/answer/156342]
* *Save a Copy* writes a new file named `<name>-NNN` (`%s-%03lu` pattern); *Save As*
  refuses to overwrite the same file (`IDS_CANT_SAVE_TO_SAME`). *Undo last save*
  restores the chain and the file bytes. [S]
* *Undo All Edits* removes the chain; *Revert to original* restores the file from the
  backup folder. The complete life-cycle is in
  [`../storage/non-destructive-editing.md`](../storage/non-destructive-editing.md).

## Open questions

1. **Tab 3–5 English tooltips** and the English wording of the Crop panel intro text
   were only seen in Hungarian; they are paraphrased here (`I`).
2. **Which aspect entries a user sees per locale**: 13 rows in a metric screenshot
   versus 19 internal keys; what controls the regional switch is unknown.
3. **`Ctrl+Z` / `Ctrl+Shift+H|V` / `Ctrl+Shift+E`** – defined in the key map but not
   proven live in the editor.
4. **Tuning tab**: are Apply/Cancel visible there; is the slider change live?
5. **Retouch** algorithm and the exact moment the pixels of Redeye/Retouch are
   written to the file (Apply or Save).
6. **`writetodisk` history button** – purpose and visibility.
7. **Pan / cursor behaviour** and mouse-wheel action in the editor (zoom vs page).
8. **Relationship of the *Show text* check box to `textactive=`**.
9. The **histogram panel colour** (disputed) and whether any toggle exists in the UI.
10. The **registry name** of the remembered last crop ratio.

## Screenshots (planned)

Names under `docs/gui/screenshots/` (see [`../gui/screenshots/README.md`](../gui/screenshots/README.md)):

* `editor-basic-fixes.png` – tab 1 with Fill Light slider
* `editor-crop-menu.png` – crop panel with the aspect list open
* `editor-crop-custom-dialog.png`
* `editor-straighten-overlay.png` – overlay slider and grid
* `editor-redeye.png` – outlines and message area
* `editor-retouch.png`, `editor-text.png`
* `editor-tuning.png` – four sliders and the dropper
* `editor-undo-labels.png` – history buttons with "Undo: …" and "Redo: …"
* `editor-2up-aa.png` – AA mode with the "Selected" badge
* `editor-choose-edits-dialog.png`
* `editor-histogram.png`
