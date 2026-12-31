# Profile directory and program data on disk

Everything Picasa 3.x keeps **outside the photo folders and outside the
registry**: where the per-user data folder is on Windows, Mac and Linux/Wine,
the folder tree, an inventory of every auxiliary file with its format, purpose,
writer and "what happens if I delete it", and how Picasa migrates or recovers
its data. The formats of the big files are specified elsewhere and only
summarised here: PMP columns ([`pmp-format.md`](pmp-format.md),
[`pmp-tables.md`](pmp-tables.md)), `thumbindex.db`
([`thumbindex-db.md`](thumbindex-db.md)), thumbnail caches
([`thumbnail-cache.md`](thumbnail-cache.md)), `.picasa.ini`
([`picasa-ini.md`](picasa-ini.md)), `contacts.xml`
([`contacts-xml.md`](contacts-xml.md)).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [SBK], [PDR], [P3M], [XKI], [PPY:pmp-database.md], [PPY:picasa-indulas.md],
         [PPY:picasa-elso-inditas.md], [PPY:picasa-mappakezelo.md], [PPY:picasa-program-resources.md],
         [PPY:picasa-linux-mod.md], [PPY:picasa-email-kuldes.md], [PPY:picasa-menu-parancsok-viselkedes.md],
         [PPY:biztonsagi-mentes.md], [PPY:picasa-fen-dialogs.md], [OBS]
```

Confidence tags (`V`/`S`/`I`/`?`) are explained in
[`../00-conventions-and-sources.md`](../00-conventions-and-sources.md).
`SUP` (the web answer on where Picasa stores its data) could not be consulted
for this version of the page. Counts quoted from `PPY` come from inspecting
real profile copies (one 84-file `db3`, one fresh 51-file `db3`) and the 3.9
binary.

## 1. The four places Picasa keeps data

| Place | Holds | Lost if deleted |
|---|---|---|
| **Per-user data folder** (`…\Google\Picasa2\`, section 2) | the central database `db3\`, contacts, caches, logs, runtime font cache | caches and database are rebuilt (section 7); a few user decisions are lost (section 8) |
| **Albums folder** (`…\Google\Picasa2Albums\`) | `watchedfolders.txt`, `frexcludefolders.txt` | the folder lists |
| **Photo folders** | `.picasa.ini` / `Picasa.ini`, `.picasaoriginals\`, `PicasaCollage.cxf`, ... (section 10) | the real user data: edits, captions, albums, names |
| **Registry** (Windows) | all preferences, `HKCU\SOFTWARE\Google\Picasa\Picasa2\Preferences` (section 11) | settings reset |

The **program (install) folder** (typically `C:\Program Files\Google\Picasa3\`,
registry `AppPath`) is not user
data, but it contains `runtime\` resources that Picasa reads (shipped `.ytf`
fonts, `respack.yt`, `fliprtl.txt`, `winedisable.txt`, `filterdesc.xml`,
`picnik_effects\`, `i18n\`); section 6.3 lists them. `S[PPY]`

The profile contains **no `.ini` or `.xml` settings file**: preferences are in
the registry on Windows. `V[PPY]` (searched in the binary: every preference
path is a registry path). Where Mac Picasa stores preferences is `?`.

## 2. Locations by platform

### 2.1 Windows

The data folder is called **`Picasa2`** even for Picasa 3.x; the install folder
is `Picasa3`. The binary reads the registry value `Preferences\AppLocalDataPath`
and uses `Google\Picasa2` below the local application-data root. `S[PPY]`,
`V[PDR]` for the Windows 7 path.

| Windows version | Per-user data folder | Albums folder |
|---|---|---|
| Vista, 7, 8, 10 | `%LocalAppData%\Google\Picasa2\` = `C:\Users\<user>\AppData\Local\Google\Picasa2\` | `%LocalAppData%\Google\Picasa2Albums\` |
| XP | `%UserProfile%\Local Settings\Application Data\Google\Picasa2\` | `…\Application Data\Google\Picasa2Albums\` |

`PDR` documents `C:\Users\<USERNAME>\AppData\Local\Google\Picasa2` and `db3`
inside it; `PPY` confirms the same layout on 3.9.141. `Picasa2Albums` sits
beside `Picasa2`, not inside it. `V[PDR,PPY]`

**Relocating the folder** (feature "Tools ▸ Select database location…",
command `ID_MOVE_DATABASE`, dialog `move_database`): the user picks a new
location and presses **Move on next restart**. The dialog calls the feature
*experimental*, asks to back up first and warns never to use a network,
removable or external drive; the target must be a writable local drive and
**empty**. `S[PPY:picasa-menu-parancsok-viselkedes.md]`

* The intent is stored in the registry value `Preferences\AppLocalDataPathCopy`;
  the next start copies the **database and the albums folder**, shows
  `moving_database` ("Picasa is moving the database."), sends the **old copies
  to the Recycle Bin** and overwrites the live value `Preferences\AppLocalDataPath`
  with the new path.
* So the effective data folder is `Preferences\AppLocalDataPath` when set,
  otherwise the default above. Whether the pending value is cleared after a
  successful move was not seen in the code. `?`
* Errors named by the binary: `MoveDatabase::LocalDriveOnly`,
  `MoveDatabase::Failure` ("make sure the destination is empty"),
  `MoveDatabase::MoveDbFailed`, `MoveDatabase::MoveAlbumsFailed`.

### 2.2 Mac

`~/Library/Application Support/Google/Picasa3/db3/` is the location quoted by
`SBK` (tested with Picasa 3.9.0.522 for Mac). Only `db3` is documented; whether
the Mac version also has an albums folder, `contacts`, `runtime` or
`ioqueue` is `?`. The Mac catdata table has ten categories instead of nine
(see [`pmp-tables.md`](pmp-tables.md) §6). `V[SBK]`

### 2.3 Linux (Wine) and the "Linux" Picasa

Picasa 3.x for Linux is the Windows program running in a bundled Wine, so the
files are those of the Windows version below the Wine prefix:

```text
<prefix>/drive_c/users/<user>/AppData/Local/Google/Picasa2/db3/           (recent Wine)
<prefix>/drive_c/users/<user>/Local Settings/Application Data/Google/…    (XP-style prefix)
```

The default prefix is `~/.wine`, or the directory in `WINEPREFIX`. `S[PPY]`
Photo paths stored in `thumbindex.db` and the `.picasa.ini` files are Windows
paths (`Z:\home\<user>\Pictures\…` for the Unix root drive `Z:`), so a profile
is not portable between systems without a path remap. `I`

The program knows it runs under Wine: at start-up it resolves the `kernel32`
export `wine_get_unix_file_name` (value cached in a global), the preference
`ShowUnixPaths` (default 1 under Wine, ignored on Windows) makes dialogs show
Unix paths, `EnableLinuxMovie` lifts a block on the movie features, and the
shipped file `runtime\winedisable.txt` lists numeric command identifiers that
are disabled when running under Wine (Google Earth integration, screensaver,
FTP publishing, update check and a few others). `S[PPY]`

### 2.4 Path tokens inside the binary

The code writes paths as tokens that are resolved against the data folder:

| Token | Folder | Used for |
|---|---|---|
| `#db3\` | `<data>\db3\` | the live database (23 functions refer to it) |
| `#tmp\` | `<data>\tmp\` | staging copy for writes (section 7.1) |
| `#contacts\` | `<data>\contacts\` | contacts store |
| `#db2\` | the **Picasa 2** database folder | migration source only (`#db3\` is its successor) |
| `runtime\` | install folder or `<data>\runtime\` | resources and generated font cache |

`V[PPY]` for the token names, `S` for the folder each resolves to.

## 3. Folder tree

```text
%LocalAppData%\Google\
├── Picasa2\                      per-user data folder
│   ├── db3\                      central database (PMP tables, caches, lists)   section 5
│   ├── contacts\                 contacts.xml (+ backup)                        section 6.1
│   ├── cache\                    web caches, e.g. cache\feeds\<md5>              section 6.2
│   ├── runtime\                  generated .ytf font cache                      section 6.3
│   ├── ioqueue\                  albumsafe.ioq, filesafe.ioq, slingshot.ioq     section 6.4
│   ├── tmp\                      staging area for database writes               section 7.1
│   ├── network.log               HTTP request log                               section 6.5
│   └── network_expwebsites.log   (0 bytes in the sample)
└── Picasa2Albums\
    ├── watchedfolders.txt        Folder Manager: "Scan always" folders
    └── frexcludefolders.txt      Folder Manager: face-recognition exclusion
```

`S[PPY]` for names; all sub-folders other than `db3` were present in a real
3.9.141 profile, `tmp\` and `ioqueue\` files were empty. Other `Picasa2Albums`
content is not known. `?`

## 4. Picasa2Albums

Both files are plain text, written with `fopen "w"`: the **whole file is
rewritten** each time, one absolute folder path per line with a **trailing
backslash**, `%s\n` per entry. `V[PPY]`

| File | Written by | Meaning | Format |
|---|---|---|---|
| `watchedfolders.txt` | Folder Manager **OK** (writer `0x004f5960`, reader `0x004f5a30`) | folders set to **Scan Always** | `C:\Photos\Trip\` per line |
| `frexcludefolders.txt` | Folder Manager **OK** (writer `0x004f5d90`, reader `0x004f5e60`) | folders excluded from **face recognition** | same |

The file modification time changes on every OK, even when the content does not.
Windows file names are case-insensitive; the real files are written in lower
case, upstream notes spell them `WatchedFolders.txt` / `FRExcludeFolders.txt`;
match case-insensitively. `V[PPY]` Folder Manager semantics are in
[`../features/library-and-folders.md`](../features/library-and-folders.md) §4,
the face-recognition exclusion in
[`../features/faces-and-people.md`](../features/faces-and-people.md) §8.

## 5. `db3\` – the central database folder

A fresh, small database contained 51 files; a heavily used one 84 (59 PMP
columns and 25 other files). Names below with `<acct>` stand for a Google
account name and are matched by pattern (`albumdata_*_lh`,
`imagedata_*_lhlist`). `V[PPY]`

### 5.1 PMP tables

| Files | Content | Written by Picasa 3.9 | If deleted |
|---|---|---|---|
| `imagedata_<column>.pmp` (44 registered columns + extras), `imagedata_0` | one row per file (and per face) | yes | rebuilt from `.picasa.ini` and EXIF/XMP at the next scan `S[PPY]` |
| `albumdata_<column>.pmp`, `albumdata_0` | albums, folders, tombstones | yes | album definitions rebuilt from `.picasa.ini`; manual order and `]album:removed` tombstones are lost (section 8) |
| `catdata_<column>.pmp`, `catdata_0` | the category list (9 or 10 rows) | yes | recreated; **Hidden Folders password hash** and collapsed/expanded state are lost |
| `albumdata_<acct>_lh.pmp`, `imagedata_<acct>_lhlist.pmp` | online album ids for Picasa Web Albums ("Lighthouse"), account-specific | only with an account | online link lost |

The `<table>_0` files are 4-byte marker files (`CD CC CC 3F`, only the magic):
a table exists. They appear first on a new database; the other `.pmp` files
appear after the first scan. Column catalogue:
[`pmp-tables.md`](pmp-tables.md). `V[SBK,PPY]`

### 5.2 Caches and index

| Files | Content | Page |
|---|---|---|
| `thumbindex.db` | path catalogue (row n = file n); magic `66 66 46 40` | [`thumbindex-db.md`](thumbindex-db.md) |
| `thumbindex.tid` | companion of `thumbindex.db`; opened together with it at start; format unknown `?` | – |
| `thumbs_index.db` + `thumbs_0.db` | 144 px thumbnails | [`thumbnail-cache.md`](thumbnail-cache.md) |
| `thumbs2_index.db` + `thumbs2_0.db` | 72 px thumbnails | same |
| `bigthumbs_index.db` + `bigthumbs_0.db` | 288 px thumbnails | same |
| `previews_index.db` + `previews_0.db` | 640 px previews | same |
| `albums_index.db` + `albums_0.db` | album covers (raw BGRA) | same |
| `facetemplatesV2_index.db` + `facetemplatesV2_0.db` (older `facetemplates_*`) | face templates (1 044-byte blobs) | same |
| `profilephotos_0.db` | 4 bytes (magic only); online profile photos, unused | – |
| `makemoviecache.db`, `distims.db` | movie-maker cache; similarity fingerprints (never released similarity search) | not covered `S[PPY]` |
| `index-thumbs.db` | an older Picasa generation's index; only used by migration | – |

Picasa never deletes `thumbs_index.db`, `thumbindex.db` and `scanlist.txt`
when it discards the PMP files after corruption (section 7.2). All cache
files are rebuildable; deleting them only costs time (thumbnail regeneration)
and, for `facetemplatesV2`, face re-analysis. `S[PPY]`

### 5.3 Text lists

Written together with the PMP columns by the persistence routine
(`0x0041ba40`) unless noted. `V[PPY]` for file names, formats and addresses.

| File | Content | Format | Written / read | If deleted |
|---|---|---|---|---|
| `scanlist.txt` | scan roots and known folders | three sections, section 5.3.1 | writer `0x004f61c0`, parser `0x004f6380`; written when the scanner shuts down, **not** by the Folder Manager OK | scan roots lost; fresh-install initial-scan dialog may reappear `?` |
| `starlist.txt` | all starred pictures | CRLF-separated UTF-8 absolute paths, one per line; local and UNC paths mixed (50 lines in the sample) | writers `0x0041ba40`, `0x004a82d0`; no reader found | regenerated from the database (`I`) |
| `saverlist.txt` | pictures chosen for the Google Photos Screensaver | `%s\n` per path (0 bytes in samples) | writers `0x0041ba40`, `0x004a82d0`, `0x00531a20`; no reader found | list empties |
| `tags.txt` | keywords (content not shown) | 0 bytes in all samples; writer `0x006c0e00`, reader `0x006c0f20` | persistence | unknown `?` |
| `facetags.txt` | face tags (content not shown) | 0 bytes in all samples; writer `0x006ba000`, reader `0x006ba160` | persistence | unknown `?` |

`starlist.txt` shows that stars are not only the `star=yes` of `.picasa.ini`:
Picasa also keeps a flat list. The `]star` album token and the `star=yes` key
are described in [`picasa-ini.md`](picasa-ini.md) and
[`../features/albums-and-collections.md`](../features/albums-and-collections.md).

#### 5.3.1 `scanlist.txt`

Written by the scanner when it shuts down (together with `thumbindex.db`);
the writer holds a critical section and is re-entrant. Sections are
concatenated in this order:

```text
C:\Photos\Trip\             (1) plain lines "%s\n": folders known from earlier scans
D:\Pictures\Family\
-G:\                        (2) "-%s\n": excluded roots
-X:\
+C:\                        (3) "+%s\n": included roots (a drive root = "search my whole computer")
```

* A real file had 372 lines: 368 plain, none with `-`, four `+` drive roots.
  A small one held only `+C:\` (6 bytes); the 24-byte sample was
  `-G:\`, `-X:\`, `-P:\`, `+C:\`. `V[PPY]`
* The first-run dialog "Search my whole computer for pictures" writes one `+`
  line per fixed or remote FAT/NTFS drive; "Only search Documents, Pictures and
  the Desktop" writes the three user folders (case-insensitively sorted).
  `S[PPY:picasa-elso-inditas.md]`
* Which Folder Manager radio button maps to which section is inferred
  (Always → `watchedfolders.txt`; Remove → `-`; Once → `+`/plain) `I`. Choosing
  **Remove from Picasa** also stores the tombstone token `]album:removed` in
  the database; it deletes no pictures. `S[PPY]`
  See [`../features/library-and-folders.md`](../features/library-and-folders.md) §4.

### 5.4 Binary files

All three begin with the float `1.6` = `0x3FCCCCCD` as magic (the same magic
as PMP files and cache indexes) and are little-endian.

| File | Layout | Purpose |
|---|---|---|
| `repository.dat` | `u32` magic, `u32` pair count, then `count × (key\0 value\0)` UTF-8 | mixed key/value store: folder path → `"1"` (set of known folders; 33 pairs in one sample) plus version settings such as `rawversion` → `1.1`; writer `0x00414100` |
| `usernames.dat` | `u32` magic, `u32` count (0 → 8 bytes) | signed-in online accounts (`m_usernameRepository`); empty without an account |
| `wordhash.dat` | see below | text-search index **and** the manual picture order |

Fresh small catalogue: `repository.dat` 140 bytes; real one: 33 pairs. `V[PPY]`

`wordhash.dat` (class `CIndexer`, writer `0x004db4f0`, reader `0x004db720`;
`fopen "wbS"`) is an inverted index: a pool of NUL-terminated words, then for
every word a posting list of `thumbindex` row numbers. In the sample file
(68 116 bytes): header `1.6`, entity count (= number of `thumbindex` rows),
pool count `1`, pool size `65 536`, used pool bytes `1 179`, pool of words,
then `u32` word count (151), then per word `u32` pool offset, `u32 n`,
`n × u32` rows. The reader's error strings are
"Inconsistent dictionary.PoolSize()", "wordhash.dat: incorrect entity count" and
"wordhash.dat file: excess data": the file length is exact. Words of the form
`]album:<uid>` are albums and folders, and **the order of their rows is the
display order**, so the file is the only place where the manual picture order
lives. Full layout and semantics:
[`../features/albums-and-collections.md`](../features/albums-and-collections.md)
§4 and [`../features/search-and-filtering.md`](../features/search-and-filtering.md) §2.
`S[PPY]`

### 5.5 XML and diagnostics

| File | Content | Notes |
|---|---|---|
| `backups.xml` | Backup set definitions, root `<Picasa2Backups>`: `setname`, `diskroot`, `filter`, `type` per set | full rewrite (`wb`) after clearing the read-only attribute; writer `0x006759c0`; [`../features/backup.md`](../features/backup.md) §3.2 `S[PPY]` |
| `replicates.xml` | same structure for web "replicate" sets | same writer, other file name `S[PPY]` |
| `_lock.lck` | marker: the database was persisted but copying back to `db3` failed | contains the explanatory English sentence quoted in section 7.1 `V[PPY]` |
| `dirscanner-start.csv`, `dirscanner-up.csv`, `dirscanner-shutdown.csv` | debug dump of the path catalogue: header `Name,Creation Time,Access Time,Size,Type,Dirty,Valid`, rows `"%s",%f,%f,%d,%d,%d,%d` | only when registry `Preferences\WriteDirscannerCSV` ≠ 0; developer switch; `"w"` mode `V[PPY]` |
| `badfiles.txt` | `%s (badfile)` / `%s (baddirectory)` lines for entries of type 4 and 5 that the scanner could not process | written by the same routine as the CSV `S[PPY]` |

## 6. Other sub-folders of the data folder

### 6.1 `contacts\`

`contacts\contacts.xml` holds the local people list:
`<contacts><contact id="<16 hex digits>" name="…" modified_time="…" local_contact="1"/>…</contacts>`
and a `backup.xml` beside it. The folder is separate from `db3` (token
`#contacts\`). The names are also kept in the `[Contacts2]` section of the
`.picasa.ini` files, so `contacts.xml` can be rebuilt. Details:
[`contacts-xml.md`](contacts-xml.md); semantics:
[`../features/faces-and-people.md`](../features/faces-and-people.md). `S[PPY]`

### 6.2 `cache\`

Download cache for web resources. Observed: `cache\feeds\<md5-of-url>`, the
response of the news feed that `AutoInfoCheck` fetches (see 6.5), indexed by
the PMP `cacheindex` table of `db3` ([`pmp-tables.md`](pmp-tables.md) §7).
Other contents `?`. A cache by name, so presumably safe to delete. `S[PPY]`, `I`

### 6.3 `runtime\` and the `.ytf` font cache

Picasa draws its own text with a glyph-metrics cache. File name pattern
`<family>-<size>-<scale %f>-<weight>-<italic>.ytf`, from the format
`%s-%d-%f-%d-%d.ytf` (example `HelveticaNeue Condensed-20-1.000000-400-0.ytf`).
Twelve were **shipped** in the install folder `Picasa3\runtime\` (Praxis,
HelveticaNeue families), fifteen more were **generated** in the profile's
`runtime\` (Arial 11–24 in weights 400/700/800/900, the 800 and 900 being
synthetic, Arial Bold, Georgia 14/20/24). `S[PPY]`

`.ytf` header (little-endian; object class `ytFontCache`, 612 bytes in
memory):

| Offset | Size | Field |
|---:|---:|---|
| 0x00 | 4 | version, must be **100** |
| 0x04 | 4 | point size |
| 0x08 | 4 | weight |
| 0x0C | 1 | italic flag |
| 0x14 | 4 | scale (float) |
| 0x18 | 4 | offset of the tail block (per-character advances) |
| 0x1C, 0x20 | 4 + 4 | both 256 (character table size) |
| 0x24 | 4 | number of kerning pairs |
| 0x28 | 4 | length of the family name |
| 0x2C | n | family name, then kerning pairs `{u16 left, u16 right, i32 kern}`, then the tail block |

`S[PPY]` Deleting generated `.ytf` files only forces Picasa to rebuild them.
The install `runtime\` folder also holds `respack.yt` (UI resource pack with
2 769 layers and 140 layout files, plus `slingshot\respack.yt`),
`fliprtl.txt` (icon names mirrored for right-to-left languages),
`winedisable.txt`, `filterdesc.xml`, `picnik_effects\` (effect recipes loaded at
start-up) and `missing.jpg`. `S[PPY]`

### 6.4 `ioqueue\`

Names given by the schema registrar: `albumsafe.ioq`, `filesafe.ioq`,
`slingshot.ioq`: write-ahead buffers that Picasa flushes on exit. They were
**0 bytes** in every sample and their format is unknown. `S[PPY]`, format `?`

### 6.5 Logs

* `network.log`: plain-text HTTP request log (header `Log level 2, log faces 0`;
  the level is the `LogLevel` preference, default 2, shown read-only in the
  network options). In a 1 802-line sample only **two endpoints** occur:
  `clients2.google.com/service/update2` (258 POSTs, the Omaha update check) and
  `picasa-readme.blogspot.com/feeds/posts/default` (91 GETs, the `AutoInfoCheck`
  news feed). `V[PPY]`
* `network_expwebsites.log`: 0 bytes. `V[PPY]`
* `picasatrace.txt`: only when the preference `UseTraceFile` is set. `S[PPY]`

### 6.6 `tmp\`

Staging area for database writes; empty between writes (section 7.1). `S[PPY]`

## 7. Persistence and recovery

### 7.1 How `db3` is written

Picasa does not write the live database in place:

1. The persistence routine (`0x0041ba40`) writes PMP columns and text lists to
   `#tmp\`.
2. It copies them to `#db3\` and marks the state with **`_lock.lck`**. If the
   copy-back fails the lock file stays, with the text *"The presence of this
   file indicates that the database has been persisted successfully but there
   was a failure copying these files back to the active db directory."*
3. The write can start (a) from the menu command (message "Database saved"; error
   "Error persisting: %d"), (b) with compaction (`Always Compact` / threshold
   `compactpercentage`) and (c) in a background thread (`AsynchronousPersist`).

The loader (`0x0041ee10`) also **migrates schemas**: it reads the version keys
`gpsversion`, `colorspaceversion`, `rawversion` and `FixShortPathNames` from the
registry and `thumbindex.db` / `thumbindex.tid` are opened in the same step
(`ForceThumbUpdate` forces thumbnails to regenerate). `V[PPY]`

### 7.2 Corruption and recovery rules

* Picasa treats `db3` as **a cache of the photo folders**. On corruption it
  deletes the `.pmp` files but keeps `scanlist.txt`, `thumbindex.db` and
  `thumbs_index.db`, then rebuilds from `.picasa.ini` plus EXIF/XMP. `S[PPY]`
* Reported failure modes: a "CBlock" error on start (cache index damaged,
  rebuild required); an unexpected shutdown can desynchronise `thumbindex.db` and
  the PMP columns; duplicate face rectangles after a rebuild; compaction on exit.
  `S[PPY]`
* The cache stores are tolerant: `CBlockFile::Restore` can recover a damaged
  block file and readers must validate JPEG markers
  ([`thumbnail-cache.md`](thumbnail-cache.md) §3.2). `S[PPY]`
* There is **no recovery wizard**. Holding **Ctrl+Shift+Alt** at start shows the
  `IDS_DB_DELETE_WARNING` dialog with **Delete database** / **Don't delete**;
  deleting `db3` and re-scanning is the practical recovery. `S[PPY]`
* Never edit `db3` files while Picasa is running; every file is loaded at start
  and rewritten as a whole. `S`

## 8. What is lost when `db3` is deleted

Everything not duplicated in `.picasa.ini`:

| Lost | Why | Conf |
|---|---|---|
| **Manual picture order** of folders and albums | lives only in `wordhash.dat` (`]album:<uid>` word lists); order falls back to the default | S |
| **Hidden Folders password** | hash stored only in `catdata_info.pmp` | S |
| `]album:removed` tombstones | folders removed from Picasa reappear after the next scan | S |
| Person-album links and some face rectangles | person albums are rebuilt from `[Contacts2]`; face rectangles need face detection to run again | I |
| Collapsed/expanded state of categories | `catdata_state.pmp` | S |
| Scan roots (when `scanlist.txt` is also deleted) | the library's folder set | S |
| Web album online ids | `albumdata_*_lh` | S |
| Thumbnails and previews | regenerated; costs time | V |

Everything else (captions, keywords, stars, album definitions and membership,
folder names and dates, hidden state, crop and filter edits, face tags) is in
the `.picasa.ini` files and survives; see
[`non-destructive-editing.md`](non-destructive-editing.md) and
[`picasa-ini.md`](picasa-ini.md) §8.

## 9. Start-up discovery and migration

At start-up Picasa checks whether a database already exists and where older
data may be found (functions `0x00406770`, `0x00406c00`; details in
[`../features/startup-and-shutdown.md`](../features/startup-and-shutdown.md) §4):

* the **existence of the `#db3\` folder** decides, on the first start, between
  the clean-install and migration variants of the initial-scan dialog;
* it looks for data of a previous Windows installation (`$$` = user name):
  `C:\Windows.old\Documents and Settings\$$\Local Settings\Application Data\Google\`
  (XP shape) and `C:\Windows.old\Users\$$\AppData\Local\Google\` (Vista and later),
  including `Picasa2Albums` and `#db3\`; only on Vista and later;
* the Picasa 2 database folder `#db2\`, old index files `index-thumbs.db` and
  `thumbs_index.db`, and the Picasa 1 registry key
  `SOFTWARE\Lifescape Solutions Inc.\Picasa\Runtime\` (value `AppPath`);
* the import flags `Preferences\p1import`, `p2import`, `p3import` record what
  was imported.

`S[PPY]`. Start-up gates: `Picasa2Installing` and `Picasa2NoLaunch` registry
values. Command-line switches (`/nosplash`, `/norestart`, `/register`,
`/unregister`, `/resamplefile`, `/StiDevice`, `email`, `print`, `locate`,
`picasa://`): see [`../features/startup-and-shutdown.md`](../features/startup-and-shutdown.md).

## 10. Files in the photo folders (per-photo-folder side files)

Not in the profile, but part of the data model; details live elsewhere.

| Name | Purpose | Page |
|---|---|---|
| `.picasa.ini` (older/Windows-visible: `Picasa.ini`) | per-folder store of captions, keywords, stars, crops, filters, face tags, albums, folder metadata | [`picasa-ini.md`](picasa-ini.md) |
| `.picasaoriginals\` (older visible `Originals\`) | pre-edit copy of every saved picture, with its own `.picasa.ini` | [`non-destructive-editing.md`](non-destructive-editing.md) |
| `<name>.cxf`, `autosave.cxf` | collage project file beside the collage JPEG (finished / draft) | [`../features/collage.md`](../features/collage.md) §8 |

Keys that tie the folder files to the database: `P2category` (Hide/Unhide),
`date`, `name`, `[.album:<token>]` sections, `moddate`, `originhash`,
`backuphash`, `BKTag … -backuphash`, `faces`, `geotag`, `redo`. The last-write
time of the `.picasa.ini` is stored in the PMP column `albumdata_inisync`
(a changed time makes Picasa re-read it). `S[PPY]`

## 11. Registry (Windows)

The preferences are registry values, not a file:
`HKEY_CURRENT_USER\SOFTWARE\Google\Picasa\Picasa2\Preferences\<name>`
(string verified in the binary, address `0x00c8ae5c`). `V[PPY]`

| Sub-key | Content |
|---|---|
| `Preferences\HotFolders` | name found in the binary; presumably a registry list of watched folders, but `watchedfolders.txt` is what the Folder Manager writes and no use by 3.9.141 is shown `?` |
| `Preferences\Plugins\` | plug-ins |
| `Preferences\Buttons\Exclude`, `Buttons\UserConfig` | toolbar buttons excluded / user layout |
| `Preferences\AspectRatios` | crop aspect ratios |
| `Preferences\PrinterData` | print settings |
| `Preferences\RSSDownload` | RSS download |
| `SOFTWARE\Google\Picasa\Picasa2\Runtime\` | run-time paths (`AppPath` of the executable) |
| `SOFTWARE\Google\Picasa\PicasaNet\` | Picasa Web Albums settings |
| `HKLM\Software\Google\Google Photos Screensaver\AppPath` | the screensaver executable |

Preference values that affect the files on this page:

| Value | Effect |
|---|---|
| `AppLocalDataPath`, `AppLocalDataPathCopy` | data folder; pending relocation (section 2.1) |
| `AlbumIniSync` | album sync with `.picasa.ini` |
| `ShowAlbumThumbnails2` | album covers are shown (default 0) |
| `ForceThumbUpdate` | regenerate thumbnails |
| `Always Compact`, `compactpercentage`, `AsynchronousPersist` | database write options |
| `Write blockfile CSV`, `WriteDirscannerCSV`, `UseTraceFile` | developer dumps |
| `FRWriteFaceDataINI` | write face data to ini |
| `gpsversion`, `colorspaceversion`, `rawversion`, `FixShortPathNames` | schema/analysis versions the loader migrates |
| `p1import`, `p2import`, `p3import`, `Picasa2Installing`, `Picasa2NoLaunch`, `PreviousArgs`, `LastUpdateCheck` | start-up and migration state |
| `AutoUpgradeCheck`, `AutoUpgradeAsk`, `AutoInfoCheck` | update and news checks |
| `ShowUnixPaths`, `EnableLinuxMovie` | Wine behaviour (section 2.3) |
| `PWASyncOrder`, `AllowRemoteWeb`, `DAVSupport`, `EnableTester`, `EnableHover`, `EnableScreenCap`, `EXEPath` | web, test and UI switches |
| `ShowHidden`, `datesort`, `peoplesort`, `albumlistflip`, `captionmode`, `SlideshowEffectTime`, `EmailPrepType` (default 3), `DoNotPromptForEmailPref`, `ConfirmIgnorePerson` | user interface preferences |

The list is the set of names found in the binary; defaults and exact semantics
are mostly not established. `S[PPY]`

## 12. Internal diagnostic server

Picasa starts a hidden local HTTP server (`CLocalServer`, 14 routes). The
`/dbdebug` page lists the album, file and category tables with the Dirty
column. It is a developer feature, outside the scope of this page. `S[PPY]`

## Open questions

1. Format of `thumbindex.tid`, `tags.txt`, `facetags.txt` (all 0 bytes or
   unseen) and of the `.ioq` files. `?`
2. Which Folder Manager radio maps to which `scanlist.txt` section; whether
   deleting only `scanlist.txt` brings back the initial-scan dialog. `?`
3. Mac and Linux-native parity: preferences storage on Mac, other files of
   `Picasa2Albums`, any `contacts`, `runtime` or `ioqueue` folders on Mac. `?`
4. Whether `AppLocalDataPathCopy` is cleared after a successful move. `?`
5. Contents of `cache\` other than `cache\feeds`. `?`
6. `SUP` (the community answer on the data location) was not consulted. `?`
