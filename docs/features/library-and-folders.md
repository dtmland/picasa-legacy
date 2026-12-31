# Library and folders: the Folder Manager and the scanning model

How Picasa decides *which folders belong to the library*, what it does with them
(scan once, watch continuously, ignore, hide), where those decisions are stored,
and how the folder list in the library window is organised. GUI geometry of the
dialogs is owned by [`../gui/dialogs.md`](../gui/dialogs.md); the folder pane of
the main window by [`../gui/library-window.md`](../gui/library-window.md). This page
covers behaviour and persisted state only.

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141.259 unless stated) / Windows
Sources: [PPY:picasa-mappakezelo.md], [PPY:picasa-mappanezet.md],
         [PPY:picasa-gyari-projekt-mappak.md], [PPY:picasa-hasab-csoportfejlecek-7351.md],
         [PPY:picasa-elso-inditas.md], [PPY:picasa-lebego-ertesito.md],
         [PPY:picasa-ini-format.md], [PPY:pmp-database.md], [PPY:feature-map.md],
         [WEB] https://gilsmethod.com/how-to-control-which-folders-picasa-scans-automatically,
         [WEB] https://saseniorpcgeeks.blogspot.com/2013/04/which-folders-andor-sub-folders-will.html,
         [OVW]
```

Confidence tags (`V`, `S`, `I`, `?`) are explained in
[`../00-conventions-and-sources.md`](../00-conventions-and-sources.md). Unless a
row says otherwise, "binary" evidence below means static analysis of
`Picasa3.exe` 3.9.141.259 as reported by `[PPY]`.

## 1. The model in one page

* The **library** is not a folder. It is the set of *known folders* held in the
  database (`db3`) plus three small text files that record the user's intent
  (§4). Picasa never moves or copies the pictures; the first-run panel says so
  explicitly ("Searching for pictures never moves or copies files to new
  locations …"). `V[PPY:picasa-elso-inditas.md]`
* Every folder is in exactly one of three **scan states**, chosen in the
  **Folder Manager**: *Scan Always*, *Scan Once* (default), *Remove from
  Picasa*. A fourth, independent switch controls **face detection** for the
  folder. `V[PPY:picasa-mappakezelo.md,WEB]`
* State is **inherited** from the nearest ancestor that has an explicit entry;
  a child can override its parent. `S[PPY:picasa-mappakezelo.md]`
* A *Scan Always* folder is also **watched**: new, changed or deleted files are
  noticed while Picasa runs (§6).
* The state of a folder that the user can *see* (name, date, hidden/visible,
  category) lives in the `[Picasa]` section of that folder's `.picasa.ini`
  and therefore survives a database rebuild (§9).
* Folder rows are grouped into **categories** (Folders on Disk, Other Stuff,
  Hidden Folders …) in the folder list (§8).

## 2. Entry points

| Command | Where | Notes | Conf |
|---|---|---|---|
| `File ▸ Add Folder to Picasa…` | File menu | Opens the Folder Manager in the *add* flow. | S[PPY] |
| `Tools ▸ Folder Manager…` | Tools menu | `ID_TOOLS_INCLUDEEXCLUDEFOLDERS`, command `0x9caa`. The same command is bound to two menu entries. | S[PPY] |
| `Remove from Picasa…` | Folder context menu / Folder menu (`Folder::ID_MANAGE_ALBUM`) | A confirmation dialog for one folder, not the full Folder Manager (§9.1). | S[PPY] |
| `Hide Folder` / `Unhide Folder` | Folder context menu | §9.3. | S[PPY] |

The **first run does not open** the Folder Manager; it shows a smaller
"initial scan" panel instead (see [`startup-and-shutdown.md`](startup-and-shutdown.md)
§3). The Folder Manager is then reachable from the Tools menu, as the first-run
footer text tells the user ("…by using the Folder Manager tool (available from
the Tools menu)"). `V[PPY:picasa-elso-inditas.md]`

## 3. The Folder Manager dialog

Dialog title: **Folder Manager**. Modal; OK / Cancel / Help. Changes are applied
**only on OK**; `Esc` is Cancel. Clicking the *label* of a radio button selects the
radio. Help opens
`http://picasa.google.com/support/bin/answer.py?answer=11511&hl=<lang>`
(the Help page itself is gone). `S[PPY:picasa-mappakezelo.md]`

### 3.1 Layout (behavioural summary)

```text
+--------------------------------------------------------------+
| Folder List            | For each folder, you can choose     |
|  [Desktop]             | whether or not to have Picasa find  |
|  [My Pictures]         | pictures inside it.  You can also   |
|  [My Documents]        | pick folders to watch for new       |
|  [C:\]  ...            | pictures.                           |
|    (tree, lazy)        |                                     |
|                        | For the current folder:             |
|                        |  (o) Scan Once                      |
|                        |  ( ) Remove from Picasa             |
|                        |  ( ) Scan Always                    |
|                        |  ---------------------------------  |
|                        |  Face Detection On / Face Detection Off
|                        | Watched Folders:  [ list ]          |
|                        |                      OK  Cancel  Help
+--------------------------------------------------------------+
```

The three radios appear in the fixed order **Scan Once, Remove from Picasa, Scan
Always** (not in order of "strength"). Base size 550×450 px, buttons 98×28 px,
tree row height 22 px (observed/binary; the pixel table belongs to
[`../gui/dialogs.md`](../gui/dialogs.md)). `S[PPY:picasa-mappakezelo.md]`

### 3.2 The folder tree

| Aspect | Behaviour | Conf |
|---|---|---|
| Roots | `Desktop`, `My Pictures`, `My Documents`, then the drives `C:` … `Z:`. `A:` and `B:` are skipped. | S |
| Drive filter | Fixed (type 3) and removable (type 2) drives get a file-system check that admits **FAT, FAT32, NTFS only** (so exFAT volumes are not offered). Remote (type 4) drives are listed **without** a file-system check. CD-ROM drives are not asked for. | S |
| Children | Loaded lazily on first expand, by a background thread. | S |
| Hidden/system folders | The tree does **not** filter by the Windows hidden/system attribute. | S |
| Row contents | Expander, state icon, optional face badge, folder icon, name. | S |
| State icons | green check = *Scan Once*; red X = *Remove from Picasa*; blue circular arrow = *Scan Always*. | S |
| Inheritance | The effective state shown for a folder with no entry of its own is the nearest ancestor's. A child may override. | S |
| Face exclusion | Inherited as well. If an ancestor is excluded, the child's face toggle is greyed out. | S |

### 3.3 The "Watched Folders" list

* Shows only **explicit** *Scan Always* entries, **unsorted**, in the order they
  were loaded from `watchedfolders.txt`. `S`
* Display text is relative under the known roots with a trailing backslash
  (for example `Pictures\Holiday\`), otherwise the absolute path. `S`
* Clicking a row jumps to that folder in the tree. Tree selection and list
  selection are mutually exclusive. `S`
* Choosing *Scan Always* adds the entry to the list immediately; choosing
  *Remove from Picasa* removes it immediately (still undone by Cancel). `S`

### 3.4 Warnings and confirmations

| When | Text | Buttons | Effect | Conf |
|---|---|---|---|---|
| *Scan Always* on a **whole drive root** | "Watching an entire drive may slow your system. It would be better to choose several subfolders. Are you sure you want to do this?" (English wording inferred from the Hungarian string) | Yes / No | **No** sets the folder to *Remove from Picasa* unconditionally – not to its previous state. | S, wording I |
| OK, when face data would be deleted for newly excluded folders | "Are you sure you want to remove all faces and name tags from excluded folders?" (`CFolderMgrDialog::confirmfrexclude`) | Yes / No | Yes proceeds with deletion of face data. | S |

`IDS_HOTFOLDER_CONFIRM` and `IDS_SETTING_UP_WATCHED` exist as resource strings
but are **dead** in 3.9.141 (never shown). `S[PPY]`

### 3.5 The fourth control: face detection per folder

Below a separator the dialog shows one toggle labelled **Face Detection On** /
**Face Detection Off**. It is *independent* of the three scan radios: any scan
state can be combined with either face state. `S[PPY:picasa-mappakezelo.md]`

* Folders with face detection off are recorded in `frexcludefolders.txt`
  (the "FR" in the name is *face recognition*; §4).
* Exclusion also covers sub-folders.
* Excluding a folder that already has faces triggers the confirmation in §3.4;
  the faces and name tags in it are deleted. The toggle also rewrites the
  per-photo "face rectangle processed" state (column `imagedata_facerect`, where
  `1` = processed/no face rectangle, which protects the photo from being
  re-detected). The exact column mapping has not been measured. `S` / mapping `?`
  See [`faces-and-people.md`](faces-and-people.md).

## 4. Files that store the folder decisions

| File | Location | Content | Conf |
|---|---|---|---|
| `watchedfolders.txt` | `Picasa2Albums\` (profile; see [`../storage/profile-directory.md`](../storage/profile-directory.md)) | The *Scan Always* folders. | S |
| `frexcludefolders.txt` | `Picasa2Albums\` | Folders (and their sub-folders) excluded from face detection. | S |
| `scanlist.txt` | `Picasa2\db3\` | Scan roots (`+`/`-` prefixed) and known folders (§4.3). | S, polarity ? |
| `repository.dat` | `Picasa2\db3\` | Set of known folders plus a few settings (§4.4). | S |

Upstream documents spell the first two names `WatchedFolders.txt` and
`FRExcludeFolders.txt`; the observed profiles carry them in lower case. Windows
is case-insensitive, so treat both spellings as equal. `V[PPY]`

### 4.1 `watchedfolders.txt`

* One absolute path per line, **with a trailing backslash**, `%s\n` per entry.
* The whole file is rewritten (`fopen "w"`) whenever the list changes. `S`
* The *Simplified Tree View* (§10) uses it as its list of branches; entries
  shorter than 3 characters are ignored there. `S`

```text
C:\Users\anna\Pictures\Holiday\
D:\Photos\Family\
\\nas\media\Pictures\
```

(Anonymised example. UNC paths are valid.)

### 4.2 `frexcludefolders.txt`

Plain lines, one folder path each (same path style as above). An earlier
description suggested a signed `+`/`-` format; the real samples examined show
**plain lines only**. `S`, signed format `?`

### 4.3 `scanlist.txt`

Lives in `db3`, written by Picasa itself – **not** by the Folder Manager's OK
button (the OK handler was traced and does not write it); it is written by
start-up code and by the initial-scan code path (§5.1). Observed forms:

| Sample | Meaning | Conf |
|---|---|---|
| `+C:\` | Include root: this drive is to be scanned (the first-run choice *Search my whole computer for pictures* writes one `+` line per fixed/remote NTFS/FAT drive). | S |
| `-G:\` | Exclude root. | S |
| lines without a prefix | Known folders found by earlier scans (a real 372-line file had 368 unprefixed lines and 4 `+` drive roots). | S |

A 24-byte sample consisted of `-G:\`, `-X:\`, `-P:\`, `+C:\` and supports
"`+` = include, `-` = exclude". Which Folder Manager radio produces which
`scanlist.txt` entry has **not** been established. `S`, mapping `?`

### 4.4 `repository.dat`

Binary: magic `0x3FCCCCCD` (the float 1.6), a count, then NUL-terminated
key/value string pairs. Most pairs are *folder path → "1"*; a few are settings
(for example `rawversion` → `1.1`). It is the persistent "known folders" set the
loader reads at start-up. `S[PPY:pmp-database.md]`

### 4.5 Where "Remove from Picasa" is recorded

Removing a folder removes it from the watched/FR lists and marks the folder row
with the token **`]album:removed`** (a tombstone in `albumdata_token.pmp`). The
images are **not** deleted from the database, and the tombstone is what stops the
scanner re-adding the folder on the next scan. `S[PPY:picasa-mappakezelo.md]`
Real token types seen in `albumdata_token.pmp`: `]album:<32hex>`,
`]history:email`, `]history:upload`, `]screensaver`, `]search`, `]star`,
`]updated`, `]unknownface`, `]album:removed`, `]hidden`.
See [`albums-and-collections.md`](albums-and-collections.md) §3.

## 5. What each state does

| State | Initial scan of the folder | New files appear automatically? | Stored in | Conf |
|---|---|---|---|---|
| **Scan Always** | Yes, with sub-folders | **Yes** – the folder is watched while Picasa runs, and re-scanned at start-up | `watchedfolders.txt` | V |
| **Scan Once** (default) | Yes, once | **No** – new photos are not detected | known-folder set (`repository.dat` / `scanlist.txt`) | V[WEB], mapping I |
| **Remove from Picasa** | No; existing rows removed from the view | n/a | `]album:removed` tombstone; no longer in the watched list | V[WEB], S[PPY] |

The wording used by the user-facing descriptions on third-party sites
(corroboration) is: *Scan Always* "automatically adds new photos … actively
scans this folder for changes"; *Scan Once* "accesses all compatible image types
only once. It doesn't detect new photos added"; *Remove from Picasa* "doesn't
look in folders that are marked with this status".
`[WEB] https://saseniorpcgeeks.blogspot.com/2013/04/which-folders-andor-sub-folders-will.html`

### 5.1 First scan

1. First run: the *initial scan* panel offers **Only search My Documents, My
   Pictures, and the Desktop** or **Search my whole computer for pictures**
   (details in [`startup-and-shutdown.md`](startup-and-shutdown.md) §3).
2. A scan-list builder turns the choice into a list of roots:
   *limited* → the three system folders (My Pictures, My Documents, Desktop),
   sorted case-insensitively; *whole computer* → every fixed and remote drive
   root whose file system is FAT/FAT32/NTFS, saved as `+C:\`-style lines to
   `scanlist.txt`. `S[PPY:picasa-elso-inditas.md]`
3. The scanner walks the roots recursively, applies the filters of §5.2, and
   feeds new images to the database. While loading, the progress string is
   "Acquiring %d of %d files". `S`
4. `Preferences\skipinitialscan` skips the dialog and is equivalent to the
   *limited* choice. `S`

### 5.2 What the scanner skips

| Rule | Detail | Conf |
|---|---|---|
| Built-in folder names | `thumbs`, `RECYCLER`, `Originals`, `.picasaoriginals`, `.Picasa3Temp` are never scanned. | S |
| `runtime\filters.txt` | Six sections: `DirectoryFilters`, `DirectoryIncludes`, `FileFilters`, `FileIncludes`, `BundleFilters-BlackList`, `BundleFilters-WhiteList`. The shipped `DirectoryFilters` are `windows`, `winnt`, `temp`, `Program Files`, `Originals`. | S |
| Matching | Name rules are full-name, case-insensitive equality; path rules are case-insensitive prefixes. `DirectoryIncludes` override the excludes. | S |
| Registry-derived exclusions | Internet cache (`IECache`), `ProgramFiles`, `LocalSettings`, `AppData`. | S |
| Windows hidden/system attribute | **No check found** – hidden or system *folders* are scanned if the rules above do not exclude them. | S |
| File types | Governed by the supported-types lists; see [`../overview/supported-file-types.md`](../overview/supported-file-types.md) and [`../storage/filters-reference.md`](../storage/filters-reference.md). | – |

The scanner classes are `ytDirScanner`, `ytDirScannerWindows` and
`ytDirScannerChangeList`. Debug aids: `Preferences\WriteDirscannerCSV` writes
`dirscanner-start.csv`, `-up.csv` and `-shutdown.csv`; `badfiles.txt` lists
unreadable files/folders; `Preferences\DirscanRegression=1` dumps the CSV and
exits. `S[PPY]`

Entry kinds recorded in `thumbindex.db` for scanner bookkeeping: `1` =
directory, `4` = bad file, `5` = bad directory, `25` = structural, `1001` = face
template (see [`../storage/thumbindex-db.md`](../storage/thumbindex-db.md)). `S`

### 5.3 Removable, network and offline folders

| Situation | Behaviour | Conf |
|---|---|---|
| Removable drive in the tree | Offered if FAT/FAT32/NTFS. | S |
| Network (type 4) drive | Offered without a file-system check; UNC paths are accepted in the lists. | S |
| Folder missing at start-up | The row stays in the library; behaviour of thumbnails/offline marker is not documented in the sources used. | ? |
| Disconnected network location while watching | Not documented. | ? |

## 6. Watching for changes

`[PPY]`'s binary analysis shows the watcher is built on the classic Win32
**change-notification handles**, not on `ReadDirectoryChangesW`:

| Fact | Value | Conf |
|---|---|---|
| API | `FindFirstChangeNotificationW` (call site `0x007062b9`), re-armed with `FindNextChangeNotification`; waited on through a `WaitForMultipleObjects` wrapper with a timeout branch. | S |
| Filter | `0x17` = `FILE_NOTIFY_CHANGE_FILE_NAME` + `_DIR_NAME` + `_ATTRIBUTES` + `_LAST_WRITE` (no `_SIZE`). | S |
| Scope | `bWatchSubtree = TRUE` (recursive). | S |
| Not used | `ReadDirectoryChangesW`, `SHChangeNotifyRegister` are not imported. This contradicts the seed note in [`../../overview.md`](../../overview.md). | S |
| Event-driven? | One document describes an event loop "not periodic polling"; another says a polling/diff scan also exists. The poll interval is **unknown**. | ? |
| Preference | `Preferences\DSChangeDetect` exists (value meaning not documented). | S |

Consequences users see:

* New images in a watched folder are picked up while Picasa is running; the
  floating **Picasa Notifier** popup then announces `"%1$d %2$s received"`
  (*picture* / *pictures*). `S[PPY:picasa-lebego-ertesito.md]`
* The `.picasa.ini` of a folder is re-read according to the ini file's **own
  write time** (column `albumdata_inisync`, 99.5 % match on a real database).
  The ini → record reader is called from edit/save paths, not directly by the
  watcher. `S`
* A running Picasa does **not** notice an external change of a `.picasa.ini`
  until the photo is processed again; touching the *image file's* modification
  time makes Picasa update immediately. `S` (measured by the `[PPY]` author)
* There is **no resident background scanner** once Picasa is closed – closing the
  main window terminates the worker threads
  ([`startup-and-shutdown.md`](startup-and-shutdown.md) §5). A *Scan Always*
  folder is therefore re-examined at the next start, not while Picasa is not
  running. `S`

## 7. Rescans

| Trigger | What happens | Conf |
|---|---|---|
| Start-up | Known folders are re-checked; *Scan Always* folders are walked again. | S |
| Watcher event | The changed folder/file is processed (§6). | S |
| Tools ▸ Folder Manager changes | New *Scan Always*/*Scan Once* folders are scanned after OK; *Remove* hides them. | S |
| Re-processing of a photo | Because the `.picasa.ini` is stored beside the images, a rescan re-reads ini data via the sync (§9.2). | S |

## 8. How the folder list is organised

### 8.1 Categories

Every folder row carries a **category** (`[Picasa] P2category=` in the folder's
`.picasa.ini`; `catdata` rows in the database). The built-in category names, in
the database's built-in order:

| # | `catdata_name` | UI group | Notes | Conf |
|---|---|---|---|---|
| 0 | `Labels` | — | Internal. | S |
| 1 | `Projects (internal)` | — | Output folders of Collage, Movie, screen capture etc. (§11). | S |
| 2 | `Folders on Disk` | Folders on Disk | Default for scanned folders. | S |
| 3 | `Web Albums` | Web Albums | Out of scope; the service is gone. | S |
| 4 | `Web Drive` | — | | S |
| 5 | `Exported Pictures` | Exported Pictures | | S |
| 6 | `Other Stuff` | Other Stuff | `IDS_DEFAULTCAT`; used when a folder has no category. | S |
| 7 | **`Hidden Folders`** | Hidden Folders | Password-protectable (§9.3). | S |
| 8 | `People` | People | Face albums. | S |
| 9+ | user collections | — | | S |

A real database sample had 20 `catdata` rows (`catdata_state.pmp` 20 rows,
`catdata_catpri.pmp` 18 rows; `albumdata_category.pmp` stores `2` for folders).
Additional categories seen: `Downloaded Albums~<otheruserid>`, and – only when
the matching preference is on – iPhoto Library / Apple Photos Library
(`iPhotoSupportEnabled`, `ApplePhotosSupportEnabled`). `S[PPY]`
Full discussion of `catdata`: [`albums-and-collections.md`](albums-and-collections.md).

### 8.2 Sort mode and group headers

The folder list is sorted by one of five modes selected in the folder list's sort
menu (the `Sort::` submenu, commands `ID_NAMESORT` `0x9cd3`, `ID_DATESORT`
`0x9cd4`, `ID_SIZESORT` `0x9cd5`, `ID_REVERSESORT` `0xa0d0`; holding `Shift`
reverses). Each category restarts the numbering, and **there is no header above the
first row of a category**. `S[PPY:picasa-hasab-csoportfejlecek-7351.md]`

| Mode (`datesort`) | Sorted by | Group header | Conf |
|---|---|---|---|
| 0 | folder date | the **year** as `"%ld"`, inserted when the year changes | S |
| 1 | last changed | `Updated <Month Year>` (resource key `CAlbumBuilder::updated`, default "Updated "); only when the year is > 1900; folders in the same month share one group | S |
| 2 | name | none | S |
| 5 | size | none | S |
| 3 | (path-based) | a path-based branch; behaviour not documented | ? |

Header text for mode 1 is formatted from the folder's change date through the
locale: when the system short-date order is *month first* (`LOCALE_ILDATE ==
'0'`) the fallback template `%1$s %2$d` with English month names is used;
otherwise the system "year + month" date format. The *last-changed* date is the
maximum of a thumbindex record's FILETIME pair converted to an OLE date; whether
that is the photo date or the file time was not settled. `S`, field `?`

### 8.3 Bold names

`albumdata_unread.pmp` is almost certainly the "unread/new" state that makes a
folder name **bold** in the list. `I` (column identified, UI effect inferred).

## 9. Folder properties and operations

### 9.1 Properties kept in the folder's `.picasa.ini`

The `[Picasa]` section describes the folder itself (full key list in
[`../storage/picasa-ini.md`](../storage/picasa-ini.md)):

```ini
[encoding]
utf8=1

[Picasa]
name=Holiday 2008
category=Folders on Disk
P2category=Folders on Disk
date=39814.500000
description=Two weeks in the mountains
contactsversion=...
frversion=...
```

| Key | Meaning | Conf |
|---|---|---|
| `name` | Display name (can differ from the directory name – this is the *rename* property). | S |
| `category`, `P2category` | Category (§8.1). Empty `P2category` falls back to the legacy `category`. | S |
| `date` | Folder date as an **OLE float** (days since 1899-12-30, written `date=%f`). ISO 8601 appears only in `[.album:…]` sections. The date is **stored, not computed**; the *autodate* command uses the earliest item. | S |
| `<user>_lh` | Per-user "last handled" marker. | S |
| `*version` keys | `contactsversion`, `frversion`, `gpsversion`, `colorspaceversion`, `rawversion`: processing-version stamps used to decide re-processing. | S |
| `[encoding] utf8=1` | First section when the file is UTF-8. | S |

The legacy Lifescape-era file (2002) used `[LifeScape]` with `name`,
`description`, `date`, `category=Other Pictures`. `S`
`location` and `description` for folders follow the same mechanism as for
albums ([`albums-and-collections.md`](albums-and-collections.md) §2.3);
whether the Folder Properties dialog writes a `location` key for *folders* is
not covered by the sources used. `?`

### 9.2 Rename, date, description

The *Folder Properties* dialog edits the keys above. Renaming a folder in Picasa
changes `name=` – it does **not** rename the directory on disk. The `date` field
is persisted in `albumdata_date.pmp` (OLE double) and in the ini. `I` for the
rename wording (derived from key semantics), `S` for storage.

### 9.3 Hide / Unhide and passwords

| Item | Behaviour | Conf |
|---|---|---|
| Hide Folder | Command `0x9c72`. Writes `[Picasa] P2category=Hidden Folders` into the folder's `.picasa.ini`. | S |
| Unhide Folder | Command `0x9cd0`. **Always** writes `P2category=Folders on Disk` (the previous category is not remembered). | S |
| Persistence | The ini is master, so hidden state survives a database rebuild. | S |
| Offer after Hide | Dialog with **Add Password** / **Don't Add Password**; suppressed by `Preferences\DoNotConfirmHiddenPwd`. Unhide does not prompt. | S |
| Per-collection menu | `Add/Change a password…` (`Collection::ID_COL_PASSWORD`). | S |
| Prompts | "Please enter a password to use for this collection" → "Please verify your password" → on mismatch "The passwords did not match."; opening: "Please enter a password to open this collection" (title "Password Entry"). A wrong password re-prompts. An empty new password clears it. | S |
| Warning | "The »Hidden Folders« collection is not currently password protected." | S |
| Storage of the password | The **unsalted MD5** of the password as 32 lowercase hex characters, in the `info` column of the Hidden Folders `catdata` row. **Not** in the ini; lost when `db3` is deleted. | S |
| Protection level | Files stay on disk, unencrypted; hiding is a display-level feature. | S |
| "Don't ask again" | A checkbox (`IDS_CLOSE_LAST_CHECK`) shared by four dialogs including the Hidden Folders password offer. | S |

The per-**photo** `hidden=yes` ini key is a different mechanism (a single image
is hidden), see [`tags-captions-and-stars.md`](tags-captions-and-stars.md).

### 9.4 Remove from Picasa (folder-level)

Folder context menu ▸ **Remove from Picasa…** (`Folder::ID_MANAGE_ALBUM`):

* Confirm dialog, title "Confirm": **"Do you want to remove the folder "%s" and
  its subfolders?"**; buttons **Remove Folder** / Cancel.
* The `\Originals` and `\Modified` sub-folders are removed together with it.
* Effect: watched and FR lists rewritten, folder gets the `]album:removed`
  tombstone (§4.5). Files on disk and database image rows are untouched. `S`

### 9.5 Move, delete, "Delete from Disk"

The sources used for this page do not describe moving a folder in Picasa or the
folder-level **Delete from Disk** confirmations. Picasa shows these commands in
the Folder menu; their exact dialogs, undo behaviour and effect on the
`.picasaoriginals` backups are **open** (see *Open questions*). `?`

## 10. The folder view (`mappanézet`)

`View ▸ Folder View` offers two mutually exclusive modes and one independent
toggle `[PPY:picasa-mappanezet.md]`:

| Menu item | Meaning | Conf |
|---|---|---|
| `&Flat Folder View` | All folders as one flat list (default view, pane header "Default View"). | S |
| `&Tree View` | Folders in a tree rooted in a chosen root; pane header "My Computer" (all/watched) or the folder name. | S |
| `&Simplified Tree View` | Independent toggle (`Preferences\SimplifiedHierarchy`): swaps the `all` root for `watched`. Branches are the `watchedfolders.txt` entries, five system folders, and the `AcquirePath` target. | S |

This is a *view mode*, not a sort order. Root tokens: `flat`, `all`, `watched`,
`mypics`, `mydocs`, `desktop` (and `myvids`, `mymusic`, which are not in the
menu). `LastViewRoot` and `LastViewRoot2` are written on exit and restored at the
next start (`Preferences`). The folder-pane context menu (`thumbui/folderviewpopup`)
adds *My Computer*, *My Pictures*, *My Documents*, *Desktop*, *Simplified Tree
View* and *Show Thumbnails in Library* (`ShowAlbumThumbnails2`). Toolbar
buttons: `flatview`, `folderview`, `folderviewpopup`. `S`

## 11. Factory "project" folders

Picasa creates output folders under the user's Pictures area (`Picasa\<name>`);
the *name is localised* (resource key in parentheses). `S[PPY:picasa-gyari-projekt-mappak.md]`

| English name | Resource key | Written by |
|---|---|---|
| `Collages` | `CCollageManager::CollagesFolder` | Collage |
| `Movies` | `CMakeMoviePanel::SlideshowFolder` | Movie |
| `Screen Captures` | `Scrapture::capturepath` | Screen capture |
| `Captured Videos` | `CCaptureFrame::CaptureFolder` | Video capture |
| `Exported Pictures` | `IDS_EXPORTED_CATEGORY` | Export |
| `Other Stuff` | `IDS_DEFAULTCAT` | (default category, not a disk folder) |

New output folders get `P2category=Projects (internal)` **at creation only**;
existing folders are not re-marked. Their rows therefore do not show in the
normal *Folders on Disk* group. See [`collage.md`](collage.md),
[`movie.md`](movie.md), [`export-and-sharing.md`](export-and-sharing.md).

## 12. Rebuilding after database loss

If `db3` is deleted or replaced, the following survive on disk and are used to
reconstruct the library, in this order of importance: `[Picasa]` and per-image
sections of every `.picasa.ini` (names, dates, categories, stars, captions,
keywords, album membership, hidden state), `watchedfolders.txt` and
`frexcludefolders.txt` (in `Picasa2Albums`), and the pictures themselves. What is
**lost**: the Hidden Folders password (§9.3), the `]album:removed` tombstones
(so removed folders can reappear on the next scan), manual image order inside
albums and folders ([`albums-and-collections.md`](albums-and-collections.md) §4),
thumbnails and face-detection results not yet written to the ini or
`contacts.xml`. `I` – this follows from where each item is stored; it has not
been tested end-to-end.

The scan roots come from `scanlist.txt` (also in `db3`, so lost with it); the
first-run panel is therefore shown again unless `skipinitialscan` is set.
`I`

## Open questions

1. **`scanlist.txt` polarity and mapping.** Which Folder Manager radio produces a
   `+` or `-` line, or an unprefixed one; whether *Scan Once* has any persistent
   representation other than membership in `repository.dat`. `?`
2. **`frexcludefolders.txt`** – plain lines vs signed lines; sub-folder
   exceptions (a re-included child inside an excluded parent). `?`
3. Watcher poll interval, debounce/delay after a change notification, and the
   meaning of `DSChangeDetect`. `?`
4. Behaviour for offline/removed drives and disconnected UNC locations (rows,
   thumbnails, re-attach). `?`
5. Folder-level *Move*, *Delete from Disk* dialogs and their effect on
   `.picasaoriginals`; whether Folder Properties writes `location` to the
   folder's `[Picasa]` section. `?`
6. Hidden-folder password: non-ASCII encoding before MD5, recovery of a forgotten
   password, default of `DoNotConfirmHiddenPwd`. `?`
7. Exact "last changed" source (photo date vs file time) and the path-based
   sort mode 3. `?`
8. When thumbnails and the folder row first appear during a large initial scan
   (ordering of rows vs thumbnails). `?`
9. A registry key `Preferences\HotFolders` mentioned in some notes conflicts with
   the file-based `watchedfolders.txt`; no evidence it is used by 3.9.141. `?`
