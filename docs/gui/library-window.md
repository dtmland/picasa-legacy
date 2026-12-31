# Library window (main window)

Pixel-level description of the Picasa 3.x main window in its *library* state:
top bar, folder panel, thumbnail grid, bottom bar, blue information strip and
the floating controls around the grid. Atoms (colours, fonts, icon sizes) are in
[design-tokens.md](design-tokens.md); the bottom-left selection tray is in
[photo-tray.md](photo-tray.md); the right-hand drawer is in
[right-drawer.md](right-drawer.md). Behaviour of the features behind the
buttons is in [library and folders](../features/library-and-folders.md) and
[search and filtering](../features/search-and-filtering.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY] (konyvtar-ablak-meretek, picasa-fo-ablak-elrendezes, picasa-mappanezet,
         picasa-hasab-csoportfejlecek-7351, picasa-konyvtar-eszkoztar-viselkedes, picasa-megjelenitesi-modok,
         racs-nagyito, racs-ures-allapot, kek-info-sav, picasa-keptalca, ui-audit-mainwindow,
         picasa-respack-format, binaris-regeszet-modszertan, picasa-lebego-ertesito), [OBS]
```

All sizes are **px at 100 % DPI**. How the numbers were obtained and which kind
is normative is explained in [README §3](README.md#3-how-geometry-is-specified-and-derived).
Short version used in the tables below:

* **Size** – read from the resource-pack layer rectangle (pixel-exact).
* **Anchor / margin** – read from the layout (`.tre`) constraints (normative).
* **Absolute x/y on the 800×534 design canvas** – a *design drawing*, **not** a
  runtime position of the library window (e.g. the left panel is 210 px wide on
  the canvas but 240 px at run time). Such values are labelled *canvas*.

## 1. Overview

The library window is the document `thumbui` (internal `mainuipanel` is its
full-size content panel). It is one of four full-size panels swapped by the
global panel root (library, movie maker, collage, import); the editor, print
panel and the publish control sets live inside the same document and are shown
or hidden by *mode macros* (§2.4). `S` [PPY:picasa-fo-ablak-elrendezes.md],
[PPY:ui-audit-mainwindow.md].

```text
┌──────────────────────────────────────────────────────────────┐
│ menu bar (native Windows menu, ~20–23 px)                    │
├──────────────────────────────────────────────────────────────┤
│ top bar                                          35 px       │
│ [Import][+album][flat|tree][▾][cam]   [filters + search] [⟳] │
├────────────┬───┬───────────────────────────────────┬─────────┤
│ folder     │ ║ │ thumbnail grid (lightbox)         │ throttle│
│ panel      │ ║ │   · folder / date group headers   │ scroll- │
│ 240 px     │ ║ │   · empty-state message           │ bar 16  │
│ (draggable)│ ║ │                                   │         │
├────────────┴───┴───────────────────────────────────┴─────────┤
│ bottom bar 105 px: info strip (14) · tray · buttons · output │
└──────────────────────────────────────────────────────────────┘
        right drawer (276 + 4 px frame) slides over the right edge
```

(`║` = splitter `hlistsizer`. The info strip is at the very top of the bottom
bar, §9.)

### 1.1 Window state

| Item | Value | Conf | Source |
|---|---|---|---|
| Persisted geometry | `Preferences/mainwinpos` = `rect(l t r b)` plus a separate `mainwinismax` flag (so the normal rectangle survives a maximise); read at `0x00575f50`, written at `0x005760e0` | V | [PPY:picasa-fo-ablak-elrendezes.md] |
| Minimum window size | **None.** The program registers four window classes and none handles `WM_GETMINMAXINFO` or `WM_SIZING` | S | [PPY:picasa-fo-ablak-elrendezes.md] (index note 2026-08-24) |
| Reference state in the screenshots | maximised on a 1920×1080 screen (visible window 1918×1030; the bottom 2 px are clipped) | V | [PPY:konyvtar-ablak-meretek.md] |
| Menu bar | native Windows menu, about 20–23 px | I | [PPY:ui-audit-mainwindow.md] |

At start-up `0x0040bf70` (3486 B) applies the persisted UI state by name: the
drawer offsets, the editor's left-drawer flag, the last caption button, and the
visibility of the controls tied to the discontinued web services (`visitweb`,
`uploadmgr`, `webmode`, `webcambutton`, `searchoptions/webview`, …). `V`
[PPY:picasa-fo-ablak-elrendezes.md].

## 2. Constants and structure

### 2.1 Named layout constants (`thumbui.tre`)

| Constant | Value (px) | Controls | Conf | Source |
|---|---:|---|---|---|
| `HLISTOFFSET2` | **240** | width of the left panel; draggable | V | [PPY:konyvtar-ablak-meretek.md] |
| `searchtop` | **35** | height of the top bar (becomes **62** while the search-options panel is open) | V | same, [PPY:ui-audit-mainwindow.md] |
| `publishbottom` | **−105** | height of the bottom bar (offset from the bottom edge); **−212** is the "released" value of its `varbutton` | V | same, [PPY:picasa-fo-ablak-elrendezes.md] |
| `RIGHTDRAWEROFFSET` | 0 closed / **−280** open | the right drawer | V | [PPY:konyvtar-ablak-meretek.md], [PPY:jobb-fiok-meretek.md] |
| `LEFTDRAWEROFFSET` | 0 (library) | editor's left drawer (0 open / −279 closed in the editor) | S | [PPY:picasa-fo-ablak-elrendezes.md] |
| `tabdiv` | 0 (29 when the global tab bar is shown) | height of the global tab bar in `panelroot` | S | same |

The `HLISTOFFSET2` name exists only in `thumbui.tre`; the binary does not contain
it as a string, so no code reads or writes it by name. `V` [PPY:picasa-fo-ablak-elrendezes.md].

### 2.2 The three bands

| Band | Size | Notes |
|---|---|---|
| Top bar | height **35** | The background drawing (`buttonbarsets`) is 800×37 at canvas (0,4); the real boundary is `searchtop` = 35. |
| Left panel `listdecrect` | width **240**, from y = `searchtop` to the top of the bottom bar | Fixed width: it does **not** scale with the window; the grid grows instead. |
| Grid background `albumsback` | starts at x = `HLISTOFFSET2`, to the right edge | |
| Bottom bar `basecontrolset` | height **105** | `m_offsetLRB`: glued to left, right and bottom. |

The earlier estimates "386 px ≈ 20 %" and "210 px ≈ 26 %" for the left panel
were **wrong**: 210 is the width of the design canvas (196 of it the album list),
and the real width is the fixed 240. `V` [PPY:konyvtar-ablak-meretek.md].

### 2.3 Splitter between folder panel and grid

| Item | Value | Conf | Source |
|---|---|---|---|
| Drag strip `hlistsizer` | **8 px** wide; its left edge is at `HLISTOFFSET2 − 4` (`XConstraint 0,0,HLISTOFFSET2=240,-4`), so the grab zone starts 4 px *before* the panel boundary; vertically from `searchtop` to the top of the bottom bar | V | [PPY:picasa-fo-ablak-elrendezes.md] |
| Handle drawing `hlisthandle_win` | **8×47**, vertically centred (`m_centerY`), left-aligned (`m_alignL`) | V | same |
| What the drag moves | one variable `HLISTOFFSET2` moves `listdecrect` (panel frame), `albumsback` (grid) and `searchgroup` (search-options strip) together | V | same |
| Handler | `Handler hsplitoffset HLISTOFFSET2`; class `ytSplitterOffsetHandler` (`0x009d9d80`), default offset `240.0` (`0x00cf48b0`) | V | same |
| Clamp | the width is limited to **[240, parent width − 240]** (`0x009d9df4`–`0x009d9e56`): never narrower than 240 and the grid can never be narrower than 240 either | V | same |
| Persistence | **not persisted** – every launch starts at 240 (the name `HLISTOFFSET2` is not in the binary) | V | same |
| Vertical splitter | `vsplitoffset` uses the same class and the same 240.0 constant | S | same |

`HLISTDIV = 0.216406` and `VLISTDIV = 0.1` are written into the resource
variables on first start (`0x00565920`) but **never read** by anything – they are
leftovers and are *not* the splitter position. `V` [PPY:picasa-fo-ablak-elrendezes.md].

Superseded: an earlier note said the original had "no hard-coded limit" for the
panel width; the later disassembly of the clamp replaces it.

### 2.4 Mode macros and `varbutton`

The library state is one of several *modes* switched by macros in `macros.tre`
(each is a list of `showtarget` / `hidetarget` lines). `S`
[PPY:picasa-fo-ablak-elrendezes.md].

| Macro (trigger) | Shows | Hides |
|---|---|---|
| `m_enable_albummode` (`acquirepanel/anowbutton`) | `mainuipanel`, `infowell`, `secretcoinclip` | `acquirepanel`, `printpanel`, `editpanel`, `fullview` |
| `m_albumtoggle` (`thumbui/viewswitch`) | `editpanel`, `1to1`, `fit` | `albumsback`, `throttlegroup`, `listdecrect`, `listbutton`, `hlistsizer`, `searchgroup`, `searchcontainer` |
| `m_basecontrolset_enable` (`publishswitcher`) | `basecontrolset`, `importbutton`, `buttongroup1`, `activitycontainer` | – |
| `m_cdcontrolset_enable` (`cdmode`) | `controlsettop`, `publishcontrolsets`, `publish/presentation_group`, `thumbui/cd_label` | `searchcontainer`, `bottombevel_base`, `logo` |
| `m_backupcontrolset_enable` (`backup`) | as above with `publish/backup_group`, `thumbui/backup_label` | same |
| `m_replicatecontrolset_enable` (`replicate`) | `controlsettop`, `publishcontrolsets` and the matching group | same |
| `m_acquire_enable` (`importbutton`, `acquirebutton`) | `panelroot/acquiretab` | – |
| `m_print_enable` (`outputlayout/pbutton`) | `printpanel` | `acquirepanel`, `editpanel`, `mainuipanel`, `infowell`, `secretcoinclip` |

`m_webcontrolset_enable`, `m_collage_enable` and `m_search_disable` are defined
but unused. The mode macros do not make the hidden mode-row buttons visible (§4.3).

`Handler varbutton <var> <pressed> [<released>] [<animate>] [<t1>] [<t2>]` is the
single mechanism that moves the toggleable parts of the UI. Defaults: released
value −1000.0 means "restore the saved original", animate = 1, duration 0.4 s.
There are eleven uses in the corpus:

| Where | Variable | Pressed | Released | Animates |
|---|---|---:|---:|---|
| `thumbui.tre` | `RIGHTDRAWEROFFSET` | −280 | 0 | yes (co-moves the editor's `previewimage`, `previewimage2`) |
| `editpanel.tre` | `LEFTDRAWEROFFSET` | 0 | −279 | yes |
| `editpanel.tre` | `editbackmargin` | 4 | 0 | no |
| `editpanel.tre` | `previewx0` / `previewx1` | 5 / −5 | 0 | no |
| `editpanel.tre` | `previewy0` / `previewy1` | 5 / −25 | 0 | no |
| `editpanel.tre` | `movieparenty` | −39 | 0 | no |
| `panelroot.tre` | `tabdiv` | 29 | 0 | – |
| `thumbui.tre` | `publishbottom` | −105 | −212 | – |
| `searchcontainer.tre` | `searchtop` | 62 | restore | – |

`fullscreenswitcher` sets six variables at once, without animation. The initial
state is: right drawer closed, left (editor) drawer open. The drawer offsets are
persisted; the library splitter is not. `V` [PPY:picasa-fo-ablak-elrendezes.md].

## 3. Resizing and anchoring rules

Constraint notation: `XConstraint a, b, c` places edge *a* of the element
(0 = left/top, 1 = right/bottom, 0.5 = centre) at fraction *b* of the parent's
width/height, plus *c* px (argument order inferred from the measured results,
see [README §4](README.md#4-anchoring-conventions)); `S` below is the split point
**0.365 × window width** of the bottom bar.

| Element | Rule (original layout) | Resulting behaviour | Conf |
|---|---|---|---|
| Top bar buttons (`importbutton`, `newalbum`, `hviewtoggle`, `folderviewpopup`, `webcambutton`) | `m_offsetLT` – fixed offset from the top-left | do not move on resize; no hide-on-narrow rule exists in the original | V |
| `searchcontainer` | X `0, .4, 0` … `1, 1, −70` (parent `buttonbarsets`) | left edge = 0.4·W + 238, right edge = W − 70 + 23 (verified at W = 1920: frame 1006…1872, 1873 exclusive); the bar is **proportional on the left, fixed 70 px from the right**, and stretches | V |
| `activitycontainer` | `m_offsetRT`, 5 px from top and right | stays in the top-right corner | S |
| `listdecrect` + list | X `1, 0, HLISTOFFSET2`; Y `searchtop` … `publishbottom` | fixed 240 width, full height between the bars | V |
| `albumsback` (grid) | X from `HLISTOFFSET2` to the right edge | takes all remaining width | V |
| `throttlegroup` (scrollbar) | right edge of `albumsback`, 16 px wide | glued to the grid's right edge | S |
| `thumbui/size` (window grip) | 20×20, bottom-right corner | | S |
| `lightbox_bgtext` (empty message) | `m_centerXY` on `albumsback` | centred in the grid | S |
| `basecontrolset` | `m_offsetLRB`, 105 px | full width, glued to the bottom | V |
| Tray `scratchback` | X `0, 0, 5` … `1, S, −15` | grows with the window up to S | V |
| `webupload_rect` | X `0, S, −5` … `1, S, 140` (145 wide) | moves with S | V |
| `outputs` (button row) | X `0, S, 140` … `1, 1, −10` | starts at S + 140, ends 10 px from the right | V |
| `separator` | X `0, S, −3` … `1, 1, −17`, y 50…52 | 2 px rule across the bar | V |
| `bcenterright` (star + rotate group parent) | X `0, S, 0`, 2 px wide, right-top anchored children | star and rotate buttons span S − 3 … S + 109 (measured x 697…810) | V |
| `scale_group` (loupe + zoom slider) | `m_offsetRT`, anchored from the right at 275 | | V |
| `metadata_group` (four drawer toggles) | `m_offsetRT`, 15 px from the right edge | | V |
| `infotext_clip` | X `0, 0, 20` … `1, 1, −20`, top of the bottom bar | 20 px margins; text centred | V |
| `single_action_container` | `m_centerXY` (four constraints) | centred; its 502×40 is **not** normative | S |

Verified against the 1920-wide screenshot (S = 0.365 × 1920 = 700.8): star at
S − 3 (measured 697…732 and, in a second measurement, 698), rotate buttons at
S + 38 and S + 75 (738 and 775), tray buttons 644…678, loupe icon 1488, the four
toggles 1666…1905. `V` [PPY:picasa-fo-ablak-elrendezes.md],
[PPY:konyvtar-ablak-meretek.md].

### 3.1 Parent chain of the main controls (original)

| Control | Parent | Anchor |
|---|---|---|
| `importbutton`, `webcambutton` | `mainuipanel` / `buttonbarsets` | left-top, x 6 / 254, y 9 |
| `newalbum`, `hviewtoggle` (→ `flatview`, `folderview`), `folderviewpopup` | `buttonbarsets` | left-top, x 124 / 160 (190) / 225 |
| `searchcontainer` (→ `filterbase`, `searchbase`) | `buttonbarsets` | see §3 |
| `startoggle`, `rotateleft`, `rotateright` | `bcenterright` | right-top |
| `scratchhold`, `scratchclear`, `addtobuttcon` | `scratchback` | right-top, 7 px from its right edge |
| `scratch` (thumbnail strip) | `scratchback` | X `0,0,5`…`1,1,−50`; Y `0,0,5`…`1,1,−5` |
| `scratchlabel` | `scratchpadbase` (the `m_offsetLRB` filler of `scratchback`) | centred |
| `scale_group` → `loupehit`, `scalecontainer` | `basecontrolset` | right-top, 275 from the right |
| `metadata_group` → four toggles | `basecontrolset` | right-top, 15 from the right |
| `listdecrect`, `hlistsizer` | `mainuipanel` | see §2.3 |
| `throttlegroup` | `albumsback` | right edge, 0 |

`S` [PPY:picasa-fo-ablak-elrendezes.md] (R2/R3 table, original column).

## 4. Top bar

### 4.1 Element sizes

| Element | Size (px) | Note |
|---|---|---|
| `albumview` / `fullview` (mode switch) | 132×29 | same spot, one replaces the other |
| `importbutton` | 111×22 | icon 27×14 |
| `newalbum` | 29×22 | icon 19×14 |
| `newfolder` | 29×22 | icon 19×14; `m_hidden` (§4.3) |
| `flatview`, `folderview` | 30×22 each | inside the holder `hviewtoggle` (60×22, a container, not a control) |
| `folderviewpopup` | 22×22 | arrow `folderview_arrow` 7×4 |
| `webcambutton` | 36×22 | icon 24×17 |
| `sbutton`, `timelinebutton`, `cdmode` | 132×28 | hidden (§4.3); icons 16×14, 26×9, 20×15 |
| `searchcontainer` | 388×30 | |
| `backup` | 30×28 | hidden |
| `gplushit` | 26×26 | defunct Google+ button; `gplus` 22×22 |
| `activitycontainer` | 35×28 | §8.2 |
| `albumview_icon` | 17×15 | |

`V` [PPY:konyvtar-ablak-meretek.md]. Icon sizes in general are 14–17 px high.

Band drawings (canvas): `buttonbarsets` (0,4) 800×37; `searchcontainer` (323,4)
388×30; `searchgroupcontainer` (223,38) 577×25. `V`.

### 4.2 Positions (design canvas, y 9 for the library row)

| # | Element | x | Size | Label | Tooltip |
|---:|---|---:|---|---|---|
| 1 | `importbutton` | 6 | 111×22 | **Import** | Get photos from a camera, scanner, or other media |
| 2 | `newalbum` | 124 | 29×22 | – | Create a new album |
| 3 | `hviewtoggle` | 160 | 60×22 | – | – |
| 3a | `flatview` | 160 | 30×22 | – | Set view to show flat folder structure |
| 3b | `folderview` | 190 | 30×22 | – | Set view to show folder tree structure |
| 4 | `folderviewpopup` | 225 | 22×22 | – | View options |
| 5 | `webcambutton` | 254 | 36×22 | – | Capture photos or video from a webcam or other video device |
| – | `librarylabel_button` | 725 | 24×25 | – | – |
| – | `gplus` / `gplushit` | 733 (y 6) | 22×22 / 26×26 | – | – |

Mode row (canvas):

| Element | x | Size | Label | Tooltip |
|---|---:|---|---|---|
| `fullview` | 5 | 132×29 | **Edit photos** | Edit your photos |
| `albumview` | 5 | 132×29 | **Back To Library** | Return to organized thumbnails |
| `sbutton` | 142 | 132×28 | **Slideshow** | Watch a slideshow of photos in the selected Folder or Album |
| `timelinebutton` | 279 | 132×28 | **Timeline** | Timeline view of all your photos |
| `cdmode` | 416 | 132×28 | **Gift CD** | Create a CD with built-in slideshow for friends and family |
| `activitycontainer` | 760 | 35×28 | – | – |

`fullview` and `albumview` use the `globalbuttons/b132_*` graphics family.
The x positions of the library row were confirmed on a 1920-px screenshot
(Import 6, new album 124, view toggle 160, ▾ 225, webcam 254; tops 9 px below
the panel top). `V` [PPY:konyvtar-ablak-meretek.md], [PPY:picasa-fo-ablak-elrendezes.md].

Further tooltips of the library window: `loupehit` "Click and drag over photos
to magnify them"; `addtobuttcon` "Add selected items to an Album"; `rotateleft`
/ `rotateright` "Rotate counter-clockwise" / "Rotate clockwise"; `scratchclear`
"Clear items from the selection"; `scratchhold` "Hold selected items";
`startoggle` "Add/Remove Star"; `single_action_return` "Go back to what you were
editing"; `single_action_close` `Cancel "Get more"`; the four drawer toggles
"Show/Hide … Panel". `S` [PPY:ui-audit-mainwindow.md].

### 4.3 What is visible in the release

The layout declares more buttons than the release shows.

| Element | State in `thumbui.tre` | Evidence | Command still works |
|---|---|---|---|
| `sbutton`, `timelinebutton` | `m_hidden` (block titled "these buttons are to be removed") | `thumbui.tre:95–101, 147–149` | yes (`0x005e8a70`, flag 0 / 1) |
| `newfolder` | `m_hidden` | `:378–382` | yes (`0x005e9bb0`) |
| `cdmode` | `m_hidden` | `:463–489` | yes (`0x005675d0` → `0x006032f0` → `0x0067be30`) |
| `backup` | `m_hidden`, comment "currently not shown in UI" | same | yes (`0x006032f0` → `0x0067be30`) |
| `fullview` | `m_fakehidden`; `m_enable_albummode` actively hides it | `m_enable_albummode` | yes (`0x005683a0`) |
| `webcambutton` | **visible but disabled** by default (`Property disable 1`, `thumbuimacros_win.tre:10`) | | clickable only when a video-capture device exists (`0x0067d720`) |
| `#navback` (145,50) 26×22, `#navfw` (173,50) 26×22, `#listbox_title` (16,51) 80×14, `#listbox_title_button` (16,51) 24×14 | commented out (`#`) in the pack | the `#` is a real comment (see [README §3.4](README.md#3-how-geometry-is-specified-and-derived)) | – |

The dispatcher for all button commands is `0x005d9cc0` (7153 B); hidden resources
are therefore not missing buttons. `V` [PPY:picasa-konyvtar-eszkoztar-viselkedes.md],
[PPY:konyvtar-ablak-meretek.md]. Hidden = never visible, but declared geometry
must not be treated as proof of a visible button.

Twenty further elements are `m_render_offscreen` (X offset −9999): invisible
command proxies for menu or keyboard commands (`largethumbs`, `smallthumbs`,
`acquirebutton`, `horizonadjust`, `prev`, `next`, `fit`, `1to1`, `morethumbs`,
`lessthumbs`, `soloview`, `replicate`, `uploadmgr`, `visitweb`, `makealbum`,
`writetodisk`, `edithelpbutton`, `viewedit`, `phelpbutton`, `statustext`).
`S` [PPY:picasa-fo-ablak-elrendezes.md].

### 4.4 Search container

| Item | Value | Conf |
|---|---|---|
| Frame | 388×30 (`searchcontainer`); elements: `searchbase`, `search` (input), `search_icon`, `searchclr` (hidden, tooltip "Clear your search"), `searchautocomplete` (hidden; X −25…+28, Y 0…100), `searchbutton` (hidden), `filter_label` ("Filters"), `filterbase`, `timecontainer_label` ("Filter by date range"), `timecontainer` (date-range slider) | S |
| `filter_label` | `m_displayfont12`, `m_offsetL`, `YConstraint 0,0,−4` | S |
| Expanded options strip `searchgroup` / `searchgroupcontainer` | 25 px high, y 38…63, from x 223 (it does not extend over the folder panel); `searchtop` becomes 62 while open | V |
| Search-options popup | `searchoptions` panel, opened by `searchbutton` (hidden by default); contains the duplicate search (`dupesearch`, command `eMenuTools::ID_DUPES`) | S |

The five **filter buttons** (in order; each has an off icon `_icon_0` visible and
an on icon `_icon_1` initially hidden; `m_offsetLT`, `Property mousedown 1`; the
tooltip text is shown inside the "Filters" label via `searchcontainer/tip`):

| # | Id | Tooltip |
|---:|---|---|
| 1 | `starsearch` | Show starred photos only |
| 2 | `facesearch` | Show only photos with faces |
| 3 | `moviesearch` | Show movies only |
| 4 | `webview` | Show uploads to web albums only |
| 5 | `geotagsearch` | Show only photos with geotag |

The layout only switches the *on* icon; switching off is done by code. The
strings "Clear your search", "Filter by date range" and the five tooltips are
**not** in the i18n resources (a developer note says "Move below to external
resource for i18n") and are English in every language. `S`
[PPY:picasa-fo-ablak-elrendezes.md], [PPY:ui-audit-mainwindow.md].

## 5. Left folder panel

### 5.1 Frame

| Element | Size / margin | Conf | Source |
|---|---|---|---|
| Panel `listdecrect` | width 240, between the two bars | V | [PPY:konyvtar-ablak-meretek.md] |
| List `albums_win` / `albums_mac` | inside the panel: **9 px** left, **5 px** right margin; on the canvas the frame is x 9…205, y 75…412; the list starts below the header (header y 51…72) | S | same |
| `headerproto` (collection-header row template) | 199×17 | S | same |
| `newfolder` | 29×22, to the right of the panel; hidden (§4.3) | S | same |

The list is a code-drawn `listbox`: the resource pack has **no row template**, so
row height and indent are not in the pack (negative result). The original
`constants.ui` gives `alist_height` = 22 and `alist_indent` = 17 (see
[design-tokens §5](design-tokens.md#5-spacings-and-metrics)).

### 5.2 Collections and headers

The list is divided into collections, each with a bold header showing its item
count in parentheses and a coloured triangle button. Observed headers: **Albums**,
**People**, **Projects**, **Folders**, **Others** (HU "Egyebek"), plus the five
predefined collections (e.g. "Recently updated"). `S` [OBS], [PPY:ui-audit-mainwindow.md].

| Element | Appearance | Conf |
|---|---|---|
| Collection header | bold name + `(n)`; background gradient about `#e1e4e7` → `#eef0f2`; row height 22 | S |
| Triangle | green ▼ = open, red ▶ = collapsed; with a search filter active a magnifier icon replaces it | S |
| Folder row | blue folder icon + name + `(count)` (count in parentheses) | S |
| Folder row, tree view | expand triangle per level (▷ closed, ▲ open); a small scroll handle on the selected row | S |
| Folder row with *Show Thumbnails in Library* | a small photo thumbnail instead of the folder icon | S |
| Year label (Folders collection only) | plain grey text, no icon, no extra indent, thin rule to the panel's right edge; years run **descending**; dateless items sit directly under the header with no year group | S |
| `newalbumprompt` row (row type 4) | text "You can drag and drop pictures here to make a new album." | S |

Row types in the list model: **1** item, **2** header, **3** category header,
**4** `newalbumprompt`; sticky headers use the types {1, 5, 6, 7} (graphics
`liststicky2/3/5/6/7`); the "Albums" header is `CAlbumList::liststicky5`. A row
record is 0x38 bytes. `S` [PPY:picasa-hasab-csoportfejlecek-7351.md], [PPY:ui-audit-mainwindow.md].

Observed examples: Albums (1) with "Recently updated (1)", Projects (1),
Folders (25) with year labels; a tree "Folders (53) → My Computer (1 072) →
DS215j (227), Pictures (842) → …, Videos (3)". The collection count counts **all**
folders; tree view has no year grouping. `S` [OBS].

### 5.3 Group headers inside the folder list

Built by `0x004b3770` (2588 B), called per row from `0x004b29d0`; it depends on
the list's sort mode (`[L+0xd8]`):

| Sort mode | Code | Header |
|---|---:|---|
| Date (creation) | 0 | a year header `%ld` when the year differs from the previous row (Folders category) |
| Recent changes | 1 | "Updated " + month and year; a new header whenever the formatted text differs from the previous row **and** the year is > 1900 (folders of the same month share a header) |
| Name | 2 | none |
| Size | 5 | none |
| (mode 3) | 3 | separate code path, not documented |

There is no header above the first row of a category (previous-year state is −1
at every rebuild). The reverse-sort flag is not read by the generator. The
month-year text uses `ytDateTime::Format2` (`0x0098c780`): if the locale's
`ILDATE` is `'0'` (e.g. en-US) a fallback form such as "November 2014" is built,
otherwise `GetDateFormatA(0x400, DATE_YEARMONTH)`. The separate "Recently
Updated" album (`]updated`) is independent of this. `S`
[PPY:picasa-hasab-csoportfejlecek-7351.md].

### 5.4 View options popup (`folderviewpopup`)

Handler `0x005e2000` (1689 B) opens a drop-down menu on mouse-down; the menu is
built at `0x00733480` (1311 B). Check marks reflect the active sort items;
"Sort People by Top 10" can be greyed out.

| Item | Command |
|---|---|
| Sort by &Date | `AlbumList::ID_VIEWBYDATE` |
| Sort by &Recent Changes | `ID_VIEWBYRECENT` |
| Sort by &Size | `ID_VIEWBYSIZE` |
| Sort by &Name | `ID_VIEWBYNAME` |
| Re&verse sort | `ID_VIEWREVERSE` |
| Sort &People by Name | `ID_PEOPLEBYNAME` |
| Sort People by &Amount | `ID_PEOPLEBYAMOUNT` |
| Sort People by Top &10 | `ID_PEOPLEBYAMOUNTTOP10` |
| &Shortcuts ▸ | `AlbumList::Shortcuts` |
| Show &Thumbnails in Library | `ID_VIEW_THUMBNAILS` |
| &Simplified Tree View | preference `SimplifiedHierarchy` |

Shortcuts submenu: My &Computer (`AlbumListWin::ID_VIEW_ALL`), My &Pictures
(`ID_VIEW_MYPICTURES`), My Do&cuments (`ID_VIEW_MYDOCS`), &Desktop
(`ID_VIEW_DESKTOP`). Sort codes in the list: 0 date, 1 recent changes, 2 name,
5 size; `ID_VIEWREVERSE` = `0xa0cf`; the People sort is the preference
`peoplesort` (`0x9e18` / `0x9e19` / `0x9e38`). `S`
[PPY:picasa-konyvtar-eszkoztar-viselkedes.md], [PPY:picasa-mappanezet.md].

Context menu of an intermediate tree node (`0x00733a40`, five items): Expand All
(`Folder::ID_HIER_FOLDER_EXPAND`), Collapse All (`…COLLAPSE`), &Locate on Disk
(`FolderWin::ID_ALBUM_LOCATEONDISK`), &Remove from Picasa… (`Folder::ID_MANAGE_ALBUM`),
&Move Folder… (`HierFolder::ID_MOVEHIERFOLDER`). The full folder menu
(`0x007319f0`, 20+ items) is described in [context-menus.md](context-menus.md).

### 5.5 Folder view: flat, tree, simplified

`View ▸ Folder View` and the two toolbar buttons `flatview` / `folderview`:

| Command | ID | Label | Behaviour |
|---|---|---|---|
| `ID_VIEW_FOLDERS` | `0x9db6` | &Flat Folder View | exclusive radio |
| `ID_VIEW_ALL` | `0x9db9` | &Tree View | exclusive radio |
| `ID_VIEW_WATCHED` | `0x9db8` | &Simplified Tree View | independent persistent check (preference `SimplifiedHierarchy`) |

* The toolbar pair `flatview` / `folderview` share the handler `0x00575130`; only
  `folderview` has `Property prenotify 1`. They are **not** in the list of
  `mousedown` buttons. (Command IDs `0x9c8b` / `0x9cbd` once attributed to them are
  the *sort* commands.)
* Tokens: `flat`, `all`, `watched`, `mypics`, `mydocs`, `desktop`. Only `flat` and
  `all` (plus the `watched` variant) are real roots; the shortcuts switch to the
  full tree and then reveal and select that folder (CSIDLs Pictures `0x27`,
  Personal `0x05`, Desktop `0x00`; Pictures falls back to Documents; failure falls
  back silently to the My Computer root).
* Header captions: `ViewRoot::AllFolders` = "Default View" (flat); `ViewRoot::All`
  = "My Computer" (tree / simplified); for the three shortcuts the name of the
  resolved folder.
* **Simplified Tree View** narrows the tree to the *watched* branches – the
  contents of `watchedfolders.txt` (entries shorter than 2 characters are
  skipped). Both `all` and `watched` receive the same five system folders, in
  this order: Pictures `0x27`, Music `0x0D`, Videos `0x0E`, Documents `0x05`,
  Desktop `0x00`. (An older reading, "merges single-child chains", is superseded.)
* Preferences (HKCU `Preferences`): `SimplifiedHierarchy` (default off, written
  immediately on toggle at `0x005cc63f`); `LastViewRoot` (slot 1, primary; empty →
  `SetView("flat", 1)`) and `LastViewRoot2` (slot 0, secondary; empty → skipped),
  written together at exit (`0x00576660`) beside `LastAlbumSelected` and read at
  start-up (`0x0040d3c0`). `Hierarchy_p` is a telemetry counter, not a view
  setting.
* **A fresh install starts in the flat view.** A switch is immediate (rebuild
  `0x0065b840`, scroll position kept, no progress indication, no background
  thread).

`S` [PPY:picasa-mappanezet.md]. For the user-level behaviour see
[library-and-folders.md](../features/library-and-folders.md).

## 6. Thumbnail grid area

### 6.1 Elements and sizes

| Element | Size (px) | Note | Conf |
|---|---|---|---|
| `albumsback` | fills x ≥ 240, between the bars | grid background | V |
| `throttlegroup` (scrollbar) | 16 wide (Mac 15), design height 369 | §6.3 | V |
| `thumbui/size` | 20×20 | window-resize grip, bottom-right | S |
| `toggle_right_drawer` | 15×16 | invisible (`m_fakehidden`) hit target at the drawer edge | S |
| `output_label` | 502×13 | | S |
| `thumbui/circlecursor` (`veccursor`) | 158×98 | brush cursor canvas | S |
| `lightbox_bgtext` | 148×20 (canvas (430,231)–(578,251)) | empty-state message, `m_displayfont18_Reg`, `m_centerXY` | S |
| `headerpanel` (folder header) | 86 px + 4 px shadow (canvas) | 30 elements; layers `headerbase0` `#eaeaea` and `headerbase1` `#f8f8f8` (gradient) | S |

### 6.2 Floating 14×14 buttons at the right of the grid

Eighteen invisible `vbutton` hit areas, each **14×14**, stacked at a **15 px**
pitch (14 + 1 px gap) at canvas x 375…389; there is a 30 px gap (a group
boundary) between no. 13 and no. 14. The order and the pitch are reliable, the
absolute y values are design-canvas values.

| # | Element | y (canvas) | # | Element | y (canvas) |
|---:|---|---:|---:|---|---:|
| 1 | `largethumbs` | 76 | 10 | `morethumbs` | 211 |
| 2 | `smallthumbs` | 91 | 11 | `lessthumbs` | 226 |
| 3 | `acquirebutton` | 106 | 12 | `soloview` | 241 |
| 4 | `viewswitch` | 121 | 13 | `replicate` | 256 |
| 5 | `horizonadjust` | 136 | 14 | `publishswitcher` | 286 |
| 6 | `prev` | 151 | 15 | `uploadmgr` | 301 |
| 7 | `next` | 166 | 16 | `histogram` | 316 |
| 8 | `fit` | 181 | 17 | `visitweb` | 331 |
| 9 | `1to1` | 196 | 18 | `makealbum` | 346 |

`V` [PPY:konyvtar-ablak-meretek.md]. Many of these are command proxies (§4.3).
`prev` and `next` have `#Property mousedown 1` and `#Property setautorepeat 5`
commented out, so **holding them does not repeat**: one click steps one picture;
`morethumbs` / `lessthumbs` have `Property setautorepeat 5` active, so holding
them does repeat. `V`.

### 6.3 Scrollbar `throttle`

A custom four-button control (not the native scrollbar):

| Part | Position / size (design, px) |
|---|---|
| `prevalbum` | y 0, 16×24 (Mac 15×19) |
| `albumscrolltop` | y 24 (Mac 15×25) |
| `tilebg` (track) | y 48, 16×273 |
| `throttlethumb` | y 219, 16×64 |
| `albumscrollbottom` | y 321 |
| `nextalbum` | y 345 |
| `pageup` / `pagedown` halves | 16×184 each; the track keeps `normalcursor` |
| `throttleposition` | 16×3 |

Total design height 369, width 16. All parts auto-repeat. The graphics are in
`scrollart/` (46 layers) and `throttle/` (22). The four buttons call the
`INavigation` sub-object at `CThumbUI+0x2a4`: `albumscrolltop` → slot `+0x20`
(`0x00578460`), `albumscrollbottom` → `+0x24` (`0x00578500`), `nextalbum` → `+0x3c`
(`0x00578920`), `prevalbum` → `+0x40` (`0x00578a90`); plain up/down use `+0x28`
/ `+0x2c`.

**The album-jump buttons jump to the next / previous section-header row** (row
types {1, 5, 6, 7}) and scroll it to the top; they do not step through an album
list. `prevalbum` is not the mirror of `nextalbum`: it acts only when the
fractional scroll position within the row is ≤ 0.1 or ≥ 0.9 (at a row boundary);
in between a different routine runs (`0x006dcc40`, the web window, no scroll).
`S` [PPY:ui-audit-mainwindow.md]. (The original scrollbar is **not** native
Windows chrome – an earlier claim was corrected.)

### 6.4 Cell geometry

| Item | Value | Conf | Source |
|---|---|---|---|
| Outer margin of the lightbox | `alayout_gutter` 24 px | S | `constants.ui` via [PPY:design-guide.md] |
| Gap between thumbnails | X 12 px, Y 22 px (the vertical gap leaves room for the caption) | S | same |
| Title left indent | `alayout_titleOffsetX` 28 px | S | same |
| Folder title | Georgia 20, colour `#634B45`; date line Georgia 14 | S | same |
| Thumbnail card (observed) | white, 5 px padding, 1 px `#d9d9d9` border | S | [PPY:design-guide.md] |
| Selection frame (observed) | two-colour: outer `#009EFF`, inner `#FFFFFF` (2–3 px overall) | S | same |
| Hover | no conspicuous hover effect | S | same |

The thumbnail size range, the mapping of the zoom slider (`scalecontainer` 127×27,
preference key `Thumbscale`) to pixels, and the caption line layout are **not
found** (§Open questions). The folder-header "lightbox" shows an icon, a serif
title, the long date, an action row (green ▶ play, small buttons, an "Upload"
drop-down) and a grey "Add description" line (observed). `S` [PPY:design-guide.md].

### 6.5 Overlay badges on thumbnails

The overlay graphics belong to the *adorner* family (`0x007145c0`, global
`0xd676c0`, 0x1b8 bytes): `thumbui/#holdadorner` (10×10), `adorners/shortcut`,
`star`, `web`, `geo`, `sync`, `suppress`, `dirty`, `movie`, `people`. Observed in
screenshots: a yellow ★ for starred pictures, a ▶ for video, a red pin at the
bottom right for geo-tagged pictures. The exact cell corner of each badge was not
located. `S` [PPY:picasa-keptalca.md], [PPY:design-guide.md].

### 6.6 Empty state

`thumbui/lightbox_bgtext` is a `static` text on `albumsback`, canvas
(430,231)–(578,251), 148×20, `m_displayfont18_Reg`, `m_centerXY`, `m_hidden` until
a context shows it. One element carries seven texts, chosen by `0x00676b10`:

| Index | Text |
|---:|---|
| 0 | No photos found |
| 1 | All Files are backed up in this set |
| 2 | No photos found for cd |
| 3 | All photos have been uploaded |
| 4 | All photos currently online have these settings |
| 5 | No photos can be removed from Picasa Web Albums |
| 6 | No photos can be removed from Google Photos |

Index 5 becomes 6 when the preference `LastUserESState` is set. The publish radio
buttons map to indices by *mode + 2* (`rpoptionbox1` → 3, `rpoptionbox2` → 4,
`rpoptionbox3` → 5); indices 0/1/2 map to the base / backup / CD contexts by
inference only. Visibility is switched by the search-header builder (`0x00662b20`)
and the CD burn panel (`0x0067be30`). `S` [PPY:racs-ures-allapot.md].

The pair `lightbox_esolo_text` ("No results found in this album") and
`lightbox_esolo_button` ("Search All") is **dead** in 3.9 (`m_hidden`, never
shown); canvas geometry 148×22 at (430,237)–(578,259) and 148×20 at
(430,261)–(578,281). `S`. There is no generic "empty library" screen beyond this
text; the first-run behaviour is in [startup-and-shutdown.md](../features/startup-and-shutdown.md).

## 7. Magnifier (loupe)

| Item | Value | Conf | Source |
|---|---|---|---|
| Toggle | `thumbui/loupehit`, a `vbutton` 25×19 (no `Property`: the state is managed by code); icon `loupe` 23×16; tooltip "Click and drag over photos to magnify them" | V | [PPY:racs-nagyito.md] |
| Lens graphics | `loupe/docbounds` and `loupe/loupe` 103×103 (transparent inner diameter 65); `loupe/loupe_sm` 51×51 at (26,26) (inner diameter 32) | V | same |
| Lens shape / position | a circle centred on the cursor | S | same |
| Fade | fade-in constant 0.4 (`0xcf3ae8`), fade-out 1.2 (`0xcf4318`); opacity animated on 0 → 256, clamped to 1…256 (`0x0077be10`) | S | same |
| Content | the **full-size image drawn 1:1** into a 161×161 surface (`0x0077c445`) with the pixel under the cursor at the centre (80): `offsetX = round((cursorX − rect.left) / (rect.right − rect.left) × W) − 80` | S | same |
| Cursor | no dedicated cursor | S | same |

There is **no magnification factor**: the apparent zoom is *original pixel size ÷
on-screen thumbnail size*. The constant 2276.5556640625 (`0x00d35808`) is not a
zoom factor. The two lens sizes (103 / 51) are graphics variants; which one is
chosen when is not documented.

## 8. Bottom bar and activity indicator

### 8.1 Bottom bar overview

Container `basecontrolset`, 105 px, canvas (0,429)–(800,534). The window width W
is split at **S = 0.365 · W**. Left of S: info strip (top), tray, and its three
buttons; right of S: star / rotate buttons, the green upload slot, the output
button row, the separator, and the loupe + zoom slider + four drawer toggles.
Full tray details: [photo-tray.md](photo-tray.md). Vertical budget: 20 (info strip
region) + 81 (tray) + 4 (bottom gap) = 105; the info text itself is 14 px high,
leaving a 6 px gap before the button row. `V`.

| Element | Position / size (px) | Conf |
|---|---|---|
| `scale_group` | canvas x 366…525, 159×27 | V |
| `loupehit` | 25×19 at x 366…391, y 451…470; `loupe` icon 23×16 | V |
| gap loupe → slider | 7 | V |
| `scalecontainer` (thumbnail-size slider) | 127×27, x 398…525, y 448…475 | V |
| `metadata_group` | 240×24 at x 545…785, y 448…472; four 60×24 toggles, no gap | V |
| `people_toggle` / `places_toggle` / `tags_toggle` / `properties_toggle` | icons 19×17 / 14×19 / 19×15 / 17×18 | V |
| `startoggle` | 36×22 at x 289…325, y 449…471; icons `startoggle_icon0/1` 17×17 | V |
| `rotateleft` / `rotateright` | 36×22 at x 330…366 / 367…403 (pitch 37 px, 5 px after the star); icons 11×15 | V |
| `webupload_rect` / `webupload` / `webupload_icon` | 147×44 slot / 141×35 / 18×14 | V |
| `outputs` | 424×29 at canvas (373,480)–(797,509) | V |
| `separator` | 497×2 | V |

Order from the left of the right-hand group: loupe → slider → four toggles. The
toggles have **no text labels**, only tooltips, and fire on mouse-down. There are
no "−" / "+" buttons next to the slider.

Back-measured on the 1918×1030 screenshot (bar top y = 927, bottom 2 px
clipped): `infotext` y 927…943; `scratchback` x 5…684, y 947…1027; `separator`
x 697…1902, y 977…978; `webupload` x 697…837 (141 px), y 988…1022 (35 px);
star / rotate x 697…732 / 738…773 / 775…810 at y 947…968; three tray buttons
x 644…677 at y 952…973 / 973…993 / 1001…1022. `V`
[PPY:konyvtar-ablak-meretek.md].

Output buttons (Print, E-mail, Export, Shop, Hello, Blogger, Collage, Movie,
More…) are 55×36 buttons in 59×40 cells at a **55 px** pitch; see
[photo-tray.md §8](photo-tray.md#8-output-button-row).

### 8.2 Activity indicator (`activity.tre`)

A separate document at the top right of the library: 35×28 at canvas
(760,5)–(795,33), 5 px from the top and from the right of `mainuipanel`
(`m_offsetRT`). `S` [PPY:ui-audit-mainwindow.md].

| Element | Size | Note |
|---|---|---|
| `docbounds`, `base`, `spinnermask`, `thumbbounds`, `activitythumb` | 35×28 | `activitythumb` bicubic with shadow, hidden by default |
| `spinner` | 26×26 at (5,1)–(31,27) | `m_centerXY`, `m_hidden` |
| `activitybutton` (`vbutton`) | 22×28, x 7…29 | the cancel button, `m_hidden` |

The cancel is real (a flag at `+0x51` is read by the worker). Its confirmation
uses `IBackgroundNotify::*`: title "Want to Cancel?", text "Do you want to cancel
this operation?", buttons "Cancel Operation" / "Don't Cancel". Instances:
`activitycapture` (capture-movie popups) and `editpanelactivity` (in the editor;
spinner + mask only – **not cancellable**). Face-scan progress texts: "Scanning
for faces...", "%d%% complete", "Scanning,", "Sorting face data...", "Looking for
other people...". The spinner frame rate and whether a progress state exists are
open.

### 8.3 "Single action" bar (clip-gathering mode)

The message bar of the "Get More…" clip-collection mode of the collage and movie
makers (not a progress bar), `m_hidden` by default:

| Element | Size (px) | Status |
|---|---|---|
| `single_action_container` | 502×40 on the canvas | **not normative** – four constraints, centred |
| `single_action_group` | 481×30 | fixed |
| `single_action_message` | 335×26 | fixed, right-aligned |
| `single_action_return` | 109×43 | fixed |
| `single_action_close` | 18×18 | fixed |

`S` [PPY:konyvtar-ablak-meretek.md]; see [collage.md](../features/collage.md).

## 9. Blue info bar

A one-line strip at the **very top of the bottom bar** (`infotext` /
`infotext_clip`), not under the toolbar.

| Property | Value | Conf | Source |
|---|---|---|---|
| Position | top of `basecontrolset`: respack y 429…443 (14 px); measured y 928…942 (or 927…943) | V | [PPY:kek-info-sav.md] |
| Margins | `XConstraint 0,0,20` / `1,1,−20`; text centred in the window (measured |Δ| ≤ 0.5 px on 20 screenshots); `forceuidirection 1` | V | same |
| Font / colour | `m_displayfont12`, white bold about 12 px on `#568fb7` | S | same |
| Gap to the button row | 6 px (y 443 → 449) | V | [PPY:konyvtar-ablak-meretek.md] |
| Who writes the text | code, not `.tre`: `GetSelectionInfo` `0x0056fbc0`, `BigView` `0x00566a70`, `0x005706b0` | V | [PPY:kek-info-sav.md] |

The respack rectangle of `infotext_clip` was disproved by measurement; the `.tre`
constraints above win (see [README §3](README.md#3-how-geometry-is-specified-and-derived)).

### 9.1 Text modes

The separator inside the strip is **five spaces** (`0x00c88efc`).

| Mode | Resource key | Format |
|---|---|---|
| No selection | `il_GetSelectionInfo::1` | "No Selection" |
| One image | `::2` | `%s     %s     %dx%d pixels     %s` (file name, date-time, width×height "pixels", file size) |
| Several, different dates | `::3` + `::4` | `%s pictures` + `     %s to %s     %s on disk` |
| Several, same date | `::3` + `::5` | `%s pictures` + `     %s      %s on disk` |

`::4` vs `::5` is chosen by comparing the **formatted** date strings character by
character (`0x00570170`–`0x0057018a`). The multi-selection date is the long form
with weekday; the single-image date is a short numeric date with time.

Big view (single-image viewer): `il_BigView::1` is the four-field line above;
`::2` `     (%2$d / %1$d)`; `::3` `(nincs)` (kept in the source language); `::4`
`%1$d / %2$d`. When the selection has tags, "Tags: " plus `%s (%d)` per tag is
appended only if non-empty (`0x0056f920`). Size steps (`0x0098f9f0`): `%.0f bytes`,
`%.0f KB`, `%.1f MB`, `%.1f GB`, `%.1f TB`; counts ≥ 1000 get thousands grouping.

Examples (Hungarian UI): folder "25 képek   2026. január 2., péntek-2026. május
18., hétfő   37,5 MB a lemezen"; selection "fájlnév.jpg   2026. 02. 20. 3:28:06
1920x1080 képpont   1,4 MB"; viewer "mappa > fájlnév.jpg   dátum   4080x3060
képpont   3,6 MB   (199 / 10)". The range separator is a hyphen-minus, not an en
dash. `S` [PPY:kek-info-sav.md].

### 9.2 Truncation when the text is too long

Pixel-based (`GetTextExtentExPointA`, ellipsis "..." at `0x00cb3ee4`), in this
order:

1. Full line `folder > name  date  resolution  size  (N / i)  tags`.
2. Drop the `folder > ` prefix.
3. Cut the **middle of the file name** with "...". One measurement: head 84 px +
   "..." about 7 px + tail 58 px in a 149 px field (a 60 / 40 split is a candidate
   only).

Not examined: video text, missing or corrupt files. `S`.

## 10. Toolbar behaviour

Dispatcher `0x005d9cc0` (7153 B). Details per button:

| Button | Handler | Behaviour | Conf |
|---|---|---|---|
| `importbutton` | `0x005d3010` (223 B) | always enabled, no error branch; switches to the import panel (`m_acquire_enable`); it is the **only** Import entry point (there is no File-menu Import) | S |
| `newalbum` | `0x005eb810` (245 B) | default name from `IDS_DEFAULT_ALBUM_NAME` (id 138) = "Untitled"; opens the **Album Properties** dialog (`CEditAlbum`, `0x006dc030`); only OK creates the (empty) album (`0x0055d120`), Cancel does nothing. Dialog fields: Name, Date, Music/Browse, Place taken, Description, OK / Cancel. Menu equivalent File ▸ "&New Album..." (`0x9d67`, Ctrl+N; `0xa03f` also reaches the handler). The original thumbnail context menu has no "New Album" (it has "Add to Album") | S |
| `flatview` / `folderview` | `0x00575130` | switch the folder view (§5.5); only `folderview` has `prenotify` | S |
| `folderviewpopup` | `0x005e2000` | opens the View-options menu on mouse-down (§5.4); it does **not** open a settings dialog | S |
| `webcambutton` | `0x0062c340` (183 B) | singleton check via `EnumWindows` and a "wCPG" marker, then creates the `capturemoviepanelpopup` panel; gate `0x0067d720` = a capture device exists | S |

Tooltips appear after a **600 ms** delay (`ytToolTip`) and only when the
preference `ShowTooltips` is on (see [design-tokens §7](design-tokens.md#7-animation-and-timing)).
The menu bar equivalents are in [menus.md](menus.md).

## 11. `View ▸ Display Mode` is *not* a grid-layout switch

The submenu **View ▸ &Display Mode** is an exclusive radio group of eleven
**screen colour-rendering post-processors**, applied per scan line when the
picture is painted on screen (inferred strongly from the algorithms; nothing
written to files). It does **not** select grid / folder / timeline layouts (those
are the folder-view buttons of §5.5 and the Timeline feature, see
[timeline.md](../features/timeline.md)). `S` [PPY:picasa-megjelenitesi-modok.md].

Order of the entries (`0x00559c9e`–`0x0055a03e`; four separators, 15 records of
20 bytes; no accelerators, no tooltips): &Automatic, &24-bit, &16-bit (dithered),
&Remote Desktop, &LCD Whitepoint, &Projector Mode, &Show overflow pixels, &Mac
Gamma (1.6), Linear &Gamma (2.2), &Sepia, &Black and White.

| Mode | Algorithm | Conf |
|---|---|---|
| 24-bit | none | S |
| Automatic | 16-bit dithering only if the screen depth is 16 | S |
| 16-bit (dithered) | add noise B += 0…7, G += 0…3, R += 0…7 (mask `0x00070307`, MT19937-style generator) | S |
| LCD Whitepoint | × 246/256 | S |
| Projector Mode | × 220/256 | S |
| Show overflow pixels | pure white → `#FF7F7F` (black clipping is not marked) | S |
| Mac Gamma (1.6) | hard-coded 256-byte table at `0x00d32bd0` (effective exponent about 1.45; an older note gives `255·(x/255)^(1.6/2.2)`) | S |
| Linear Gamma (2.2) | table `round(pow(c/255, 1/2.2) · 255)` | S |
| Sepia | luma, lighten `255 − (255 − Y) · 218/256`, overlay `#9B7D63` | S |
| Black and White | `Y = (77R + 151G + 28B) >> 8` | S |
| Remote Desktop | `B+G+R < 96` → black, `> 672` → white, else `& 0xE0` per channel | S |

The choice is **not persisted**: every start is "Automatic". Preference
`Preferences\RemoteDesktopCheck` (default 1) makes the program ask in a remote
session. The twelfth item, "Use Colour Management" (`ID_VIEW_COLOR_MANAGED`,
littleCMS), is documented elsewhere. The single-image viewer has no Display Mode
menu.

## 12. Floating notifications (brief)

Background events are announced by a small, always-on-top tool window, the
**Picasa Notifier** (class `CNotifierPopup`), placed relative to the *work area*
(`SPI_GETWORKAREA`) with a 144 px offset from the edge; clicking it leads to the
result (for example "Screenshot saved – click to view"). Its layout, texts and
timing belong to [dialogs.md](dialogs.md). `S` [PPY:picasa-lebego-ertesito.md].

## Open questions

1. **Zoom slider mapping.** The range of `Thumbscale`, the thumbnail pixel sizes at
   the slider's ends and the caption line layout are not found. `?`
2. **Folder-row metrics in the code-drawn list**: apart from `alist_height` 22 and
   `alist_indent` 17 the exact icon offsets, text baseline and count alignment are
   not in the pack. `?`
3. **Badge corners.** The exact cell corner of each overlay badge (hold, star,
   video, geo, upload, edited). `?`
4. **Hover, selection and drag-over visuals** of folder rows: only the colour
   tokens are known ([design-tokens §2.1](design-tokens.md#2-colours)); the
   precise rendering (full-row fill, insets) is not measured. `?`
5. **Window chrome**: exact menu-bar height and any status text area besides the
   blue strip (the `statustext` element is an off-screen proxy). `?`
6. **Hover/pressed look** of the toolbar buttons (bitmaps per state, no colour
   tokens). `?`
7. **Dateless rows in recent-changes mode** ("1899" case), the exact change-date
   field used for the "Updated" header, and the behaviour when a folder disappears
   from disk while in a view. `?`
8. **Spinner animation rate** and a possible progress state of the activity
   indicator. `?`
9. Whether the `scratch` tray and the "Selection" label are drawn at S = 0.365·W
   on every DPI scale (only 100 % was measured). `?`

## Screenshots (planned)

* `screenshots/library-overview-1920.png` – maximised library at 1920×1080,
  English UI, ~25 folders, one folder selected (measure the three bands, panel
  and splitter).
* `screenshots/library-resize-series.png` – the same window at 800, 1024, 1280 and
  1920 px width (verify the anchoring table of §3, especially the search bar
  formula and S = 0.365·W).
* `screenshots/library-folder-panel-states.png` – folder panel in flat view and
  tree view, expanded/collapsed headers, hover/selected/drag-target rows,
  year labels (measure row height, indent, icon offsets).
* `screenshots/library-view-options-menu.png` – the View-options popup (and the
  Shortcuts submenu).
* `screenshots/library-grid-zoom-min-max.png` – the grid at the smallest and
  largest slider position (thumbnail size, gutters, caption lines).
* `screenshots/library-grid-badges.png` – starred, video, geo-tagged, uploaded and
  edited thumbnails (badge corners).
* `screenshots/library-empty-state.png` – an empty folder/search result (message
  position, font).
* `screenshots/library-magnifier.png` – the loupe active over a thumbnail (103 px
  lens, 161×161 content).
* `screenshots/library-info-strip-modes.png` – none / one / several (same and
  different dates) selected, plus a very long file name (truncation).
* `screenshots/library-scrollbar-states.png` – the four-button scrollbar.
* `screenshots/library-search-filters.png` – the filter buttons on/off and the
  expanded search-options strip.
