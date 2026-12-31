# Import: bringing pictures from cameras, cards and folders

The *Import* feature copies pictures and videos from a **source** (camera, memory
card, removable drive, a folder) into a **folder on disk** that Picasa then adds
to the library. This page describes the import panel's flow and options, the
sub-folder naming rules, duplicate detection, the "wipe the card" warnings, and
what an import leaves behind in the database and `.picasa.ini` files. Panel
geometry lives in [`../gui/dialogs.md`](../gui/dialogs.md) and
[`../gui/library-window.md`](../gui/library-window.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141.259 unless stated) / Windows
Sources: [PPY:picasa-importalas.md], [PPY:picasa-menu-parancsok-viselkedes.md] (§41),
         [PPY:picasa-lebego-ertesito.md], [PPY:picasa-indulas.md],
         [PPY:picasa-kereses-modok.md] (§4, §6),
         [WEB] https://support.google.com/picasa/answer/156339?guide=16027,
         [WEB] https://helpmerick.com/import-photos-using-picasa-3-5-video-tip.htm
```

Confidence tags: see [`../00-conventions-and-sources.md`](../00-conventions-and-sources.md).
The sharing/upload block of the import panel belongs to the retired web service
and is out of scope here ([`web-albums.md`](web-albums.md)).

## 1. Summary

* Import is a **left-hand panel** of the library window (resource `acquirepanel`),
  not a separate dialog. It shows thumbnails of the pictures at the source, an
  *Import Tray* of what will be imported, and options for the target. `S[PPY]`
* **Copying, not moving** – unless the user explicitly chooses an *After Copying*
  option that deletes originals from the card. `S`
* The destination is a normal folder on disk; after the copy, the files are
  ordinary library pictures, found through the normal scan path
  ([`library-and-folders.md`](library-and-folders.md)). `I`
* Duplicate detection is content-based (not by file name). `S`

## 2. Entry points

| Entry | Where | Conf |
|---|---|---|
| `File ▸ Import From...` | menu command `ID_FILE_IMPORTPICTURE` ("&Import From...") | S[PPY] |
| **Import** toolbar button | library toolbar (`thumbui/importbutton`; the layout node is `acquirebutton`, macro `m_acquire_enable`, panel root `panelroot/acquiretab`) | S |
| Camera/card inserted | the Still Image start-up switch `/StiDevice` launches Picasa when a camera connects; Picasa then opens the import panel for that device | S for the switch, I for the flow |
| Drag-and-drop / open from shell | handled by shell integration (`P2GetImageCmd`), not by the import panel | ? |

Closing Picasa during an import raises a prompt, see §9.

## 3. The import panel

String keys are `CAcquireUI::*` (51 strings in `acquirepanel_text.tre`). English
strings below are verbatim from the resource unless marked *inferred*.

### 3.1 Controls, top to bottom

| Control | Resource id / text | Behaviour | Conf |
|---|---|---|---|
| Source menu | "Import from:" (`import_from_menu`) | Lists the available sources (§4). | S |
| Thumbnail area | – | Shows the pictures at the source; empty text "No photos available". | S |
| Preview | "Preview" + rotate clockwise / counter-clockwise buttons, previous / next buttons ("View the previous / next Photo") | Browses the import preview only; **writes no data**. | S |
| Star toggle | Add / Remove Star | Marks the picture to be starred on import. | S |
| Exclude / Include toggle | per-picture | Removes a picture from the import without deleting it. | S |
| **Import Tray** | – | The selection that will be imported. | S |
| Target | "Import to:" (`import_folder_menu`) | Folder menu (§5.1), delimiter `/` in the displayed path. | S |
| Sub-folder naming | "Folder title:" (`subfolder`) | See §5.2. | S |
| Duplicates | **Exclude Duplicates** (`excludedupesbutton`), tooltip "Exclude photos that are already imported into Picasa" | Checked by default in the shipped UI. | V[WEB] |
| After copying | "After Copying:" (`delete_label`, `delete_menu`) | What happens to the source files (§6). | S |
| Buttons | **Import All** (`anowbutton`), **Import Selected**, **Cancel** | "Import All" imports everything not excluded; "Import Selected" only the highlighted pictures. | V[WEB] |
| Share block | "Nobody", groups, upload check box, *Options* (`sync_options_button`, tooltip "Online options", `sync_starred` "only starred") | Out of scope. | S |

A user tutorial confirms the default target ("*Import to* will automatically be
My Pictures (Windows XP) or Pictures folder (Vista/7)"), the *Exclude Duplicates*
check box being on by default, and the *Import All* / *Import Selected* buttons.
`[WEB] https://helpmerick.com/import-photos-using-picasa-3-5-video-tip.htm`

### 3.2 Tip line

A line under the target controls changes with the state of the form (4 texts):

| State | Text |
|---|---|
| Nothing chosen | "Enter new folder title or choose existing folder to continue" |
| Ready | "Click Import All or Import Selected" |
| Sub-folder mode *Date Taken* | "Import into separate folders for each date taken" |
| Sub-folder mode *Today* | "Import into folder with today's date" |

`S[PPY:picasa-importalas.md]`

## 4. Sources ("Import from")

| Source kind | Resource key / text | Meaning | Conf |
|---|---|---|---|
| Removable drive | `Removeable` – "Removable drive (%s)" | Memory card or USB stick; `%s` is the drive/label. | S |
| Folder on disk | `folderondisk` – "Folder on disk" | Any folder chosen with the folder chooser; also "files" via a file-open filter (§4.1). | S |
| WIA device | `WiaDev` ("Wia-…") | Camera / scanner through *Windows Image Acquisition*. | S |
| None | `devnone` – "None" | No source selected. | S |

Camera and card detection is performed by Windows (autoplay / WIA / Still Image
events); the sources used here document only the strings and the `/StiDevice`
switch, not the detection logic. `?`

### 4.1 File picker filter

When the user chooses *files* rather than a folder, the file-open dialog filter
uses three resource strings – `CAcquireUI::picsfilter`, `picsmovfilter`,
`allfilesfilter` – with extension groups such as `*.jpg;*.jpe;*.jpeg;`,
`*.bmp;`, `*.psd;`, `*.tif;*.tiff;`, `*.webp;`, `*.gif;`. The full list of
supported types is in [`../overview/supported-file-types.md`](../overview/supported-file-types.md).
`S`

## 5. Target folder

### 5.1 "Import to"

* The menu lists previously used targets, the default location, and **Choose…**
  (`Acquire::ChooseFolder`). `S`
* Registry (`Preferences`): `AcquirePath` = current target, `LastImport%x` =
  indexed list of earlier targets, `acquireUseSubFolder` = remembered
  sub-folder mode. `S`
* The `AcquirePath` target also appears as a branch in the *Simplified Tree
  View* of the folder pane ([`library-and-folders.md`](library-and-folders.md) §10).

### 5.2 "Folder title" – the three naming modes

The *Folder title* control is a combo box whose menu (`subfolder_menu`) chooses
how the import sub-folder under the target is named:

| Mode | Menu text (key) | Resulting folder | Conf |
|---|---|---|---|
| Typed | "Enter Folder Title" (`iCAcquireUI::SubFolder`) | One folder with the text typed by the user (e.g. `2008-06-14 Camping`). | S |
| By date taken | "Date Taken (YYYY-MM-DD)" (`AutoDate`) | **Separate folders per date**; each picture goes to the folder of the day it was taken. | S |
| Today | "%s (Today)" (`TodayDate`) | One folder named with today's date, e.g. `2008-06-14`. | S |

The date pattern is fixed `YYYY-MM-DD`; there is no user-editable pattern in the
sources. `S` Picking an *existing* folder from the target list imports into it.
`S`

```text
Import to:     C:\Users\anna\Pictures
Folder title:  Date Taken (YYYY-MM-DD)

result:   Pictures\2008-06-14\IMG_0001.JPG
          Pictures\2008-06-15\IMG_0042.JPG   (one folder per shooting day)
```

*Which timestamp* is "date taken" (EXIF `DateTimeOriginal` or file time) is not
stated in the sources used. `?`

### 5.3 File names

The sources describe no renaming option in the import panel (no "rename files
with prefix" in 3.x). Files keep their source names; collisions are handled by
the copy routine (behaviour not documented). `?`

## 6. "After Copying" and wiping the card

The `delete_menu` controls what happens to the originals on the card after a
successful copy. The English item labels are **not** confirmed from the original
resources; a third-party replica uses "Leave card alone" / "Delete only copied
photos" / "Delete everything on card", which is consistent with the warning
texts below. `I`

Two groups of warnings exist.

**Severe warning** (when "delete everything on the card" is selected). Built from
several resource strings:

| Key | Text (English partly *inferred* from the Hungarian) |
|---|---|
| `WipeCardIntro` | "WARNING … ALL FILES" |
| `WipeCardDupesNotDone` | "%d files will be erased after import." |
| `WipeCardScanNotDone` | "An unknown number of files will be erased…" (when duplicate scan has not finished) |
| `WipeCardFinalWarning` | "THIS CANNOT BE UNDONE" |
| `WipeCard1OtherFile` / `WipeCardOtherFiles` | lines about files Picasa does not recognise as pictures |
| `WipeCardSingleExlcuded` | (sic – the key is misspelled in the binary) |

**Milder confirmation** (when only imported files are removed):

* Title "Confirm Remove" (`confirmRemove::title`).
* "Are you sure you want to remove the imported files from your card? This cannot be undone." (`WipeCardWillBeImported`).
* Buttons **Remove Imported Files** (`confirmRemoveCopied`) / **Remove All Files** (`confirmRemoveAll`).
* A "Don't show this warning in the future." check box (`dontwarn`).

`S[PPY:picasa-importalas.md]`

## 7. Duplicate detection

* Switch: **Exclude Duplicates** in the panel; a global option **Detect duplicates
  while importing** exists in `Tools ▸ Options ▸ General`. `V[WEB]`
  `[WEB] https://support.google.com/picasa/answer/156339?guide=16027`
* Algorithm: a background queue (`AcquireDupeCheckThread`, with
  `iCAcquireDupeChecker` / `iCAcquireDupeCheckJob`) computes the file's
  **`originfast`** value – a content MD5, see
  [`../storage/picasa-ini.md`](../storage/picasa-ini.md) – and compares the 64-bit
  value with the list of existing pictures. It is **not** the backup hash and
  **not** the file name. `S[PPY]`
* In the thumbnail area a duplicate is marked with a **red X** (documented by the
  official help). `V[WEB]`
* Messages: "… will not be imported because it is a duplicate already in Picasa."
  (single and multiple variants). `S`
* While the duplicate scan is still running and the card would be wiped, the
  severe warning uses `WipeCardDupesNotDone` / `WipeCardScanNotDone` (§6).

## 8. Progress, completion, errors

| State | Resource key / text | Conf |
|---|---|---|
| Reading source | `loading1` – "%d file(s) loading" | S |
| Copying | `copying` – "Copying (%1$d/%2$d) files" (the Hungarian translation swaps the two parameters; always use positional substitution) | S |
| Finishing | `finishing`, `cleanup` | S |
| Done | `AcquiredFiles`; notifier `donenotifer` ("Import completed" – key misspelled in the binary) | S |
| Error notifier | `errornotifer` | S |
| No connection | `eNoConnection` | S |
| Device busy | `eAuthenticationErr` | S |
| File error | `eFileErr` – "Either the source is unavailable or the destination is full or read only." and "A file error has occurred while importing files. Cancelling Import." | S |
| All files failed | `eAllErr` (text unknown) | ? |

On completion the **Picasa Notifier** popup can announce the result (see
[`library-and-folders.md`](library-and-folders.md) §6). Import tool: a *Share*
upload may follow if requested; out of scope.

## 9. Closing Picasa during an import

`IDS_WARNCLOSEACQUIRE`: **"Import pictures before closing Picasa?"** with buttons
**Import Pictures** / **Exit**. The English wording is not verified (Hungarian:
"A Picasa bezárása előtt importálja a képeket?"). See
[`startup-and-shutdown.md`](startup-and-shutdown.md) §5. `S`, wording I

## 10. What an import writes

The sources do not trace the import's writes in detail; the following is what is
known or follows from the architecture.

| Item | Behaviour | Conf |
|---|---|---|
| Files | Copied to `<target>\<folder title>\…`. Originals on the card are untouched unless *After Copying* deletes them. | S |
| Folder in library | The destination is added through the normal scan path and shown under *Folders on Disk*; a new folder gets a row in the folder list and a `[Picasa]` section in its `.picasa.ini` when anything is written there. | I |
| Stars set in the panel | Applied to the imported pictures (`star=yes` in the ini, see [`tags-captions-and-stars.md`](tags-captions-and-stars.md)). | I |
| Rotation set in the panel | Applied as a non-destructive `rotate` filter or EXIF orientation; which one is not documented. | ? |
| `Preferences\AcquirePath`, `LastImport%x` | Updated; used for the next import. | S |
| Videos | Included when the picker filter is *pictures and videos* (`picsmovfilter`); they follow the movie handling of the library. | S |

## Open questions

1. Device detection: autoplay registration, WIA events, which drive letters are
   treated as cameras vs removable drives. `?`
2. Exact English labels of the *After Copying* menu items and the verbatim
   English text of `WipeCard*` / `IDS_WARNCLOSEACQUIRE`. `?`
3. "Date taken" source for the `AutoDate` mode; behaviour when EXIF is missing. `?`
4. Handling of file-name collisions at the target. `?`
5. Whether the star and rotation set in the panel are written to the ini, to the
   database only, or applied by re-scan. `?`
6. Interaction with the global *Detect duplicates while importing* option when
   the panel check box is off. `?`
