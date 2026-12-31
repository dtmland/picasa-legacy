# Photo Tray (the "Selection" tray)

The **Photo Tray** (internal name `scratch`, label **"Selection"**) is the
gathering area at the bottom left of the Picasa 3.x library window: a strip of
small square thumbnails of the photos the user has selected or *held*, three
small icon buttons beside it, and – to the right of the tray – the row of
output buttons (Print, E-mail, Export, …) that act on the tray contents. This
page describes the layout, the thumbnails, the buttons, the folder/album token,
the tray context menu, the two "clear" confirmations, drag and drop, the output
button row and the "Add to Album" menu. Where the tray sits in the whole bottom
bar is in [library-window.md §8](library-window.md#8-bottom-bar-and-activity-indicator);
colours and fonts are in [design-tokens.md](design-tokens.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY] (picasa-keptalca, konyvtar-ablak-meretek, picasa-fo-ablak-elrendezes, design-guide,
         ui-audit-mainwindow, picasa-respack-format), [OBS] (measurements on 1920×1080 and 1918×1030
         screenshots of an original Picasa 3.9 UI), [BIN] (disassembly of Picasa3.exe 3.9.141)
```

All sizes are **px at 100 % DPI**. Sizes come from the resource-pack layer
rectangles (pixel-exact) and anchors from the `.tre` layout constraints
(normative); see [README §3](README.md#3-how-geometry-is-specified-and-derived).
Conf tags: `V` verified, `S` single source, `I` inferred, `?` unknown
([conventions](../00-conventions-and-sources.md)).

```text
bottom bar: 105 px high, window width W, split point S = 0.365 · W
x=0                                     S                                            W
┌───────────────────────────────────────┬──────────────────────────────────────────┐
│ blue info strip (20 px band)          │ ★  ↺  ↻                                  │
│ ┌──────────────────────────────┬────┐ │ [upload slot]  [Print][E-mail]…[More…]   │
│ │ scratch strip: square thumbs │hold│ │                output row: S+140 … W−10  │
│ │ (label "Selection" behind)   │clr │ │                                          │
│ │                              │add │ │                                          │
│ └──────────────────────────────┴────┘ │                                          │
└───────────────────────────────────────┴──────────────────────────────────────────┘
  tray frame x 5 … S−15; the right 50 px of the frame carry the three buttons
```

## 1. Identity and persistence

| Item | Value | Conf | Source |
|---|---|---|---|
| Internal name | `scratch` (layout `scratch.tre`, host elements in `thumbui.tre`) | V | [PPY:picasa-keptalca.md] |
| Label | "Selection" (`scratchlabel`, `Text`, font macro `m_displayfont14`, `m_centerXY`, 205×19 on the canvas) | V | [PPY:picasa-keptalca.md], [PPY:picasa-fo-ablak-elrendezes.md] |
| Role | A "gathering workspace": the current photo selection of the library plus *held* items; the output buttons act on it | S | [PPY:picasa-keptalca.md] |
| Position | Left 36.5 % of the bottom bar, bottom-anchored | V | [PPY:picasa-fo-ablak-elrendezes.md] |

### 1.1 The tray is not persisted

The tray contents live in memory and are **lost when Picasa exits**. Three
independent negative checks:

| Looked for | Where | Result |
|---|---|---|
| a `]scratch` (or any tray-like) token | a real `albumdata_token.pmp` of 2371 lines | none; exactly **seven** non-`]album:` tokens exist: `]star`, `]screensaver`, `]updated`, `]history:email`, `]history:upload`, `]unknownface`, `]search` |
| a tray file | the real `Picasa2` profile folder | none; only `cache`, `db3`, `ioqueue`, `runtime`, `tmp` and two log files |
| a `Preferences\…` key about tray/hold/scratch | the complete string table of the binary | none |

Conf: `V` for the token list and the folder contents (measured); the
"nowhere else" negative rests on the completeness of the string table. Rated
strong in the source. [PPY:picasa-keptalca.md §1]

## 2. Layout and anchoring

### 2.1 The `.tre` constraints

`XConstraint a,b,c` places edge *a* of the element (0 = left, 1 = right) at
fraction *b* of the parent's width plus *c* px (argument order: see
[README §4](README.md#4-anchoring-conventions)). Parent of the whole group is
the bottom-bar container `basecontrolset`; `S = 0.365 · W`.

| Element | Parent | Macros | Constraint | Meaning | Conf |
|---|---|---|---|---|---|
| `scratchback` (tray frame) | `basecontrolset` | `m_offsetB` | X `0,0,5` … `1,.365,-15` | left edge 5 px from the bar's left, right edge at S − 15; bottom-anchored, **81 px high** (20 + 81 + 4 = 105) | V |
| `scratch` (thumbnail strip) | `scratchback` | – | X `0,0,5` / `1,1,-50`; Y `0,0,5` / `1,1,-5` | inset 5 px left, **50 px kept free on the right** for the buttons, 5 px top and bottom | V |
| `scratchpadbase` | `scratchback` | `m_offsetLRB` | – | background fill of the tray (`#f8f8f8`) | V |
| `scratchlabel` | `scratchpadbase` | `m_displayfont14`, `m_centerXY` | – | "Selection", centred in the tray | V |
| `scratchhold`, `scratchclear` | `scratchback` | `m_buttontypecolor`, `m_offsetRT` | – | top-right anchored icon buttons | V |
| `addtobuttcon` | `scratchback` | `m_offsetRT` | – | top-right anchored drop-up button | V |

The `scratch.tre` author comment explains why the label is centred rather than
left-aligned: "I chose this dumb constraint because the tray can get so small that there's
no room for text". [PPY:picasa-keptalca.md §2.1, §17]

### 2.2 Resulting rectangles

| Item | At W = 1920 (from the constraints) | Measured | Conf |
|---|---|---|---|
| `scratchback` | x 5 … 685.8 | frame x 5 and x 683 (1920×1080, in the 20-shot series); x 5…684, y 947…1027 (1918×1030 shot, bar top y 927) | V |
| `scratch` strip | x 10 … 635.8 (**625.8 px** wide) | first cell boundary centre x 10.5 | V |
| Capacity | ⌊625.8 / 30⌋ = 20 per row and ⌊625.8 / 21⌋ = 29 per row | exactly the measured per-row maxima (§4) | V |
| Vertical budget | 20 (info-strip band) + 81 (tray) + 4 (bottom gap) = 105 | blue strip y 927…943, tray y 947…1027 (2 px of the window bottom clipped) | V |

[PPY:picasa-keptalca.md §15.3], [PPY:konyvtar-ablak-meretek.md §5]

### 2.3 Fills

| Element | Fill | Conf |
|---|---|---|
| tray (`thumbui/scratchpadbase`) | `#f8f8f8` | V |
| bottom-bar background (`thumbui/basepanel`) | `#e8e8e8` | V |

See [design-tokens §2.2](design-tokens.md#2-colours). [PPY:design-guide.md]

### 2.4 Z-order: thumbnails are drawn over the label

`scratchlabel` is a child of `scratchpadbase`, which is declared *before*
`scratch`; the strip therefore draws **over** the label. Observed proof: in a
6-thumbnail screenshot the thumbnails hide the left part of the word
"Selection" and its end sticks out to the right of the images. The label is
**not hidden** when the tray is non-empty. V [PPY:picasa-keptalca.md §16]

## 3. The three tray buttons

Four controls live in the tray: the label and three icon buttons. The `Label`
lines of the buttons are **commented out** in the layout; they have no text,
only an icon and a tooltip.

| Control | Size (resource) | Icon | Tooltip (EN) | Notes | Conf |
|---|---|---|---|---|---|
| `scratchhold` | 34×22 | `scratchhold_icon` 9×12 (468 B in the pack); observed as a green pin | "Hold selected items" | keeps the selection in the tray (§5.2) | V (size), S (icon look) |
| `scratchclear` | 34×20 | `scratchclear_icon` 11×11 (593 B); observed as a red circle | "Clear items from the selection" | clears the tray (§5.2, §6.2) | V (size), S (icon look) |
| `addtobuttcon` | 34×22 | `dropup_icon` 16×18 + `addto_arrow` 7×4 (53 B in the pack); observed as a blue book with a drop-down arrow | "Add selected items to an Album" | `popuplist` opening **upward**, `customwidth 200`, `maxrows 0`; menu in §10 | V (size), S (icon look) |

* The pack contains only icons for these buttons (plus `#holdadorner`, §9).
* Position: the three buttons are stacked in a vertical column in the 50-px free
  strip at the right of the tray, `m_offsetRT`, **7 px from the right edge of
  `scratchback`**. Measured on the 1918×1030 screenshot: all three at
  x 644…677 (a second measurement on the 1920-wide screenshot gives 644…678);
  y 952…973 (hold), 973…993 (clear), 1001…1022 (add-to-album). V
* The icon looks come from a screenshot description (single source); the
  tooltips come from `thumbui_text.tre`. [PPY:picasa-keptalca.md §2, §2.1],
  [PPY:konyvtar-ablak-meretek.md §5], [PPY:ui-audit-mainwindow.md §5.1]

## 4. Thumbnails in the tray

### 4.1 Cell shape

The tray cells are **square** and the photo is **cropped to the centre** (not
stretched, not letter-boxed). Evidence: a portrait photo (816×1456, ratio 0.560)
appears as a 54×54 cell; normalised cross-correlation against the grid
thumbnail wins for centre-crop in 3 of 3 cases:

| Grid source | centre crop | full stretch | aspect-fit |
|---|---:|---:|---:|
| 75×138 (0.543) | **+0.587** | +0.214 | +0.055 |
| 77×138 (0.558) | **+0.900** | +0.589 | +0.466 |
| 90×138 (0.652) | **+0.902** | +0.673 | +0.041 |

Conf: V. [PPY:picasa-keptalca.md §15.1]

### 4.2 Measured size series (1920×1080, strip width ≈ 625.8 px)

The cell size shrinks as the item count grows, and the items wrap into more
rows. The per-row counts add up to the item count printed in the blue info
strip in all 16 cases.

| Items | Rows | Cell (content, px) | Pitch (px) | Per row |
|---:|---:|---|---:|---|
| 3 | 1 | 54 | 57.00 | 3 |
| 6 | 1 | 54 | 57.20 | 6 |
| 10 | 1 | 54 | 57.00 | 10 |
| 11 | 1 | 54 | 56.00 | 11 |
| 12 | 1 | 48 | 51.00 | 12 |
| 14 | 1 | 42 | 44.00 | 14 |
| 15 | 1 | 38 | 39.93 | 15 |
| 16 | 1 | 35 | 37.00 | 16 |
| 17 | 1 | 33 | 35.00 | 17 |
| 18 | 1 | 33 | 33.94 | 18 |
| 19 | 1 | 29 | 31.00 | 19 |
| 27 | 2 | 28 | 29.94 | 19 + 8 |
| 39 | 2 | 28 | 30.00 | 20 + 19 |
| 49 | 2 | 22 | 24.00 | 25 + 24 |
| 67 | 3 | 18–19 | 21.00 | 29 + 29 + 9 |
| 82 | 3 | 18–19 | 21.00 | 29 + 29 + 24 |

Measurement method: pixel classification (box background / frame shadow / photo
content), row bands from the per-row content ratio, cell boundaries from the
per-column content ratio; the fractional pitch is
`(last − first content pixel + 1 − cell width) / (count − 1)`. A plain
threshold-based background separation does **not** work (it measures the box
frame). Conf: V (16 observations).

### 4.3 Gap between cells

The gap is the **same horizontally and vertically** – the cell is square and
the pitch is the same in both directions:

| Shot (items) | Rows | Content | Column pitch | Row pitch |
|---|---:|---:|---:|---:|
| 67 | 3 | 18 | 21 | 21 (y 956 → 977) |
| 39 | 2 | 28 | 30 | 30 (y 957 → 987) |
| 49 | 2 | 22 | 24 | 24 (y 963 → 987) |
| 19 | 1 | 29 | 31 | – |

In the 67-item shot the row bands are y 956…974 (18) · gap 974…977 (3) ·
y 977…995 (18) · gap 995…998 (3) · y 998…1018. So the gap is 2 px at content
sizes 22–29 and 3 px at 18; whether it is a function of the cell size or comes
from distributing the remainder is not known. An earlier claim of "3 px between
rows and 0 between images" is **disproved**. V
[PPY:picasa-keptalca.md §18]

### 4.4 The cell-size formula is not known

The obvious model – "the largest `s ≤ limit` such that
`⌈n / ⌊W/(s+gap)⌋⌉ · (s+gap) ≤ H`" – was searched exhaustively
(`W` 560…720, `H` 52…90, limit 45…62, gap 1…4). With a ±1 tolerance on the
pitch **912 parameter sets** fit; with exact agreement **0** fit, and the
fractional pitches measure as integers, so the model is wrong, not the
measurement. **No formula is given.** The 16 observations above are the
specification until the layout routine of the `scratch` panel is decompiled.
`?` [PPY:picasa-keptalca.md §15.4]

### 4.5 Selection outline

A selected tray thumbnail has a two-colour outline taken from
`runtime/constants.ui` (a plain text file shipped with Picasa) – the **same**
tokens as the grid:

| Key | Value | Role |
|---|---|---|
| `thumbsel_color1` | `#009EFF` | outer ring |
| `thumbsel_color2` | `#FFFFFF` | inner ring |

The file's own comment gives the order ("color1 = outside; color2 = inside").
The ring width is not recorded. Observed: three thumbnails, the middle one
selected with a blue outline. V (colours), S (look)
[PPY:picasa-keptalca.md §19]

## 5. Selection and hold semantics

### 5.1 The tray has its own selection

The tray is a selection node of the same class as the photo grid
(`CSelectionNode`): items can be selected **within the tray**, and the tray
commands (Remove Selection, rotate, properties, …) apply to that selection. The
per-item state is held in flag bytes of each element:

| Field | Meaning |
|---|---|
| node `+0x32c` | element array |
| node `+0x330 >> 1` | element count |
| `[elem+0x59]` | *selected* flag |
| `[elem+0x5a]` | anchor / suppress flag – also used as the **exclusion** flag by the tray counter |
| `[elem+0x5b]` | focus flag |

The tray counter (`0x00716cb0`, 46 B) counts the elements whose `[+0x5a]` is 0,
i.e. the per-item state exists inside the tray and is not a mirror of the grid
selection. Conf: strong (screenshot + flag layout).
[PPY:picasa-keptalca.md §19.1]

### 5.2 Hold, Remove, Clear

| Command | Where | Behaviour | Conf |
|---|---|---|---|
| **Hold** (`ID_PICTURE_HOLDINPICTURETRAY`) | `scratchhold` button, tray context menu "Hold Selection" | keeps the selected photos in the tray (the tooltip is "Hold selected items") so they stay while the grid selection changes; the grid marks held photos with the hold badge (§9) | I (behaviour), V (command identity) |
| **Remove Selection** (`ID_REMOVE_SELECTION`) | tray context menu only | removes the photos selected *in the tray* from the tray; files are untouched | S |
| **Clear** | `scratchclear` button | empties the tray ("Clear items from the selection"); full-clear confirmation in §6.2 | I (trigger of the confirmation not traced) |

"Hold Selection" and "Add to Picture Tray" are the **same command**: the
internal id is `ID_PICTURE_HOLDINPICTURETRAY`, the user-visible label is
"&Hold Selection"; the name "Add to Picture Tray" does not exist in the text
store. The **tray context menu is the only menu** that carries Hold and
Remove (each label string has exactly one reference in the binary). V
[PPY:picasa-keptalca.md §12]

### 5.3 The folder / album token

When a whole **folder or album** is the current selection and the photo
selection is empty, the tray does **not** show thumbnails; it shows **one
token**: the cover photo with a blue pill label.

| Item | Value |
|---|---|
| Format | `%1$s - %2$d %3$s` (hyphen-minus) – e.g. "Folder Selected - 82 photos" |
| `%1$s` | "Album Selected" (the selection is an album) or "Folder Selected" (a folder) |
| `%2$d` | number of items |
| `%3$s` | "photo" (count 1) or "photos" |
| Fallback | "No selection" when there is no folder/album selection **or** the item count is 0 |
| Hungarian pack | "Kiválasztott album" / "Kiválasztott mappa", "fotó" for both singular and plural, "Nincs kijelölés" |

* **Trigger.** A type test, not a command: the `CThumbUI` setter
  (`0x0056bc10`) dynamic-casts the incoming selection to `CAlbumSelectionNode`
  (whole folder/album); only then is it stored at `CThumbUI+0xeac`. The
  condition function (`0x00563530`) is: album selection non-null **and**
  non-empty (mask `0xfffffffe` – bit 0 is ignored) **and** photo selection
  (`+0xea4`) empty. The setters are called from view switching, the main
  library view, navigation, "find selection for upload" and the collage – i.e.
  explicit **selection** actions, not merely "folder opened". Strong, not
  bit-exact (callers identified from their strings).
* **Never mixed.** The token occupies the whole tray canvas and excludes the
  thumbnail strip: the album layer rectangle equals the document bounds
  ((0,0)–(174,87)), and the strip is a clip on the same canvas. In 20 screenshots
  exactly one shows a token (without a grid); the other 19 show a grid without
  a token. V
* The text is composed by `CThumbUI::UpdateAlbumCover` (`0x0056ba10`, 498 B);
  "album or folder" is decided by `0x004461a0` (true = album), the same test
  that picks the context-menu title `&Album` (`ThumbUIOutput::AlbumMenu`) or
  `F&older` (`ThumbUIOutput::FolderMenu`).

| Layer | Rectangle (canvas) | Size | Notes |
|---|---|---|---|
| `scratch/docbounds` | (0,0)–(174,87) | 174×87 | |
| `scratch/album` | (0,0)–(174,87) | 174×87 | `m_scaleXY`, `m_hidden` |
| `scratch/albumsize` | (63,31)–(94,53) | 31×22 | inset 8 px on all four sides of `album` |
| `scratch/albumcover` | (63,31)–(94,53) | 31×22 | `m_centerXY`, `usealpha 1`, bicubic; a single cover photo, aspect-fitted, with a drop shadow |
| `scratch/albumlabel` | (45,30)–(165,52) | 120×22 | `m_centerXY`, `m_displayfont12`, text colour `#F5F5F5` |
| `scratch/highlight` | (45,36)–(165,52) | 120×16 | pill behind the label: `#2E72A1` at alpha 179/256 (69.9 %), −4/+4 px horizontally, +1 px vertically relative to the label, `round 2`, `predraw 1` |

On screen (1920×1080): pill x 251–392, y 979–995 = **142×17**, colour
RGB(107,153,186); cover x 309–337 = 29 px wide with a drop shadow. Over white
the pack's colour and alpha give RGB(109,157,189), i.e. ≤ 4 per channel from the
measurement. The pill height (17) matches the canvas value (16): the token is
not scaled; its **width grows with the text** (142 > 120), so 120 is a
placeholder. V [PPY:picasa-keptalca.md §17, §20 and the two later sections on the token condition]

## 6. Context menu, confirmations, guard message

### 6.1 Tray context menu (8 rows)

Opened by right-clicking a tray thumbnail (menu context `0x8b`); the full menu
catalogue with accelerators is in
[context-menus.md §12](context-menus.md#12-picture-tray-menu-context-0x8b-8-rows).
Built at `0x00732ee0` (entry table from `0xd6edc0`, once-only initialisation
guarded by a bit at `0xda038c`; caller `0x005e7d10`).

| # | Label (EN) | Label (HU) | Command id |
|---|---|---|---|
| 1 | `&View and Edit` | `&Megjelenítés és szerkesztés` | `AlbumPhoto::ID_PICTURE_VIEW` |
| 2 | `&Hold Selection` | `Kijelölés &megtartása` | `Tray::ID_PICTURE_HOLDINPICTURETRAY` |
| 3 | `&Remove Selection` | `Kijelölés &eltávolítása` | `Tray::ID_REMOVE_SELECTION` |
| 4 | `R&otate Clockwise` | – | `AlbumPhoto::ID_PICTURE_ROTATECLOCKWISE` |
| 5 | `Rotate &Counterclockwise` | – | `AlbumPhoto::ID_PICTURE_ROTATECOUNTERCLOCKWISE` |
| 6 | `&Locate on Disk` | `&Keresés a lemezen` | `FolderPhotoWin::ID_FILE_LOCATEONDISK` |
| 7 | separator | – | – |
| 8 | `Propert&ies` | `T&ulajdonságok` | `AlbumPhotoWin::ID_PICTURE_PROPERTIES` |

* The `Tray::` namespace has exactly **two** command ids; the other six rows
  come from other namespaces. An earlier note that the menu "has exactly two
  commands" is wrong.
* The record field `+0x0a` = `0x9ca0` is **not** a command id (the same value
  appears in the "&Add to Album" record); do not derive an id from it.
* Open: the shared secondary pointer of rows 4 and 5 (`0xc8d794`) and the flag
  bit of row 6 are not interpreted.

V [PPY:picasa-keptalca.md §3, §12]

### 6.2 Two different "clear" confirmations

| Key | English text | Buttons | Conf |
|---|---|---|---|
| `IDS_CLEARTRAY` | "This will clear your entire tray. Are you sure you want to do this?" | `IDS_CLEARTRAY_YES_BUTTON` "Clear Tray" | V (text) |
| `il_ClearFromTray` | "Would you like to clear your old held items from the tray?" | `il_ClearFromTrayYesButton` "Clear Tray" / `il_ClearFromTrayNoButton` "Don't Clear" | V (text) |

The first is the full clear. The second is a **separately offered clean-up**
and is **not** the confirmation of the Clear button – the two must not be
merged. Hungarian: "Törlés a tálcáról" for the yes button.

**"Old" is not time-based.** The check (`0x00571e50`, 2352 B) compares the
number of non-excluded tray items with a remembered number and asks only if the
count has **grown**:

```text
0x00571f03  cmp edi, [ebx+0x3194]     ; edi = non-excluded item count (0x00716cb0)
0x00571f09  jbe 0x571f97              ; not larger -> no question, silently refresh
0x00571f97  mov [ebx+0x3194], edi     ; remembered count := current count
```

| Field | Meaning |
|---|---|
| `+0x3190` | flag "something to clean up" (written at `0x005727e0`, `0x00571ef8`) |
| `+0x3194` | the **last remembered item count** (the threshold) |
| `+0x3198` | latest result of `0x00716d10` |

A snapshot of the count is taken by `0x005727e0`. There is **no timestamp,
timer or threshold constant**: "old held items" means items that were already
in the tray before the count grew. V [PPY:picasa-keptalca.md §4, §13]

### 6.3 Guard message

`IDS_MUST_SELECT`: "You must have images in the Picture Tray to do this."
(Hungarian: "A művelet elvégzéséhez a képtálcán elemeknek kell lenniük.") It is
shown when a tray-based command (slideshow, timeline, …) is invoked with an
empty tray. It is distinct from `IDS_MUSTHAVESELECTION` and
`IDS_NEEDS_SELECTION`, which concern the grid selection. V
[PPY:picasa-keptalca.md §5]

## 7. Drag and drop

The tray (the selection node) is a **drag source**. Mechanism:

| Item | Address | Evidence |
|---|---|---|
| drag-source node class `ytDragNode` | vtable `0x00ce5b9c` | RTTI |
| `DoDragDrop` wrapper | `0x00aa1fb0` (700 B) | the 30th vtable slot of `ytDragNode` (no direct callers) |
| system bridge `CSysDragDrop` | vtable `0x00ce5c94` | RTTI |
| shell formats | `0x005378e0` | Shell IDList Array, FileGroupDescriptor, FileContents, FileName, Preferred DropEffect, UniformResourceLocator, Net Resource, Embedded Object |

The `ytDragNode` constructor (`0x00aa1b90`, 179 B) is called from **exactly
three** places in the whole program:

| Call site | Enclosing function | Owner |
|---|---|---|
| `0x005b97b5` | `0x005b9700` (1122 B) | `filmeditstrip` – the movie editor's filmstrip |
| `0x008607fc` | `0x008606d0` (778 B) | `CollageNodeHandler` – the collage tiles |
| `0x0071ac84` | `0x0071abc0` (1008 B) | the `CSelectionNode` module – i.e. **the selection = the tray** |

The third is identified from the RTTI neighbourhood (the `CSelectionNode`,
`CAlbumSelectionNode` and `CFoundFaceSelectionNode` vtables and the tray
counters sit in the same address range), not from a name on that function:
strong, not verified. Drag nodes are created **in code**; no element in the
resource pack has the type `Dragnode` (of ~1700 layers: `text` 263,
`superbutton` 259, `rect` 200, `button` 145, `clip` 128, `docbounds` 99,
`buttcon` 87, `static` 71 …), so they cannot be found in the `.tre` files.

Two misleading leads, closed:

1. `ytSelectionDragHandler` / `SelectionDragCreator` / the `selectiondrag`
   handler are **not** photo drags: in the `.tre` it sits on
   `editpanel/cropselection`, `editpanel/addfaceselection` and `nav/` – it is the
   **rubber-band** drag inside an image.
2. "Confirm Copy" / "Confirm Move" is **not** an Explorer-drop confirmation; it
   belongs to `CThumbUI::MoveFilesToAlbumFolder::1` / `::2` (the internal copy or
   move into an album folder): "Are you sure you want to copy the file(s) to %s ?",
   "This folder already contains files with the same name. Would you like to
   rename or skip these files?".

V (mechanism, three call sites, two closed leads); drag threshold, cursor and
drop targets are not measured (see Open questions).
[PPY:picasa-keptalca.md §14]

## 8. Output button row

To the right of the green upload slot the bottom bar carries the **output
button row**: actions that operate on the tray contents. Host: `thumbui/outputs`,
type `rect(0, outputlayout)`, **424×29** on the canvas ((373,480)–(797,509)),
starting at **S + 140** and ending at W − 10.

### 8.1 One cell template, nine buttons

`outputlayout` is a single **cell template** that the container instantiates:

| Element | Rectangle | Size |
|---|---|---|
| `outputlayout/docbounds` | (0,0)–(59,40) | 59×40 |
| `outputlayout/overflowcontainer` (type `overflow:`) | (0,0)–(59,40) | 59×40 |
| each of the nine buttons | (2,2)–(57,38) | **55×36** |
| `outputlayout/separator` | (28,8)–(30,35) | **2×27** (centred horizontally, 8 px from the top, 5 px from the bottom) |

All nine buttons have the same rectangle. In `outputlayout.tre` every button is
a child of `outputlayout/overflowcontainer`, which is a child of `root`.
V [PPY:picasa-keptalca.md §11, §21.1]

### 8.2 Order, labels and tooltips

Declared order (also the visible order): **print → email → export → shop →
hello → blog → collage → movie → more**.

| Element | Label (EN pack) | Label (HU) | Tooltip (HU pack; gloss) |
|---|---|---|---|
| `pbutton` | Print | Nyomtatás | print the photos in the tray |
| `ebutton` | E-mail | E-mail | send the photos in the tray by e-mail |
| `folderbutton` | Export | Exportálás | copy the photos in the tray into a folder on the hard disk |
| `orderbutton` | Shop | Vásárlás | order prints and other products from an online provider |
| `sharewith` | Hello | Hello | send the photos in the tray to Hello |
| `blogger` | Blogger | Blogger | upload photos to Blogger |
| `collage` | Collage | Kollázs | make a photo collage of the selected pictures |
| `makemovie` | Movie | Mozgófilm | create a movie presentation from the selected items |
| `morebutton` (`buttcon`) | More… | További lehetőségek... | EN: "Click here for more options" |

Hello and Blogger belonged to Google services that no longer exist. Print,
Export and the collage/movie buttons are described in
[print.md](../features/print.md),
[export-and-sharing.md](../features/export-and-sharing.md),
[collage.md](../features/collage.md) and [movie.md](../features/movie.md).

**Do not take the order from the button definition file.** The core button set
is `buttons/core-lh2.pbz` – a ZIP archive of nine `.pbf` XML files
(`<button id= type="static|dynamic">`, `<placement>`, `<label>`,
`<icon name= src="runtime"/>`, `<tooltip>` in 19 language variants). Its
`<placement>` numbers (webupload 1.0, ebutton 2.0, pbutton 3.0, folderbutton
4.0, orderbutton 5.0, blogger 6.0, collage 7.0, sharewith 9.0) give a
**different** order: they are the insertion order of extension buttons, not the
base layout. V [PPY:picasa-keptalca.md §7]

### 8.3 Pitch is 55, not 59

The horizontal step of the row is the button's **laid-out width, 55 px**; the
59×40 is only the size of the `docbounds` graphic.

* Measured on the 1918-px-wide screenshot: label centres 867.5 · 922.5 · 977.5
  (pitch 55); the first button centre is S + 140 + 55/2 = 867.5; there are **no
  gaps** between buttons. V
* In the layout routine (`0x00597f80`) the accumulator advances, at the end of
  the loop (`0x0059883e`–`0x00598863`), by the child's own laid-out width
  (`x1 − x0`), not by `cellwidth`.
* The container declares `Property cellwidth 50` and `Property cellheight 52`
  (`outputlayout/overflowcontainer: root`, `m_offsetT`, `m_scaleX`). The
  property setter `0x00597390` stores `cellwidth` at `+0x274` (dword,
  `0x00597549`), `cellheight` at `+0x278` (`0x00597611`) and `center` at `+0x29c`
  (byte). The layout reads `cellwidth` at `0x0059862c` (0 → the child's own
  width), but the cursor does not step by it. Which rectangle receives the 50 is
  **not** read back (`?`).

[PPY:picasa-keptalca.md §11 "stepping", konyvtar-ablak-meretek.md §5]

### 8.4 Icons

| Icon | Size | Distinct colours | Main-ink pixels |
|---|---|---:|---:|
| `export7_icon` (More…) | 13×7 | 1 | 49 |
| `collage_icon` | 16×15 | 3 | 136 |
| `pbutton_icon` | 15×12 | 3 | 97 |
| `blogger_icon` | 17×19 | 5 | 134 |
| `folderbutton_icon` | 17×13 | 6 | 159 |
| `orderbutton_icon` | 13×11 | 6 | 57 |
| `default_icon` | 16×15 | 8 | 175 |
| `movie_icon` | 17×15 | 9 | 198 |
| `ebutton_icon` | 16×11 | 11 | 45 |
| `earth_icon` | 17×17 | 15 | 99 |
| `sharewith_icon` | 40×21 | 279 | – (photo-like, not a pictogram) |

The main ink of every icon in the row is **`#69729B`** (RGB 105,114,155); the
others dilute it with anti-aliasing. The `export7_icon` is a solid upward
triangle ▲ in that single colour, **no anti-aliasing**, rows of width
1, 3, 5, 7, 9, 11, 13 px (49 px in total; row 6 is 13 px wide at x 0..12). The
orientation is not an assumption: the unpacking order was checked against two
icons with an unambiguous orientation (the folder icon's tab is top-left, the
printer icon's paper is on top). V [PPY:picasa-keptalca.md §21.3]

### 8.5 The "More…" overflow button

`morebutton` is a `buttcon` whose container type `overflow:`
(`COverflowContainer`, vtable `0x00c9221c`) hides buttons that do not fit the
424×29 strip.

* The click handler `0x005fe090` (150 B; dispatched from `0x005d9cc0` on the
  element name `outputlayout/morebutton`) does two things: it flips a state
  (`[morebutton+0x359]` is read and its inverse written to byte `+0x264` of the
  main-window object at `[+0xea0]`), and it **invalidates the layout cache** of
  `outputlayout/overflowcontainer` (`[+0x268] = 0xFFFFFFFF`, then virtual slot
  `+0x38` = `0x005978f0`). The `-1` is not a state: the layout routine compares
  the current child count with `+0x268` and skips the recalculation if equal; `-1`
  never equals a child count, so a recalculation is forced.
* Overflow detection: the layout (`0x00597f80`) measures each child (virtual
  `+0x20`), sums the widths (`0x00598053`) and compares with the container width
  (`0x00598061`); if everything fits, the short path runs, otherwise a strategy
  field (`[+0x28c]`) selects the layout.
* In the cell branch (`0x005986b0`–`0x005988d3`) the **X accumulator is constant
  and the Y accumulator grows for every child** (`0x00598858` adds to `[esp+0x30]`
  for each child): the overflowing buttons are stacked in **one vertical
  column** – not a second row, not a wider strip, not scrolling.
* "More…" therefore does not open a separate menu; it toggles the overflow
  container, as its tooltip says.

Conf: confirmed for the call chain and the two nodes involved; strong for the
vertical stack (the branch that reads `cellwidth`/`cellheight` is the only
reader, and the `.tre` sets exactly those two properties on this container).
Not measured: the source of `[+0x28c]`, the direction in which the column
opens (up or down), whether it covers other controls, and the reader of the
toggled state (`?`). [PPY:picasa-keptalca.md §22, §23]

### 8.6 `trayexec`: data-driven actions

The buttons do not each have a hand-wired handler. A function (`0x005dc890`)
whose string neighbourhood contains `action`, `foreach`, `trayexec`, `export`,
`export_message`, `uploader`, `provider`, `hybrid`, `hybridalbum`, `geolocate`,
`country`, `internal`, "Preparing images…" and `ExecuteAction::defaultmsg`
shows a declarative action system with named actions; `trayexec` is the scope
that makes an action work **on the tray contents**. Rated strong (string
context only; the dispatcher was not traced instruction by instruction).
[PPY:picasa-keptalca.md §8]

The string "Tray contains:" is **not** user interface: it belongs to the
built-in HTTP debug page `/uidebug` (`0x004c8350`, with `/focusalbum` and
`%s/thumb/%s.jpg?size=-%d`), which lists the tray as thumbnails. V
[PPY:picasa-keptalca.md §9]

## 9. Hold badge and the adorner family

`thumbui/#holdadorner` is a 438-byte layer of **10×10** (canvas x 87…97,
y 450…460). The `#` prefix in the resource language marks composite/overlay
elements. Its only reference in the binary is the one-time filler
(`0x007145c0`, global `0xd676c0`, 0x1b8 bytes, called from `0x00714990`) of the
cache of **adorner images** – overlay badges drawn on thumbnails:

| Offset | Resource | Offset | Resource |
|---:|---|---:|---|
| +0x00 | `thumbui/#holdadorner` | +0xc8 | `adorners/sync` |
| +0x28 | `adorners/shortcut` | +0xf0 | `adorners/suppress` |
| +0x50 | `adorners/star` | +0x118 | `adorners/dirty` |
| +0x78 | `adorners/web` | +0x140 | `adorners/movie` |
| +0xa0 | `adorners/geo` | +0x168 | `adorners/people` |

The hold badge is therefore a badge of the same family as the star, geo-tag,
web-upload and face badges; by name and by the command table it marks the
**held** state of a photo. The exact corner of the thumbnail cell where it is
drawn is **not found** (`?`). The other overlay icons of the grid are in
[library-window.md §6.5](library-window.md#65-overlay-badges-on-thumbnails).
V (family), I (meaning) [PPY:picasa-keptalca.md §6]

## 10. The "Add to Album" menu

The `addtobuttcon` button opens a **drop-up** menu. Event chain: the command
dispatcher `0x005d9cc0` routes `thumbui/addtobuttcon` to the button handler
`0x005fe130` (at `0x005da88a`); it prepares the dynamic album-target list with
`0x004b94a0` and calls `0x00664130` to process the menu rows. `0x00664130`
walks the input rows and then appends the **`New Album...`** row after them.

| Case | Observed menu | Conf |
|---|---|---|
| one photo selected, no own albums | `Screensaver` → `Starred Photos` → `New Album...` | measured run on the original; the raw frame is not available |
| one own album | `Screensaver` → `Starred Photos` → `Untitled` → `New Album...`, **no separator** | measured run on the original |
| several own albums | order among them not measured | ? |

The special-collection registration order in the code is `]star` (`Starred
Photos`) and then `]screensaver` (`Screensaver`) – **not** the visible order.
The string `--` appears in the code when the new row array is allocated
(`0x00664fb0`–`0x00664fd9`), but that does not prove a visible separator line;
the render meaning of the row flag `0x10` is also undecided.

| Menu row | Action | Conf |
|---|---|---|
| `Screensaver` | the `action/screensaver` branch of `0x005d9cc0` reaches `0x00531900`, which builds a photo list from the selection (for an album selection it warns about every image of the album); `0x00531a20` adds the list to the `]screensaver` target and writes `#db3\saverlist.txt` (`0x004755f0`); on success `0x00531ac0` may run the screensaver installer | strong; an on-disk example is not measured |
| `Starred Photos` | the special album token is `]star`; the `thumbui/startoggle` branch reaches `0x005e81e0`. Observed: for a selected, not yet starred photo the row writes `star=yes` into that photo's section of `.picasa.ini` (no backup hash) and the folder panel shows `Starred Photos (1)` and the thumbnail the star | measured; the already-starred case is not covered |
| own album row | adds the selection to that album (`albums=<token>` in the photo section; [picasa-ini](../storage/picasa-ini.md)) | S |
| `New Album...` | the `thumbui/makealbum` branch goes `0x00577c30` → `0x00577ea0` and opens the same **Album Properties** dialog (`0x006dc030`) as the toolbar path (`0x005eb810`); after OK the `Untitled` album is created with the selected photo, `[.album:<token>]` (`name`/`token`/`date`) in the ini and `albums=<token>` on the photo | measured |

An album-membership notifier (`0x004a51f0`) fires after the album token has
been processed when the `]album:` key resolves, the member list changed and the
photo object's listener field (`+0x3f8`) is non-zero; the listener's callback
was not traced.

**Button enabling is unknown.** The menu opens with one selected photo and no
own album, so an own album is not required. The handler inspects fields
`[this+0x10b0]+0x14` and a local of `0x004b94a0`, and `0x005683a0` calls the
state setter `0x009cd7e0` (zero argument) on `thumbui/addtobuttcon`, which writes
the control's byte `+0x20e` (`0x009cd80a`) – the meaning of that byte and the
complete enabling condition (selection, held items, number of albums) are
**not found**. The `.tre` entry only says `maxrows 0` and `customwidth 200`, no
conditional enabling. `?` [PPY:picasa-keptalca.md §24]

## Open questions

1. **Cell-size formula** of the tray strip (§4.4): the 16 measurements fit no
   simple model exactly; the gap (1–3 px) may be a function of the cell size.
   `?`
2. **Exact corner of the hold badge** on a thumbnail (§9) and its size relative
   to the cell. `?`
3. **Overflow column** (§8.5): direction (up/down), whether it covers other
   controls, the source of `[+0x28c]`, the reader of the toggled state, and
   which rectangle receives `cellwidth 50`. `?`
4. **`addtobuttcon` enabling predicate** and the meaning of control byte
   `+0x20e` (§10); order of several own albums; whether a separator row is
   ever shown. `?`
5. **Drag and drop details**: drag threshold, drag image/cursor, whether the
   tray accepts drops from the grid, which drop targets are supported. `?`
6. **Trigger of the full-clear confirmation** (`IDS_CLEARTRAY`) – assumed to be
   the Clear button – and the place where the "clear old held items" check is
   called. `?`
7. **Tray rendering at other DPI scales** and at other window widths than
   1918/1920: only 100 % DPI was measured. `?`
8. **Hover and pressed look** of the three buttons and the selection-ring width
   (only colours are known). `?`

## Screenshots (planned)

* `screenshots/tray-empty-1920.png` – empty tray, English UI, 1920×1080: label
  position, the three buttons (x/y), strip fill.
* `screenshots/tray-fill-series.png` – 1, 3, 10, 12, 19, 20, 39, 67 and 82 photos
  (cell size, pitch, row wrap – to find the cell-size formula).
* `screenshots/tray-selected-held.png` – tray with one selected thumbnail (ring
  width and colours) and the grid with hold badges (badge corner).
* `screenshots/tray-folder-token.png` – folder token and album token, one photo
  and several (pill size, text, cover shadow).
* `screenshots/tray-button-states.png` – hover and pressed state of Hold, Clear
  and Add-to-Album.
* `screenshots/tray-addto-menu.png` – the drop-up menu with 0, 1 and several own
  albums (separator, order).
* `screenshots/output-row-narrow.png` – the output row at decreasing window
  widths and with *More…* open (overflow column direction).
* `screenshots/tray-context-menu.png` – the 8-row context menu (bold default).
