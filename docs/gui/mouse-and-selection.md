# Mouse interaction and selection model of Picasa 3.9

How the pointer behaves in the original program: when a click fires, what modifier keys change, how the thumbnail grid
selects (click, Shift/Ctrl, rubber band, keyboard), what a drag starts, where a drop is accepted, how selection relates to
the Picture Tray, which cursors and hover effects exist, and how scrolling and the wheel work. Key bindings themselves are
on [`keyboard-shortcuts.md`](keyboard-shortcuts.md); right-click menus are on [`context-menus.md`](context-menus.md); the
tray's layout and buttons are on [`photo-tray.md`](photo-tray.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY]
```

Source keys: `EGR` = `PPY:picasa-eger-es-kijeloles.md` (§ numbers as in that file), `TRY` = `PPY:picasa-keptalca.md`,
`LIB` = `PPY:picasa-konyvtar-eszkoztar-viselkedes.md`, `PAR` = `PPY:paritas-ellenorzes.md` (and its `-archiv-1/-2` files),
`IDO` = `PPY:picasa-idorend-viselkedes.md`, `SLD` = `PPY:picasa-diavetito-sav-5550.md`, `KEY` = `PPY:picasa-gyorsbillentyuk.md`,
`BTN` = `PPY:picasa-gomb-es-menu-rendszer.md`, `DSG` = `PPY:design-guide.md`, `RTC` = `PPY:paritas-folyamat-7327.md`,
`AUD` = `PPY:ui-audit-context-menus.md`.

`Conf`: **V** = confirmed by two independent sources or a live measurement; **S** = one static reading of the binary or of the
resource files; **I** = inferred; **?** = open. Almost everything in this page comes from static reading of the program
(there was no live mouse measurement of the original except where stated), so **S** is the normal grade. Function addresses
are collected in the cross-reference table of section 15 and kept out of the prose.

## 1. Overview

Three independent layers produce what a user perceives as "the mouse behaviour":

1. **Declarative controls.** Buttons, tabs, toggles, sliders and drop-downs are described in the resource trees (`.tre`
   files). Each control carries properties that decide *when it fires* (on press or on release), whether it autorepeats,
   whether **Esc** also fires it, and which cursor it shows. See sections 2 and 10.
2. **The selection node of the thumbnail grid.** Every folder (or album) shown in the grid owns one selection node. It
   handles click, Ctrl/Shift selection, the rubber band, keyboard stepping and the start of a drag. See sections 4–7 and 12.
3. **Operating-system drag and drop.** One outgoing format (a file list) and a small set of drop targets (the grid, the
   folder list). See section 8.

Everything below describes the **Library** unless a section says otherwise; Editor and Viewer pointer behaviour is in
sections 13 and 14.

## 2. When a mouse click fires: press versus release

### 2.1 The two firing rules

| Rule | Behaviour | Conf / Source |
|---|---|---|
| **Fire on press** (`mousedown 1`) | The action runs the moment the button goes **down**. Pressing and then moving off the control does **not** cancel it, and a control never fires a second time on the release. | S [EGR §2.1] |
| **Fire on release** (all other buttons) | The action runs when the button goes **up**, **and only if the pointer is still over the control** (the release does a hit test). Pressing, dragging off and releasing cancels the click — the normal Windows behaviour. | S [EGR §2.1] |

Both rules were read at instruction level from the button node's event handler, which has one branch for the press and one
for the release; the press branch has no hit test (so it cannot be cancelled) and the release branch skips controls that
already fired on press.

### 2.2 Which controls fire on press (49)

The pattern is consistent: **anything that switches a view or opens a menu fires on press; anything that performs an action
(Save, Cancel, Create collage …) fires on release.**

| Group | Controls (internal names) | Conf / Source |
|---|---|---|
| Editor tabs | `editpanel/tab1` … `tab5` | S [EGR §2] |
| Editor view toggles | `aa_2up_toggle`, `ab_2up_toggle`, `only_1up_toggle`, `fit`, `1to1` | S |
| Picture stepping | `oneup/prev`, `oneup/next`, `editoneup/prev`, `editoneup/next` | S |
| Search-bar filters | `searchbutton`, `starsearch`, `facesearch`, `moviesearch`, `webview`, `geotagsearch` | S |
| Right-drawer toggles | `thumbui/properties_toggle`, `tags_toggle`, `places_toggle`, `people_toggle` (see [`right-drawer.md`](right-drawer.md)) | S |
| Header strip | `headerpanel/play`, `create_movie`, `create_collage`, `select_star`, `sync_options` | S |
| Text formatting | Text tool: `bold`, `italic`, `underline`, `leftalign`, `centeralign`, `rightalign`; movie text: `bold`, `italic`, `outline` | S |
| Other | `thumbui/albumview`, `thumbui/folderviewpopup`, import `sync_options_button` and `add_groups_button`, mail/share `ltr`/`rtl` toggles and `add_groups_button`, print `captionoptionsbutton` and `selectprinterbutton` | S |

The older grid arrows `thumbui/prev` / `thumbui/next` have their autorepeat lines commented out in the shipped
resources, so they do not repeat. S [EGR §7]

### 2.3 Autorepeat (a held button repeats)

| Control | Rate | Conf / Source |
|---|---|---|
| `thumbui/morethumbs`, `thumbui/lessthumbs` | 5 (fast) | S [EGR §7] |
| `oneup/plusone`, `oneup/minusone`, `editoneup/plusone`, `editoneup/minusone` (the "+/−" pair of the viewer and editor) | 1 | S |
| `keywords/closebutton` | 1 | S |

The `oneup/prev` / `oneup/next` buttons of the Viewer have no autorepeat property; stepping repeatedly is done with the
arrow keys or the wheel (section 11). S [EGR §7]

### 2.4 Esc also fires these 11 buttons

Pressing **Esc** acts as a click on the *Cancel* of whichever panel is open: Import (`acquirepanel/acancelbutton`),
Collage (`collagepanel/cancelbutton`), Editor tools (`editpanel/tool_cancel`, `cancel`, `redeyecancel`, `cropcancel`,
`retouchcancel`), Text tool (`edittextpanel/edittextcancel`), Movie (`makemoviepanel/cancel`), People manual tag
(`peoplepanel/manual_cancel`), Print (`printpanel/pcancelbutton`). Esc is blocked while a drag is in progress
(section 8.5). S [EGR §8]

### 2.5 How the Windows mouse messages map to the program's own events

The program turns Windows messages into numbered internal events. Mapping recovered from the mouse-message handler of
the main window: `WM_MOUSEMOVE` → events 2 and 3; `WM_LBUTTONDOWN` → 1; `WM_LBUTTONDBLCLK` → 13 (0x0d);
`WM_LBUTTONUP` → 4; `WM_RBUTTONDOWN` → 5; `WM_MBUTTONDOWN` → 7 (and 4); `WM_MBUTTONUP` → 8; `WM_MOUSEWHEEL` → a separate wheel
path that receives `delta / 120`. Meanings recovered from the handlers: 1 = left button down; 2/3 = move; 4 = button up;
5 = right button down (opens a context menu, e.g. in the collage); 11 = drop on a node; 19 = hit test / cursor request;
31/32 = pointer enters/leaves. Handlers return "handled" or "not handled, pass on". On a hit, the handler also takes the
mouse capture for the clicked element. S [IDO (message dispatcher notes); EGR §4.2/b]

The thumbnail-grid selection node has its **own** 26-entry jump table with a different numbering (there, 5 means "selection
changed" and 13 means "activate"); the two numberings must not be mixed. Reading both together, node event 13 is the
double-click message — see section 4. I

## 3. Modifier keys

* **Shift, Ctrl and Alt are read live** from the keyboard (an asynchronous "is the key down right now" query), not from
  the mouse message. The program therefore sees the physical key state at the instant it handles the event. Shift is
  queried at 45 places, Ctrl at 32, Alt at 7. S [EGR §3]
* A **global "keyboard alive" gate** makes both Ctrl and Shift read as *not pressed* whenever it is off (window
  inactive / keyboard not live). A window that was pushed to the background therefore never behaves as if Ctrl were held.
  S [EGR §3]
* What each modifier does for mouse gestures in the Library:

| Gesture | No modifier | Ctrl | Shift | Alt | Conf / Source |
|---|---|---|---|---|---|
| Press on a picture | selects it and **starts a drag** | changes the selection, **no drag** | range selection, **no drag** | no recorded effect | S [EGR §14.7] |
| Double-click on a picture | opens it — the activation branch runs only when the picture was **already selected** (the first click of the double-click selected it) and neither Ctrl nor Shift is held | never activates | never activates | — | S/I [EGR §4.3, §9] |
| Press on empty area | rubber band (replaces) | rubber band that **keeps** the previous selection | same as Ctrl | — | S/I [EGR §14.7]; see 6 |
| Editor selection rectangle (crop, red-eye, add face) | free proportions | **4:3** | **photo's own aspect** | **3:2** | S [EGR §4/b] |

The editor row: if several are held, **Alt beats Ctrl, Ctrl beats Shift**, and the constraint lives only while the drag
lasts. The "photo's own aspect" is the proportion of the picture itself, not a square. S [EGR §4/b]

## 4. Clicking in the thumbnail grid

A thumbnail's clickable area is **the drawn picture**, not its whole cell (section 7.2). The topmost element wins when
elements overlap.

| Gesture | Effect | Conf / Source |
|---|---|---|
| Click on an unselected picture (no modifier) | Selects it (clears the others of that folder) and arms a drag. | S [EGR §14.7] |
| Press on a selected picture (no modifier) | Selects it and arms a drag. What happens to a multi-selection that contains it (collapse to one, or keep for dragging) is **not recorded**; the drag carries all currently selected pictures. | ? [EGR §14.7; PAR] |
| Ctrl+click | Changes the selection of that picture without clearing the rest; no drag. Whether it is a strict toggle is not recorded. | S / I [EGR §14.7] |
| Shift+click | Selects the **range** between the anchor and the clicked picture inside the same folder; no drag. The range routine only *selects*: pictures already selected outside the range stay selected. Direction does not matter. | S [EGR §11.4, §15.6] |
| Double-click | The system double-click message reaches the selection node's **activation** branch: it opens the picture only if that picture was already selected and neither Ctrl nor Shift is held (with a modifier it never activates). The source states the two conditions as fact (S) but cannot say from the node's own table whether that branch is the single or the double click; combined with the message mapping of section 2.5 and the observed "double-click opens", it is the double click (I). The opening command is the default (bold) item **View and Edit**. | S / I [EGR §4.3, §9; IDO] |
| Press on empty space (gap between cells, or the strip beside a picture inside its cell) | Starts the rubber band (section 6). | S [EGR §14.2] |
| Right-click | Opens the grid context menu — a **different menu for a folder view and an album view**. Whether the right-press first (re)selects the picture under the pointer is **not recorded**. | S / ? [EGR §4/f]; see [`context-menus.md`](context-menus.md) |
| Click on a folder/album header in the grid | Not recorded here (see [`library-window.md`](library-window.md)). | ? |

**Double-click timing** is the system setting: the program never reads the double-click time itself and relies on the
Windows double-click message, so the threshold is whatever the user configured in Windows. S [EGR §9]

**Hit area.** A click only counts as a hit when the pointer is over the *image*. Pictures that do not fill their square cell
are drawn centred in it, and the empty band next to them, like the gap between cells, belongs to the rubber band
(section 7.2).

## 5. The selection model and its scope

### 5.1 Selection is per folder — never across folders

The Library is a list of album rows (one per folder/album section), and **each row owns its own selection node**. The grid
points at "the current folder's" node. When focus moves to another folder, the previous folder's selection is **cleared
completely**. Consequently, in the original:

| Operation | Scope | Conf / Source |
|---|---|---|
| Select All (Ctrl+A) | the current folder only | S [EGR §10.3, §11] |
| Clear Selection (Ctrl+D) | the current folder | S |
| Shift+click range | the current folder; a range cannot cross into another folder | S |
| Shift+Home / Shift+End | the current folder | S |
| Rubber band | the current folder (the press happened in that folder's node and the whole drag stays there) | S [EGR §15.3] |
| Arrow stepping | the current folder; **stops** at the first/last picture (no wrap, no jump into the next folder, nothing new is selected) | S [EGR §15.4] |
| Home / End | the current folder | S |

Two independent code paths state this, and the structure makes it a consequence, not a switchable rule: no routine can reach
an item outside its own node. A selection that spans several folders is **impossible** by any gesture. S [EGR §10.2, §15]

The pointer to the focused folder is also released when the folder disappears from the current view (for example after a
filter change). S [EGR §10.2]

### 5.2 The selection commands

| Menu item | Key | What it does | Conf / Source |
|---|---|---|---|
| Edit ▸ Select All / folder menu *Select All Pictures* | Ctrl+A | Selects every picture of the current folder in one pass; the anchor becomes the first picture; one change notification is sent; hidden/suppressed pictures are never selected. Both menus use the same command. | S [EGR §11.2–11.3] |
| Edit ▸ Clear Selection | Ctrl+D | Clears the current folder's selection. | S |
| Edit ▸ Invert Selection | Ctrl+I | Inverts within the current folder. | V [menus.md] / S |
| Edit ▸ Select Starred | — | Selects the starred pictures (header-strip button `select_star` is the same idea). | S |

Ctrl+A works only once the grid has the keyboard focus (after clicking a thumbnail); see [`menus.md`](menus.md) (Edit menu).

### 5.3 The anchor

The selection keeps one **anchor** (the last picture touched). It is used for two things:

| Use | Behaviour | Conf / Source |
|---|---|---|
| Keyboard stepping | The step starts from the anchor, and the anchor **moves** to the newly selected picture. | S [EGR §4/c] |
| Shift+click range | The range is measured from the anchor; the click itself does **not** move the anchor. | S [EGR §15.6] |

Example from the source: click picture 1, press Shift+Right twice (1–3 selected, anchor now on 3), then Shift+click picture
5 → pictures 1–5 are selected (the range 3–5 is added; 1–2 remain). S [EGR §15.6]

### 5.4 Suppressed items

Items carrying the "suppressed/excluded" flag are skipped by every selection routine (Select All, range, rubber band,
hit test). Such an item is never selected and an already selected one is dropped by Select All. The flag's origin
(for example hidden pictures) is not documented. S / ? [EGR §11.3]

### 5.5 What a selection change costs

A range, Select All or rubber band is one pass over the folder's items, one notification round to the observers and one
repaint of the whole view; there is no per-item disk access, no database query and no per-item callback. S [EGR §13.1]

## 6. The rubber band (lasso)

| Aspect | Behaviour | Conf / Source |
|---|---|---|
| Start | Only when the press hits **empty area** — the gutter between cells, or the strip beside a narrower picture inside its cell. | S [EGR §14.2, §14.4] |
| Previous selection | The press first **snapshots** the current selection. This is how Ctrl/Shift + rubber band keeps what was selected before. What a plain (no-modifier) empty-area click does to the old selection is not stated explicitly. | S / ? [EGR §14.7] |
| Rectangle | From the press point to the pointer; never degenerate (a zero width or height becomes 1 px). | S [EGR §4/e] |
| Hit rule | A picture is touched if its rectangle **intersects** the band; it need not be fully inside. The intersection must have **strictly positive area** (touching an edge does not count). | S [EGR §4/e] |
| Skipped | Items flagged "suppressed" or "focus" are skipped. | S |
| Scope | Only items of the folder in which the press happened (section 5.1). | S [EGR §15.3] |
| Not the same thing | The "selection drag" of the Editor (crop, red-eye, add face rectangle) is a different handler; it is **not** the grid's rubber band. | S [EGR §4/b, TRY §14] |

The band's colour/stroke and whether it auto-scrolls the view at the edges are **not documented**.

## 7. Starting a drag

### 7.1 The trigger

* The program itself applies **no pixel or time threshold**: it never queries Windows for the drag-start rectangle or delay,
  and starts the drag from the move event that follows a press on a picture. S [EGR §14.6]
* The grid decides by **hit test**, not by a mode switch: a press on a picture (no Ctrl/Shift) arms a drag, a press on empty
  area arms the rubber band. With Ctrl or Shift the press never arms a drag. S [EGR §14.7]
* While a drag runs, the Library refuses to close (Esc/close do nothing). S [EGR §14.1]

### 7.2 The hit rectangle and the grid geometry

| Item | Value | Conf / Source |
|---|---|---|
| Clickable area of a thumbnail | the **drawn picture**, scaled and **centred** in its cell — not the whole cell. The picture adapts to its aspect ratio; the row is as tall as its tallest element. | S [EGR §14.3, §14.4] |
| Cell edge | thumbnail-size setting × 144 / 512 pixels (the setting is in 512-units) | S [EGR §14.4] |
| Layout parameters of the **tray's** grid | margin 4 px; proportional gap 6/512 of the size setting; initial size setting 192; "auto-fit" mode starts at 256 and is recomputed over 30 rounds. The Library's folder rows get their own parameter sets but use the same formula; their values are not in the sources. | S [EGR §14.4] |
| Cell gap | `gap = proportional gap × size / 512 + fixed gap`; the leftover width is shared out equally between the columns, so the gap is almost never zero | S [EGR §14.4] |
| Tray thumbnails | **square, centre-cropped** (a portrait photo becomes a square crop, not a letterboxed picture) | V [TRY §15] |
| Selected-thumbnail outline | two colours: outside `#009EFF`, inside `#FFFFFF` (2–3 px overall); unselected thumbnail = white card with a 1 px `#d9d9d9` edge | V / S [TRY §19.2; DSG] |

"Empty area" therefore exists in two places: the **gutter between cells** and the **letterbox strip** beside a picture that
does not fill its square cell. Both start a rubber band. S [EGR §14.4]

## 8. Drag and drop

### 8.1 Drag sources

Exactly **three** places in the program create a draggable node: the movie editor's film strip, the collage tiles, and the
selection-node module — which serves both the thumbnail grid and the Picture Tray. A drag from the tray therefore works
like a drag from the grid. The folder list and album list are **not** drag sources: a folder row supplies no picture list.
S [TRY §14; PAR]

What a drag carries: the selected pictures of the node that started it (each grid item is created as a draggable node, and
the drag-start routine turns the node list into file paths). S [EGR §5.1, §14.1]

### 8.2 What leaves the program (to Explorer or another application)

| Property | Value | Conf / Source |
|---|---|---|
| Format | a single **file list** (the Windows "HDROP" clipboard format); wide-character paths | S [EGR §5.1] |
| Header | the standard file-drop header, file list in the order of the dragged items | S |
| Allowed effects | copy, move and link are all offered; the receiver chooses | S |
| Other formats | none (no URL list, no Picasa-specific format) in the data object | S |
| Number of exit paths | one | S |

The shell formats the program knows by name (Shell IDList Array, FileGroupDescriptor, FileContents, FileName, Preferred
DropEffect, UniformResourceLocator, Net Resource, Embedded Object) belong to a different, general format table; the
outgoing drag itself offers the file list only. S [TRY §14; EGR §5.1]

### 8.3 Drop targets

| Target | What a drop does | Conf / Source |
|---|---|---|
| **Thumbnail grid** | The grid has a drop receiver of its own (`ThumbUIDropper`); inside a **collage**, dropping one tile on another swaps the two pictures. What a drop from Explorer or from another view does in the grid is **not described** in the sources. | S / ? [EGR §4.2/b, §5] |
| **A folder row in the folder list** | Starts the internal **copy/move to that folder**: the program shows "Copying file(s) to %s", asks "Are you sure you want to copy the file(s) to %s ?", and — if names clash — "This folder already contains files with the same name. Would you like to rename or skip these files?". The confirmation buttons are *Confirm Copy* / *Confirm Move*. This is an in-program copy/move into an album folder, **not** a confirmation of dropping onto Explorer. | S [TRY §14; PAR] |
| **The "new album" prompt row** (left list, Albums section) | A drop on this row creates a **new album** from the dropped pictures: it opens Album Properties, and after OK the pictures are added to the new album. The row shows "You can drag and drop pictures here to make a new album." | S [LIB §7; PAR] |
| **An existing album row** | Whether the drop adds the pictures to that album is **not decided** by the sources. | ? [PAR] |
| **Another folder row, dragging a folder row** | A drag that starts on a folder row supplies no picture list, so dropping it on another folder row returns without any file operation in the original. | S [PAR] |
| **Picture Tray** | Not documented as a drop target in the sources; the tray is filled by the **Hold Selection** command and by the selection itself (section 9). | ? |
| **Labels / tag fields / right drawer** | Not documented. | ? |

Row highlight while dragging over the left list: the "drag target" colour `#82A6BD` (hover `#83A7BD`, selection `#25648B`).
S [DSG]

### 8.4 Double-click in the left list

A double-click on a folder or album row (row types 1 and 5, when a flag byte of the row is zero) opens **Folder / Album
Properties**; rows of type 4 (the new-album prompt) and type 2 return without opening anything. Which named rows (special
albums such as Starred Photos) have which type, and what the flag byte means, are not decided. S/? [PAR (`lb_predouble`)]

### 8.5 Esc during a drag

While a drag is active the grid raises a "drag in progress" flag (set by the drag-start notification, cleared by the stop
and cancel notifications); the main window's close/Esc handling reads it and does nothing. S [EGR §14.1]

## 9. The Picture Tray versus the selection

The tray (internal name `scratch`, caption **"Selection"**) is a bottom-left strip, 36.5 % of the bottom bar wide, with 50 px
reserved on its right for two icon buttons. S [TRY §2.1] Its facts that matter for mouse and selection:

| Topic | Behaviour | Conf / Source |
|---|---|---|
| Contents live in memory only | The tray is **lost when Picasa closes**; nothing is written to the database or profile. | S (three negative searches) [TRY §1] |
| The tray has **its own selection** | It is a selection node of the same kind as the grid's, separate from the folder's selection. A picture inside the tray can be selected (blue outline, same two-colour style); commands such as *Remove Selection* apply to what is selected in the tray. | S [TRY §19] |
| Two selection nodes | One for the folder/album being shown, one for the tray. Only a **whole folder/album selection** is held in the "album selection" slot. | S [TRY §20.1] |
| Folder token | When the focused selection is a **whole folder or album** and the photo selection is empty, the tray shows **one cover token** instead of thumbnails. Caption format `%1$s - %2$d %3$s`, e.g. `Folder Selected - 82 photos`, `Album Selected - 12 photos`, `Folder Selected - 1 photo`; `No selection` when there is no folder or it has 0 items. The separator is a plain hyphen with spaces. Thumbnails or the token, never both. Whether a selection is a "folder/album selection" is a type test, not a command. | V [TRY §17, §20] |
| Held items | The tray's own context menu has **`&Hold Selection`** (keeps the picked pictures in the tray) and **`&Remove Selection`** (removes the picture selected in the tray); the *Hold selected items* button sits beside the tray. "Add to Picture Tray" does not exist as a label in the string table — `Hold Selection` is the only entry point. Held pictures in the grid carry a small **hold badge** (10 × 10; its corner is not recorded). | S [TRY §3, §6, §12] |
| Clear | The button *Clear items from the selection* asks: "This will clear your entire tray. Are you sure you want to do this?" (button **Clear Tray**). | S [TRY §4.1] |
| Offered clean-up | When the **count** of non-excluded items has **grown** since the last snapshot, the program asks "Would you like to clear your old held items from the tray?" (**Clear Tray** / **Don't Clear**). It is **not time-based**; if the count did not grow it silently updates the stored count. | S [TRY §4.2, §13] |
| Empty tray guard | "You must have images in the Picture Tray to do this." | S [TRY §5] |
| Add to Album button | Button *Add selected items to an Album* opens a menu: **Screensaver**, **Starred Photos**, your own albums, then **New Album...**. *Starred Photos* writes `star=yes`; *Screensaver* adds to the `]screensaver` list. The conditions that enable the button are **not known**. | S / ? [TRY §24] |
| Drag from the tray | The tray is a drag source (same file list as section 8.2). | S [TRY §14] |

The tray's buttons below it (Print, E-mail, Export, Shop, Share, Blog, Collage, Movie, More…) act on the tray contents. S [TRY §7–8]

## 10. Hover, cursors and button states

### 10.1 Cursors

| Where | Cursor | Conf / Source |
|---|---|---|
| Over a picture in the grid | **Hand** (system hand cursor) | S [EGR §14.2] |
| 16 declared controls — `headerpanel/create_movie`, `create_collage`, `select_star`, `sync_options`, `websync0`, `websync1`; `faceheaderpanel/websync0`; `thumbui/folderviewpopup`; `throttle/pageup`, `throttle/pagedown`; `bigslider/bigslider`; import `sync_options_button`, `add_groups_button`; share `add_groups_button`, `composeclip` | **Stays an arrow** (no hand) | S [EGR §7] |
| One text control | I-beam text cursor | S [EGR §1.2] |
| Editor preview image over a text overlay | The cursor changes when it is over the text (the text-aware cursor handler) | S [EGR §6] |
| Retouch brush | A circle follows the pointer (`thumbui/circlecursor`); the binary limits its radius by the view size (`min(100, shorter side / 2)`); small views were not measured | S / ? [EGR §6; RTC] |

### 10.2 Hover effects

| Element | Hover | Conf / Source |
|---|---|---|
| Grid thumbnail | The grid sends a hover notification and sets the hand cursor; the original shows **no visible hover effect** on the thumbnail itself. | S [EGR §14.2; DSG] |
| Left-list row | Row background `#83A7BD` (hover/mark), selected row `#25648B`, secondary highlight `#E5E2DA`, drag target `#82A6BD`; row height 22, indent 17 per level | S [DSG] |
| Folder / album label in the grid header | `#e2e2e2` → `#f2f2f2` on hover | S [DSG] |
| Standard button | Three pictures per button: normal, **hover** (differs from normal by only ~229 pixels — a soft inner shadow from the top left), **pressed**; some toggle buttons have a fourth "toggled" picture | S [BTN §2.3, §9] |
| Button text | 80 % black in all three states for most buttons; some switch to **white** on hover | S [BTN §5] |
| Green button | Uses the **same picture** in all three states (white text) — no hover or press feedback | S [BTN §4] |
| Tabs | inactive `#CAD1D5`/`#9CA3A7`, hover `#E1E4E6`/`#C2C6C8`, active `#F7F7F7` | S [BTN §7] |

## 11. Scrolling, paging and the wheel

| Control / input | Behaviour | Conf / Source |
|---|---|---|
| Scrollbar thumb (`throttle/throttlethumb`) | Dragged with the left button (`drag 1`). | S [EGR §1.4] |
| Scrollbar buttons `throttle/pageup`, `throttle/pagedown` | Scroll by one step = (thumbnail height / 5) + 90 px, where thumbnail height = size × 144 / 512. The scroll is **animated**; repeated clicks add up to the pending target; **Shift** changes the animation duration. They only scroll and never touch the selection. | S [EGR §12.3] |
| `throttle/albumscrolltop`, `nextalbum`, `prevalbum` | Jump to the top / next / previous album section (routed in the same key table; the behaviour is inferred from the names). | I [EGR §12.1] |
| PageUp / PageDown keys | Routed to one scroll routine (argument 1 = up, 0 = down); the selection-stepping routines are not involved. | S/I [EGR §12.1] |
| Ctrl+Home / Ctrl+End | Scroll to the very beginning of the library / to the last folder. | S [EGR §12.2] |
| Home / End | Narrow the selection to the **first / last** picture of the current folder. | S [EGR §12.2] |
| Shift+Home / Shift+End | Select from the anchor to the start / end of the current folder (all of it if there is no anchor). | S [EGR §12.2] |
| Enter, Delete | Handled in the same grid key table (Enter via the grid's surface, Delete by its own routine); their effect is the menu command bound to the key, see [`keyboard-shortcuts.md`](keyboard-shortcuts.md). | S/I [EGR §12.1] |
| **Mouse wheel in the Library grid** | **Not documented** in the sources (scroll amount, Ctrl+wheel for thumbnail size, Shift+wheel). | ? |
| Wheel in the full-size viewer / slideshow | Wheel **up = previous picture**, **down = next** (the delta is divided by 120, and the handler calls the previous/next routine repeatedly). It does nothing while a certain key (the keyboard-gate key) is held. In Timeline mode the wheel effect differs and is not fully traced. | S [IDO] |
| Wheel in the editor's Retouch tool | **No effect**: it neither zooms nor changes the brush size (measured). | V [RTC] |

## 12. Keyboard selection (summary)

Full key tables are in [`keyboard-shortcuts.md`](keyboard-shortcuts.md); this is the selection behaviour behind them.

| Key | Behaviour in the grid | Conf / Source |
|---|---|---|
| ← / → | Replace the selection by the neighbouring picture and move the anchor; stops at the folder ends. With **nothing selected**, → selects the first and ← the last picture. | S [EGR §4/c, §12.2] |
| Shift+← / Shift+→ | **Extend one picture at a time** and move the anchor. This differs from Windows Explorer, which keeps a fixed anchor and selects a range. | S [EGR §4/c] |
| ↑ / ↓ | Row-wise stepping is **not recorded** (the stepping routine takes only a ±1 direction). | ? |
| Ctrl+A / Ctrl+D / Ctrl+I | See section 5.2. | S |
| Home / End, Shift+Home / Shift+End, PageUp / PageDown, Ctrl+Home / Ctrl+End | See section 11. | S |
| Delete | The command behind it depends on the view: *Delete from Disk* in a folder view, *Remove from Album* in an album view; which key the grid really accepts (Delete or Ctrl+Delete) is unresolved — see [`keyboard-shortcuts.md`](keyboard-shortcuts.md). | S / ? |

## 13. Persistence of the selection across views

| Situation | Behaviour | Conf / Source |
|---|---|---|
| Focus moves to another folder | The old folder's selection is cleared; the new folder becomes current. | S [EGR §10.2] |
| The focused folder leaves the current view (list changed) | The pointer to its node is released. | S [EGR §10.2] |
| Switching between folder view and album view | Different context menus are built for each (Folder vs Album); whether the selection survives is not recorded. | ? |
| Going Library → Editor/Viewer → back | Not recorded in the sources. | ? |
| Tray contents | Persist while the program runs (across folders), are lost at exit. | S [TRY §1] |
| Tray folder token | Exists only while a whole folder/album is the focused selection and the photo selection is empty. | S [TRY §20] |

## 14. Pointer behaviour outside the grid

### 14.1 Viewer / slideshow

| Behaviour | Detail | Conf / Source |
|---|---|---|
| Left-click | Static reading only (no live confirmation): during normal playback a click **anywhere** in the slideshow reaches the same pause switch as the Space key — the handler does no hit test and does not consume the click. While paused, the full-width area from the top down to 97 px above the bottom (`oneup/auto2`) takes the click and its **release** resumes. **Caveat:** one earlier live recording of the original did not react to a click, so the click-to-pause reading is unconfirmed. | S / ? [SLD §1.3.2; KEY §12.17] |
| Pointer visibility | The pointer is **hidden when the slideshow starts**, **shown while paused**, hidden again on resume, and restored on exit. | S [KEY §12.6] |
| Control strip auto-hide (Ctrl+4 slideshow) | A pointer move of more than 50 px from a reference point (the reference point is reset after 0.5 s without movement), or a pointer already over the strip, counts as "activity". The strip is visible while the last activity is less than 1.5 s old. Fade-in 0.25 s, fade-out 1.2 s. **While paused** the strip stays visible from the start of the pause until resume, even with a still pointer outside it (measured: 124 frames), because pausing makes the OneUp layer the active child; why the idle timer does not hide it then is **unknown**. | S / V [KEY §12.8] |
| Wheel | Previous / next (section 11). | S [IDO] |
| Right-click | Viewer context menu with default item **Return to Library** (see [`context-menus.md`](context-menus.md)). | S [AUD §C] |
| Double-click and right-press in the slideshow window | In the Timeline-view slideshow handler both messages go to a "Timeline switch" routine while the show is playing; this branch was not verified in the disassembly. | ? [IDO] |

### 14.2 Editor

| Behaviour | Detail | Conf / Source |
|---|---|---|
| Crop, red-eye, add-face rectangles | Dragged with the "selection drag" handler; aspect constraints by Shift/Ctrl/Alt (section 3); the area outside the rectangle is dimmed with a 56 % dark-grey (`#2F2F2F`) — it fades, it is not blanked. | S [EGR §4/b, §4/d] |
| Retouch | A brush ring follows the pointer (`retoucher` and `dragscale` handlers on the retouch overlay); dragging the *Brush Size* handle sets the ring size; the wheel does nothing (measured). | S / V [EGR §6; RTC] |
| Zoom navigator | A floating window with an overview thumbnail, a close button and the label "Zoomed to %3.0f%%" (percentage of the photo's real pixel size); the visible part stays light, the rest is dimmed (same 56 % dark grey); dragging its frame pans the picture. | S [EGR §4/e, §4/d] |
| Text tool | One handler chooses among several text boxes on the overlay; the text "ghost" is kept centred. | S [EGR §6] |

### 14.3 Splitters and sliders

| Control | Behaviour | Conf / Source |
|---|---|---|
| `thumbui/hlistsizer` | A draggable divider between the left panel and the grid (`hsplitoffset`). | S [EGR §6] |
| `scaleslider/scaleslider` | Thumbnail-size (zoom) slider of the feed container; events are handled by the container, not by the selection node. | S [EGR §15.3] |
| Collage tiles | Left press on a tile selects it and starts a drag; dropping on another tile swaps the two pictures; right press opens the collage-tile context menu (see [`context-menus.md`](context-menus.md)). | S [EGR §4.2/b] |

## 15. Binary cross-reference (for implementers verifying against the executable)

| Topic | Address(es) in `Picasa3.exe` 3.9.141 |
|---|---|
| Button node: `mousedown` flag test / release hit test (mask `0x80`) | `0x00a643f8` / `0x00a64543`; flag stored at node `+0x35c` |
| Main-window mouse-message handler (message → event numbers; takes the capture) | `0x00a52890` |
| Ctrl query (Shift/Alt likewise) and keyboard gate | `0x0097e4a0`; global gate byte `0xd67849` |
| Grid selection node: whole mouse handler (vtable slot 29; click, selection change, rubber band, hit test) | `0x007199b0`; jump table `0x0071a150` |
| Click → selection change (ctrl, shift flags) | `0x0071bae0` |
| Range core / Select All core / Clear selection | `0x00716ae0` / `0x00716f40` / `0x00718a50` |
| Step core (arrow keys) and its Shift wrappers | `0x00717eb0`; `0x00717260` (forward), `0x007172a0` (back) |
| Home / End: node part / multi-folder part | `0x00718880`, `0x00718930` / `0x0076a390`, `0x0076a400` |
| Page buttons of the scroll bar | `0x0076a250`, `0x0076a2a0` |
| Library key handler (key → surface slot) | `0x005c24c0`; Delete routine `0x005c9b00` |
| Hit test (drawn-picture rectangle) | `0x007194e0` |
| Rubber-band rectangle / per-item intersection test | `0x00719f91` / `0x0071bc90` |
| Grid item creator (creates each item as a draggable node) | `0x0071abc0` |
| Draggable node's drag start (the only `DoDragDrop` caller) | `0x00aa1fb0` |
| Left list `lb_drop` handler / file mover | `0x005e39a0` / `0x005350b0` |
| New-album prompt row drop → album creation | `0x005e39a0` → `0x005ea770` → `0x006dc030` |
| Left list `lb_predouble` / `lb_preclick` handler | `0x00765d30` |
| Tray: clean-up condition / folder-token caption / current-selection setter | `0x00571e50` / `0x0056ba10` / `0x0056bc10` |
| Slideshow mouse handler / pause switch / resume call / OneUp event handler (wheel) | `0x007fde80` / `0x00801130` / `0x00803110` / `0x00803180` |
| `ShowCursor` wrapper | `0x0097e510` |
| Control-strip auto-hide handler | `0x005c4a10` |
| Selection outline colours | file `runtime/constants.ui`: `thumbsel_color1=#009EFF`, `thumbsel_color2=#FFFFFF` |

## Open questions

1. **Library mouse wheel**: scroll step, Ctrl+wheel (thumbnail size?), Shift+wheel — absent from the sources. Needs a live
   measurement.
2. **Drop on an existing album row**, **drop on the tray** and **drop on tag/label fields**: whether and how they add
   membership; whether the new-album prompt row is shown once albums exist.
3. **Right-click selection effect**: does a right-press on an unselected picture first replace the selection with it, or on
   an already selected one keep the multi-selection? (The selection node's own event table is numbered differently from the
   window messages, section 2.5, so the sources cannot say.)
4. **Press on a selected picture inside a multi-selection** (no modifier): collapse to one or keep? (Presumably it keeps the
   selection when a drag follows, otherwise dragging several pictures would be impossible; not recorded.)
5. **What a plain empty-area click does** to an existing selection (clears? keeps?), and the rubber band's look and edge
   auto-scroll.
6. **Ctrl+click**: strict toggle, or add-only.
7. **↑ / ↓ in the grid**: row stepping or none.
8. **Selection across views** (Library → Editor/Viewer → Library; folder view ↔ album view).
9. **Slideshow click-to-pause**: static code says yes, one live recording of the original showed no reaction; confirm.
10. **Tray "Add to Album" enabling condition** and the corner of the hold badge.
11. Whether the grid shows any visible **hover** state on thumbnails beyond the hand cursor (the design notes say none).
12. **Library thumbnail shape**: the layout formula adapts each item to its picture's aspect ratio (letterbox strip beside
    it), while measurements of the tray show square, centre-cropped thumbnails — confirm what the Library grid draws.
13. **Slideshow double-click / right-press**: whether they switch to Timeline mode while playing (unverified branch).
14. **Folder-token click behaviour**: nothing is recorded about clicking the tray's folder token itself.

## Screenshots (planned)

* `gui/screenshots/grid-selection-outline.png` – a selected thumbnail at 1:1; record the two outline colours and widths.
* `gui/screenshots/grid-rubber-band.png` – mid-drag rubber band over several cells; record band fill/stroke and whether partly
  covered cells highlight.
* `gui/screenshots/grid-shift-ctrl-selection.png` – Ctrl-click / Shift-click results across rows, including the folder boundary.
* `gui/screenshots/drag-to-folder-list.png` – dragging pictures over a folder row (drop highlight `#82A6BD`) and the
  copy/move confirmation.
* `gui/screenshots/drag-to-new-album-row.png` – dropping on the new-album prompt row; the Album Properties dialog.
* `gui/screenshots/tray-folder-token.png`, `tray-held-items.png` – the tray with a folder token and with held pictures
  including the hold badge.
* `gui/screenshots/slideshow-strip-fade.png` – the strip while fading in/out.
