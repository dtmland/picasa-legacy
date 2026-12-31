# GUI design tokens (original Picasa values)

The colours, fonts, icon and control sizes, spacings, timings and cursors of the
original Picasa 3.x desktop GUI, as far as they have been measured. Only values
of the **original** application are listed; values that a re-implementation
chose for itself are deliberately left out. Geometry of whole windows lives in
the per-window pages ([library](library-window.md), [right drawer](right-drawer.md),
[photo tray](photo-tray.md)); this page is the lookup table for the *atoms*.

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY] (design-guide, konyvtar-ablak-meretek, picasa-fo-ablak-elrendezes, picasa-respack-format,
         picasa-program-resources, picasa-keptalca, racs-nagyito, kek-info-sav, picasa-megjelenitesi-modok,
         ui-audit-mainwindow, ui-lefedettseg), [OBS] (pixel sampling of Hungarian-UI screenshots by the PPY authors)
```

## 1. Where an original value comes from

| Kind | Where it lives in Picasa | Reliability | Typical use |
|---|---|---|---|
| `constants.ui` | `[Picasa2]` section of `runtime/constants.ui` (46 live keys, 1723 bytes; `_win` / `_mac` variants – the `_win` ones apply on Windows) | Authoritative – a file shipped by Picasa | folder-panel row metrics and colours, lightbox gutters, selection frame colours |
| Resource-pack layer header | `respack.yt` `layer:` entry: `int16 x0,y0,x1,y1` rectangle, opacity, encoding | Authored geometry; pixel-exact for **sizes** (see [README §3](README.md#3-how-geometry-is-specified-and-derived)) | control sizes, icon sizes, solid-fill colours of background layers |
| Layout macros | `.tre` files, e.g. `fontmacros_win.tre`, `macros.tre` | Authoritative | font family/size/weight/tracking/leading, hidden/offset behaviour |
| Executable constants | Values in `Picasa3.exe` read from the disassembly | Authoritative for the build analysed | tooltip delay, fade times, colour constants of display modes |
| Pre-rendered font caches | `*.ytf` files bundled with the application | Authoritative for glyph advances | text metrics |
| Screenshot sampling | Pixel colours / distances measured on 1920×1080 screenshots of the Hungarian UI (Picasa 3.9) | Observed, single source (`S`) | sampled colours, info-bar colour, gaps |

Confidence tags are those of [`../00-conventions-and-sources.md`](../00-conventions-and-sources.md)
(`V` verified, `S` single source, `I` inferred, `?` unknown). All pixel values are
**px at 100 % DPI**.

## 2. Colours

### 2.1 `constants.ui` – folder panel, lightbox and selection colours

| Key | Value | Meaning | Conf | Source |
|---|---|---|---|---|
| `alist_bgcolor` | `#F3F3F3` | folder-panel background | V | [PPY:design-guide.md] (also sampled) |
| `alist_hicolor_win` | `#83A7BD` | hover / highlight tone of a folder-panel row | V | [PPY:design-guide.md] (constants.ui + sampled) |
| `alist_hicolor2_win` | `#E5E2DA` | secondary highlight | S | [PPY:design-guide.md] |
| `alist_selcolor_win` | `#25648B` | **actual selection** of a row (darker blue; distinct from hover) | S | [PPY:design-guide.md] |
| `alist_dragcolor` | `#82A6BD` | drag-target row | S | [PPY:design-guide.md] |
| `alist_catcolor` | `#EDEAE4` | category-header background | S | [PPY:design-guide.md] |
| `alist_scatcolor` | `#25648B` | selected category header | S | [PPY:design-guide.md] |
| `alist_stickycolor` | `#EAE7DC` | "sticky" (pinned) section header | S | [PPY:design-guide.md] |
| `alist_dotcolor` | `#BEBEBE` | separator dots | S | [PPY:design-guide.md] |
| `alabel_fldrcol`, `alabel_albumcol` | `#e2e2e2` | folder / album label base | S | [PPY:design-guide.md] |
| `alabel_fldrhicol`, `alabel_albumhicol`, `alabel_hicol` | `#f2f2f2` | label hover | S | [PPY:design-guide.md] |
| `alabel_lighttext`, `alabel_darktext` | not recorded | light/dark label text colours exist | ? | [PPY:design-guide.md] |
| `alayout_titleColor` | `#634B45` | folder title in the lightbox | S | [PPY:design-guide.md] |
| `thumbsel_color1` | `#009EFF` | selected-thumbnail frame, **outer** colour (azure) | S | [PPY:design-guide.md] |
| `thumbsel_color2` | `#FFFFFF` | selected-thumbnail frame, **inner** colour (white) | S | [PPY:design-guide.md] |
| `publishtoweb_color` | `#0000FF` | **dead key** – no consumer found; do not read it as a link colour | S | [PPY:design-guide.md] |

Notes:

* The folder list uses **three** blues, not one: hover `#83A7BD`, selection
  `#25648B`, drag target `#82A6BD`. A screenshot of a selected row shows the
  hover tone `#83A7BD` with white text; the reason for that discrepancy with
  `alist_selcolor_win` is not resolved (open question 1).
* `constants.ui` has further numeric keys (e.g. `alabel_iconoffsety = 8`) whose
  role was not verified individually.

### 2.2 Solid fills of background layers (resource pack)

Only true background layers (`rect`, `decrect`, `static`) carry a trustworthy
colour. For `clip`, `superbutton` and `buttcontainer` layers the stored colour
is often just a hit-test mask (purple, mustard yellow, …) and **must not** be
read as a UI colour.

| Layer | Colour | Used for | Conf | Source |
|---|---|---|---|---|
| `thumbui/basepanel` | `#e8e8e8` | chrome: toolbar band, menus, viewer side panel background | V | [PPY:design-guide.md] (respack + sampled) |
| `thumbui/scratchpadbase` | `#f8f8f8` | photo-tray background | V | [PPY:design-guide.md], [PPY:picasa-keptalca.md] |
| `headerpanel/headerbase0` | `#eaeaea` | lightbox (thumbnail grid) background; first layer of the folder header | V | [PPY:design-guide.md] |
| `headerpanel/headerbase1` | `#f8f8f8` | second layer of the folder header – a subtle gradient with `headerbase0`, not a flat fill | S | [PPY:design-guide.md] |
| People-panel base | `#e2e2e2` | background of the right-drawer People panel | S | [PPY:design-guide.md] |

Neutral greys (R = G = B) are not affected by the BGRA channel order of the pack.

### 2.3 Sampled colours (observed on screenshots)

Hungarian Picasa 3.9, 1920×1080, pixel sampling. All `S` (single source,
observed); a value may differ by ±1–2 per channel on other renderings.

| Token (descriptive name) | Value | Where | Notes |
|---|---|---|---|
| chrome background | `#e8e8e8` | toolbar, menus, viewer side panel | equals `thumbui/basepanel` |
| folder-panel background | `#f3f3f3` | left panel | equals `alist_bgcolor` |
| folder-panel section header | `#e1e4e7` → `#eef0f2` | collection header bar | slight vertical gradient |
| folder-panel selected row | `#83a7bd` | full-width row, white text | equals the *hover* tone of `constants.ui` |
| lightbox background | `#eaeaea` | thumbnail grid | equals `headerpanel/headerbase0` |
| folder title | `#634b45` | lightbox folder header (Georgia, serif) | equals `alayout_titleColor` |
| thumbnail card | `#ffffff` | white frame around a thumbnail, 5 px padding | |
| thumbnail border | `#d9d9d9` | 1 px border of the card | |
| selected thumbnail | `#009eff` | frame, 2–3 px, bright azure | two-tone with white inside (`thumbsel_color1/2`) |
| info bar | `#568fb7` | solid blue strip above the tray, white bold text (~12 px) | see [library-window §9](library-window.md#9-blue-info-bar) |
| tray background | `#f8f8f8` | photo tray | equals `thumbui/scratchpadbase` |
| green action button | `#3b8f00` | the large "upload" button in the bottom bar | |
| viewer background | `#808080` | single-image viewer area (plain mid-grey) | |
| viewer filmstrip bar | `#dcdcdc` | strip at the top of the viewer | |
| editor tool-tab bar | `#cac5bc` | tab strip of the editor tool panel | |
| year separators | `#8a8a8a` | plain grey year labels in the folder panel (older measurement of the label colour: `#7a776f`) | the two measurements disagree slightly; both single-source |

### 2.4 Other colour constants

| Colour | Where | Conf | Source |
|---|---|---|---|
| `#69729B` | main ink of all output-button icons (Print, E-mail, Export, …) in the bottom bar | S | [PPY:picasa-keptalca.md] |
| `#4A904E` | dominant colour of the editor `ok_icon` (after the BGRA channel-order fix) | S | [PPY:ui-audit-editor.md] |
| `#A14B52` | dominant colour of the editor `cancel_icon` | S | [PPY:ui-audit-editor.md] |
| `#2E72A1` at alpha 179/256 (69.9 %) | "selected folder/album" pill in the tray token | S | [PPY:picasa-keptalca.md] |
| `#F5F5F5` | text colour of the tray folder-token label | S | [PPY:picasa-keptalca.md] |
| `#FF7F7F` | exe constant: *overflow* marker – pure-white pixels are repainted this colour in the "Show overflow pixels" display mode | S | [PPY:picasa-megjelenitesi-modok.md] |
| `#9B7D63` | exe constant: sepia overlay colour | S | [PPY:picasa-megjelenitesi-modok.md] |

### 2.5 Icon-colour coding in the folder panel

The left panel encodes the **type** of an entry by the colour of its icon
(original behaviour): folder = blue, album = orange, special album = green,
project = purple, tag = grey. The disk-folder icon `icons/folder` is **17×15 px
and blue**, not gold. [PPY:design-guide.md] — `S`. (A claim that it was "gold" was
corrected by the same source.)

## 3. Typography

All text in the original is rendered from **pre-rendered bitmap glyph caches**
(`*.ytf`, §3.3); the font is named in `.tre` macros.

### 3.1 Font macros (`fontmacros_win.tre`)

| Macro | Family | Size (pt) | Weight | Tracking | Leading | Other | Conf | Source |
|---|---|---|---|---|---|---|---|---|
| `m_buttonfontC` | Praxis Semi Bold/Heavy | 12 | 400 | −1 | 10 | centred; inner margins left 5 / right 5 | S | [PPY:picasa-respack-format.md] |
| `m_displayfont12` | Praxis Semi Bold/Heavy | 12 | 400 | −1 | – | e.g. the "Filters" label, the info strip, the tray token | V | [PPY:ui-audit-mainwindow.md] (win/mac files byte-identical) |
| `m_displayfont14` | Praxis Semi Bold/Heavy (same family) | 14 | – | – | – | tray label "Selection" | S | [PPY:picasa-keptalca.md] |
| `m_displayfont16` | family not recorded | 16 | – | – | – | right-drawer header title | S | [PPY:jobb-fiok-meretek.md] |
| `m_displayfont18_Reg` | Praxis LT Regular (inferred from the `_Reg` suffix and the bundled 18 pt file) | 18 | – | – | – | empty-state message of the grid | I | [PPY:racs-ures-allapot.md], [PPY:picasa-program-resources.md] |

* `fontleading` takes the values 10 (15 places in `fontmacros_win.tre`) and 15
  (1 place); `fonttrack` takes −1 (34 places) and −2 (1 place). The default
  leading, when a text element sets none, is 12. `fontleading` is stored in the
  text node at `+0x298` and ends up in the font cache as the line advance in
  pixels; `fonttrack` is stored at `+0x29c` and ends up as tracking.
  [PPY:picasa-megjelenitesi-modok.md] — `S`.
* `fontmacros_win.tre` and `fontmacros_mac.tre` define `m_displayfont12`
  identically (no platform difference). `V`.
* Georgia is used for the **lightbox folder title** (20 pt, `#634B45`,
  `alayout_titleFont` / `Size` / `Color`) and the **date line** below it
  (14 pt, `alayout_bodyFont` / `Size`). [PPY:design-guide.md] — `S`. A sampled
  screenshot suggests smaller on-screen heights (about 17 px title / 12 px date
  line) – the point-vs-pixel conversion has not been measured (open question 4).
* The folder-panel button font is `alabel_buttfont_win` = Praxis Semi Bold/Heavy,
  12. `S`.
* The base UI font of the viewer/side panels (a "system sans", Segoe UI-like,
  ~12 px) is only an observation from screenshots and has no source in the
  resource files: `?`.

### 3.2 Bundled fonts

Twelve `.ytf` files ship in `runtime`; the families and the sizes seen in the
file names are:

| Family | Sizes in file names | Notes |
|---|---|---|
| Helvetica Neue MediumCond | 14, 28 | advance ≈ 1.59 px per pt |
| Helvetica Neue Condensed | 20 | advance ≈ 1.577 px per pt |
| Praxis LT Regular | 18 | advance ≈ 1.935 px per pt |
| Praxis Semi Bold/Heavy | 11–18 (weights 400 and 700) | advance ≈ 1.946–2.038 px per pt |

(Sizes seen across all files: 11, 12, 13, 14, 16, 18, 20, 28.) `S`
[PPY:picasa-program-resources.md].

Measured Praxis 14 advances (px): `A` = 31 (weight 400) / 33 (weight 700);
`i` = 14 / 13; space = 12 / 13. `S`. A comparison of the `.ytf` glyph shapes
against open fonts gave no single winner (400 resembles Open Sans, 700 resembles
Archivo Narrow), so **no free substitute font is asserted**.

### 3.3 `.ytf` glyph-cache format

| Item | Value |
|---|---|
| File name | `<family>-<size>-<scale>-<weight>-<style>.ytf`, loaded through the format string `%s-%d-%f-%d-%d.ytf` |
| In-memory class | `ytFontCache` (612 bytes) |
| Header | `u32 100` (magic/version), size, weight, `u8` italic, `f32` scale |
| Record | 20 bytes: width, height, bearing, h-repeat, `u16` advance at `+0x10` |

`S` [PPY:picasa-program-resources.md]. Text *widths* used for layout (e.g. the
file-name truncation of the info bar) are computed through GDI
(`GetTextExtentExPointA`), not from the `.ytf` advances alone.

## 4. Sizes of recurring controls

| Control | Size (px) | Where | Conf | Source |
|---|---|---|---|---|
| small icon button | 14×14 | most common size in the pack; drawer header buttons, floating grid hit areas | V | [PPY:design-guide.md], [PPY:jobb-fiok-meretek.md] |
| output (bottom-bar action) button | 55×36 | Print / E-mail / … | V | [PPY:design-guide.md], [PPY:picasa-keptalca.md] |
| header button | 29×27 | | S | [PPY:design-guide.md] |
| list-header button | 29×22 | | S | [PPY:design-guide.md] |
| top-bar mode button (`fullview`, `albumview`) | 132×29 | | V | [PPY:konyvtar-ablak-meretek.md] |
| Import button | 111×22 | | V | same |
| new-album button | 29×22 | | V | same |
| view toggle buttons | 30×22 each | | V | same |
| view-options drop-down | 22×22 | | V | same |
| webcam button | 36×22 | | V | same |
| scrollbar | 16 wide (Mac 15) | custom control, see §4.2 | V | [PPY:ui-audit-mainwindow.md] |
| tray hold / clear / add-to buttons | 34×22 / 34×20 / 34×22 | | S | [PPY:picasa-keptalca.md] |
| bottom-bar toggle (People/Places/Tags/Properties) | 60×24 | | V | [PPY:konyvtar-ablak-meretek.md] |
| star / rotate buttons | 36×22 | | V | same |

### 4.1 Icon sizes

| Icon | Size (px) | Conf |
|---|---|---|
| `albumview_icon` | 17×15 | S |
| `newalbum_icon` | 19×14 | S |
| `importbutton_icon` | 27×14 | S |
| `webcambutton_icon` | 24×17 | S |
| `folderview_arrow` | 7×4 | S |
| `sbutton` icon | 16×14 | S |
| `timelinebutton` icon | 26×9 | S |
| `cdmode` icon | 20×15 | S |
| disk-folder icon `icons/folder` | 17×15 | S |
| `startoggle_icon0/1` | 17×17 | S |
| rotate icons | 11×15 | S |
| `loupe` icon | 23×16 | S |
| people / places / tags / properties toggle icons | 19×17 / 14×19 / 19×15 / 17×18 | S |
| `webupload_icon` | 18×14 | S |
| output-button icons: Print / E-mail / Export / Shop / Blogger / Collage / Movie | 15×12 / 16×11 / 17×13 / 13×11 / 17×19 / 16×15 / 17×15 | S |
| `export7_icon` ("More…" ▲) | 13×7 – a solid triangle with rows of 1,3,5,7,9,11,13 px (49 px), no anti-aliasing | S |
| `sharewith_icon` | 40×21 | S |
| `default_icon` / `earth_icon` | 16×15 / 17×17 | S |
| `hold` badge on thumbnails | 10×10 | S |
| tray hold / clear / drop-up icons | 9×12 / 11×11 / 16×18 (arrow 7×4) | S |

Sources: [PPY:konyvtar-ablak-meretek.md], [PPY:picasa-keptalca.md].

### 4.2 Scrollbar (`throttle`)

The Picasa scrollbar is **not** the Windows common control: it has its own
artwork (`scrollart/`, 46 layers, and `throttle/`, 22 layers) in a Windows and a
Mac variant (Mac grey/graphite/blue sub-variants). `V`
[PPY:ui-audit-mainwindow.md].

| Part | y (design px) | Size (px) | Notes |
|---|---|---|---|
| `prevalbum` | 0 | 16×24 | jump to the previous section header |
| `albumscrolltop` | 24 | 16×24 | scroll up |
| `tilebg` (track) | 48 | 16×273 | tiled background |
| `throttlethumb` | 219 | 16×64 | thumb |
| `albumscrollbottom` | 321 | 16×24 | scroll down |
| `nextalbum` | 345 | 16×24 | jump to the next section header |
| `pageup` / `pagedown` | track halves | 16×184 each | page areas; the track keeps the normal arrow cursor |
| `throttleposition` | – | 16×3 | position marker (`decelev*` variants) |

Overall design height 369, width 16 (Mac 15; Mac buttons 15×19 / 15×25). All
four buttons and both page areas auto-repeat while held (`m_autorepeat`). Every
button uses three state images (normal / pressed / hover).

### 4.3 Sliders (template widths, design canvas)

| Template | Width × height (px) | Used for |
|---|---|---|
| `scaleslider` | 107×27 | Fill Light, brush, zoom, text opacity, outline weight, movie sliders, print border |
| `editslider` | 171×27 | the four "Fine tune" sliders |
| `bigslider` | 171×27 | collage spacing |
| `toolslider` | 253×28 | tool sliders |
| thumbnail-zoom `scalecontainer` | 127×27 | bottom-bar thumbnail-size slider (a different element; range and pixel mapping not found) |

**Value quantisation:** a slider value is the thumb's pixel offset divided by the
trough width; `fill` sits on a 1/107 grid, `finetune2` and `sat` on 1/171.
`S` [PPY:picasa-respack-format.md].

## 5. Spacings and metrics

| Token | Value (px) | Meaning | Conf | Source |
|---|---|---|---|---|
| `alist_height` | 22 | folder-panel row height | S | constants.ui via [PPY:design-guide.md] |
| `alist_indent` | 17 | tree indent per level | S | same |
| `alabel_subhead` | 20 | sub-head bar height | S | same |
| `alayout_gutter` | 24 | lightbox outer margin | S | same |
| `alayout_thumbGutterX` | 12 | horizontal gap between thumbnails | S | same |
| `alayout_thumbGutterY` | 22 | vertical gap (larger – room for the caption) | S | same |
| `alayout_titleOffsetX` | 28 | title left indent | S | same |
| thumbnail card padding / border | 5 / 1 | observed | S | [PPY:design-guide.md] |
| list margins (collection header template `headerproto` 199×17) | left 9 / right 5 | | S | [PPY:konyvtar-ablak-meretek.md] |
| toolbar band | 35 (`searchtop`) – the background image is 37 tall | | V | [PPY:konyvtar-ablak-meretek.md] |
| left-panel width | 240 (`HLISTOFFSET2`) | | V | same |
| splitter | 8 wide | | V | same |
| bottom bar | 105 (`publishbottom`) | | V | same |
| tab bar (varbutton `tabdiv`) | 29 | | S | [PPY:picasa-fo-ablak-elrendezes.md] |
| right drawer | 276 canvas / 280 open offset | | V | [PPY:jobb-fiok-meretek.md] |
| left (editor) drawer | 279 | | S | [PPY:picasa-fo-ablak-elrendezes.md] |

The 800×534 design canvas of the library window is *not* a runtime size; only
sizes and relative arrangement carry over (see [README §3](README.md#3-how-geometry-is-specified-and-derived)).

## 6. Opacity values in the resource pack

Layer opacity is a `uint16` on a 0–256 scale (256 = opaque). Ten distinct values
occur: 256 (2629 layers), 0 (100 `docbounds` layers), 247, 242, 230, 204, 179,
153, 128, 77. The pack's own tooling once dropped this field; the pack is
authoritative. `S` [PPY:picasa-respack-format.md]. (For example the tray token
pill uses 179 → 69.9 %.)

## 7. Animation and timing

| Item | Value | Conf | Source |
|---|---|---|---|
| Right/left drawer slide (`Handler varbutton` default animation) | 0.4 s | S | [PPY:picasa-fo-ablak-elrendezes.md] |
| Tooltip delay (`ytToolTip`, constant at `0x00c7e304`) | 600 ms (0.6000000238 s); gated by the `ShowTooltips` preference | S | [PPY:picasa-konyvtar-eszkoztar-viselkedes.md] |
| Magnifier fade-in / fade-out | 0.4 / 1.2 (exe constants `0xcf3ae8` / `0xcf4318`; unit not measured, ratio exactly 3×) | S | [PPY:racs-nagyito.md] |
| Magnifier opacity | animated on a 0→256 scale, clamped to 1..256 | S | same |
| Auto-repeat of `morethumbs` / `lessthumbs` and the scrollbar buttons | `setautorepeat 5` (interval unit not documented) | S | [PPY:konyvtar-ablak-meretek.md] |
| `runtime/bezier.txt` | four rows of Bézier control points (x, y, weight), presumably easing curves; alternates commented out | I | [PPY:picasa-program-resources.md] |

Animation curves and the spinner frame rate of the activity indicator were not
measured.

## 8. Cursors

| Name | Where / what | Conf |
|---|---|---|
| `normalcursor` | default arrow (also kept explicitly on the scrollbar page areas and some buttons) | S |
| `textcursor` | text insertion | S |
| `textawarecursor` | text-aware cursor | S |
| `scalecursor` | resize/scale | S |
| `rotatecursor` | rotate | S |
| `deletecursor` | delete | S |
| `actascursor` | "acts as cursor" proxy | S |
| `veccursor` / `thumbui/circlecursor` | retouch brush cursor, 158×98 canvas | S |
| `xhairs.png` | crosshair used by geotagging | S |

The magnifier has **no dedicated cursor**. Sources: [PPY:racs-nagyito.md],
[PPY:picasa-respack-format.md], [PPY:picasa-program-resources.md].

## 9. Resource-name conventions

* State suffixes: `_n` normal, `_h` hover, `_p` pressed (button properties
  `button_state_n/h/p`, `button_state_decrect_n/h/p/t`, `button_buttcon`).
* Size suffixes `_lg` / `_sm`; platform suffixes `_win` / `_mac` (and
  `_mac_gray`).
* Two-state toggle icons use `<name>_icon_0` (off, visible) and `<name>_icon_1`
  (on, initially hidden); the `.tre` only switches *on* – the switch back is done
  by code.
* Runtime graphics: `missing.jpg` (96×72 placeholder of a missing picture),
  `xhairs.png`, `splashbk.jpg`, `picasaweb_logo.gif`, `favicon.ico`.

## 10. Hover and selection visuals (what is *not* in the pack)

* Grid thumbnails have **no conspicuous hover effect** in the original. `S`
  [PPY:design-guide.md].
* A selected thumbnail has a two-colour frame: outer `#009EFF`, inner `#FFFFFF`
  (2–3 px overall as sampled). `S`.
* A starred picture shows a yellow ★ badge, a video a ▶ overlay, a geo-tagged
  picture a red pin at the bottom right (observed). `S`.
* Folder-row hover/selection/drag tones: §2.1.

## Open questions

1. Why does a selected folder row sample as the *hover* tone `#83A7BD` while
   `alist_selcolor_win` is `#25648B`? Possibly the sampled row was hovered, or
   `selcolor` applies only to focused state. `?`
2. Values of `alabel_lighttext` / `alabel_darktext` and the role of the other
   `constants.ui` numeric keys. `?`
3. The easing curves in `bezier.txt` and which animation uses which row. `?`
4. On-screen pixel height of the Georgia 20 pt / 14 pt lightbox title and date
   line (DPI/point conversion). `?`
5. Unit of the magnifier fade constants (0.4 / 1.2). `?`
6. Hover/pressed colours of the toolbar buttons (they are bitmaps per state;
   no colour tokens exist). `?`

## Screenshots (planned)

* `screenshots/tokens-folder-panel-states.png` – library, folder panel with one
  hovered, one selected and one drag-target row (measure the three blues).
* `screenshots/tokens-thumbnail-states.png` – normal, hovered, selected, starred,
  video and geo-tagged thumbnails at 100 % DPI (measure frame colours/widths).
* `screenshots/tokens-lightbox-folder-header.png` – a folder header (title font,
  date line, action row) for font metrics.
* `screenshots/tokens-scrollbar-states.png` – the four-button scrollbar in
  normal / hover / pressed states.
* `screenshots/tokens-tooltip.png` – a tooltip right after the 600 ms delay.
