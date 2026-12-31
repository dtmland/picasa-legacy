# Right drawer (People, Places, Tags, Properties)

The **right drawer** is the sliding side panel on the right edge of the Picasa
3.x main window. It is *one* drawer with a common header; the four contents
(People, Places, Tags, Properties) replace each other inside it. This page gives
the geometry of the drawer and of every control in the four panels. Atoms such as
colours and fonts are in [design-tokens.md](design-tokens.md); the buttons that
open it live in the bottom bar ([library-window.md §8](library-window.md#8-bottom-bar-and-activity-indicator)).
The features behind the panels are described in
[faces and people](../features/faces-and-people.md),
[places and geotagging](../features/places-and-geotagging.md) and
[tags, captions and stars](../features/tags-captions-and-stars.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY] (jobb-fiok-meretek, picasa-fo-ablak-elrendezes, konyvtar-ablak-meretek,
         picasa-metaadat-tulajdonsagok, picasa-respack-format, binaris-regeszet-modszertan §14/c)
```

All sizes are **px at 100 % DPI**. Unlike the library window, the drawer panels
are authored on a **fixed-width canvas of their own** (276 px wide), and the
layout file only embeds them; therefore **the absolute x/y values below are
usable** (see [README §3](README.md#3-how-geometry-is-specified-and-derived)). Sizes
come from the resource-pack layer rectangles (80 elements: `rightdrawerpanel` 16,
`peoplepanel` 14, `tagpanel` 28, `geopanel` 18, `propertiespanel` 4); parents and
behaviour from `rightdrawerpanel.tre`. Status: `V` (normative: pack rectangle plus
layout agree).

## 1. Structure of the drawer

### 1.1 One drawer, four stacked panels

Elements that exist in the **released** pack (`rightdrawerpanel/…`; canvas 276×388):

| Element | Position (x, y) | Size (px) | Role | Conf |
|---|---|---|---|---|
| `base` / `docbounds` | (0, 0) | 276×388 | the drawer | V |
| `base_decrect` (`decrect(insetleft2)`) | (0, 0) | 276×388 | the inset frame | V |
| `header` | (24, 0) | 3×30 | the **30 px** high header bar | V |
| `size_toggle` | (8, 10) | 14×14 | switches between the small and the large drawer | V |
| `title_text` | (29, 5) | 218×19 | the title, centred (`m_centerXY`, `m_displayfont16`) | V |
| `close` | (255, 10) | 14×14 | closes the drawer | V |
| `propertiespanel` | (0, 31) | 276×357 | Properties content | V |
| `tagpanel` | (0, 31) | 276×357 | Tags content | V |
| `peoplepanel` | (0, 31) | 276×357 | People content | V |
| `geopanel` | (0, 31) | 276×357 | Places content | V |

The **four panels sit exactly on top of each other** (same position, same size);
only one is visible at a time. The canvas height is 388 in the final pack (an
older design note said 360).

```text
rightdrawerpanel (276 × 388)
┌──────────────────────────────────────┐
│[◂▸]        title (centred)        [x]│  header 30 px
├──────────────────────────────────────┤  y = 31
│  one of: Properties / Tags /         │
│          People / Places             │  panel 276 × 357
│  (content inset +4 left / −2 right)  │
└──────────────────────────────────────┘
 size_toggle (8,10) 14×14        close (255,10) 14×14
```

`S` the "+4 / −2" inset of the content inside the frame: [PPY:jobb-fiok-meretek.md].

### 1.2 Correction: the tab bar is commented out (2026-08-16)

An earlier reading of the layout (and a design diagram) showed a **tab bar** below
the header. In the released pack the tab bar and all four tabs are **commented
out with `#`**:

```text
#buttcontainer: tab_container            (  2,  5)  273x25
#superbutton(drawer_tab, tab1): tab1     (  2,  5)   89x25
#superbutton(drawer_tab, tab2): tab2     ( 94,  5)   89x25
#superbutton(drawer_tab, tab3): tab3     (186,  5)   89x25
#superbutton(drawer_tab, tab4): tab4     (186,  5)   89x25
```

It was a design-time bar (3 × 89 + 2 × 3 gap = 273 px); `tab3` and `tab4` were
meant to share one slot. **There are no tabs in the shipped drawer.** The header
holds only three controls (size toggle, title, close); the panel is switched
through the **View** menu, and the **title names the panel in front**.
`V` [PPY:jobb-fiok-meretek.md] (raw pack read; the `#` prefix is the comment
marker, see [README §3.4](README.md#3-how-geometry-is-specified-and-derived)).

What stays valid from the earlier reading: one drawer of 276×388 with a common
30 px header, four panels stacked in the same place.

### 1.3 Title text

| Panel | Title resource | English | Hungarian (localised pack) |
|---|---|---|---|
| Properties | `PropertiesPanel::title` | Properties | Tulajdonságok |
| Tags | `TagPanel::tags` | Tags | Címkék |
| People | `PeoplePanel::title` | People | Emberek |
| Places | `GeoPanel::title` | Places | Helyek |

The English `eMenuView` labels are "&Properties", "&Tags", "&People", "&Places"
(`eMenuView::ID_VIEW_PROPERTIES`, `ID_CAPTAG`, `ID_VIEW_PEOPLE`, `ID_VIEW_PLACES`);
the title is the **same text as the menu item** (the Hungarian pair is
confirmed; the English title wording is therefore inferred from the English menu
labels: `I`). `V` [PPY:jobb-fiok-meretek.md].

**Conflict recorded.** The first part of the source page says the title is the
fixed word *Metadata* (HU "Metaadatok", layout text `rightdrawerpanel_text.tre`,
line 1). The correction of 2026-08-16 shows the title is the **panel's own name**;
the static "Metaadatok" text is the layout's default. The newer statement is used.

### 1.4 Tooltips of the header buttons

| Button | HU tooltip (pack) | Meaning |
|---|---|---|
| `size_toggle` | „Váltás a kis és a nagy oldalpanel közt" | switch between the small and the large side panel |
| `close` | „Oldalpanel bezárása" | close the side panel |

The pack is localised; the English tooltip strings were not recorded. `S`
[PPY:jobb-fiok-meretek.md].

## 2. Opening, closing and the two widths

### 2.1 Open / closed

The drawer is moved by the layout variable `RIGHTDRAWEROFFSET`.

```text
thumbui/toggle_right_drawer: thumbui/basecontrolset
m_fakehidden
Property setpressed 0
Property showtarget thumbui/right_drawer
Handler varbutton RIGHTDRAWEROFFSET -280 0 1 editpanel/previewimage editpanel/previewimage2
```

| `RIGHTDRAWEROFFSET` | State |
|---:|---|
| 0 | closed (initial state) |
| −280 | open |

The drawer pushes the content in by **280 px**: the panel is 276 wide plus the
4 px frame. The toggle notifies `editpanel/previewimage` and `previewimage2` so the
editor preview is resized as well (hence the drawer is shared with the editor).
`toggle_right_drawer` is an `m_fakehidden` **15×16** invisible hit target at the
drawer's edge. `V` [PPY:jobb-fiok-meretek.md], [PPY:konyvtar-ablak-meretek.md].

| Item | Value | Conf | Source |
|---|---|---|---|
| Slide duration | 0.4 s (default of `varbutton`, animate = 1) | S | [PPY:picasa-fo-ablak-elrendezes.md] |
| Persistence | the offset **is persisted** and re-applied at start-up by `0x0040bf70` (it reads `RIGHTDRAWEROFFSET` by name and sets the visibility of `thumbui/right_drawer`, `thumbui/rightdrawerpanel` and the four panels) | V | same |
| Opening buttons | the four toggles in the bottom bar (`people_toggle` 60×24, `places_toggle`, `tags_toggle`, `properties_toggle`; tooltips "Show/Hide … Panel", fire on mouse-down) and the View menu | V | [PPY:konyvtar-ablak-meretek.md] |

### 2.2 Small and large drawer

`size_toggle` and `close` are handled by one handler (`0x00632060`, 377 B). The
`size_toggle` branch passes the button's pressed state (`[elem+0x359]`,
`0x006321ad`) to the width switcher `0x005d95d0` (`thumbui/toggle_right_drawer`):

| State | Drawer width | Evidence |
|---|---|---|
| off (default) | **280 px** | constant −280.0 at `0x00cf4e3c` (sign = offset to the left) |
| on ("large") | **min(30 % of the window width, 392 px)** | constants 0.3 (`0x00cf3ae0`) and 392.0 (`0x00cf4e40`); the smaller of the two is taken |

The large drawer is therefore **not a fixed size**; in a narrow window (< 280 px
for 30 %) the two states can coincide. `V` [PPY:jobb-fiok-meretek.md] (both
constants read from the binary). How the panel content reacts to the wider drawer
(do lists stretch? is the 276 canvas centred?) was not measured.

## 3. Common patterns

| Pattern | Size (px) | Where |
|---|---|---|
| list width | **260** (x 8…268; 8 px margin on both sides of the 276 canvas) | all four panels |
| section-label text | 213–220 × 14 | `status_label`, `add_tag_label`, `search_label`, `quick_label` |
| text input + button | 212×17 field + 28×28 button | Tags, Places |
| header button | 14×14 | `size_toggle`, `close` |
| paired button | 98×28 | `manual_cancel` |

The 260 px list width is a signature dimension of the drawer. `V`
[PPY:jobb-fiok-meretek.md].

## 4. People panel (`peoplepanel`)

Origin of the coordinates: the panel's own canvas (276 wide), x/y in px.

| Element | Size | Position | Note | Conf |
|---|---|---|---|---|
| `status_label` | 213×14 | x 10, y 6 | HU "Válasszon ki egy mappát az arcok megjelenítéséhez" (choose a folder to show faces) | V |
| `addname` (add name) | 163×20 | x 0, y 0 | position as authored; probably relative to its own group (`I`) | V |
| `ignore` | 163×17 | x 0, y 26 | | V |
| `suggestion_yes` | 27×22 | x 68 | accept a name suggestion; icon button, no text | V |
| `suggestion_no` | 27×22 | x 100 | reject a suggestion (pitch 32 px) | V |
| `peoplelist` | 260×322 | x 8…268 | list of people | V |
| `manual_frame` | 239×145 | x 18…257, y 105 | frame of the "add a face manually" mode | V |
| `manual_instructions` | 221×86 | x 27…248 | instruction text | V |
| `manual_cancel` | 98×28 | x 89…187, y 210 | | V |
| `manual_add` | 259×21 | x 8…267, y 331 | | V |

The accept / reject pair is two 27×22 icon buttons at a 32 px pitch (no text).
`V` [PPY:jobb-fiok-meretek.md].

## 5. Tags panel (`tagpanel`)

| Element | Size | Position | Conf |
|---|---|---|---|
| `add_tag_label` | 213×14 | x 8, y 6 | V |
| `input_group` (the input frame) | 266×39 | x 5…271, y 23 | V |
| `taginput` (the field) | 212×17 | x 19…231, y 36 | V |
| `taginput_base` (the field's frame) | 220×22 | x 13…233 | V |
| `addtag` (+ button) | 28×28 | x 237…265, y 29 | V |
| `add_icon` | 16×17 | inside `addtag` | V |
| `tag_info` | 255×14 | x 8…263, y 65 | V |
| `taglist` / `taglist_group` | 260×123 | x 8…268, y 83…206 | V |
| `quick_label` | 220×14 | y 245 | V |
| `quick_config` | 12×13 | x 249…261 | V |
| `quicktag_group` | 266×98 | below the label | V |

### 5.1 The ten quick-tag buttons (2 · 3 · 2 · 3)

Every quick-tag button is **21 px** high; neighbours are 2 px apart.

| Row | Buttons | Width (px) | y |
|---:|---|---:|---:|
| 1 | `quicktag_0`, `quicktag_1` | 128 / 129 | 262 |
| – | `divider` | 242×3 | 286 |
| 2 | `quicktag_2`, `quicktag_3`, `quicktag_4` | 85 | 292 |
| 3 | `quicktag_5`, `quicktag_6` | 128 / 129 | 315 |
| 4 | `quicktag_7`, `quicktag_8`, `quicktag_9` | 85 | 338 |

`V` [PPY:jobb-fiok-meretek.md]. (The labels of the buttons are the user's quick
tags. The layout inventory also has a `quicktagconfig` panel of 33 elements, which
is presumably what the `quick_config` button opens: `I`.)

## 6. Places panel (`geopanel`)

| Element | Size | Position | Note | Conf |
|---|---|---|---|---|
| `places_icon` | 14×21 | x 4, y 7 | | V |
| `geo_info` | 243×14 | x 18…261 | | V |
| `map_menu` (`popuplist`) | 104×19 | x 169…273, y 5 | map-type drop-down | V |
| `geolist` | 260×60 | x 8…268, y 28…88 | list of places | V |
| `geolist_group` (with frame) | 260×66 | y 25…91 | | V |
| `mapnode` (the map) | 264×284 | x 6…270, y 28…312 | | V |
| `loading_base` | 264×284 | same place as the map | map-loading overlay | V |
| `loading_title` | 213×25 | y 117 | | V |
| `loading_icon` | 64×52 | y 153 | | V |
| `search_label` | 213×14 | y 314 | HU "Cím keresése:" (search for an address) | V |
| `search_group` | 258×28 | x 10…268, y 328 | | V |
| `searchinput` | 212×17 | x 19…231 | | V |
| `search` (button) | 28×28 | x 237…265 | | V |
| `search_icon` | 17×17 | inside `search` | | V |

The search row is the same pattern as in the Tags panel: a 212×17 field and a
28×28 button in a 220×22 frame. `V` [PPY:jobb-fiok-meretek.md]. The map content
itself (tiles, markers) is described in
[places-and-geotagging.md](../features/places-and-geotagging.md).

## 7. Properties panel (`propertiespanel`)

| Element | Size | Position | Conf |
|---|---|---|---|
| `properties_info` | 253×28 | x 11…264, y 4 | V |
| `propertieslist` | 260×234 | x 8…268, y 32…266 | V |

That is all: **four** layout elements – a header text and a list, no buttons and
no input fields. `V` [PPY:jobb-fiok-meretek.md].

What the list shows is decided by `runtime/properties.xml`: its reader
(`0x00637660`) builds a chain of (key, hidden) pairs; the refresh routine
(`0x00636f80`) collects the value for all 335 keys but writes **only the rows on
that chain** (`0x006372f8`–`0x006374d3`). The shipped file has 44 elements, 6 of
them `hide="1"`. A property that is not in the file is collected but never shown
(for example *Light source* is not listed; the "White balance" row is key 94,
values "Auto"/"Manual", unknown codes are shown as the number). `S`
[PPY:picasa-metaadat-tulajdonsagok.md]. The property keys and their value
formatting are in [metadata-interop.md](../storage/metadata-interop.md).

## 8. Summary of sizes (quick lookup)

| What | Size (px) |
|---|---|
| Drawer canvas | 276×388 |
| Open offset (`RIGHTDRAWEROFFSET`) | −280 |
| Large state | min(0.3 × window width, 392) |
| Header | 30 high; buttons 14×14 at (8,10) and (255,10); title 218×19 at (29,5) |
| Content panels | 276×357 at (0,31) |
| Lists | 260 wide, x 8…268: People 260×322, Tags 260×123, Places 260×60, Properties 260×234 |
| Input + button | 212×17 + 28×28 |
| Map | 264×284 |
| Quick-tag buttons | 21 high; 128/129 or 85 wide |

## Open questions

1. Does the content canvas stay 276 px wide when the drawer is in the **large**
   state (up to 392 px), and how do lists and the map stretch? `?`
2. The English wording of the header tooltips (only the Hungarian pack text was
   read) and of the panel titles as seen on screen. `?`
3. Vertical extent of the open drawer in the library window (does it start at
   the top bar or below it, and end above the bottom bar?). Only the canvas
   height (388) is known; the screen-space rectangle was not measured. `?`
4. Whether the pressed state of the four bottom-bar toggles follows the panel that
   is currently in front, and what the toggles do when the drawer is already open
   on a different panel. `?`
5. Row layout inside the four lists (they are drawn by code, as the folder list
   is): row heights, icon sizes, fonts. `?`

## Screenshots (planned)

* `screenshots/drawer-people.png` – drawer open on the People panel, library
  window 1920×1080 (measure header, list, suggestion buttons).
* `screenshots/drawer-people-manual-add.png` – the manual "add a face" state
  (frame, instructions, cancel / add buttons).
* `screenshots/drawer-tags.png` – Tags panel with several tags and the ten
  quick-tag buttons filled in.
* `screenshots/drawer-places.png` – Places panel with the map loaded, and one
  with the loading overlay.
* `screenshots/drawer-properties.png` – Properties panel with a photo selected.
* `screenshots/drawer-large-state.png` – the drawer after pressing the size
  toggle, at 1920 and at 1024 px window width (verify min(0.3 W, 392)).
* `screenshots/drawer-closed-vs-open.png` – the library window with the drawer
  closed and open, showing the 280 px push and the editor preview resize.
