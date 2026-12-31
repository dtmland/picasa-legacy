# Context (right-click) menus of Picasa 3.9

Every right-click menu of the Library, Viewer, folder list, tray, collage and import panels: which control opens it, the exact
item order with separators, accelerator text, enabled/removed rules and the effect of each item. The menu *bar* is on
[`menus.md`](menus.md); key bindings are on [`keyboard-shortcuts.md`](keyboard-shortcuts.md); mouse mechanics (selection model, drag and drop) are on [`mouse-and-selection.md`](mouse-and-selection.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY], [WEB]
```

Source keys (all under `PPY:`): `AUD` = `ui-audit-context-menus.md` (owner screenshots + binary record tables, incl. §B–§F),
`BEH` = `picasa-menu-parancsok-viselkedes.md`, `KEY` = `picasa-gyorsbillentyuk.md`, `TRY` = `picasa-keptalca.md`,
`COL` = `picasa-kollazs-felulet.md`, `LEL` = `picasa-menu-leltar.md`, `PAR` = `paritas-ellenorzes*.md` (screenshot checks of the English UI).
`Conf`: **V** = binary record table and an owner screenshot agree; **S** = single source (binary or screenshot); **I** = inferred
(English wording derived from the Hungarian label when the English string table is not at hand); **?** open.

## 1. Architecture

| Fact | Detail | Conf / Source |
|---|---|---|
| Native menus | Context menus are ordinary Win32 popup menus (`CreatePopupMenu`, 36 call sites in the program), not Picasa-drawn. They follow the OS theme. The only Picasa-drawn drop-downs are the in-panel lists (`popuplist`), which are not context menus. | S [LEL, AUD §B] |
| Context id | Each menu is built by a small *record-table builder* and opened through one entry point; a numeric **context id** (stored as the menu's data) tells the shared post-processor which menu it is dealing with. 25 call sites, ~20 distinct ids (section 2). | S [AUD §B, §C] |
| Subtractive design | The post-processor starts from a *superset* record table and **removes** items that do not apply to the context (e.g. the irrelevant half of Hide/Unhide). Items that are merely not applicable *right now* stay **visible and greyed**; so an empty gap never appears, the separators regroup. | S [AUD §B.3, BEH §36.1] |
| Bold default item | Set by command id: viewer context → **Return to Library** (Esc); grid photo, album photo and tray contexts → **View and Edit** (Enter). All other menus have **no** default (nothing bold). | S [AUD §C] |
| Accelerator text is only a label | Shortcuts printed in a menu are text from the record; they are *not* what receives the key (see [`keyboard-shortcuts.md`](keyboard-shortcuts.md) §2). Several shortcuts exist **only** as context-menu text: Enter, Esc, Ctrl+H, Ctrl+Delete. | S [KEY] |
| No plural labels | No label in the Album/Folder/AlbumList classes contains a count or "pictures"; the menu text **does not change with a multi-selection**. Single vs multiple only changes (a) enabled state and (b) the *Locate* substitution (section 3.2). | V [AUD §6.2] |
| Selection effect of a right-click | Not documented in the sources (Open questions 4). | ? |

English labels marked **I** are translations of the Hungarian wording; the nearest English string key is given where known.

## 2. Context ids and where each menu opens

| Context id | Menu | Opened from | Section |
|---|---|---|---|
| 0x70 | Grid photo (folder view) | right-click a thumbnail in a folder | 3 |
| 0xa4 | Album photo (album view) | right-click a thumbnail in an album | 4 |
| 0x8a | Viewer / editor big picture | right-click the large picture (viewer / OneUp) | 5 |
| 0x8b | Picture Tray | right-click a tray thumbnail | 12 |
| 0xa6 | Folder | grid empty area · folder header in the grid · folder row in the left list | 6 |
| 0x77 | Album | album header / album row | 7 |
| 0x127 | Collection / folder-list header | the "Folders (n)" collection header in the left panel | 8 |
| 0x86 | Folder-list ("AlbumList") | right-click empty area of the left panel / "▾" popup source | 8.3 |
| 0x13d | People-album photo | thumbnail inside a People album | 9.2 |
| 0x13c | People album | People album header/row | 9.1 |
| 0x88 | Collection | collection rows | 8.1 |
| 0xa5 | Publish (select all / none) | publish list | 14 |
| 0xd8 | Text / address field | any text field | 10 |
| 0x13b | Tag (in the Tags drawer) | right-click a tag | 11 |
| 0x126 | Configure Buttons | button row | 14 |
| 0x128, 0x13f | Import: include/skip file; import groups | import tray / group header | 14 |
| 0x13e | Upload / sync options | web-album sync panel | 14 |
| 0x12f / 0x130 / 0x131 | Collage: single image / multiple images / canvas ("arrange") | collage canvas | 13 |
| 0x136 | Movie film-strip slide | movie tab strip | 13.4 |
| 0x13a | Online album sync | | 14 |
| 0x64 / 0x65 | Upload image-size / visibility sub-menus | upload settings | 14 |

## 3. Grid photo menu (context 0x70 — a thumbnail in a **folder**)

Opened by right-clicking a thumbnail (single, or one of several selected). The binary's record table has **21** records; the owner's English
screenshot shows **19** items, because only one of the Hide/Unhide pair is kept and *Online Actions* is removed for pictures that cannot be
uploaded. Thin separators fall between the lettered groups.

| Grp | # | Label | Accel. | Enabled / shown | Behaviour | Conf / Source |
|---|---|---|---|---|---|---|
| A | 1 | **View and Edit** (bold) | Enter | always | Opens the picture in the editor (all selected pictures stay selected; the first is edited). | V [AUD §2, §C] |
| A | 2 | Add to Album ▸ | — | always | Sub-menu built on open: album list · separator (only if albums exist) · Starred Photos · Screensaver · separator · New Album.... Adds the selection to the chosen album (Starred Photos writes the star; Screensaver adds to the screensaver list). See [albums](../features/albums-and-collections.md). | V [AUD §2, PAR] |
| B | 3 | Rotate Clockwise | Ctrl+R | always | Rotates the selected pictures 90° clockwise (job runs in the background; non-JPEG types may report "One or more images could not be rotated because of the file type."). | V [AUD §2] |
| B | 4 | Rotate Counterclockwise | Ctrl+Shift+R | always | 90° counter-clockwise. | V |
| C | 5 | Undo All Edits | — | **greyed** when no selected picture has edits | Confirms, then removes all edits of all selected pictures. Same command as Picture ▸ Undo All Edits. | V [AUD §2] |
| D | 6 / 7 | Hide / Unhide | — | exactly one of the pair is kept: *Hide* for unhidden pictures, *Unhide* for hidden ones | Sets / clears the `hidden` flag. | V [AUD §2, BEH §36.1] |
| E | 8 | Move to New Folder... | — | always | Moves the selected pictures into a **new** folder (asks for a name). | V [AUD §2, PAR] |
| E | 9 | Split Folder Here... | — | folder view only (absent in the album menu) | Splits the folder at this picture: pictures from here on go to a new folder. | V [AUD §2] |
| F | 10 | Open File | Ctrl+Shift+O | always | Opens the file(s) in the system's default program. | V |
| F | 11 | Open With ▸ | — | always | Sub-menu **filled by the Windows shell** with the applications registered for the file type; nothing of it is in Picasa's resources. | V [AUD §6.3] |
| G | 12 | Save | Ctrl+S | **greyed** unless the picture has unsaved edits | Writes the edits to the file (original preserved). | V |
| G | 13 | Revert | — | **greyed** unless the picture is revertable | File-level revert to the original version. | V |
| H | 14 | Locate on Disk | Ctrl+Enter | see 3.2 | Shows the file in Explorer. | V |
| H | 15 | Delete from Disk | **Ctrl+Delete** | always | Moves the selected files to the Recycle Bin after a confirmation. Plain Delete in the grid means "remove from album", hence the Ctrl. | V [AUD §3, §D.4] |
| H | 16 | Copy Full Path | — | always | Puts the full path of the file on the clipboard. | V [PAR #3448] |
| I | 17 | Upload to Picasa Web Albums... | — | online services retired (2016) | Uploads to the web album. | V [AUD §2] |
| I | 18 | Online Actions ▸ | — | removed (with *Upload...*) when the selected item cannot be uploaded | Sub-menu: **View Online** (0xa09f), **Co&py URL** (0xa0b3), **Update Online Photo** (0xa0b4). Services are retired. | S [AUD §B] |
| I | 19 | Block from Uploading | — | | Marks the pictures as never to be uploaded (key `ID_SUPPRESS`). | V [PAR, AUD §2] |
| J | 20 | Reset Faces | — | always | Clears the face rectangles of the **selection** (no confirmation); Ctrl/Shift modifiers do the library-wide variants (see [`menus.md`](menus.md) §7). | V [AUD §2, BEH §34.4] |
| K | 21 | Properties | Alt+Enter | always | Opens the picture properties dialog. | V |

The English screenshot (13th image of the owner's set) shows exactly: View and Edit · Add to Album · Rotate Clockwise/Counterclockwise ·
Undo all Edits (grey) · Hide · Move to New Folder · Split Folder Here · Open File · Open With · Save and Revert (grey) · Locate on Disk ·
Delete from Disk · Copy Full Path · Upload to Picasa Web Albums · Block from Uploading · Reset Faces · Properties; items that do not
apply are **absent, with no empty gap**, and thin lines separate the groups. V [PAR #3448]

**Not in this menu** (and so reachable only from the menu bar or keys): Rename (F2), Cut/Copy/Paste, Select All, Print, E-Mail, Set as Desktop, Star toggle.
There is also **no similarity search** in any context menu; `loadsim` is a search-bar command. V [AUD §D.1]

### 3.1 Single vs multi-selection variants

* Labels are identical. The menu acts on **the whole selection**. How a right-click changes the selection before the menu opens (unselected thumbnail → replaced by it; selected thumbnail → multi-selection kept) is not documented in the sources; the usual Windows behaviour is assumed (I, see Open questions).
* The "revertable" state used by *Revert* and by the Locate rule is computed over the selection: the bit is set if **at least one** selected picture is revertable. S [AUD §D.2]
* The Locate substitution (below) applies **only to a single selected picture**.

### 3.2 The Locate rule

The record table builds a flat **Locate on Disk** (Ctrl+Enter). The shared post-processor replaces it with a **Locate ▸** sub-menu when:

```
context ∈ { 0x70 grid photo, 0xa4 album photo, 0x8a viewer, 0x8b tray }
AND exactly ONE picture is selected            (mask bit 0x200 clear)
AND that picture is revertable (has an original) (mask bit 0x80 set)
```

| Sub-menu item | Accel. | Effect |
|---|---|---|
| `&File on Disk` | Ctrl+Enter | Shows the current (edited) file in Explorer. |
| `Original on &Disk` | — | Shows the backed-up original (in the `.picasaoriginals` folder) in Explorer. |

In every other case the flat *Locate on Disk* remains. The "Locate in Picasa" item is **not** part of the sub-menu. V [AUD §D.2]

## 4. Album photo menu (context 0xa4 — a thumbnail inside an **album**)

Identical to section 3 with **three differences**: V [AUD §D.1, §6.1]

1. no *Split Folder Here...*;
2. directly after *Locate on Disk* there is an extra flat item **Locate in Picasa** (`ID_FILE_LOCATEINPICASA`), which selects the picture's *real folder* in the library;
3. the delete item reads **Remove from Album** (command id shared with Delete from Disk, accelerator Ctrl+Delete): it removes the picture from the album only, the file stays.
   For a *People* album it reads *Remove from People Album*; in the **Starred Photos** album it removes the star (the `]star` tag) — the file stays. V [AUD §D.8]

## 5. Viewer / editor big-picture menu (context 0x8a, 17 items)

Opened by right-clicking the large picture in the Viewer (OneUp / slideshow-pause) and in the single-picture editor view. Bold default: **Return to Library (Esc)**.

| # | Label | Accel. | State | Notes |
|---|---|---|---|---|
| 1 | **Return to Library** (bold) | Esc | | Closes the viewer. |
| 2 | Add to Album ▸ | — | | As in 3. |
| 3 | Rotate Clockwise | Ctrl+R | | |
| 4 | Rotate Counterclockwise | Ctrl+Shift+R | | |
| 5 | Undo All Edits | — | greyed if no edits | |
| 6 | Hide | — | | (Hide/Unhide pair as in 3.) |
| 7 | Open File | Ctrl+Shift+O | | |
| 8 | Open With ▸ | — | | Shell-filled. |
| 9 | Save | Ctrl+S | greyed if no unsaved edits | |
| 10 | Revert | — | greyed if not revertable | |
| 11 | Locate on Disk | Ctrl+Enter | | Locate ▸ sub-menu rule of 3.2 applies. When mask bit 0x10 is set (the picture's container is an album, e.g. Starred Photos; the exact meaning of the bit is not fully established) the label becomes **Locate in Picasa** (`IDS_LOCATE_SOURCE_IMAGE`). |
| 12 | Delete from Disk | **Delete** | | **Plain Delete** here (no conflict with "remove from album"); label "Delete from Disk" (or "Remove from Album" with mask bit 0x10). |
| 13 | Copy Full Path | — | | |
| 14 | **Quick Upload** | — | | Replaces "Upload to Picasa Web Albums..." (online services retired). |
| 15 | Block from Uploading | — | | |
| 16 | Reset Faces | — | | |
| 17 | Properties | Alt+Enter | | |

Differences from the grid menu (four systematic ones, V [AUD §3]): bold item and its key; **no** *Move to New Folder...* / *Split Folder Here...*;
Delete accelerator **Delete** instead of Ctrl+Delete; *Quick Upload* instead of *Upload to Picasa Web Albums...*.
English wording for items 1 and 14 is I (Hungarian "Visszatérés a könyvtárhoz", "Gyors feltöltés"); the string keys are `IDS_LOCATE_SOURCE_IMAGE` = "Locate in Picasa",
`IDS_REMOVE_FROM_LABEL` / `IDS_DELETE_FROM_DISK`. See [viewer & slideshow](../features/viewer-and-slideshow.md).

## 6. Folder menu (context 0xa6 — **three** opening points)

The same menu opens from (1) the empty area of the grid between thumbnails, (2) a folder row in the left panel, and (3) the folder header at the top of a folder in the grid
(big folder icon, name, date, action row). V [AUD §1, §1.b]

| Grp | # | Label | Accel. | Behaviour | Conf / Source |
|---|---|---|---|---|---|
| A | 1 | Expand All | — | Expands every folder in the tree (shown only in **Tree View** mode of the folder list). | S [AUD §B] / I |
| A | 2 | Collapse All | — | Collapses the tree (same condition). | S / I |
| B | 3 | `&Edit Folder Description...` | — | Edit the description shown in the folder header. | V [AUD §1] |
| C | 4 | `Select &All Pictures` | Ctrl+A | Selects all pictures of this folder. | V |
| C | 5 | `&Clear Selection` | Ctrl+D | | V |
| C | 6 | `&Invert Selection` | Ctrl+I | | V |
| C | 7 | `Mo&ve to Collection` ▸ | — | Moves the folder into another collection (list of collections). | V [AUD §1; PAR] |
| D | 8 | `Refresh &Thumbnails` | — | Rebuilds the thumbnails of the folder. | V |
| D | 9 | `S&ort Folder By` ▸ | — | `&Date` · `&Name` · `&Size` · `&Reverse order`. Sorts the **pictures inside the folder** (not the folders); Date ascending = oldest first, Reverse order flips. | V [AUD §6.3] |
| E | 10 | `&Hide Folder` / `&Unhide Folder` | — | One of the pair is kept. Hide moves the folder into the collection **Hidden Folders**; the first time the collection has no password a prompt "The "Hidden Folders" collection is not currently password protected. Would you like to add a password now?" appears (*Add Password* / *Don't Add Password*; check box "Do not ask me again."). Unhide returns it to *Folders on Disk*. | V [BEH §32, §38] |
| F | 11 | `&Locate on Disk` | Ctrl+Enter | Shows the folder in Explorer. | V |
| F | 12 | `&Remove from Picasa...` | — | Stops watching the folder; **files stay on disk**. | V |
| G | 13 | `&Move Folder...` | — | Moves the folder on disk (the menu bar item is just "Move..."). | V |
| G | 14 | `&Delete Folder...` | — | Deletes the folder (to the Recycle Bin) after confirmation. | V [AUD §1] |
| H | 15 | `Online Actions` ▸ | — | Sub-menu of the online commands (`ID_UPLOAD_ALBUM_TO_GOOGLE_PLUS_PHOTOS` / `ID_UPLOAD_ALBUM_TO_LIGHTHOUSE`, shown as "Upload to Google &Photos..." or "Upload to &Picasa Web Albums..." depending on a run-time branch; `ID_ALBUM_MAKE_WEB`). The services behind them no longer exist. | S [AUD §B] |
| I | 16 | `E&xport as HTML Page...` | — | Opens the web-page export dialog. | V |
| J | 17 | `&Add name tags` | — | Runs face detection / name tagging on the folder's pictures (`ID_ALBUM_FILTERFACES`). | V [AUD §1] |

The owner's screenshot shows **15** entries (Expand/Collapse All are not visible in the flat view and the online items are one entry); the binary record table has **18**
(Expand All, Collapse All, the three online commands). The folder **date** is not edited here but in the folder-properties dialog.
The folder menu's online item reads "Upload to Google Photos..." while the grid menu still says "Upload to Picasa Web Albums..." (half-finished rename). S [AUD §1, §B]

## 7. Album menu (context 0x77)

For a user album (not a folder). Same builder family; shortened. S [AUD §6.1, BEH §30–32]

| # | Label | Accel. | Notes |
|---|---|---|---|
| 1 | Delete Album | — | Deletes the album (pictures stay). |
| 2 | Edit Album Description... | — | |
| 3 | Add Name Tags | — | |
| 4 | Export as HTML Page... | — | |
| 5–7 | Select All · Clear Selection · Invert Selection | Ctrl+A · Ctrl+D · Ctrl+I | |
| 8 | Online Actions ▸ | — | retired services |
| 9 | Refresh Thumbnails | — | |
| 10 | Upload to Google Photos... / Picasa Web Albums... | — | |
| 11 | Sort Album By ▸ | — | `Date` · `Name` · `Size` · `Reverse order` |

Order is as recovered from the builder's key list; exact separator placement not recorded (I). "Delete" semantics by container: **folder** → Delete from Disk
(Recycle Bin); **album** → remove membership; **People album** → "Remove from People Album"; **Starred Photos** → removes the star only; the Starred album itself
cannot be deleted (a message says so; English wording not recorded). V [AUD §D.8]

## 8. Left panel (folder list) menus

### 8.1 Collection header (context 0x88 / 0x127; the "Folders (n)" header row)

| # | Label | Notes |
|---|---|---|
| 1 | Rename Collection... | |
| 2 | Remove Collection | |
| 3 | Set/Change Password... | Collections can be password-protected; prompts "Please enter a password to open this collection" (title "Password Entry"). |

V [AUD §4]. The built-in collection **Hidden Folders** relies on this password.

### 8.2 Folder row

Opens the **folder menu of section 6** (byte-identical). In addition the screenshots show *Split Folder Here...*, *Copy full path* and an *Associate with* sub-menu for the folder list
variant — recorded as a single-screenshot note, **unverified** (?). [AUD §1; BEH §32]

### 8.3 Folder-list ("AlbumList", context 0x86) menu

The menu of the left panel's empty area / sort popup (12 + 3 Windows items), see the "▾" popup in [`menus.md`](menus.md) §9.2:

* sort folders: by creation date · recent changes · name · size · **reverse**;
* sort people: by name · amount · top 10;
* Simplified Tree View;
* `Show Thumbnails in Library`;
* `&Shortcuts` ▸ My Computer, My Documents, My Pictures (Windows) and `Desktop`.

S [BEH §36.3–36.5]. In this menu the sort labels are the shorter *AlbumList* wording (e.g. "Sort by date"), not the long View-menu wording.

## 9. People (faces) menus

### 9.1 People album (context 0x13c) — 7 items, always enabled

| # | Label | Accel. | Cmd |
|---|---|---|---|
| 1 | `&Edit People Album...` | — | 0x9c69 |
| — | separator | | |
| 2 | `Select &All` | Ctrl+A | |
| 3 | `&Clear Selection` | Ctrl+D | |
| 4 | `&Invert Selection` | Ctrl+I | |
| — | separator | | |
| 5 | `&Refresh Thumbnails` | — | 0x9c5e |
| 6 | `Sort &Album By` ▸ | — | `Name` 0x9cd3 · `Date` 0x9cd4 · `Size` 0x9cd5 · `Reverse order` 0xa0d0 |
| — | separator | | |
| 7 | `&Delete People Album` | — | 0x9d44 |

All seven stay enabled whatever the selection (measured from the record table: no enable/disable branch for this context). V [AUD §F]. See [faces & people](../features/faces-and-people.md).

### 9.2 People-album photo (context 0x13d)

Items (exact order unconfirmed, S [AUD §E; PAR]): **Remove from People Album** (Ctrl+Delete) · **Move to People Album** ▸ · **Move to New Person...** ·
**Set as People Album Thumbnail** · View and Edit (Enter) · Locate on Disk (Ctrl+Enter, with the Locate in Picasa companion) · Properties (Alt+Enter).
The delete command is the *remove from the album* variant, not a delete from disk.

## 10. Text / address field menu (context 0xd8, 7 items)

`Undo` · `Cut` · `Copy` · `Paste` · `Delete` · `Select All` · `Auto-complete` — the standard edit-control set, using the standard Windows edit messages (cut/copy/paste/undo),
so these items do not go through Picasa's own clipboard. *Auto-complete* is a check item backed by the e-mail auto-complete preference. Used by the e-mail address field and other
single-line fields. S [AUD §E, PAR]

## 11. Tag menu (context 0x13b)

Opened by right-clicking a tag in the Tags drawer: **Add This Tag to Selection** · **Search for Items with This Tag** · **Remove This Tag**. S [BEH]. See [tags](../features/tags-captions-and-stars.md).

## 12. Picture Tray menu (context 0x8b, 8 rows)

Opened by right-clicking a tray thumbnail. Bold default: **View and Edit** (Enter). Builder `0x00732ee0`. V [TRY §3]

| # | Label | Accel. | Behaviour |
|---|---|---|---|
| 1 | `&View and Edit` (bold) | Enter | Opens the picture in the editor. |
| 2 | `&Hold Selection` | Ctrl+H | **Pins** the selected pictures in the tray (the tray's "hold" function; the string "Add to Picture Tray" is not in the string table). |
| 3 | `&Remove Selection` | — | Removes the selected tray items (does not touch the files). |
| 4 | `R&otate Clockwise` | Ctrl+R | |
| 5 | `Rotate &Counterclockwise` | Ctrl+Shift+R | |
| 6 | `&Locate on Disk` | Ctrl+Enter | Locate ▸ sub-menu rule (3.2) applies to a single revertable picture. |
| — | separator | | |
| 7 | `Propert&ies` | Alt+Enter | |

(The eight rows include the separator.) The tray's own buttons and their confirmations ("This will clear your entire tray. Are you sure you want to do this?" – *Clear Tray*) are in
[`photo-tray.md`](photo-tray.md). The command ids of items 1–6 in this menu are unknown; `0x9ca0` is a shared flag value there, not the id of View and Edit (?). The tray's **Add to Album** button
(`addtobuttcon`, tooltip "Add selected items to an Album") opens the same *Add to Album* menu as in 3 (Screensaver → Starred Photos → own albums → New Album...). S [TRY, PAR]

## 13. Collage and Movie menus

### 13.1 Collage canvas, single image (context 0x12f, 8 items)

Opened by right-clicking an image on the collage canvas (right button = event 5 of the collage node handler). V [COL §6]

| # | Label | Notes |
|---|---|---|
| 1 | Remove | Removes the image from the collage. |
| 2 | Set as Background | |
| 3 | Set as Frame Center | |
| 4 | Change Border ▸ | `None` · `White border` · `Polaroid camera` |
| 5 | Align Rotation ▸ | `0` · `90` · `180` · `270` (for the *snap_9* layout `−90` instead of 270) |
| 6 | Bring to Top | |
| 7 | Move to Bottom | |
| 8 | View and Edit | |

### 13.2 Collage, multiple images selected (context 0x130, 3 items)

`Remove` · `Change Border ▸` · `Align Rotation ▸` (same sub-menus). V [COL]

### 13.3 Collage canvas background (context 0x131, 4 items)

`Select All` · `Clear Selection` · `Shuffle Pictures` · `Scatter Pictures` — the last is suppressed for the *Multiple Exposure* theme (its button label is "Scramble Collage"). V [COL]. See [collage](../features/collage.md).

### 13.4 Movie film-strip slide (context 0x136)

`Insert Text Slide` · `Remove` · `View and Edit`. S [AUD §B, BEH §30]. See [movie](../features/movie.md).

## 14. Other (panel) context menus

| Name | Where | Items | Source |
|---|---|---|---|
| `Publish` (0xa5) | publish / upload list | Select All · Select None | S [BEH] |
| `BtnConf` (0x126) | the bottom button row | Configure Buttons... | S |
| `Import` (0x128) | Import tray | Include / Skip file (toggle for the clicked picture) | S |
| `ImportGroups` (0x13f) | Import group header | group actions (select / import group) – exact items not recorded | ? |
| `SyncOpts` (0x13e) | web-album sync panel | 15 items (sync options) | S |
| `ImpULOpts` | import-and-upload options | 5 items | S |
| `Border` | collage border button | None · White border · Polaroid camera | S [COL] |
| `AcqDevList` | import device list | "No devices available" when empty | S |
| `Slingshot` | **Windows Explorer shell context menu** for image files (shell extension) | 8 items: Edit in Picasa · Copy · E-Mail · Blog · Print · Locate on Disk · Quick Upload · Show captions | S [AUD §B] |
| `filmstripcontext` | the editor's film strip | (own builder) | ? |
| Named popups | `locatemenu`/`locateondiskmenu`, `albumbutton_menu`, `import_from_menu`, `subfolder_menu`, `import_folder_menu`, `editpanel/crop_aspect_menu`, `publish/backup_set_menu`, `publish/picsizemenu`, `uploadsize_menu`, `webalbums_menu`, `geopanel/map_menu`, `acquirepanel/delete_menu` | drop-down choices of panels, documented with their panels (see [`editor-layout.md`](editor-layout.md), [`dialogs.md`](dialogs.md), [import](../features/import.md), [places](../features/places-and-geotagging.md)) | S |

## 15. Accelerator text per menu (44 records)

| Menu | Texts shown |
|---|---|
| Grid photo, album photo | Enter · Ctrl+R · Ctrl+Shift+R · Ctrl+Shift+O · Ctrl+S · Ctrl+Enter · Ctrl+Delete · Alt+Enter |
| Viewer | Esc plus the same seven (Delete instead of Ctrl+Delete) |
| Folder | Ctrl+A · Ctrl+D · Ctrl+I · Ctrl+Enter |
| Album | Ctrl+A · Ctrl+D · Ctrl+I |
| People album | Ctrl+A · Ctrl+D · Ctrl+I |
| People-album photo | Enter · Ctrl+Enter · Ctrl+Delete · Alt+Enter |
| Tray | Ctrl+H · Ctrl+R · Ctrl+Shift+R · Ctrl+Enter · Alt+Enter |
| Collection / folder list | Ctrl+Enter |

The prefix words come from the localisation (`Ctrl+`, `Shift+`, `Alt+`; the key name "Delete" is localised too — "Törlés" on the Hungarian UI). S [AUD §D.4, KEY §3]

## Open questions

1. Exact **English** wording of several items is known only through the Hungarian label or a screenshot summary: "Undo All Edits" vs "Undo all Edits" capitalisation, "Return to Library", "Quick Upload", "Move to People Album", "Move to New Person...". A direct capture of each menu from an English build would settle it.
2. **Order and separators** of the Album menu, the People-album photo menu and the Online Actions sub-menus (recorded as item sets, not as ordered tables).
3. **Command ids of the tray menu** (shared flag value `0x9ca0` is not the id) and the true id of *Hide Folder* / *Unhide Folder* in the folder-list menu vs the Folder menu in the bar.
4. Whether a **right-click on a selected thumbnail** keeps the multi-selection (assumed, as in Explorer) and whether a right-click on an **unselected** one changes the selection before the menu opens (assumed).
5. The *folder-list* variant's extra items ("Split Folder Here...", "Copy full path", "Associate with") are from a single screenshot note.
6. Conditions under which **Online Actions ▸** is shown in the grid menu.
7. Exact **separator placement** of the viewer menu (the audit gives the item list without separators).
8. Whether the *Locate* sub-menu appears in the **People-album photo** context (the substitution list in the post-processor does not name 0x13d).

## Screenshots (planned)

* `gui/screenshots/ctx-grid-photo-single.png` – right-click one thumbnail in a folder; measure item height, separator height, bold item, shortcut column x.
* `gui/screenshots/ctx-grid-photo-multi.png` – three selected; show unchanged labels.
* `gui/screenshots/ctx-grid-photo-revertable.png` – a saved/edited picture; shows the `Locate ▸` sub-menu (File on Disk / Original on Disk).
* `gui/screenshots/ctx-grid-photo-hidden.png` – hidden picture (Unhide instead of Hide), Show Hidden on.
* `gui/screenshots/ctx-album-photo.png`, `ctx-viewer.png` (with the bold *Return to Library*), `ctx-people-photo.png`, `ctx-tray.png`.
* `gui/screenshots/ctx-folder-grid-empty.png`, `ctx-folder-header.png`, `ctx-folder-left-panel.png` (tree view, to see *Expand All / Collapse All*), `ctx-album.png`, `ctx-people-album.png`, `ctx-collection.png`.
* `gui/screenshots/ctx-add-to-album-submenu.png`, `ctx-sort-folder-by-submenu.png`, `ctx-move-to-collection-submenu.png`, `ctx-online-actions-submenu.png`.
* `gui/screenshots/ctx-collage-single.png`, `ctx-collage-multi.png`, `ctx-collage-canvas.png`, `ctx-text-field.png`, `ctx-tag.png`.
