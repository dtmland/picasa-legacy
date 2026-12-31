# Albums and collections

What Picasa calls an *album*, a *folder*, a *project*, a *label* or a
*collection*; where each is stored (`.picasa.ini` versus the `db3` database);
how the order of pictures inside a folder or album is kept; and which built-in
categories and system albums exist. Folder *scanning* is in
[`library-and-folders.md`](library-and-folders.md); the people/face albums in
[`faces-and-people.md`](faces-and-people.md); the retired online albums in
[`web-albums.md`](web-albums.md). The left-hand collection list's geometry is in
[`../gui/library-window.md`](../gui/library-window.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141.259 unless stated) / Windows
Sources: [PPY:album-sorrend.md], [PPY:pmp-database.md], [PPY:picasa-ini-format.md],
         [PPY:picasa-mappakezelo.md], [PPY:picasa-gyari-projekt-mappak.md],
         [PPY:picasa-beepitett-konyvtarak.md], [PPY:picasa-idorend-bemutato-kutatas.md] (§38.2.113),
         [FBU], [IMG], [OVW]
```

Confidence tags: [`../00-conventions-and-sources.md`](../00-conventions-and-sources.md).

## 1. Vocabulary

| Term | What it is | Backed by | Conf |
|---|---|---|---|
| **Folder** | A real directory on disk that Picasa knows. Membership of a picture = where the file is. | directory + `.picasa.ini` `[Picasa]` | V |
| **Album** | A *virtual*, user-made list of pictures that can come from any folder; a picture may be in several albums. Nothing is copied. | `[.album:<token>]` section + `albums=` key per picture; `albumdata_*` rows | V |
| **System album** | An album Picasa maintains itself (recently updated, starred, etc.). | reserved `]…` tokens (§5) | S |
| **Project** | Output of Collage / Movie / screen capture – real files in a factory folder marked `Projects (internal)`. | folder + `P2category` | S |
| **Collection** | A *category* that groups rows in the left list (*Folders on Disk*, *Other Stuff*, *Hidden Folders*, user collections). Also used loosely for "anything shown in the list". | `catdata_*` rows; `P2category` | S |
| **Label** | The built-in category named `Labels` (internal). Its UI role is not documented; it is *not* the same as keywords/tags. | `catdata_name` row 0 | ? |

Note the first four are *rows of the same table* (`albumdata_*`): a folder and an
album differ by their token (`]album:<32hex>` for albums) and category.
`S[PPY:pmp-database.md]`

## 2. User albums

### 2.1 Creation and names

* Toolbar button `newalbum` (a File-menu command with the same effect exists;
  its exact label is not verified here), or dropping pictures on the "new album"
  row of the album list (`CAlbumList::newalbumprompt`, drop onto row 4 creates
  one, `lb_drop`). `S`
* The default name is the resource `IDS_DEFAULT_ALBUM_NAME` = **"Untitled"**
  (string id 138). There is **no numeric suffix** on collision – two albums may
  share a name. `S[PPY]`
* The properties dialog (name, date, location, description) and the album's
  menu commands are described with the library toolbar behaviour (the dialog's
  fields map to the keys in §2.3). See [`../gui/dialogs.md`](../gui/dialogs.md).

### 2.2 Storage in `.picasa.ini`

Albums are stored in `.picasa.ini` files, in two parts. (The definition section
is seen in the ini of folders that contain members; whether it is repeated in
*every* such folder is open – see Open questions.)

1. A definition section per album:

```ini
[.album:604c294a68b0de9cc9222c4714f289d5]
name=Summer 2008
token=604c294a68b0de9cc9222c4714f289d5
date=2008-07-12T10:00:00+02:00
description=Best of the trip
location=Lisbon, Portugal
```

2. Membership in each member picture's own section (comma-separated tokens):

```ini
[IMG_0012.JPG]
star=yes
albums=604c294a68b0de9cc9222c4714f289d5,9a1b3c5d7e9f20416283a4c5e6f70819
```

| Key | Meaning | Conf |
|---|---|---|
| `name` | Album title. | V[FBU,PPY] |
| `token` | 32-hex-digit album id. Equal to the part after `.album:` in the section header. | V |
| `date` | **ISO 8601** here (while the folder `[Picasa] date` is an OLE float). Whether Picasa accepts an ISO date on *reading* of a hand-edited file was not measured. | S |
| `description` | Free text. | S |
| `location` | Free text (place name); see [`places-and-geotagging.md`](places-and-geotagging.md). | S |
| `<name>_lh` | Per-user "last handled" marker, as in `[Picasa]`. | S |
| `albums=` (per picture) | CSV of tokens. | V[FBU,IMG] |

A rarely seen `[photoid]` section maps a **64-bit id** to a file name
(`<id>=File.jpg`), apparently an id used by online albums. `S[FBU]`
`immich-go` reads `albums=` to rebuild albums on import. `[IMG]`

### 2.3 Storage in the database

| Table / file | Content | Conf |
|---|---|---|
| `albumdata_token.pmp` | One token per row: `]album:<32hex>` for albums and the reserved `]…` tokens of §5. | S |
| `albumdata_category.pmp` | Category type; `2` = folder. | S |
| `albumdata_date.pmp` | Stored date (OLE double). | S |
| `albumdata_unread.pmp` | Probably the "new/unread" (bold) state. | I |
| `albumdata_hascollage.pmp` | Flag, by its name: folder/album contains a collage. | I |
| `albumdata_inisync.pmp` | Write time of the `.picasa.ini` last synchronised. | S |
| `catdata_*` | Categories (§6). | S |
| `db3\wordhash.dat` | **The order of pictures in each folder/album** (§4) and the search index. | S |
| `albums.db` (+ index) | The 5th thumbnail store: the cover picture of an album/folder (a loose "pile of photos" with a deterministic scatter and a soft shadow). See [`../storage/thumbnail-cache.md`](../storage/thumbnail-cache.md). | S |

Schema of the `.pmp` tables: [`../storage/pmp-tables.md`](../storage/pmp-tables.md).

### 2.4 Memberships when files move

Because membership is a token on the *picture*, moving a file with its
`.picasa.ini` section keeps the album link; renaming or deleting the album removes
the definition and leaves orphan tokens that Picasa ignores. `I`

## 3. Where each kind lives (ini versus db)

| Kind | Source of truth | Survives deleting `db3`? | Conf |
|---|---|---|---|
| Folder name, date, category, hidden state | `[Picasa]` in the folder's `.picasa.ini` | Yes | S |
| Album definition and membership | `[.album:…]` + `albums=` | Yes (rebuilt from ini) | S |
| Image order inside an album/folder | `wordhash.dat` (db) | **No** – falls back to default order | S |
| `]album:removed` tombstones | `albumdata_token.pmp` | No | S |
| Hidden Folders password | `catdata` row, `info` column | No | S |
| Collapsed/expanded category state | `catdata_state.pmp` | No | S |
| System albums (recent, starred, …) | computed from the database | Recomputed | I |
| Collage / Movie files | files in factory folders | Yes (they are files) | S |

## 4. Order of pictures

### 4.1 No stored "sort mode"

An early description placed manual order in `albums_0.db`. This was later
**corrected** (binary tracing): the order of the pictures of each folder or album
is the **order of a record-index list** kept inside the search index:

* Each folder/album is a *word* `]album:<token>` in `db3\wordhash.dat`; the word's
  list of `thumbindex` row numbers, **in list order**, is the display order. `S`
* Reader and writer: `CSlice` → `CIndexer` (writer `0x004db4f0`, reader
  `0x004db720`); a list checksum (`h = rol(h,7) XOR element`) flags the list
  dirty when it changes. `S`
* **No ini key, database column or registry value stores a sort mode** – the
  current "Sort by" choice is not remembered. `S`

File layout of `wordhash.dat` (verified on three real files, 0 bytes left over):

| Field | Type | Meaning |
|---|---|---|
| version | float32 | `1.6` (`0x3FCCCCCD`) |
| entity count | uint32 | = number of `thumbindex` records |
| pool count | uint32 | number of word pools |
| pool size | uint32 | `0x10000` |
| used bytes in last pool | uint32 | |
| pools | bytes | NUL-terminated words |
| word count | uint32 | |
| per word | uint32 offset, uint32 `n`, `n` × uint32 `thumbindex` row | the posting list |

Error strings in the binary: "Inconsistent dictionary.PoolSize()", "wordhash.dat:
incorrect entity count", "wordhash.dat file: excess data". `S`
It is therefore **not only a cache**: it can be rebuilt for search, but the
manual order would be lost. See [`search-and-filtering.md`](search-and-filtering.md) §2.

### 4.2 Manual order (drag and drop)

Dragging pictures inside the thumbnail area of a folder or album **moves them to
the drop position** in the list: the handler (`0x00784100`) removes the item from
the list and inserts it at the target index inside the `CSlice` lock/unlock
bracket, which marks the list dirty. The order is saved with the database. `S`

### 4.3 "Sort Folder By" / "Sort Album By"

The `Sort::` submenu (`ID_NAMESORT` `0x9cd3`, `ID_DATESORT` `0x9cd4`,
`ID_SIZESORT` `0x9cd5`, `ID_REVERSESORT` `0xa0d0`) is a **one-shot re-order of the
list**, not a persistent mode: after it runs the new order *is* the stored
order. `Shift` reverses the direction. Applier: `0x005e5ce0`. `S`

| Menu item | Internal mode | Key | Conf |
|---|---|---|---|
| Date | 3 | the `thumbindex` record's **first FILETIME** (metadata date); ties broken by name | S |
| Size | 5 | file size | S |
| Name | 6 | byte-wise "natural" compare (below) | S |
| Reverse | 12 | reverses the current order | S |

Name key, as implemented: digit runs are **accumulated into a 32-bit number** (it
wraps modulo 2³²); only ASCII `A`–`Z` are case-folded; every non-digit byte
contributes the key `c − 0x100`; UTF-8 sequences are **not decoded**, so accented
letters sort by their bytes. `S`
A grid sort mode `0` means "unsorted, list order" (the default display); mode `11`
("priority") exists but is unproven. `?`

### 4.4 Group headers in the folder list

For the *list of folders and albums* (not the pictures), sort order and group
headers (year, `Updated <Month Year>`) are in
[`library-and-folders.md`](library-and-folders.md) §8.2.

## 5. System albums and reserved tokens

Token values found in a real `albumdata_token.pmp`:

| Token | Meaning | UI name | Conf |
|---|---|---|---|
| `]album:<32hex>` | A user album (or a folder identity). | album name | S |
| `]album:removed` | Tombstone of a folder removed from Picasa. | not shown | S |
| `]updated` | "Recently updated" system album. | **Recently Updated** (measured: row under *Albums*) | S |
| `]star` | Starred photos. | name not documented in the sources | ? |
| `]hidden` | Hidden pictures (token exists; meaning from its name). | – | I |
| `]search` | Search results as a virtual list. | – | I |
| `]screensaver` | Screensaver list (cf. `saverlist.txt`). | – | I |
| `]history:email`, `]history:upload` | History of mailed/uploaded pictures. | – | I |
| `]unknownface` | Faces not yet named. | – | I |

The token *names* are verified (seen in real data); the "Meaning" column of the
rows marked `I` is deduced from the names.

### 5.1 Recently Updated

A virtual album of pictures whose date is within the **last 7 days**:

* Built by a database-loader callback when Picasa starts (`CThumbDB::RecentUpdate`,
  token `]updated`). `S`
* A picture qualifies if its **first FILETIME pair** (the metadata date – can be
  overridden by EXIF `DateTimeOriginal`) is more recent than *now − 7 × 86 400 s*;
  the comparison is done in local calendar time, so across a DST change the window
  is not exactly 604 800 seconds. `S`
* Limit: the preference `RecentLimit` (default **250** = `0xFA`); when
  exceeded, the oldest item (last index) is dropped. New items are inserted at
  position 0, so the newest are first. `S`
* Some record types (internal codes `0x15`, `0x17`, `0x18`, `0x1A`) skip the date
  test. Their human meaning is not known. `?`
* Observed: an album named **Recently Updated (24)** under the *Albums* group on a
  test library, appearing as the last card of the Timeline
  ([`timeline.md`](timeline.md)). `S`

`starlist.txt` (CRLF, one absolute path per line, mixing local and UNC paths) is
generated from the database for the star set; `saverlist.txt` (format `%s\n`)
for the screensaver. `S`

## 6. Built-in categories (`catdata`) and collections

The collection list in the left pane is the list of **categories** with their
folders/albums beneath. Built-in rows, in database order:

| # | `catdata_name` | Meaning | Conf |
|---|---|---|---|
| 0 | `Labels` | Internal. | ? |
| 1 | `Projects (internal)` | Collage, Movie, capture outputs (see [`library-and-folders.md`](library-and-folders.md) §11) – not shown as a normal folder group. | S |
| 2 | `Folders on Disk` | Default for scanned folders. | S |
| 3 | `Web Albums` | Online albums (retired). | S |
| 4 | `Web Drive` | Online drive. | S |
| 5 | `Exported Pictures` | Output of *Export* (`IDS_EXPORTED_CATEGORY`). | S |
| 6 | `Other Stuff` | Default when a folder has no category (`IDS_DEFAULTCAT`). | S |
| 7 | `Hidden Folders` | Folders hidden by the user; may be password-protected. | S |
| 8 | `People` | Face albums, see [`faces-and-people.md`](faces-and-people.md). | S |
| 9+ | user collections | Custom categories created by the user ("collections"). | S |

Companion files: `catdata_state.pmp` (expanded/collapsed per category, 20 rows in
a sample), `catdata_catpri.pmp` (category priority = display order, 18 rows),
`albumdata_category.pmp` (a folder's category type). `S`
A *collapsed* category (`catdata` state 0) may hide its members from some views,
including the Timeline ([`timeline.md`](timeline.md) §3) – read from the code, not
confirmed at run time. `I`

Additional categories that appear conditionally: `Downloaded Albums~<otheruserid>`
(albums shared by another account) and **iPhoto Library** / **Apple Photos
Library** (only when `iPhotoSupportEnabled` / `ApplePhotosSupportEnabled` is on –
the Mac library readers; whether they appear in the Windows build is not
established). `S`, platform `?`

A *super group* is a category named `Name~Subname`; it appears to be shown nested
under `Name`, and a collapsed super group is skipped by the Timeline. `I`

### 6.1 Per-collection password

See [`library-and-folders.md`](library-and-folders.md) §9.3 – the same
`Add/Change a password…` command can be applied to collections; the password is
the unsalted MD5 in the `catdata` row.

## 7. Projects, Exported Pictures, Other Stuff

Output folders created by Picasa (`Collages`, `Movies`, `Screen Captures`,
`Captured Videos`, `Exported Pictures`) are real folders that carry
`P2category=Projects (internal)` or `Exported Pictures`; their pictures are normal
library pictures. Collage drafts are saved to the **Collages** folder (the draft
prompt reads "Draft saved to the 'Collages' album"). **Other Stuff** collects
folders without a category. `S` Details and localised names:
[`library-and-folders.md`](library-and-folders.md) §11; features:
[`collage.md`](collage.md), [`movie.md`](movie.md),
[`export-and-sharing.md`](export-and-sharing.md).

## 8. Web Albums and online sync

* The `Web Albums` and `Web Drive` categories and the `]history:upload` token are
  the local trace of **Picasa Web Albums** (retired in 2016). The seed notes
  describe a two-way sync with online albums; the specification sources describe
  only the local state and treat the service as out of scope. A "sync" option
  existed in the import and publish panels (`sync_options_button`,
  `sync_starred`). See [`web-albums.md`](web-albums.md). `S`
* A `[photoid]` ini section and the `webview` search filter (the "uploaded"
  filter) are further traces. `S`

## 9. Quick recipes

*Find every album a photo is in:* read its `albums=` CSV; each token matches a
`[.album:<token>]` section in the same or another folder's ini.

*Rebuild albums from ini only:* scan all `.picasa.ini` files; collect
`[.album:…]` sections; add each picture's `albums=` tokens. Order within albums is
**not** recoverable from the ini.

## Open questions

1. What exactly does the `Labels` category hold and how is it shown? `?`
2. Whether `.picasa.ini` duplicates the album definition into every folder that
   has a member, or only keeps it in one – observed layouts differ. `?`
3. UI names of `]star`, `]screensaver`, `]history:*` albums and whether they are
   visible. `?`
4. Whether Picasa accepts an ISO `date=` on a hand-edited `[Picasa]` section;
   album `date=` rules when created empty and filled later. `?`
5. Initial value of "Updated" dates for virtual rows (creation timestamp vs member
   dates) – the sources say the virtual row stands on its creation time. `?`
6. Whether the iPhoto / Apple Photos Library branches exist in the Windows build. `?`
7. Meaning of the record types `0x15`, `0x17`, `0x18`, `0x1A` and of grid mode 11. `?`
