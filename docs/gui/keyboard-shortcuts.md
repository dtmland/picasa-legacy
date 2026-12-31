# Keyboard shortcuts of Picasa 3.9

Every key binding the original program responds to, organised by where the key works (Library grid, Editor, Viewer/slideshow, Collage/Movie/Print panels,
dialogs), plus the keymap file that localises them, the keys that appear only in context menus, the conflicts and the keys that look plausible but have **no**
binding. Menu labels are on [`menus.md`](menus.md); the pointer side is on [`mouse-and-selection.md`](mouse-and-selection.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY], [WEB]
```

Source keys: `KEY` = `PPY:picasa-gyorsbillentyuk.md` (§ numbers as in that file), `EGR` = `PPY:picasa-eger-es-kijeloles.md`,
`GRP` = `PPY:picasa-menusor-csoportok.md`, `BEH` = `PPY:picasa-menu-parancsok-viselkedes.md`, `AUD` = `PPY:ui-audit-context-menus.md`.
`WEB1` = Photos Resources "Keyboard Shortcuts" (`https://sites.google.com/site/picasaresources/picasa/keyboard-shortcuts`);
`WEB2` = X. Lee, "Picasa Picture Viewer keys" (`http://xahlee.info/kbd/picasa_picture_viewer_keys.html`);
`WEB3` = Google's "Edit photos in Picasa" help (`https://support.google.com/picasa/answer/156342`).
The three web pages could be read only as **search-result excerpts** (direct page fetching was not possible when this page was written); entries they confirm are marked
**V** (two independent sources agree) — see section 11.

`Conf`: **V** = measured on a running original (Wine, grid focused) **or** two independent sources agree; **S** = single static reading of the binary / one source;
**I** = inferred; **?** = open. "Measured" below always means run on the original Picasa 3.9 under Wine, with the thumbnail grid focused by a click.

## 1. Summary of how keyboard handling works

* Keys are not Win32 accelerators. The text printed next to a menu item (`Ctrl+N`, `F2` …) is a label only; the keys are received by Picasa's own key handlers.
  The **menu bar, the context menus and the key handler are three separate places** that happen to agree for most keys. S [KEY §3, §10]
* The key handlers form a **chain**, not one handler per view: a focused control (text field, slider) sees a key first; then the single-picture editor handler; the project-tab
  handler; the slider stepper; a "forward to focused element" step; then the Library's own **Ctrl table** (a switch over `Ctrl+<key>` from `0x0D` to `0x78`) and
  the table of **unmodified keys**. S [KEY §10.13, §10.18]
* The localisation file `SHORTCUTS.XML` remaps only *letters, `VK_` names and punctuation* (section 2); arrows, Esc, Home/End etc. are never remapped. S [KEY §2]
* All modifier tests use the live key state (`GetAsyncKeyState`) and are ignored while the Picasa window is inactive. S [EGR §1]
* **Most Ctrl shortcuts need the grid focused** (click a thumbnail first). With focus in the search field, tags box or another text field, keys act on the field. V (measured) [KEY §12.16]

## 2. The keymap: `SHORTCUTS.XML` (48 slots)

Stored as an XML resource in the language DLL (`Picasa3i18n.dll`). Each of the 48 `<item>` entries is a *slot*; **the slot's position binds it to the command** — the
XML comments are for translators and are partly out of date. Attributes: `srckey` (what the user presses in that language), `dstkey` (the canonical English key it is translated to;
empty = no remap), `ctrl` / `shift` / `alt` (source modifiers; `dctrl`/`dshift`/`dalt` appear only in the Italian table). S [KEY §2]

| Slot | Canonical key | Keymap comment (command) | What it does in 3.9 | Live? | Conf |
|---:|---|---|---|---|---|
| 1 | Ctrl+N | New label | File ▸ New Album... (0x9d67) | yes | V |
| 2 | Ctrl+O | Add File to Picasa | File ▸ Add File to Picasa... (0xe101) | yes | V [WEB1] |
| 3 | Ctrl+M | Import from | File ▸ Import From... (0x9c91) | yes | V [WEB1] |
| 4 | Ctrl+Shift+O | Open File in Editor | File ▸ Open File(s) in an Editor (0x9c9b) | yes | S |
| 5 | F2 | Rename | File ▸ Rename... (0x9d4f); also Picture ▸ Batch Edit ▸ Rename | yes | V (measured) |
| 6 | Ctrl+Shift+S | Export Picture to Folder | File ▸ Export Picture to Folder... (0x9c81) | yes | S |
| 7 | Ctrl+S | *Save a Copy* (outdated) | File ▸ **Save** (0xe103) | yes | S |
| 8 | Ctrl+Enter | Locate on Disk | File ▸ Locate on Disk (0x9c99) and Folder ▸ Locate on Disk (0x9cba) | yes | V [WEB1, WEB2] |
| 9 | Delete | Delete from Disk | File ▸ Delete from Disk... (0x9c9a) | yes (menu bar); in the grid see section 8 | S |
| 10 | Ctrl+P | Print | File ▸ Print... (0xe107) | yes | V [WEB1] |
| 11 | Ctrl+E | Email | File ▸ E-Mail... (0x9c97) | yes | V [WEB1, WEB2] |
| 12 | Ctrl+T | *Order Prints* (outdated) | View ▸ **Tags** (0x9d2c, right-drawer Tags page) | yes | V [WEB1] |
| 13 | Ctrl+X | Cut | Edit ▸ Cut (0x9d39) | yes | S |
| 14 | Ctrl+C | Copy | Edit ▸ Copy (0x9d3b) | yes | S |
| 15 | Ctrl+V | Paste | Edit ▸ Paste (0x9d3c) | yes | S |
| 16 | Ctrl+A | Select All | Edit ▸ Select All (0x9cb8) | yes | V [WEB2, WEB3] |
| 17 | Ctrl+I | Invert Selection | Edit ▸ Invert Selection (0x9c47) | yes | V [WEB2] |
| 18 | Ctrl+D | Clear Selection | Edit ▸ Clear Selection (0x9c90) | yes | V [WEB2] |
| 19 | Ctrl+1 | Small Thumbnails | View ▸ Small Thumbnails (0x9c9d) | yes | V [WEB2] |
| 20 | Ctrl+2 | Normal Thumbnails | View ▸ Normal Thumbnails (0x9c9c) | yes | V [WEB2] |
| 21 | Ctrl+3 | Edit View | View ▸ Edit View (0x9c8f) **and** Picture ▸ View and Edit (0x9ca0) | yes | V [WEB2] |
| 22 | Ctrl+K | Keywords | **No menu item**; the Library handler opens the Tags drawer (same branch as Ctrl+T) | yes (key only) | S |
| 23 | Ctrl+4 | Slideshow | View ▸ Slideshow (0x9c9f) **and** Folder ▸ View Slideshow (0x9c6d) | yes | V [WEB1, WEB2] |
| 24 | Ctrl+5 | Timeline | View ▸ Timeline (0x9ccc) | yes | V [WEB1, WEB2] |
| 25 | Ctrl+Shift+P | Print Contact Sheet | Folder ▸ Print Contact Sheet... (0x9cd0) | yes | V [WEB1] |
| 26 | Ctrl+W | *Export as Web Page* (outdated) | No menu item; only closes a project tab (section 4.4) | tab strip only | S |
| 27 | Ctrl+R | Rotate Clockwise | Picture ▸ Batch Edit ▸ Rotate Clockwise (0x9ca2) | yes | V [WEB2] |
| 28 | Ctrl+Shift+R | Rotate Counterclockwise | Picture ▸ Batch Edit ▸ Rotate Counterclockwise (0x9ca3) | yes | V [WEB2] |
| 29 | Alt+Enter | Properties | Picture ▸ Properties (0x9ca8) | yes | S |
| 30 | F1 | Help Contents and Index | Help ▸ Help Contents and Index (0x9cac) | yes | V [WEB1] |
| 31 | Ctrl+Shift+B | Black-and-White | No menu label; Library branch applies black-and-white to selection and tray | yes (key only) | V [WEB2] |
| 32 | Ctrl+Shift+E | I'm Feeling Lucky | No menu label; Library branch applies I'm Feeling Lucky | yes (key only) | S |
| 33 | Ctrl+F | Search | No menu item; focuses the search field | yes (key only) | S |
| 34 | Ctrl+H | Hold in Tray | **Tray context menu** only (Hold Selection, 0x9cca) | yes | V [WEB1, WEB2, WEB3] |
| 35 | Ctrl+Shift+H | Flip Horizontal | No menu item; Library branch flips horizontally | yes (key only) | V [WEB2, WEB3] |
| 36 | Ctrl+Shift+V | Flip Vertical | No menu item; Library branch flips vertically | yes (key only) | V [WEB2, WEB3] |
| 37 | — (empty) | Move to End of Album | slot left empty in the shipped table | dead | S |
| 38 | Ctrl+N | New Album | duplicate of slot 1, same menu item | yes | S |
| 39 | F11 | Full Screen Mode | No menu item; library borderless full-screen (measured) | yes | V [WEB1] |
| 40 | Home | Select 1st Picture in Album | grid: select the first picture of the current folder (section 5) | yes | V [WEB2] |
| 41 | End | Select Last Picture in Album | grid: select the last picture | yes | V [WEB2] |
| 42 | `/` | Pause/Play Movie | no path from key to a receiver; **dead** | dead | S |
| 43 | `,` | Rewind Movie | dead | dead | S |
| 44 | `.` | Fast Forward Movie | dead | dead | S |
| 45 | — (empty) | Next Picture | the **Right arrow** (not remappable) | yes | S |
| 46 | — (empty) | Previous Picture | the **Left arrow** | yes | S |
| 47 | — (empty) | Switch Between Automatic and Manual Modes | empty slot, skipped by the parser; dead | dead | S |
| 48 | — (empty) | Return to Main Library View | **Esc** in the Viewer (0x9cc6) | yes | S |

Tally by the table above: 48 slots = **35** with a menu or context-menu binding + **11** without one (22, 26, 31, 32, 33, 35, 36, 39, 42, 43, 44) + **2** empty (37, 47). (The source's own text says "35 + 12 + 1"; its table has two ➖ slots, 37 and 47 — see Open questions.) Of the 11 without a menu item, **7 work as keys** (22, 31, 32, 33, 35, 36, 39), slot 26 only in a tab strip and 42–44 are dead. By key column: 43 slots carry a key and 5 do not (37, 45, 46, 47, 48); of those 45, 46 and 48 work through non-remappable keys. S [KEY §2.5]

### 2.1 Localised keymaps

Eight keymap resources exist: the English base plus **DE** (7 remapped slots), **ES** (11), **FR** (2), **IT** (11 + 1 extra), **NL** (7), **PT-BR** (10), **RU** (10).
There is **no Hungarian** keymap — a Hungarian UI uses the English layout. The Italian table inserts one extra first slot (`ctrl+alt` "disable", `srckey="VK_MENU"`),
probably a guard against AltGr. Example (German): Ctrl+D = Rotate Clockwise ("**D**rehen"), Ctrl+Shift+W = Black-and-White ("Schwarz-**W**eiß"). An optional external `shortcuts.xml` under the program's
runtime folder overrides the built-in table (none is shipped). The menu-label prefixes (`Ctrl+`, `Shift+`, `Alt+`) and key names ("Delete") are localised too. S [KEY §2.3, §3.2]

## 3. Library (thumbnail grid) — keys with a modifier

Measured with the grid focused. Where an earlier static reading predicted a different result, the measured one is shown and the difference noted in section 9.

| Key | Action | Notes | Conf |
|---|---|---|---|
| Ctrl+0 | Toggle the right drawer (open ↔ close) | | V (measured) |
| Ctrl+1 / Ctrl+2 | Small / normal thumbnails | same as View menu | V [WEB2] |
| Ctrl+3 | Edit View (`thumbui/fullview`) | | V [WEB2] |
| Ctrl+4 | Slideshow | guarded: needs pictures | V [WEB1] |
| Ctrl+5 | Full-screen Timeline show | Esc did not close it under Wine | V [WEB1] |
| Ctrl+6 | Open the *timeslicer* view | only with the hidden `AdvancedFeatures` preference; inactive otherwise | S |
| Ctrl+8 | Toggle star on the selection | shows "Starred Photos (1)" | V (measured) [WEB1, WEB2] |
| Ctrl+9 | Toggle the editor's left drawer | inactive in the Library | S |
| Ctrl+A / Ctrl+D / Ctrl+I | Select all in the current folder / clear / invert | one folder only (section 5) | V [WEB2, WEB3] |
| Ctrl+C / Ctrl+X | Copy / cut | cut changes the tray badge | S |
| Ctrl+V | Paste | menu key (slot 15); the notes list no separate Library branch for it | ? |
| Ctrl+F | Focus the search field (same as F3) | | S |
| Ctrl+Enter | Locate on Disk | not measurable under Wine | V [WEB1, WEB2] |
| Ctrl+K, Ctrl+T | Open the Tags drawer | Esc afterwards only removes field focus | V [WEB1 for Ctrl+T] |
| Ctrl+M | Open the Import view | | V [WEB1] |
| Ctrl+N | Open "Album Properties" to create an album | | V [WEB1, WEB2] |
| Ctrl+O | Add File to Picasa | | V [WEB1] |
| Ctrl+Shift+O | Open selected file with the system opener | | S |
| Ctrl+P | In-window Print view (Esc closes) | | V [WEB1] |
| Ctrl+Shift+P | Print contact-sheet view (Esc closes) | | V [WEB1] |
| Ctrl+R / Ctrl+Shift+R | Rotate 90° clockwise / counter-clockwise | | V [WEB2] |
| Ctrl+S | Save an edited image | | S |
| Ctrl+Alt+S | Save the database in the background (message `IDS_DB_SAVED`) | not a photo save | S |
| Ctrl+Shift+B | Black and white on selection and tray | | V [WEB2] |
| Ctrl+Shift+E | I'm Feeling Lucky | | S |
| Ctrl+Shift+H / Ctrl+Shift+V | Flip horizontal / vertical (Save becomes active) | | V [WEB2, WEB3] |
| Ctrl+Shift+G | Geotag with Google Earth | without Google Earth: *Warning* "In order to use the geotagging features in Picasa, you will need to install Google Earth. Click 'Learn More...' to go to the Google Earth home page." (Learn More... / Cancel) | S |
| Ctrl+Alt+Shift+G | Builds a large contact image `ginormous.jpg` and opens it externally | | S |
| Ctrl+Shift+L | Starts the built-in local web server and opens its URL in the browser | not started under Wine | S |
| Ctrl+Shift+U | Re-initialises the in-memory thumbnail caches | no file deletion proven | S |
| Ctrl+Shift+Y | Easter egg: a plush-bear head overlay near the bottom right | | S |
| Ctrl+F6 / F7 / F8 | `dupesearch`, `loadsim`, `clearsim` search-bar commands | no visible effect when measured | S |
| Ctrl+F9 | Flips an internal viewer flag | no Library effect | S |
| Ctrl+Alt (held, pointer over a thumbnail) | **Full-screen hover preview** (PopDisplay) | needs the *EnableHover* preference, window in foreground, client width > 1024 px | V [WEB1: "hover + Ctrl-Alt"] |
| Ctrl+G, Ctrl+Alt+G | no action | | S |
| Ctrl+Left | In the grid: select the previous picture | measured; the static reading said "tab strip only" | V (measured) |
| Ctrl+Right, Ctrl+Tab, Ctrl+Shift+Tab, Ctrl+W | Next / previous tab, close tab | only while a project tab strip is shown | S |

## 4. Library — unmodified keys, selection navigation, tabs

### 4.1 Function keys and letters

| Key | Action | Notes | Conf |
|---|---|---|---|
| F1 | Help | guarded: opens Help, or the editor help button in the editor; under Wine no window opened | V [WEB1] |
| F2 | Rename → the **Rename Files** dialog ("Please enter a new name for these files:", *Include in filename: Date, Image resolution*, "Example:") | works with a selection; whether the Viewer passes F2 on is open | V (measured) |
| F3 | Show the search bar and focus its field | same as Ctrl+F | V (measured) |
| **F4** | **Toggle the star** of the selection ("Starred Photos (1)" appears) | **not** a slideshow, as the static reading had assumed | V (measured) |
| F5 | Background refresh of the library | no visible change | S |
| **F11** | **Borderless full-screen** of the Library window | measured; the static reading had expected only the Viewer | V (measured) [WEB1, WEB2] |
| F12 | no function | | S |
| `8` (plain key) | Toggle the star | listed as "8 or Ctrl+8" by the web lists only; not in the binary notes | S [WEB1, WEB2] |

### 4.2 Selection and navigation in the grid

All of these act inside the **current folder** (selection never spans folders, section 5 of [`mouse-and-selection.md`](mouse-and-selection.md)).

| Key | Action | Conf |
|---|---|---|
| Arrow keys | Replace the selection by the neighbouring picture (step ±1 in the folder's picture list) and move the *anchor*. At the first/last picture the move stops (no wrap, no jump to the next folder). With an **empty** selection Right selects the **first** picture and Left the **last**. Whether Up/Down move by a grid row is not recorded (?). | V [EGR §4/c, §12] |
| Shift+Arrow | Extend the selection one picture at a time **and move the anchor** | V [EGR §12] |
| Home / End | Select only the first / last picture of the current folder (slots 40 / 41) | V [WEB2] |
| Shift+Home / Shift+End | Extend from the anchor to the first / last picture; Shift+End with no anchor selects all | S [EGR §12] |
| Ctrl+Home | Scroll to the very beginning of the library | S |
| Ctrl+End | Scroll to the last folder | S |
| Page Up / Page Down | Scroll only (animated); the selection is **not** touched. Step ≈ thumbnail height/5 + 90 px per press; presses accumulate during the animation; Shift changes the duration. The on-screen throttle buttons `pageup` / `pagedown` use the same step. | S [EGR §12] |
| Enter | Activate the selected picture → View and Edit | S [EGR] |
| Delete (bare) | The same command id (0x9c9a) means **Delete from Disk** in a folder view (Recycle Bin) and **Remove from Album** in an album view (file stays on disk); the exact key shown on the grid menu (`Delete` vs `Ctrl+Delete`) is unresolved | S [KEY §5 "Delete is context-dependent"] |
| Space | no Library-grid binding is documented (the Ctrl table has no branch for the `0x0E`–`0x2F` range; the key is only forwarded to a focused control) | S [KEY §10.5, §10.18] |
| Esc | closes a panel that is open (print, contact sheet, …); in the Tags field it only removes focus; blocked while a drag is in progress | S |

### 4.3 Esc as "cancel"

Eleven panel buttons are flagged as the **Escape key** target (pressing Esc clicks them): `acquirepanel/acancelbutton` (Import), `collagepanel/cancelbutton`, `editpanel/tool_cancel`,
`editpanel/cancel`, the red-eye / crop / retouch cancel buttons, `edittextpanel/edittextcancel`, `makemoviepanel/cancel`, `peoplepanel/manual_cancel` and `printpanel/pcancelbutton`. S [EGR §3]

### 4.4 Tabs and sliders

* Project-tab strip (appears when a project such as a collage or movie is open): Ctrl+Left / Ctrl+Right or Ctrl+Shift+Tab / Ctrl+Tab move to the previous/next tab; Ctrl+W closes the tab after confirmation. S [KEY §10.15]
* In the Editor, a focused slider changes by ±0.02 per press of `+` / `=` (increase) and `-` / `_` (decrease). S [KEY §10.14]

## 5. Editor (Edit View)

The editor is the same window; the chain of section 1 applies with the single-picture editor handler first.

| Key | Action | Notes | Conf |
|---|---|---|---|
| Esc | The Esc-flagged Cancel button of the active tool; otherwise leaves the single-picture view | | S |
| Left / Right (↑ ↓) | Previous / next picture of the collection | | S |
| Space, Pause, Play | Toggle the **editor slideshow** (`editoneup/auto`) | digits 0–9 type into the speed/time field | S [KEY §12] |
| `+` `=` / `-` `_` | Step the focused slider by ±0.02 | editor tabs 3–5 | S |
| Shift (held) | Live-switches the alternate second effect set of the Effects tiles | | S |
| Ctrl+S | Save | | S |
| Ctrl+Z | **No effect** — there is no Undo shortcut (measured: "Undo Red Eye" remained). Use the Undo button | | V (measured) |
| F8, F9 (plain) | no handler | | S |
| F1 | Help (the edit-help button) | | S |
| Ctrl+R / Ctrl+Shift+R, Ctrl+Shift+H / V, Ctrl+Shift+B, Ctrl+Shift+E | the same Library branch as in section 3; applicability while a tool panel is open is not recorded | | I |

## 6. Viewer / slideshow (full-window picture)

| Key | Action | Conf |
|---|---|---|
| Esc | Return to the Library (**Return to Library**, 0x9cc6; in the viewer context menu) | S [KEY §12] |
| Left / Right (↑ / ↓) | Previous / next picture | S |
| Space | Pause / play (toggles the automatic mode); **Ctrl+Space** sets a separate flag | S |
| Digits 0–9 | Written into the time field (slideshow interval) | S |
| F, B, O | Have their own branches; visible meaning unknown | ? |
| F11 | Full-screen (web lists; the notes document F11 for the Library only) | S [WEB1] |
| `/` `,` `.` | **No effect**, though the keymap names them Pause/Play, Rewind, Fast Forward | S |
| Left mouse click | Pauses / resumes the slideshow (anywhere) | S [EGR] |
| Mouse wheel | Up = previous, down = next picture; ignored while the gate button is held | S [EGR §12] |
| F2 | The Viewer's own handler has no F2 branch; whether the Library handler still receives it is open | ? |

Stand-alone *Picasa Photo Viewer* (the Windows shell viewer; a separate program) has its own keys — E edit in Picasa, M mail, U upload (dead since 2016), B blog (dead), C viewer configuration,
8 toggle star, Esc close, Delete to Recycle Bin, Ctrl+U — documented by `WEB1`; not verified against the binary. I [WEB1]

In a running slideshow the on-screen bar auto-hides after 1.5 s without activity; the cursor is hidden during play and shown when paused. S [KEY §12.8]

## 7. Collage, Movie, Print, Import, dialogs

| Context | Keys | Conf |
|---|---|---|
| Collage panel | Esc = `collagepanel/cancelbutton`. No other collage-specific key is bound. | S |
| Movie panel | Esc = `makemoviepanel/cancel`. The keymap's movie keys (`/` `,` `.`) are dead. | S |
| Print view | Ctrl+P / Ctrl+Shift+P open it; Esc = `printpanel/pcancelbutton`. | S |
| Import view | Ctrl+M opens it; Esc = `acquirepanel/acancelbutton`; **X** excludes a photo from the import (web lists only; not in the binary notes). | S [WEB1, WEB2] |
| People / face-name panel | Esc = `peoplepanel/manual_cancel` | S |
| Dialogs (Rename, Options, Properties, Adjust Date and Time …) | Standard Windows dialog keys (Enter = default button, Esc = Cancel, Tab/Shift+Tab) — dialogs are described in [`dialogs.md`](dialogs.md); Picasa's key handler is not involved | I |

## 8. Keys that appear only in context menus, and their conflicts

| Key | Where it is printed | Real meaning | Conf |
|---|---|---|---|
| **Enter** | grid/album/tray/People-photo context menus ("View and Edit") | Activates the selected picture; the key handler is the grid's, not the menu | S [KEY §4] |
| **Esc** | viewer context menu ("Return to Library") | the Viewer's Esc | S |
| **Ctrl+H** | tray context menu ("Hold Selection") | works as a key too (slot 34); V [WEB1, WEB2, WEB3] | V |
| **Ctrl+Delete** | grid / album / People-photo context menus ("Delete from Disk" / "Remove from Album") | the *real* shortcut for removing files from disk **from the grid**; the label is "Ctrl+Delete" | S [KEY §4, AUD §D.4] |
| **Delete** | File menu bar ("Delete from Disk...") and the **viewer** context menu | The grid menu's string table label is `Delete from Disk\tDelete` / `Remove from Album\tDelete`, but a record measurement of the picture context menu gave `Ctrl+Delete`; which key the grid really accepts is not measured | S [KEY §4, §5; AUD §3] |

### 8.1 One key, several commands

| Key | Commands | Note |
|---|---|---|
| Ctrl+3 | View ▸ Edit View (0x9c8f) and Picture ▸ View and Edit (0x9ca0) | same effect |
| Ctrl+4 | View ▸ Slideshow (0x9c9f) and Folder ▸ View Slideshow (0x9c6d) | folder variant runs the folder |
| Ctrl+Enter | File ▸ Locate on Disk (0x9c99) and Folder ▸ Locate on Disk (0x9cba) | file vs folder |
| Ctrl+N | slots 1 and 38 (two slots, one command) | |
| Ctrl+T / Ctrl+K | both open the Tags drawer | slot 12 vs 22 |
| F3 / Ctrl+F | both show and focus the search field | |
| 8 / Ctrl+8 / F4 | all toggle the star of the selection | |

### 8.2 Plausible keys with **no** binding in the Library (do not implement)

Ctrl+7, Ctrl+J, Ctrl+Q, **Ctrl+Z**, Ctrl+F1 … Ctrl+F5, F12, and the whole `0x0E`–`0x2F` virtual-key range (Esc, Space, arrows, Home/End, Page, Insert, Delete) *inside the Ctrl table* — these keys are handled elsewhere in the chain (section 4.2). S [KEY §10.5]
Edit ▸ Undo / Redo do not exist ([`menus.md`](menus.md) §4).

## 9. Early expectations that measurement corrected

| Key | Static expectation | Measured on the original |
|---|---|---|
| F4 | start the slideshow | toggles the star |
| F11 | Viewer-only full-screen | borderless full-screen of the Library |
| Ctrl+8, Ctrl+A/D/I, Ctrl+0/2, Ctrl+M/N, Ctrl+Shift+R/V | "no effect" in the first run (grid not focused) | all work when the grid has focus |
| Ctrl+Left | project-tab strip only | also steps the selection to the previous picture in the grid |

S → V corrections come from [KEY §12.14, §12.16]. The first measurements failed only because the grid was not focused by a click — a useful reminder when reproducing them.

## 10. Mouse-wheel, Space, Enter, arrows — quick reference

| Input | Library grid | Editor | Viewer / slideshow |
|---|---|---|---|
| Mouse wheel | scroll position behaviour **not documented in the sources** (?) | does **not** zoom the picture in the retouch tool (measured) | up = previous, down = next picture |
| Space | none documented | toggles the editor slideshow | pause / play (Ctrl+Space = flag) |
| Enter | View and Edit on the selection | — | — |
| ← → | move selection one picture (stops at ends) | previous / next picture | previous / next picture |
| ↑ ↓ | not documented for the grid (?) | collection navigation | collection navigation |
| Esc | closes the open panel / removes field focus | cancel tool / leave | **Return to Library** |

S [EGR §12, KEY §10, §12]

## 11. Corroboration from published lists

The following pages were consulted by web search (snippets only). `V` entries in the tables above mean the page lists the same key with the same meaning as the binary notes.

| Source | Keys listed (selection) | Differences / extras |
|---|---|---|
| `WEB1` Photos Resources "Keyboard Shortcuts" (Picasa for Windows) | Ctrl+H hold in tray; Ctrl+O add file; Ctrl+Enter locate in Explorer; hover + Ctrl+Alt full-screen preview; F11 full-screen; Ctrl+4 slideshow; Ctrl+5 timeline; Ctrl+8 add/remove star; Ctrl+E e-mail; Ctrl+P print; Ctrl+Shift+P print contact sheet; Ctrl+T tags; Ctrl+N new album; Ctrl+M import; F1 help; viewer keys (E, M, U, B, C, 8, Esc, Delete, Ctrl+U) | **X** = exclude a photo when importing — not in the binary notes (?). Mac-only keys (Space = star, Command+4) are out of scope |
| `WEB2` xahlee.info "Picasa Picture Viewer keys" (2012) | Ctrl+A/D/I; Home/End; Ctrl+H; Ctrl+1–5; Ctrl+Enter; Ctrl+R / Ctrl+Shift+R; Ctrl+Shift+H / V (flip); Ctrl+Shift+B; 8 or Ctrl+8; Ctrl+E; Ctrl+P; Ctrl+Shift+P; Ctrl+T; Ctrl+N; X; Ctrl+M; F11 | |
| `WEB3` Google Help "Edit photos in Picasa" | Ctrl+Shift+H / Ctrl+Shift+V flips; Ctrl+A select all; "Hold" keeps photos in the tray | |

## Open questions

1. **Library mouse wheel**: what the wheel does in the thumbnail grid (scroll amount, Ctrl+wheel = thumbnail size?) is not in the notes. Needs a measurement.
2. **X (exclude when importing)** — listed by two community pages, absent from the binary notes: verify in the Import view.
3. Viewer keys **F, B, O**: what they do visibly; and whether **F2** reaches the Library handler while the Viewer is open.
4. **Ctrl+Z in the Library** for undoing a file operation (delete, move): the notes say no handler exists; not measured for those cases.
5. Ctrl+Shift+Y: the exact visual of the "egg" overlay. Ctrl+F9: the visible effect in the Viewer (a measurement exists, not summarised here).
6. Which key the grid accepts for Delete from Disk / Remove from Album (`Delete` per the string table, `Ctrl+Delete` per the menu record measurement), and what a bare Delete does in a folder view.
7. Which of the editor's Library-branch keys (Ctrl+R, Ctrl+Shift+H/V, Ctrl+Shift+B/E) are active while a tool panel (crop, red-eye …) is open.
8. The **Ctrl+Alt hover preview** thresholds (client width > 1024 px) were read statically; behaviour in smaller windows is unverified.
9. The source's own tally says "35 live + 12 without binding + 1 empty", but its table marks two empty slots (37 and 47) and 11 without binding.
10. Whether Up/Down move the selection by a grid row (the stepping core takes only a ±1 direction).

## Screenshots (planned)

* `gui/screenshots/help-keyboard-shortcuts.png` – whatever Help ▸ Keyboard Shortcuts shows (target page of the menu item).
* `gui/screenshots/popdisplay-ctrl-alt-hover.png` – Ctrl+Alt hover preview, window > 1024 px; record margins and background.
* `gui/screenshots/f11-library-fullscreen.png` – Library after F11; confirm the bar layout.
* `gui/screenshots/ctrl-shift-g-warning.png` – Geotag warning dialog without Google Earth.
* `gui/screenshots/rename-files-dialog-f2.png` – the F2 dialog.
* `gui/screenshots/ctrl-shift-y-egg.png` – the Easter-egg overlay position (about x 730–887, y 969–1020 on a 1280×1024 window).
