# GUI documentation: windows, views, geometry

Index of the pages that describe the graphical user interface of the Picasa 3.x
desktop program: which windows and views exist, where each is specified, and –
most important for the pixel-level pages – **how the geometry numbers were
obtained**, which of them are normative and which are only observed, and the
coordinate and anchoring conventions that all GUI pages share. Read §3 and §4
once before using any table in the other GUI pages.

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY] (picasa-respack-format, konyvtar-ablak-meretek, picasa-fo-ablak-elrendezes, ui-lefedettseg,
         ui-audit-mainwindow, binaris-regeszet-modszertan), [OBS] (pixel measurements on screenshots of an original
         Picasa 3.9 UI, as reported in the PPY notes)
```

Confidence tags (`V`, `S`, `I`, `?`) are those of
[the conventions page](../00-conventions-and-sources.md).

## 1. Window and view inventory

Picasa's UI is a single main window (`Picasa3.exe`) whose content is a stack of
*documents/panels*; there are no separate top-level windows for the editor or
the collage maker. The top-level panels swapped by the global panel root
(`panelroot.tre`) are the library (`mainuipanel`), Movie Maker
(`makemoviepanel`), Collage (`collagepanel`) and Import (`acquirepanel`); the
editor, print panel and the publish control sets live inside `thumbui.tre` and
are shown or hidden by mode macros. The UI is drawn by an in-house toolkit
(window classes `ytWindow` / `ytFrameWindow`, `.tre` layout files, `.fen` dialog
descriptions such as `options.fen`), not by Win32 controls; the menu bar is a
native menu (see [architecture](../overview/architecture.md)). The resource inventory counts
**2020 elements in 74 panels**, of which about 1300 are pure drawing elements
(backgrounds, frames, icons, masks, clips, handles) and about 600 carry a label
or tooltip or are named like controls (heuristic classification). `S`
[PPY:ui-lefedettseg.md]

| View / window | What it is | Main layout modules (`.tre`) | Specified on |
|---|---|---|---|
| **Library** (main window) | top bar, folder panel, thumbnail grid, bottom bar, info strip | `thumbui` (140 elements), `panelroot`, `searchcontainer` (25), `searchoptions`, `headerpanel` (30), `throttle` (scrollbar) | [library-window.md](library-window.md) |
| **Photo Tray** | the "Selection" strip, three buttons, output button row | `thumbui`, `scratch`, `outputlayout` (31) | [photo-tray.md](photo-tray.md) |
| **Right drawer** | People, Places, Tags, Properties panels | `rightdrawerpanel`, `peoplepanel`, `geopanel`, `tagpanel`, `propertiespanel` | [right-drawer.md](right-drawer.md) |
| **Folder / people headers** | album and face header panels above the grid | `headerpanel`, `faceheaderpanel` (39), `unknownfaceheaderpanel` (18) | [library-window.md](library-window.md), [faces and people](../features/faces-and-people.md) |
| **Editor** (Edit view) | left tool panel (280 px, five tabs), filmstrip on top, image canvas, zoom bar | `editpanel` (312), `edittextpanel` (45), the editor sliders, `nav` (floating zoom navigator), `nerdview` (histogram) | [editor-layout.md](editor-layout.md), [editing tools](../features/editing-tools.md), [effects](../features/effects.md) |
| **Viewer / slideshow** | one-up view, full-screen slideshow overlay, video bar | `oneup` (33), `editoneup` (34), `slideshowctrls`, `video_control_bar`, `moviecontrols`, `movieeditpanel` | [viewer and slideshow](../features/viewer-and-slideshow.md) |
| **Collage** | collage canvas and its settings/clips tabs | `collagepanel` (108) | [collage](../features/collage.md) |
| **Movie Maker** | movie project panel, capture popup | `makemoviepanel` (111), `capturemoviepanelpopup` (45), `titledialog` | [movie](../features/movie.md) |
| **Import** | import source and import tray | `acquirepanel` (67), `initialscan` (18) | [import](../features/import.md) |
| **Print** | print panel, print options | `printpanel` (73), `printoptions` (49) | [print](../features/print.md) |
| **Export / publish** | export, e-mail, gift CD, backup, upload controls | `publish` (125), `compose_mail`, `choose_mail` | [export and sharing](../features/export-and-sharing.md), [backup](../features/backup.md) |
| **Folder Manager** and **Options** | folder-watching dialog; application preferences | `foldermgr` (32); the options template | [library and folders](../features/library-and-folders.md), [options-dialog.md](options-dialog.md) |
| **Small dialogs** | wait/progress dialogs, quick-tag setup, button manager, the `gedialog` panel (Places / Google Earth), instruction bubbles | `wait_dialog`, `modalprogress`, `quicktagconfig` (33), `buttonmgr` (29), `gedialog`, `instructionpanel`, `pickerpanel` | [dialogs.md](dialogs.md), [options-dialog.md](options-dialog.md) |
| **Web-service panels** | Picasa Web Albums upload, sharing, Buzz | `upload` (61), `buzzupload` (55), `compose_share` (49), `collab` (23), `uploadmgr` (17) | defunct since 2016: [web-albums](../features/web-albums.md) |
| **Menus, shortcuts, mouse** | menu bar, context menus, key bindings, selection and drag-and-drop mechanics | – | [menus.md](menus.md), [context-menus.md](context-menus.md), [keyboard-shortcuts.md](keyboard-shortcuts.md), [mouse-and-selection.md](mouse-and-selection.md) |

The number in brackets is the element count of the module in the resource
inventory. Panels with two elements are the slider templates (zoom, time,
transition, tool sliders, …).

Facts that apply to the main window as a whole (state, constants, mode macros)
are in [library-window.md §1–§2](library-window.md#1-overview); notably the
window has **no minimum size** and starts maximised.

## 2. Pages in this documentation set

### 2.1 GUI pages (this folder)

| Page | Content |
|---|---|
| [library-window.md](library-window.md) | pixel-level Library window: bands, constants, splitter, top bar, folder panel, grid, magnifier, bottom bar, info strip, toolbar behaviour |
| [right-drawer.md](right-drawer.md) | the right drawer: 276-px canvas, header, People / Places / Tags / Properties panels |
| [photo-tray.md](photo-tray.md) | the Photo Tray: layout, thumbnails, buttons, folder token, menu, drag and drop, output button row, Add-to-Album menu |
| [design-tokens.md](design-tokens.md) | colours, fonts, icon sizes, spacings, timings, cursors – original values only |
| [editor-layout.md](editor-layout.md) | the Edit view layout |
| [menus.md](menus.md) | menu bar inventory |
| [context-menus.md](context-menus.md) | right-click menus |
| [keyboard-shortcuts.md](keyboard-shortcuts.md) | key bindings |
| [options-dialog.md](options-dialog.md) | Tools ▸ Options |
| [`dialogs.md`](dialogs.md) | catalogue of dialogs |
| [`mouse-and-selection.md`](mouse-and-selection.md) | selection model, drag and drop |
| [screenshots/README.md](screenshots/README.md) | the planned screenshot collection |

### 2.2 Feature pages (behaviour behind the GUI)

[library and folders](../features/library-and-folders.md) ·
[import](../features/import.md) ·
[albums and collections](../features/albums-and-collections.md) ·
[search and filtering](../features/search-and-filtering.md) ·
[timeline](../features/timeline.md) ·
[backup](../features/backup.md) ·
[startup and shutdown](../features/startup-and-shutdown.md) ·
[tags, captions and stars](../features/tags-captions-and-stars.md) ·
[faces and people](../features/faces-and-people.md) ·
[places and geotagging](../features/places-and-geotagging.md) ·
[editing tools](../features/editing-tools.md) ·
[effects](../features/effects.md) ·
[viewer and slideshow](../features/viewer-and-slideshow.md) ·
[collage](../features/collage.md) ·
[movie](../features/movie.md) ·
[export and sharing](../features/export-and-sharing.md) ·
[print](../features/print.md) ·
[web albums](../features/web-albums.md)

### 2.3 Overview and storage pages

[history and versions](../overview/history-and-versions.md) ·
[platforms and editions](../overview/platforms-and-editions.md) ·
[architecture](../overview/architecture.md) ·
[supported file types](../overview/supported-file-types.md) ·
[profile directory](../storage/profile-directory.md) ·
[`.picasa.ini`](../storage/picasa-ini.md) ·
[PMP format](../storage/pmp-format.md) ·
[PMP tables](../storage/pmp-tables.md) ·
[thumbnail cache](../storage/thumbnail-cache.md) ·
[`contacts.xml`](../storage/contacts-xml.md)

## 3. How geometry is specified and derived

All sizes on the GUI pages are **pixels at 100 % DPI** unless stated. There is
no scaling step between a number in a table and a pixel on screen. Whether a
number is *normative* or merely *observed* depends on where it came from.

### 3.1 Where the GUI is defined: the resource pack

The look and layout of the whole UI is data, not code. The resource pack
`respack.yt` (an index of named blocks; 2909 entries in the analysed build)
holds two kinds of entry:

| Entry | Count | Content |
|---|---:|---|
| `layer:<module>/<element>` | 2769 | a drawable bitmap layer: icon, button state, frame, solid fill |
| `tre:<module>` | 140 | the **layout source** of a panel (about 296 KB of plain ASCII) |

* **Layer header** (13 bytes): `int16 LE x0, y0, x1, y1` (`x1`, `y1` exclusive;
  signed – 17 layers have negative origins), `uint16` opacity (256 = opaque),
  `uint16` reserved (0), `uint8` encoding (0 empty, 1 RLE, 2 solid fill). So
  every element has an exact **pixel rectangle** on its panel's *design
  canvas*. `V` [PPY:picasa-respack-format.md §3]
* **`.tre` source**: a declarative tree. `element: parent` declares the parent;
  `XConstraint` / `YConstraint` lines place it; `Property …` sets attributes;
  `Handler …` binds behaviour; macros (`#define`, §4.3) group common
  constraints. `*_text.tre` files hold only `Label`, `Text` and `Tooltip`
  bindings.
* **Localisation chain.** `tre:<module>` gives the element names and layout;
  `tre:<module>_text` the label/tooltip bindings; the string table of
  `Picasa3i18n.dll` (41 languages) the translations (ids like
  `oneup/tllabel.title`); `layer:<module>/…` the graphics of the same element.
  The same names are used by the button definition files (`buttons/*.pbz`) and
  `fliprtl.txt`.
* A few numbers do not live in the pack at all: `runtime/constants.ui` (a text
  file with row heights and selection colours), the executable (fade times,
  display-mode colour constants) and the pre-rendered `.ytf` font caches. See
  [design-tokens §1](design-tokens.md#1-where-an-original-value-comes-from).

### 3.2 Design canvas and runtime pixels

* Each panel is authored on a **design canvas**. The library window uses
  800×534; the right drawer a fixed 276-px-wide canvas; the editor panel, the
  collage and so on have their own. Origin is the top-left corner, x grows to
  the right, y downwards; a layer rectangle is `[x0, x1) × [y0, y1)` and its
  size is `x1 − x0`, `y1 − y0`.
* **Sizes** (width, height of a control or icon) are read from the layer
  rectangles and are **pixel-exact at runtime**. The sizes of controls are
  *not* stretched: the panel is laid out by constraints, not scaled.
* **Absolute x/y on the canvas** are a design drawing. For the library window
  they are **not** the runtime positions (the left panel is 210 px wide on the
  canvas but 240 px at run time; the splitter strip is 210…218 on the canvas but
  starts at `HLISTOFFSET2 − 4` at run time). The tables of the library pages
  label such numbers *canvas*. For the right drawer, which is authored on a
  canvas of its own fixed size, the absolute positions are usable.

### 3.3 Which source is normative

Rule, established by comparing the 1381 controls present in both sources:
the `.tre` states a size for only **4 of 1381** (0.3 %).

| Question | Normative source | Conf |
|---|---|---|
| structure: parent, anchoring, behaviour, text, which elements exist | the **`.tre`** | V |
| geometry: x, y, width, height of a control | the **layer rectangle** in `respack.yt` | V |
| a runtime position given by a `.tre` constraint | the **constraint wins** over the layer rectangle (e.g. the info-text clip rectangle of the pack was disproved by measurement) | V |
| *whether a control is shown* in the release | neither source proves it – see §3.4 and the "negative result" rule below | S |

**Negative-result rule.** A `.tre` element or a string-table key does not prove
that a control is visible in the final product; conversely, "no string found"
is weaker than "string found". Observed evidence (screenshots) outranks both
when it contradicts them, and a later correction in the source notes
(`HELYESBÍTÉS`, `MEGDŐLT`) outranks an earlier statement – the GUI pages always
state the final reading and name the superseded one.

**Screenshots.** Numbers measured on 1:1 screenshots (1920×1080 and
1918×1030 captures of a Picasa 3.9 UI, Hungarian or English) are marked
*observed*. Where the pack gives the exact rectangle, a screenshot is used only
to cross-check; it is never used to scale a number. A measurement that depends
on a threshold is not trusted until the threshold has been tightened until the
structure separates (a recorded pitfall of the tray measurements).

### 3.4 The `#` marker: comment in `.tre`, type marker in a layer name

The character `#` means two different things and mixing them up has produced
wrong "dead code" claims:

| Where | Meaning |
|---|---|
| **start of a line in a `.tre`** | a real **comment** – except the preprocessor directives `#define`, `#include`, `#includeonce` and `#includesystem`. A commented-out element line means the element receives no placement, i.e. it does **not appear** (e.g. the three `#Label` lines of the tray buttons, a commented-out `collagepanel` include, the right drawer's tab bar). |
| **inside a layer name** (257 of 2909) | only a **layer-type marker** (composite/overlay layers such as `thumbui/#holdadorner`, `adorners/#geo`, `#histogram_icon`). It does **not** mean the layer is unused. |

Consequence for reading the inventory: an element whose name starts with `#` in
the *layer* list may be live; an element commented out with `#` in the `.tre`
is not placed. Commented-out elements can still have a rectangle in the pack
(the four abandoned folder-list controls `#navback`, `#navfw`, `#listbox_title`
and `#listbox_title_button` are an example, see
[library-window.md](library-window.md)), which is why a pack rectangle alone
does not prove visibility.

### 3.5 Counts and cross-checks

Typical cross-checks used on the pixel-level pages: the right-drawer tab-bar
correction, the 55-px output-button pitch (pack says 59), the tray cell sizes
(16 observations), the splitter clamp, the info-bar clip. Where a number was
corrected by a later source, the page keeps a one-line note ("superseded") and
lists the contradiction in its *Open questions* or in the text.

## 4. Anchoring conventions

### 4.1 Constraint syntax

```text
element: parent
XConstraint a, b, c          ; a = edge/point of the element (0 left, 0.5 centre, 1 right)
                             ; b = position on the parent as a fraction of its width
                             ; c = pixel offset (a variable name may be given instead/in addition)
YConstraint a, b, c          ; the same for the vertical axis
```

| Pattern | Reads as |
|---|---|
| `0.5, 0.5, 0` | centred on the parent |
| `0,0,0` + `1,1,0` | stretched over the whole parent |
| `0,0,5` + `1,1,-50` | 5 px inside the left edge, right edge 50 px inside the parent's right edge |
| `1, .365, -15` | right edge at 36.5 % of the parent's width minus 15 px |
| `0, 0, -9999` (`m_render_offscreen`) | pushed off-screen: the element exists but is invisible – an invisible command proxy used to keep hidden buttons alive for key commands |

The argument order is **inferred from the measured results** (older source text
words it as "parent point *a* ↔ own point *b*", which does not fit
`1, .365, -15`): the results – e.g. `scratchback` right edge at 0.365·W − 15,
`searchcontainer` at 0.4·W … W − 70 – were verified on screenshots. Order `I`,
results `V`.

A single-axis constraint (`m_offsetLT`, …) fixes only an offset from a corner;
the size then comes from the layer rectangle. A pair of constraints on one
axis (left + right) determines the size from the parent.

### 4.2 Named variables

Some offsets are resource variables changed at run time, for example
`HLISTOFFSET2` (folder-panel width, 240), `searchtop` (top-bar height, 35 / 62),
`publishbottom` (bottom-bar height, −105), `RIGHTDRAWEROFFSET` (0 / −280),
`LEFTDRAWEROFFSET`, `tabdiv`. They are moved by `Handler varbutton` and
`Handler hsplitoffset`; the tables are in
[library-window.md §2](library-window.md#2-constants-and-structure).

### 4.3 Macros

`macros.tre` and `fontmacros_win.tre` define 105 unique `#define` macros: 37
layout macros, 19 mixed, 46 property-only; 30 carry non-zero pixel offsets and
**none carries a size**. The ones the GUI pages refer to:

| Macro | Effect |
|---|---|
| `m_offsetL`, `m_offsetR`, `m_offsetT`, `m_offsetB` | glue to one edge |
| `m_offsetLT`, `m_offsetRT` | glue to a corner (left-top / right-top) |
| `m_offsetLRB` | glued to left, right and bottom |
| `m_centerXY`, `m_centerY` | centred on both axes / vertically |
| `m_alignL` | left-aligned |
| `m_scaleX`, `m_scaleXY` | stretch along one / both axes |
| `m_hidden` | `Property setvisible 0` – hidden until a `showtarget` makes it visible |
| `m_fakehidden` | `setvisible 0` plus `hiddentimer 1` – an event gate |
| `m_render_offscreen` | `0,0,-9999` – invisible proxy (see above) |
| `m_buttontypecolor`, `…2`, `…3`, `…4` | text colour of a button in its three states (normal / hover / pressed) |
| `m_displayfont12/14/16/18_Reg` | text styles – see [design-tokens §3](design-tokens.md#3-typography) |

`Property hidden` does not exist; `hitbox` and `wraptext` are ignored by the
executable. The `Property` parser knows 53 keys in the executable and 65 appear
in the corpus. `V` [PPY:picasa-respack-format.md §8–§9]

### 4.4 Panels, modes and visibility

`showtarget` / `hidetarget` pairs give the complete panel navigation (which
button shows which panel, e.g. the five editor tabs, the four right-drawer
panels, the histogram). The library, the editor and the print panel are modes of
one document; see the mode macros in
[library-window.md §2.4](library-window.md#24-mode-macros-and-varbutton).

### 4.5 Proportional bands in the bottom bar

The bottom bar splits at **S = 0.365 · W**; the tray is anchored to the left of
S and the upload slot, star/rotate group and output row to S. Elements measured
in the screenshots are given relative to S and as absolute values at the
captured width. See [library-window.md §3](library-window.md#3-resizing-and-anchoring-rules)
and [photo-tray.md §2](photo-tray.md#2-layout-and-anchoring).

## Open questions

1. **DPI scaling.** All numbers were measured at 100 % DPI; the behaviour at
   other scales (and the relation of the 800×534 canvas to a window of another
   size) is not documented. `?`
2. **Argument order** of `XConstraint`/`YConstraint` is inferred from results,
   not read from the parser. `I`
3. **Visibility in the release** of controls that exist in the `.tre` is known
   only where a screenshot or a code path confirms it; elsewhere the pages say
   "present in the layout". `?`
4. **Pixel-level state variants** (hover, pressed, disabled bitmaps) are mostly
   not measured; see [design-tokens §10](design-tokens.md#10-hover-and-selection-visuals-what-is-not-in-the-pack).
5. **Window chrome** of the main window (menu bar height, any status area
   besides the blue info strip) is not measured. `?`

## Screenshots (planned)

A **massive screenshot collection** is planned – every window, panel, dialog,
menu, tool state and tooltip of Picasa 3 at known window sizes, with sidecar
measurement files – to turn the derived numbers of these pages into verified
ones. The work is **postponed**; nothing is checked in yet. Scope, capture
protocol and file naming: [screenshots/README.md](screenshots/README.md).
Each GUI page ends with its own list of the screenshots it needs.
