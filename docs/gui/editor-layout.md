# Editor view layout (pixel level)

The geometry of Picasa 3's **Edit view** ("one-up" editor): the 280 px left panel with its five tabs, the control
rectangles of each tab and tool panel, the top control bar with the filmstrip, the image canvas, the bottom zoom
controls, the histogram panel, the video bar, and how everything is anchored when the window is resized. Dialogs that
the editor raises (confirmations, custom aspect ratio) are summarized at the end and catalogued in
[`dialogs.md`](dialogs.md); the tools' behaviour is in [`../features/editing-tools.md`](../features/editing-tools.md)
and the effects in [`../features/effects.md`](../features/effects.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY:szerkeszto-panel-meretek.md], [PPY:szerkeszto-felso-sav.md], [PPY:ui-audit-editor.md],
         [PPY:picasa-hisztogram.md], [PPY:picasa-gomb-es-menu-rendszer.md], [PPY:picasa-beviteli-mezok.md],
         [PPY:picasa-bezaras-es-kilepes.md], [OBS] (PPY authors' measurements on 1:1 screenshots of an original
         Picasa 3.9 UI)
```

Confidence tags: see [`../00-conventions-and-sources.md`](../00-conventions-and-sources.md). Here `V` is used where the
layout-resource number was cross-checked against a 1:1 screenshot; `S` where it comes from the resource only.

---

## 1. Method and measurement rules

### 1.1 Where the numbers come from

| Kind | Source inside Picasa | Used for | Reliability |
|---|---|---|---|
| Layer rectangles | the resource pack `respack.yt`: each drawable layer has a 13-byte header with `int16 x0, y0, x1, y1` | position and size of every control (**design canvas**, px) | normative for sizes |
| Layout constraints | `editpanel.tre` (+ `edittextpanel`, `video_control_bar.tre`) | anchors, relations, hidden flags, tab/escape behaviour | normative |
| Layout macros | `macros.tre`, `fontmacros_win.tre` | fonts, text insets, button state colours | normative |
| Screenshots | 1:1 captures (1920 × 1200 and others) of an original Picasa 3.9 UI | cross-check | observed |

Nothing here was measured by scaling screenshots. The cross-check: the effect grid tiles are 88 × 71 in the resource and
in a 1:1 screenshot; six top-bar controls agree to ±1 px. **Design-canvas sizes are runtime pixels (px at 100 % DPI); there
is no scaling.** Conf: V.

### 1.2 The rule: sizes and gaps are normative, absolute *y* is informational

* **Width, height, and the gaps/offsets between controls are normative** – re-create them exactly.
* **The absolute *y* of a control on the canvas is informational**: it is a value of the authoring canvas and the runtime
  may shift a block vertically (for example icons are re-centred at run time, see §4). Use *y* to learn the **order and
  relative spacing**, not as an absolute coordinate.
* **The *x* of a control inside the left panel is normative** (controls use fixed offsets from the left edge).
* A resource rectangle is the control's **slot**, not always its drawn frame: the Undo/Redo buttons are 132 × 28 slots
  with a drawn frame of **130 × 26** (1 px inset); the "Back to Library" button's frame equals its slot (122 × 22).
  Measured on a 1920 × 1200 1:1 screenshot. Conf: S.
* The same element can appear in several coordinate systems below; each table states its origin
  (**panel** = the left panel's top-left corner = window content x 0; **bar** = left edge of the top bar; **tile** =
  the effect tile's top-left).

### 1.3 Constraint vocabulary used in this page (`editpanel.tre`)

| Token | Meaning | Conf |
|---|---|---|
| `m_offsetLT`, `m_offsetRT`, `m_offsetRB`, `m_offsetLB`, `m_offsetLRB`, `m_offsetT`, `m_offsetB` | element keeps a fixed pixel offset from the named edges of its parent (L/R/T/B); `LRB` = left, right and bottom fixed ⇒ it stretches horizontally | S |
| `m_scaleX`, `m_scaleXY` | stretches with the parent | S |
| `m_centerX`, `m_centerXY` | centred in the parent | S |
| `XConstraint a,b,c[,d]` / `YConstraint …` | place an edge: `a`, `b` = fractions (0 = left/top, 0.5 = centre, 1 = right/bottom) of the parent resp. own size that are aligned, last number = pixel offset (in `LEFTDRAWEROFFSET` forms a variable is added); meaning of the argument order is inferred from usage | I |
| `m_hidden` | initially hidden; shown by code or by a `showtarget` | S |
| `m_autorepeat` | press-and-hold repeats the action | S |
| `Property mousedown 1` | the button fires on **press**, not release | S |
| `Property setpressed 1` | the button starts in the pressed (selected) state | S |
| `escapekey 1` | the button is also triggered by Esc | S |

---

## 2. Anatomy of the editor window

```text
┌───────────────┬──────────────────────────────────────────────────────────────┐
│ left panel    │ top control bar (oneup_controls, 520×37 – centred over canvas) │
│ 280 px        ├──────────────────────────────────────────────────────────────┤
│  · Back to    │                                                              │
│    Library    │              image canvas  (editpanel/previewimage)          │
│  · tab bar    │              straighten overlay bar floats at its bottom     │
│  · tab panel  │              video control bar (39 px) at its bottom         │
│  · Undo/Redo  │                                                              │
│  · histogram  ├──────────────────────────────────────────────────────────────┤
│    + EXIF     │ bottom tool strip: … rotate | fit 1:1 | zoom slider | …      │
└───────────────┴──────────────────────────────────────────────────────────────┘
```

* The **left panel** (the "left drawer") is 280 px wide and can be collapsed; the canvas then grows (see §16).
* The **top bar** is centred over the *canvas* area (the drawer's 279 px are excluded), not over the window.
* The **image canvas** is the element `editpanel/previewimage` inside `editpanel/preview`; its inset rectangle is
  `editpanel/insetleft`.
* The **bottom tool strip** holds (left to right, from a 1920 × 1200 screenshot) the star button, two rotate buttons, the
  `fit` / `1:1` pair, the magnifier with the zoom slider, and the people/places/tags buttons; only the zoom group is
  documented at pixel level (§13). The strip is probably shared with the library view (inferred; see
  [`photo-tray.md`](photo-tray.md)).

---

## 3. Left panel skeleton

Panel origin = left edge of the window content. All values px, design canvas.

| Element | x | y | w | h | Notes | Conf |
|---|---:|---:|---:|---:|---|---|
| panel (drawer) | 0 | 0 | **280** | window height | image view starts at x = 280 (`insetleft` = 279 + 1); collapse toggles the drawer | V |
| `albumview` (**Back to Library**) | 10 | 9 | 122 | 22 | icon 17 × 15 left-aligned (`m_buttoniconleft`); anchored to the window root, not to the panel; tooltip "Return to organized thumbnails"; the same button as the library header's (alias `thumbui/albumview`) | V |
| `toggle_left_drawer` | 1 | – | 15 | 16 | collapses/expands the drawer | S |
| content column (`editcontrols`, `edittabbase`, `fxthumbs`) | 3 | 40 | 276 | 351 | x 3…279, y 40…391; its bottom edge is **270 px above the window bottom** (`YConstraint 1,1,-270`) | S |
| tab bar (`tabs`, `buttcontainer`) | 3 | 45 | 276 | **25** | five tabs, gapless (§4) | V |
| `tabpanel1` | 3 | 79 | 273 | 277 | Basic Fixes content | S |
| `tabpanel2` | 3 | – | 273 | 316 | Tuning content | S |
| `editcontrol_well` | 8 | – | 266 | 276 | x 8…274; container of tool/effect parameter panels | S |
| `filter_name` | 14 | – | 140 | 16 | hidden by default; font `m_displayfont18_Reg` (Praxis LT Regular 18); shown for parametric effects and filled from the string `filter_<Key>_label0` | S |
| `filter_undo` | 7 | 361 | 132 | 28 | slot x 7…139; drawn frame 130 × 26; bound to the panel **bottom** with a 2 px margin | V |
| `filter_redo` | 144 | 361 | 132 | 28 | slot x 144…276; gap between the two 5 px (7 + 132 + 5 + 132 = 276) | V |

The first 40 px of the panel contain only the Back-to-Library button.

The histogram panel is docked **inside** the drawer below this column (§14).

---

## 4. Tab bar

Five tabs (`editpanel/tab1`…`tab5`), each **25 px** high, placed without gaps over x 3…279 (55 + 55 + 56 + 55 + 55 = 276).
**PicasaPy's own design uses seven tabs; that is not the original – the original has five.** The binary builds the
tab elements in a loop over 1…5. Conf: V.

| Tab | x (panel) | w | Icon | Icon size | Icon x | Name / content | Conf |
|---|---:|---:|---|---|---:|---|---|
| 1 | 3…58 | 55 | `basic_icon` (wrench) | 15 × 16 | 22 | **Basic Fixes** (§5) | V |
| 2 | 58…113 | 55 | `tuning_icon` (sun) | 17 × 18 | 75 | **Tuning** (§6) | V |
| 3 | 113…169 | 56 | `tab3_icon` (plain brush) | 20 × 19 | 126 | **Effects**, page 1 (§7) – tooltip (HU) "useful image editing options"; English tooltip `?` | S |
| 4 | 169…224 | 55 | `tab4_icon` (brush on a green square) | 25 × 19 | 184 | Effects, page 2 – tooltip (HU) "More…" | S |
| 5 | 224…279 | 55 | `tab5_icon` (brush on a blue sky) | 25 × 19 | 241 | Effects, page 3 – tooltip (HU) "Even more…" | S |

* An extra hidden tab `movietab` (35 px wide, x 187…222) wedges between tabs 4 and 5 when a video is shown. Conf: S.
* **Icon position is computed at run time**: the icon is centred (`XConstraint 0.5,0.5,0`, `YConstraint 0.5,0.5,-1`), so
  its top is `round((25 − h)/2 − 1)` = 4, 3, 2, 2, 2 px below the tab top. The *y* = 49 in the resource is a design value.
  Measured on-screen icon origins (x, y): (24,4), (78,3), (131,2), (185,2), (240,2). Conf: V.
* Colours: icon ink `#373535`; inactive tab frame beige `(202,197,188)`; tab-bar gradient sand `(213,209,202)` →
  `(167,163,156)`. Conf: S.
* The exact English names of tabs 3–5 are `?` (the Hungarian tooltips are known; the English strings are not quoted in the
  sources).

---

## 5. Tab 1 – Basic Fixes

Eight tiles of **44 × 30** in a 3-column grid, plus a fill-light row. Columns start at x = **37**, **118**, **198**
(pitch 81). Row *y* = 91 / 155–156 / 223 (informational). The text label is a **separate element below the tile**, centred
(`m_buttonfontCbelow`, `YConstraint 0,1,0`).

| Element (id) | Label (EN) | x | y | w | h | Notes | Conf |
|---|---|---:|---:|---:|---:|---|---|
| `crop` | Crop | 37 | 91 | 44 | 30 | opens the Crop panel (§8.1) | S |
| `horizonadjust` | Straighten | 118 | 91 | 44 | 30 | shows the Straighten overlay bar (§12) | S |
| `redeye` | Redeye | 198 | 91 | 44 | 30 | Redeye panel (§8.2) | S |
| `enhance` | I'm Feeling Lucky | 37 | 155 | 44 | 30 | (an earlier PPY note called it "equalize"; corrected) | S |
| `autolighting` | Auto Contrast | 118 | 155 | 44 | 30 | | S |
| `autocolor` | Auto Color | 198 | 155 | 44 | 30 | | S |
| `retouch` | Retouch | 37 | 223 | 44 | 30 | Retouch panel (§8.3) | S |
| `edittext` | Text | 118 | 223 | 44 | 30 | Text panel (§8.4) | S |
| `picnik` | Creative Kit (Picnik) | 198 | 223 | 44 | 30 | **hidden**; the third slot of row 3 is empty in real screenshots (the Picnik service shut down in 2012) | S |
| `filllight_icon` | – | 37 | 290 | 44 | 30 | icon in the first column, left of the label and slider | S |
| `filllightlabel` | Fill Light | 94 | 283 | 141 | 14 | label sits above the slider and slightly overlaps it | S |
| `backlight_container` (`scaleslider`) | – | 101 | 294 | 127 | 27 | Fill Light slider (§10.1) | S |
| `showtextcheckbox` | – | 148 | 198 | 14 | 14 | hidden unless text exists; parent `tabpanel1` | S |
| `showtextlabel` | Show Text | 164 | 197 | 74 | 14 | clickable label | S |

Notes

* `picnik` appears twice in the resource: one copy (x0 = 187, 65 × 30) is commented out, the other is 44 × 30 at x = 198.
  Either way it is hidden. Conf: S.
* "Show Text" toggles the text overlay of the picture for the **session only** (no preference value); menu commands
  `ID_PICTURE_SHOW_TEXT` / `ID_PICTURE_HIDE_TEXT`; tooltip (HU) "Show or hide the text on the photo". Conf: S.
* Because several tab-1 buttons carry only `m_offsetLT` in the layout file, the **order in the `.tre` file is not the
  display order**; the resource rectangles give the order above. Conf: S.
* Text colour states of a tile label: macro `m_buttontypecolor` (§10.4).

---

## 6. Tab 2 – Tuning

Panel `tabpanel2` is 273 × 316. All sliders are the 191 × 27 "edit slider" (§10.1). **No numeric value is displayed**
next to any slider. Controls are bound to: **Fill Light, Highlights, Shadows, Color Temperature**, and a neutral-colour
picker.

| Element | x | y | w | h | Notes | Conf |
|---|---:|---:|---:|---:|---|---|
| `editslider1_container` … `editslider4_container` | 30…221 | 111 / 164 / 218 / 270 | 191 | 27 | pitch 53, 54, 52 | S |
| `editlabel1`…`editlabel4` | 50…201 | slider y − 17 | 151 | 12 | always 17 px above its slider; font `m_fxlabel2` (Praxis Semi Bold/Heavy 12, weight 400, tracking −1), centred | S |
| `editcheckbox1`, `editcheckbox2` | 38…52 | – | 14 | 14 | checkbox is 14 × 14 here (the generic `checkbox2` component is 15 × 15) | S |
| `editlabel5`, `editlabel6` | 52…203 | – | 151 | 12 | labels of the two check boxes | S |
| `greybalancelabel` | 25…244 | – | 219 | 14 | | S |
| `colorwheel0`, `colorwheel1` | 94…156 | 94…144 | 62 | 50 | | S |
| `colorwheel_label0/1` | 50…201 | 96 / 80 | 151 | 12 | | S |
| `slidercircle0/1` | 61 / 81 | 122…141 | 19 | 19 | draggable circle on the wheel | S |
| `droppertoggle` | 138…167 | 324…348 | 29 | 24 | colour dropper toggle | S |
| `editcircle1` | – | – | 21 | 22 | | S |
| `eraserbutton` | – | – | 14 | 14 | | S |
| `magic_lighting` | 245…271 | 165…189 | 26 | 24 | purpose inferred from the name: one-click auto button of the lighting group | I |
| `magic_color` | 245…271 | 325…349 | 26 | 24 | purpose inferred from the name: one-click auto button of the colour group | I |

Parametric effect panels (opened from tabs 3–5) **reuse `editcontrol_well`** (266 × 276) with the same pieces: up to four
sliders, two check boxes, two colour wheels, one dropper, one eraser, and OK / Cancel buttons (`editpanel/ok`,
`editpanel/cancel`, centred at ±52 px, Cancel has `escapekey 1`). While such a panel is open the other tabs are blurred
and disabled. Esc = Cancel; Shift switches to the second-token variant of an effect. Conf: S.

---

## 7. Tabs 3–5 – effect grids (`fxthumbs`)

A 3-column × 4-row grid of 12 slots (`fx1`…`fx12`) per tab; the grid does not scroll and has no section header (13 px of
empty space between the tab bar and the first row).

| Property | Value | Conf |
|---|---|---|
| Tile click rectangle | **88 × 71** at x = 8 / 96 / 184; y = 102 / 173 / 244 / 315 (informational; pitch 71) | V |
| Tile frame | x 6 / 94 / 182, drawn **86 × 69**, 1 px border `#BBBBBB`, fill ≈ `#EDEDED`, panel background `#E8E8E8`; 2 px gap between neighbours | V |
| `fxpreview` (thumbnail) | **78 × 48** at tile +5, +5 (measured +4, +4) | S |
| `fxlabel` | 86 × 14 at x = 9 / 97 / 185, y = tile bottom − 15; font `m_fxlabel` size 11, weight 700, tracking −1, leading 10; colour `#333333`; centred, one line, 4 px side insets; the label bar is 18 px high (`YConstraint 0,1,-18`) | S |
| `fx_adorn` ("effect applied" badge) | 13 × 12; offset `XConstraint 1,1,-6`, `YConstraint 1,1,-19`; bottom-right quarter disc `#379FFD`; carries **no number** (an earlier "1" reading was refuted) | S |
| Tile states `fx_n` / `fx_p` / `fx_h` | full 88 × 71; normal border `#BBBBBB`; hover/pressed border `#9E6757`, line below `#CC8670`; pressed fill `#E9E9E9 → #E0BBAF` | S |
| `picnik_fx` | dead Picnik launch button | S |

**Effect lists** (internal names; display labels and tooltips come from `filter_<Key>_label0` /
`filter_<Key>_tooltip0` strings, e.g. `filter_Holga_label0` = "Holga-ish"). 36 effects, three pages of 12. Pairs
`a / b` are the two tokens toggled by Shift. See [`../features/effects.md`](../features/effects.md) for the filter
semantics.

| Tab 3 | Tab 4 | Tab 5 |
|---|---|---|
| Sharpen (`unsharp2`/`unsharp`) | `IR` | `Boost` |
| Sepia | `Lomo` | `Soften` |
| B&W | `Holga` | `Vignette` / `Matte` |
| Warmify | `HDR` | `Pixelate` / `PicnikFocalPixelate` |
| Film Grain (`PicnikGrain`/`grain`) | `Cinemascope` | `FocalZoom` |
| Tint (`PicnikTint`/`tint`) | `Orton` | `PencilSketch` |
| Saturation | `Sixties` | `Neon` |
| Soft Focus (`radblur`) | `Invert` | `Comicize` |
| Glow (`glow2`/`glow`) | `HeatMap` / `NightVision` | `Border` / `RoundedEdges` |
| Filtered B&W (`ansel`) | `CrossProcess` | `DropShadow` |
| Focal B&W (`radsat`) | `QuantizePalette` | `MuseumMatte` |
| Graduated Tint (`dir_tint`/`radtint`) | `TwoTone` | `Polaroid` |

Source of the list: the effect table of the executable (36 records). Vignette belongs to **tab 5** (an earlier note put
it on tab 3 and was corrected). Conf: S.

---

## 8. Tool panels (inside the 266 × 276 well)

Common patterns: paired action buttons 98 × 28–29; wide buttons (Retouch) 118 × 28–29; dropdowns (`popuplist`) 21 px
high; check boxes 14 × 14; slider containers 127 × 27 or 191 × 27. The **Apply** and **Cancel** buttons of every tool
panel carry an icon (a green round tick `#4A904E` right-aligned, `XConstraint 1,1,-9`, resp. a dark-red round X
`#A14B52`), tooltips "Apply Changes" / "Cancel Changes" (HU "Vágási szerkesztések alkalmazása" for Crop's Apply).
Conf: S.

### 8.1 Crop (`crop_well`, 276 × 312)

| Element | x | y | w | h | Notes | Conf |
|---|---:|---:|---:|---:|---|---|
| `crop_icon2` | 14…58 | 81 | 44 | 30 | | S |
| `crop_label` ("Crop") | 62…270 | 82 | 208 | 16 | font `m_displayfont18_Reg` | S |
| `croptext` (help text) | 14…271 | 115 | 257 | 54 | | S |
| `crop_aspect_menu` | 9…258 | 172 | 249 | 21 | drop-down; `maxrows` 16 | S |
| `crop_delete_custom` | 261…275 | 175 | 14 | 14 | small button next to the aspect menu (presumably deletes the selected custom ratio – inferred from the name) | I |
| `cropsug1` / `2` / `3` | 10 / 102 / 190 | 203 | 80 | 50 | three suggestion thumbnails, no titles; preview `cropsug_preview1..3` 77 × 47 (+1) | S |
| `croprotatecrop` | 38 | 282 | 98 | 28 | left button of the first button row (name suggests "rotate crop"; label not quoted in the sources) | I |
| `croppreview` | 142 | 282 | 98 | 28 | | S |
| `cropdiscard` ("Reset") | 90…188 | 316 | 98 | 28 | centred; an audit text says "full width" – the resource rectangle (98 × 28) is used | S |
| `cropapply` | 38 | 351 | 98 | 28 | | S |
| `cropcancel` | 142 | 351 | 98 | 28 | | S |

Aspect drop-down content (observed in a Hungarian screenshot; English strings of the preset captions unconfirmed): a
dynamic first item "Manual: W x H", "Current ratio: WxH", then `5x8`, `9x13: Small print`, `10x15: Large print`, `13x18`,
`20x25`, `A4: Full page`, `Square: CD cover`, `4:3: Standard screen`, `16:10: Widescreen`, `16:9: HDTV`,
`5:3: Widescreen frame`, a header "Custom ratios" and an item "Add custom ratio…". Conf: S/?.

Custom ratio dialog (`customaspectratio.fen`): title "Add Custom Aspect Ratio"; "Dimensions:" two 3-em number fields
(`width`, `height`) separated by `  x  `; "Name:" (13 em `title`); "Example:" read-only text `   4 x 6   Small print`;
OK (disabled while a field is empty) / Cancel; window width `fit`. See
[`dialogs.md` §6.1](dialogs.md#61-file-album-and-database-dialogs).

Suggestion strategies behind the three thumbnails: "Close crop to faces", "Compose picture around faces", "Crop by
horizon line", "Crop by Red/Green", "Crop by variance", "Crop border", "Fake crop". Conf: S.

### 8.2 Redeye (`redeye_well`, 276 × 288)

| Element | x | y | w | h | Notes | Conf |
|---|---:|---:|---:|---:|---|---|
| `redeye_icon2` | 14…58 | 81 | 44 | 29 | | S |
| `redeye_label` ("Redeye Repair") | 62…150 | 82 | 88 | 16 | | S |
| `redeyetext` | 18…260 | 115 | 242 | 129 | help text; message keys `RedEye::DragToSelectMessage`, `AutoFixedMessage`, `AutoFixRedoMessage` | S |
| `redeyeauto` | 38 | 280 | 98 | 29 | tooltip "Reapply auto redeye corrections"; disabled after the auto fix has run | S |
| `redeyepreview` | 144 | 280 | 98 | 29 | tooltip "Preview changes without square outlines" | S |
| `redeyediscard` ("Reset") | 91…189 | 314 | 98 | 28 | tooltip "Undo Red-Eye changes" | S |
| `redeyeapply` | 38 | 348 | 98 | 29 | tooltip "Apply effect and exit Red-Eye repair" | S |
| `redeyecancel` | 144 | 348 | 98 | 29 | tooltip "Exit Red-Eye repair without applying effect" | S |

Alert strings used by this tool (English wording not quoted): `IDS_CONFIRM_UNDO_REDEYE`, `IDS_UNABLETOREDEYEREADVOLUME`,
`IDS_WARN_REDEYE_ACCURACY` (shown after Straighten).

### 8.3 Retouch (`retouch_well`, 276 × 288)

| Element | x | y | w | h | Notes | Conf |
|---|---:|---:|---:|---:|---|---|
| `retouch_label` | 14…270 | 80 | 256 | 16 | | S |
| `retouchtext` | 12…270 | 101 | 258 | 96 | help text | S |
| `eraserbutton` | 1…15 | 93 | 14 | 14 | | S |
| `retouch_brush_label` | 18…261 | 211 | 243 | 16 | | S |
| `brushslider_container` | 74…201 | 227 | 127 | 27 | `scaleslider` – brush size | S |
| `retouchreset` | 80…198 | 257 | 118 | 28 | | S |
| `retouchundo` | 18 | 293 | 118 | 28 | | S |
| `retouchredo` | 143 | 293 | 118 | 28 | | S |
| `retouchapply` | 18 | 339 | 118 | 29 | | S |
| `retouchcancel` | 144 | 339 | 118 | 29 | | S |

### 8.4 Text (`edittextpanel`, 276 × 321, 55 elements)

The *y* values are informational; sizes and gaps normative. `.tre` line numbers (in brackets) are the anchors of each
element in `edittextpanel`.

| Element | x | y | w | h | Notes | Conf |
|---|---:|---:|---:|---:|---|---|
| `text_icon` | 5…59 | 8 | 54 | 36 | [:7] | S |
| `edittext_label` ("Edit Text") | 59…266 | 15 | 207 | 16 | [:10] | S |
| `font_label` ("Font:") | 0…66 | 57 | 66 | 15 | right-aligned [:14] | S |
| `fontfamily` | 70…272 | 55 | 202 | 21 | drop-down; `maxrows` 9 [:19] | S |
| `size_label` ("Size:") | 0…66 | 87 | 66 | 15 | [:24] | S |
| `sizelist` | 70…118 | 85 | 48 | 21 | `maxrows` 7 [:29] | S |
| `style_label` ("Style:") | 121…167 | 86 | 46 | 15 | [:37] | S |
| `bold` / `italic` / `underline` | 172 / 202 / 232 | 81 | 27 | 27 | toggle buttons [:45/:53/:61] | S |
| `align_label` ("Alignment:") | 72…166 | 117 | 94 | 15 | [:70] | S |
| `leftalign` / `centeralign` / `rightalign` | 172 / 202 / 232 | 112 | 27 | 27 | [:78/:86/:94] | S |
| `separatorA` / `separatorB` | 13…263 | 145 / 193 | 250 | 2 | | S |
| `no_fill` | 55…84 | 158 | 29 | 22 | [:181] | S |
| `colorcircle` / `bgcolorcircle` | 31 / 115 | 159 | 19 | 19 | [:189/:206] | S |
| `colorpicker_bevel` / `bgcolorpicker_bevel` | 30 / 114 | 158 | 21 | 21 | [:192/:209] | S |
| `outlineweightslider_container` | 137…264 | 158 | 127 | 27 | [:135] | S |
| `transparency_label` ("Transparency") | 79…206 | 202 | 127 | 15 | centred, **above** its slider [:118] | S |
| `textopacityslider_container` | 79…206 | 217 | 127 | 27 | [:128] | S |
| `usecaption` | 38 | 250 | 98 | 29 | [:105] | S |
| `clearall` | 141 | 250 | 98 | 29 | [:111] | S |
| `edittextapply` | 38 | 284 | 98 | 29 | [:146] | S |
| `edittextcancel` | 141 | 284 | 98 | 29 | [:158] | S |

The labels form a left column except "Transparency". Hungarian equivalents (informational): Betűtípus, Méret, Stílus,
Igazítás, Átlátszóság, Szöveg szerkesztése.

---

## 9. Colour-picker pop-ups (inside parametric panels and the Text tool)

| Component | Size | Parts | Conf |
|---|---|---|---|
| `colorpicker` | document 225 × 140 | `spectrum_press` 208 × 140 at x 17; `spectrum_normal` / `_hover` 21 × 21 | S |
| `pickerpanel` | document 225 × 225 | `base` 203 × 171 at (12, 8); `bezels` 183 × 28 at (19, 14); `palette_0/1` 181 × 147 at (20, 15) | S |
| MRU swatches `mru_0`…`mru_4` | 26 × 26 | x = 51, 82, 113, 144, 175 (pitch 31); `mru_5` at x = 206 is commented out | S |
| `globalbuttons/dropper` | 27 × 28 (pressed 25 × 25) | dropper icon | S |

---

## 10. Reusable components

### 10.1 Sliders

| Component | Total | Track | Thumb layer (solid thumb) | Used for | Conf |
|---|---|---|---|---|---|
| `bigslider` | 191 × 27 | 171 × 27 at x 10 | 16 × 26 | panel-level sliders | S |
| `editslider` | 191 × 27 | 171 × 27 at x 10; groove 9 px high | 16 × 26 (drawn 14 × 23) | Tuning and parametric effects | S |
| `toolslider` | 267 × 28 | 253 × 28 at x 7 | 16 × 24 | wide tool-panel sliders; Straighten bar | S |
| `scaleslider` | 127 × 27 | base 121 × 9 at (3, 8) | 16 × 22 (drawn 14 × 19) | Fill Light, brush size, text sliders, **zoom**, movie volume | S |
| `timeslider` | 97 × 13 | base 97 × 7 at (0, 3) | 10 × 13 | search-bar date range | S |

The slider shadow extends 2 px to the right and 3 px down.

### 10.2 Button families (respack names)

`fx` 88 × 71 · `af` 44 × 30 · `b32` 32 × 28 · `b38` 40 × 28 · `b38a`/`b38l`/`b38r` 37 × 21–22 · `b3_decrect` 15 × 21 ·
`eb` 26 × 24 · `b1_decrect` 27 × 27 (generic 9-slice, §14 of [`dialogs.md`](dialogs.md#14-button-menu-and-control-rendering)).
The colours of the states (normal/hover/pressed/toggled) are listed in [`design-tokens.md`](design-tokens.md) and in
[`dialogs.md` §14](dialogs.md#14-button-menu-and-control-rendering).

### 10.3 Fonts

| Macro | Face | Size / weight | Used by | Conf |
|---|---|---|---|---|
| `m_displayfont18_Reg` | Praxis LT Regular | 18, 400 | tool titles ("Crop", "Redeye Repair", `filter_name`) | S |
| `m_fxlabel` | Praxis Semi Bold/Heavy | 11, 700, tracking −1, leading 10 | effect tile labels | S |
| `m_fxlabel2` | Praxis Semi Bold/Heavy | 12, 400, tracking −1 | Tuning labels | S |
| `m_buttonfontC` | Praxis Semi Bold/Heavy | 12, 400, tracking −1, leading 10, centred, insets 5/5 | button captions | S |
| `m_systemfont11` | system | 11 / 400 | video time text | S |

### 10.4 Text colours (`Property typecolor`, normal / hover / pressed, ARGB)

| Macro | Value |
|---|---|
| `m_buttontypecolor` | `CC000000` for all three |
| `m_buttontypecolor2` | `CC000000` / `FFFFFFFF` / `CC000000` |
| `m_buttontypecolor3` | `FFFFFFFF` / `CCFFFFFF` / `FFFFFFFF` (white; dark-button text) |
| `m_buttontypecolor4` | `99000000` for all three |
| `m_buttonfont12` | `FF000000` / `FFFFFFFF` / `FF000000` |

Conf: S [PPY:ui-audit-editor.md].

---

## 11. Top control bar (`editpanel/oneup_controls`)

The bar is **520 × 37** (design canvas x 280…800, y 0…37), anchored to `insetleft` with `m_offsetT` + `m_centerX`: it is
centred over the **image area**. `insetleft`: left = window left + `LEFTDRAWEROFFSET` + 279, right = window right +
`RIGHTDRAWEROFFSET`, bottom = window bottom − 92. Verified on a 1:1 screenshot (inset 1241…1918, centre 1579.5; bar
1319…1839, centre 1579). Conf: V.

**Offsets are measured from the bar's left edge and may be negative (left of the bar) or exceed 520 (right of it).**
Sizes and offsets are normative.

| Control | w × h | Δx (bar) | y | Default | Notes | Conf |
|---|---|---:|---|---|---|---|
| `upload_buttons_container` | 34 × 22 | −97 | 9…31 | visible | holds `quickupload` / `uploadchanges` | S |
| `quickupload` | 34 × 22 | −97 | 9…31 | hidden | tooltip "Upload to your Web Albums Drop Box"; command `OneUp::ID_QUICKUPLOAD`; icon (3 photos + green up arrow) 23 × 15 at −91, y 12…27 | S |
| `weblink` | 43 × 22 | −53 | 9…31 | hidden | shown only if the picture has a web link (string length > 1); tooltip (HU) "Go to the website associated with this photo" | S |
| `editcollage` / `editslideshow` | 128 × 22 | −138 | 9…31 | hidden | captions "Edit Collage" / "Edit Movie"; shown when a `.cxf` of the same base name exists, resp. a `.mxf` with a `.wmv` output exists | S |
| `sbutton` ("Play") | **94 × 22** | +10 | 9…31 | visible | icon 11 × 11 at +16, y 15…26; the same button as the library's (alias `thumbui/sbutton`) | V |
| `filmcontainer` | **288 × 33** | +114 | 3…36 | | `m_centerX`; overlay pieces L 20 × 33 at +114, C 248 × 33 at +134, R 20 × 33 at +382 | V |
| `prev` | **29 × 30** | +119 | 6…36 | | round arrow (`globalbuttons/lfs_*`), `m_offsetLT`, `m_autorepeat` | V |
| `filmclip` / `filmstrip` | **214 × 28** | +151 | 6…34 | | `m_offsetLRB` | V |
| `indicator` | **28 × 28** | – | 6…34 | | `m_centerX` | S |
| `next` | **29 × 30** | +371 | 6…36 | | round arrow (`rfs_*`), `m_offsetRT`, `m_autorepeat` | V |
| `uploadchanges` | 34 × 22 | +423 | 9…31 | hidden | tooltip "Update online copy with this version"; icon 24 × 17 at +429, y 12…29; mutually exclusive with `quickupload` | S |
| `layout_2up_group` | **116 × 24** | +413 | 8…32 | visible | three 39 × 24 segments; sticks out ≈ 9 px beyond the bar's right edge | V |
| `swap_2up_focus` | 36 × 22 | – | 9…31 | hidden | 2-up only; icon 21 × 15 | S |
| `swap_2up_layout` | 36 × 22 | – | 9…31 | hidden | 2-up only; icon 22 × 17 | S |

Left-to-right order with measured screenshot x (1920-wide window): Back to Library 971…1093 · quickupload 1222…1256 ·
Play 1329…1423 · prev 1440…1470 · filmstrip 1499…1656 · next 1692…1721 · `A | AB | AA` 1733…1848. The Back-to-Library
button is attached to the window (x = window left + 10), not to the bar. Conf: V.

### 11.1 Filmstrip

* **Seven fixed slots**, 28 × 28 px thumbnails, pitch 31 (3 px gap): 7 × 28 + 6 × 3 = 214. The current picture is
  always the **middle** slot; with fewer pictures the outer slots stay empty. Conf: V.
* The indicator frame around the centre slot: outer 1 px `#009EFF`, inner 1 px `#D4D4D4`, centre transparent. Conf: S.
* **Selection happens on mouse-button release**; the press only aims. An empty slot selects nothing. The host may veto the
  change (return code `0xF4242`, e.g. when a modal tool is modified – see §17). A `filmstripmove` notification is sent.
  The arrows auto-repeat while held. Conf: S.
* quickupload / uploadchanges availability depends on a state code of the online-album plug-in (details in
  [`../features/web-albums.md`](../features/web-albums.md)); the Picasa Web Albums service no longer exists.

### 11.2 2-up mode controls

* Segmented control: `only_1up_toggle` (label/icon "A", 39 × 24, starts pressed, icon 20 × 15), `ab_2up_toggle`
  ("A B", icon 27 × 15), `aa_2up_toggle` ("A A", icon 27 × 15). Drawn with the `buttcon_LS/MS/RS_text_RC` styles;
  `Property mousedown 1` (they fire on press); mutual exclusion via `Property uptarget`. Tooltips (HU): "Show only one
  image", "Show two different images", "Show the same image twice". Conf: S.
* `swap_2up_focus`: tooltip (HU) "Switch focus between the pictures"; `swap_2up_layout`: tooltip (HU) "Switch between
  horizontal and vertical layout". Measured in a 1280-wide window: `A|AB|AA` x 933…1047, swap-focus 1057…1091,
  swap-layout 1096…1130. Conf: S.
* The "Selected" badge (`selection_label`, `selection_label_zoom`; HU "Kijelölve"): rounded grey `#666666` plate with
  white bold `m_displayfont18` text, measured 86 × 26 px, drawn in the **margin outside the image**, 27 px from the
  image edge. Clicking an image also moves the focus there. Conf: S.
* `wipe_2up_toggle` exists in the binary but not in the UI; `editpanel/edithelpbutton` is a stripped "Help" button
  (icon commented out). Conf: S.

---

## 12. Straighten overlay bar (`editpanel/tool_container`)

Child of `editpanel/preview`, `m_centerX`, `YConstraint 1,1,-10` (10 px above the canvas bottom), `m_hidden` until
Straighten is active. Contents: `tool_slider_container` (`toolslider`, `Property slider 0`), `tool_cancel`
(`escapekey 1`) and `tool_ok`.

| Property | Value | Conf |
|---|---|---|
| Buttons | **82 × 28**, fill `#505050` at alpha 229, border `#CBCACA` at alpha 229, white caption, **no icons** | S |
| Gap | 5 px (observed: OK x 835…916, Cancel x 922…1003) | S |
| Font | `m_buttonfontC` (12, tracking −1, insets 5), colour `m_buttontypecolor3` | S |
| Captions | all caps from per-language strings: `APPLY` / `CANCEL` (HU `ALKALMAZ` / `MÉGSE`) | S |

The idea that one such overlay bar serves four tools was disproved: **only Straighten uses it**; the Crop, Redeye,
Retouch and Text tools use the panel buttons of §8. Conf: S.

---

## 13. Image canvas and bottom zoom controls

### 13.1 Canvas

The picture is drawn in `editpanel/previewimage`. The canvas rectangle is `insetleft` (§11). In 2-up mode it is split in
two halves (A/B), each with its own "Selected" badge (§11.2). While a video is shown the canvas bottom moves up by **39 px**
for the video control bar (§15).

### 13.2 Zoom group (`editpanel/zoombuttcontainer` and friends)

Anchored to the **bottom-right** of `editpanel/editbase` (`m_offsetRB`), i.e. about 440 px from the right edge and
50 px above the bottom of the design canvas, directly after the rotate buttons of the bottom tool strip. Conf: S/V (a
1920 × 1200 screenshot confirms the order *star · rotate ×2 · fit 1:1 · magnifier + slider · people/places/tags*).

| Element | x (canvas) | y | w × h | Notes | Conf |
|---|---|---|---|---|---|
| `fit` | 286…323 | 449…471 | 37 × 22 | left segment (`b38l_*`), icon `fit_icon` 14 × 12 at x 298…312; `m_offsetLT`, `mousedown 1`; tooltip "Fit Photo inside viewing area" | S |
| `1to1` | 323…360 | 449…471 | 37 × 22 | right segment (`b38r_*`), icon `1to1_icon` 17 × 12 at x 332…349; tooltip "Display Photo at actual size" | S |
| `inbetweenzoom` | 322…324 | 455…457 | 2 × 2 | **always hidden**, no artwork: the "none" member of the radio group so the state selector has somewhere to point | S |
| `zoomup_icon` | 368…392 | – | 24 | magnifier icon | S |
| `zoomslider_container` | 399…526 | – | 127 | `scaleslider` (§10.1) | S |

`fit` and `1to1` form a glued two-segment button (37 + 37 = 74 px). The y values are informational.

**Slider semantics.** The slider stores a **normalized value v ∈ [0, 1]**, not a zoom factor.

| v | Zoom relative to the "fit" size | Meaning |
|---|---|---|
| 0.0 | 1 | fit in view (the **smallest** allowed; the picture cannot be zoomed out further) |
| 0.5 | r | actual size (100 %), where *r* = actual size ÷ fitted size |
| 1.0 | 4 r | **400 %** (maximum) |

* For `0 ≤ v < 0.5`: `scale = 1 + (2^(2v) − 1)·(r − 1)`; for `0.5 ≤ v ≤ 1`: `scale = r · 2^(4(v − 0.5))`. The upper
  half doubles every quarter step: v = 0.5 → 100 %, 0.625 → 141 %, 0.75 → 200 %, 0.875 → 283 %, 1.0 → 400 %. Conf: V
  for the formula shape, S for the identification of *r*.
* The `fit` button sets v = 0.0 and `1to1` sets v = 0.5, both **animated**. Stepping with wheel/keys clamps v to [0, 1],
  is **not animated**, and **snaps to 0.5**: a step that would cross 100 % stops exactly at 100 %. Conf: V (clamp), S (snap).
* When the slider value equals 0.0 / 0.5 the radio group highlights `fit` / `1to1`; any other value selects the hidden
  `inbetweenzoom`. Conf: S.
* The slideshow view has its own variant of the zoom slider (`editoneup/sszoomsliderclip`, `editoneup.tre:68-69`); its
  geometry is not documented here (see [`../features/viewer-and-slideshow.md`](../features/viewer-and-slideshow.md)).
  Conf: S.

---

## 14. Histogram and camera-information panel (`nerdview`)

The panel is **docked inside the left drawer** (it slides out with it), not floating over the canvas. Coordinates in the
table are relative to the panel's own top-left corner.

| Element | x | y | w × h | Notes | Conf |
|---|---:|---:|---|---|---|
| `nerdview` document | 0 | 0 | **238 × 144** | `nerdview_container`: `XConstraint 0,0,LEFTDRAWEROFFSET,20`, `YConstraint 1,1,-95` – left = drawer left + 20 (right = +258), bottom = **95 px above the window bottom**, so its top is 239 px above the bottom, below the controls column (which ends 270 px above the bottom) | S |
| `nvhead` header "Histogram & Camera Information" | 13 | 4 | 100 × 11 | `m_displayfont14`; the string exists in English only (not translated in the HU build) | S |
| `histoback` / `histo` | 13 | 25 | **213 × 59** | `histo` is centred on `histoback`; source = the displayed preview image (`histogram(editpanel/previewimage)`) | S |
| `detail1` (left text column) | 13 | 82 | 138 × 41 | | S |
| `detail2` (right text column) | 157 | 82 | 69 × 41 | 6 px gap between the columns; 138 + 6 + 69 = 213 | S |

* **Drawing:** the program renders a **256 × 70** bitmap (one column per bin) and scales it into the 213 × 59 box
  (×0.832 horizontally, ×0.843 vertically). Normalization is to the **mean** bin count, not the peak: column height =
  `count · 70 / (3N/128)`, where N = number of pixels; i.e. an average bin is 11.67 px and 6× the average reaches the full 70 px;
  heights are clipped at 70 per channel. The three channels are **added**: each adds `0x55` (85) to its own colour
  component and to alpha. Result: one channel = saturated colour at 33 % opacity; two = half-brightness mix at 67 %; all
  three = opaque dark grey `#555555`. Conf: S.
* **Text block** (below the plot; the Windows build has no font macro for it, i.e. the system default font, the Mac build
  uses `m_displayfont11`): seven format strings `il_NerdView::1…7`: "No EXIF data available." ·
  `%1$s\nFocal Length: %2$3.1fmm\n` · `(35mm equivalent: %3.0fmm)\n` · `1/%ds\n` · `%2.1fs\n` · `f/%3.1f\n` ·
  `ISO: %2d`. Left column: camera name + focal length (+ 35 mm equivalent); right column: shutter time (the two time
  formats are presumably for fractions of a second resp. longer exposures – inferred), aperture, ISO. There is
  **no flash line**. Conf: S.
* **Visibility.** The panel is not hidden by default. A 14 × 14 hidden hit area `thumbui/histogram` at (375, 316)
  exists in the root and a 37 × 22 switch `editpanel/histogram` is fully commented out; **the shipped UI shows no
  histogram button**. Conf: S.

---

## 15. Video control bar (`video_control_bar.tre`)

Shown when the edited item is a video; `#include`d into `editpanel.tre`. The canvas bottom moves up by **39 px**
(`Handler varbutton movieparenty -39`). `video_control_container` is 42 px high, `XConstraint −6/+6` (6 px wider than the
canvas each side), hidden by default. The bar has **19 elements**:

| Group | Elements |
|---|---|
| trimming | `trimslider`, `trimruler`, `lefttrim`, `righttrim`, `startthumb`, `endthumb` |
| scrub | `moviescrubslider_container` (`scaleslider`), `time` (font `m_systemfont11`, centred), `sliderbaseL/C/R`, `thumb` |
| volume | `volumeslider_base`, `volumeslider`, `volumethumb` |
| buttons | `setin` – tooltip "Create a new starting point"; `setout` – "Create a new ending point"; `moviemode1` – "Play full screen" (icon `fullscreen_icon`) |
| frame | `controlbar`, `moviecontrolsclip` |

Marker captions (HU): "Kezdőpont"/"Végpont" (`filter_moviestart_label0`/`filter_movieend_label0`). The tooltips exist
in English only, even in the HU build. Pixel geometry of the bar is not given in the sources (`?`). Conf: S.

---

## 16. Resize and anchoring behaviour

| Anchor | Effect | Conf |
|---|---|---|
| `LEFTDRAWEROFFSET` | variable used by every element of the left drawer; the collapse button (`Handler varbutton LEFTDRAWEROFFSET 0 -279 1 editpanel/previewimage`) toggles it between **0** (open) and **−279** (collapsed). `insetleft`'s left edge = `LEFTDRAWEROFFSET` + 279, so the canvas starts at 279 (≈ 280) when open and 0 when collapsed | S |
| `RIGHTDRAWEROFFSET` | 0 (right drawer closed) or −280 (open); `insetleft`'s right edge = window right + this value | S |
| `insetleft` bottom | window bottom − 92 | S |
| left panel | fixed 280 px wide; does not stretch; its controls keep fixed offsets from the panel's left edge (`m_offsetLT`) – so *x* is normative | S |
| Undo/Redo | bound to the panel bottom (`m_offsetB`, 2 px) | S |
| `editcontrols` | bottom 270 px above the window bottom | S |
| histogram | bottom 95 px above the window bottom; slides with the drawer | S |
| top bar | centred over `insetleft`; Back to Library glued to the window's left (+10) | V |
| straighten bar | horizontally centred, 10 px above the canvas bottom | S |
| zoom group | glued to the bottom-right of `editbase` | S |
| video bar | child of the canvas; canvas bottom −39 px | S |

Minimum window size and any layout change below it are not documented (`?`).

---

## 17. Dialogs raised by the editor (summary)

Full texts and behaviour: [`dialogs.md` §4.6](dialogs.md#46-editor-confirmations).

| Dialog | Trigger | Buttons |
|---|---|---|
| **Choose Edits** (`CThumbUI::Confirm2up*`) | leaving 2-up mode when both halves hold different edits: "The same image has two different edits. Which one would you like to keep?" | Left / Right (or Top / Bottom) + Cancel; check box "Don't ask again, always use the selected image" |
| **Confirm Edit** (`IDS_ENDEDITMODALITY_*`) | switching away from a modified modal tool (crop, retouch, redeye, text) | Apply Changes / Discard Changes / Cancel; check box "Don't ask me again, always apply changes." |
| App-exit edit prompt | closing the program with an open modified tool: "Apply changes to current image before proceeding?" | Apply Changes / Discard Changes / Cancel |
| Add Custom Aspect Ratio | Crop ▸ aspect menu ▸ "Add custom ratio…" | OK / Cancel (§8.1) |

---

## 18. Source contradictions and corrections

| Topic | Conflict | Used here |
|---|---|---|
| Number of tabs | PicasaPy's design has seven; the original has five | **5** |
| Reset button width (Crop) | an audit says full panel width; the resource says 98 × 28 centred | resource |
| Vignette tab | first assigned to tab 3; later corrected to tab 5 | tab 5 |
| Icon *y* | respack *y* = 49 / design centre | runtime centring (§4) |
| "Shared tool bar for four tools" | disproved; Straighten only | §12 |
| `LEFTDRAWEROFFSET` default | one note says "default 279"; the collapse handler toggles 0 ↔ −279 with 279 as the constant offset in `insetleft` | §16 |
| Histogram placement | an older note said the panel floats over the canvas, anchored to the drawer's right edge; the constraints show it is docked in the drawer | §14 |
| "I'm Feeling Lucky" | earlier called "equalize" | `enhance` = I'm Feeling Lucky |
| Effect-tile badge | earlier read as carrying a number | no number |

## Open questions

1. **Editor bottom strip and status/hint line.** The strip's own pixel geometry (heights, button spacing) and whether the
   editor has a separate hint/status line are not documented in the sources; only the zoom group is.
2. **English names/tooltips of tabs 3–5** and the English captions of the crop-aspect presets.
3. **Video control bar geometry** (rectangles of the 19 elements) and the minimum window size / reflow below it.
4. Whether the first-column x of the Basic Fixes tiles (37 / 118 / 198) are exact runtime values or design-canvas values
   only (they are treated as normative here).
5. Precise values of *r* in the zoom formula at run time (inferred as actual ÷ fitted size).
6. Behaviour of every tool-panel button when disabled (the disabled look is the generic 25 % alpha, see
   [`dialogs.md` §14](dialogs.md#14-button-menu-and-control-rendering)).

## Screenshots (planned)

* `editor-basic-fixes.png` – Basic Fixes tab, 1920 × 1200 window, 100 % DPI, EN UI; measure tile columns, label
  positions, fill-light row.
* `editor-tuning.png`, `editor-effects-1.png`, `editor-effects-2.png`, `editor-effects-3.png` – the other tabs
  (record the English tab tooltips).
* `editor-effect-parametric.png` – an effect with sliders open (e.g. Soft Focus), showing the blurred other tabs.
* `editor-crop.png`, `editor-crop-aspect-menu.png`, `editor-redeye.png`, `editor-retouch.png`, `editor-text.png`.
* `editor-topbar-1up.png`, `editor-topbar-2up.png` – the control bar in one-up and 2-up mode with filmstrip at both
  ends of a folder (empty outer slots).
* `editor-straighten.png` – overlay bar with the slider, OK / Cancel.
* `editor-bottom-strip.png` – bottom tool strip with the zoom group at three slider values (0, 0.5, 1).
* `editor-histogram.png` – drawer bottom with the histogram and EXIF text (with and without EXIF).
* `editor-video.png` – video control bar.
* `editor-collapsed-drawer.png` – drawer collapsed, canvas full width (to measure the reflow).
