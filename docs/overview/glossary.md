# Glossary

Terms of the Picasa product, its file formats and its binary-analysis
literature. Part 3 is a mini **Hungarian → English** glossary for contributors who
need to read the PPY analysis documents (cited as `[PPY:…]` throughout this
repository); part 4 explains English UI strings whose meaning is easy to misread.

```text
Status: Draft
Applies to: Picasa 3.9.141.259 (Windows); terms also used for 3.0–3.8 and Mac where noted
Sources: [PPY], [SBK], [XKI], [JFR], [FBU], [SUP], [WEB]
```

Related pages: [architecture](architecture.md),
[supported file types](supported-file-types.md),
[conventions and sources](../00-conventions-and-sources.md).

## 1. Picasa product and UI terms

| Term | Meaning |
|---|---|
| **Album** | A user-made virtual collection of photos. In 3.9 it is stored as an `[.album:<token>]` section in `.picasa.ini`; older albums (`.pal`) were files; online albums carry a `_lh` id (see *Lighthouse*). See [albums](../features/albums-and-collections.md). |
| **Batch Edit** | Applies one edit (e.g. contrast, red-eye) to many selected photos. |
| **Caption** | Free text under a photo (`caption=` in the ini; for JPEG the text is written to the IPTC caption instead `S[PPY:picasa-ini-format.md]`). Distinct from *album description*. |
| **Collage** | Composite of several photos in a chosen layout theme (e.g. Picture Pile = class `CPileTheme`). See [collage](../features/collage.md). |
| **Creative Kit / Picnik** | Online editor Google integrated; 32 "Glimmer" effects descend from Picnik; "Edit in Creative Kit" was removed in 3.9.137. |
| **Drawer (right drawer)** | The 276-px-wide pane on the right of the main window that hosts the **People**, **Tags**, **Places (geo)** and **Properties** panels (`rightdrawerpanel.tre`) `S[PPY:jobb-fiok-meretek.md]`. See [right drawer](../gui/right-drawer.md). |
| **Edit view / one-up** | Editing a single photo, with the three editor tabs *Basic Fixes*, *Tuning*, *Effects*. |
| **Face / Name Tag** | A rectangle on a photo with an assigned person; stored as `faces=rect64(…),<contact id>;` in the ini. "Name Tags" is also the name of an Options tab. |
| **Folder Manager** | Dialog assigning each folder *Scan Always*, *Scan Once* or *Remove from Picasa* (files `watchedfolders.txt`, `scanlist.txt`). |
| **Glimmer** | The internal name of the pixel-effects set inherited from Picnik (32 effects listed in `filterdesc.xml`) `S[PPY:filterdesc-registry.md]`. |
| **Hello** | Google's 2006 photo-chat/sharing companion application; see [platforms §8](platforms-and-editions.md#8-sister-applications-and-optional-components). |
| **Hold** | Button of the picture tray that keeps the current selection in the tray when the user selects something else (Hungarian "Kijelölés megtartása"). |
| **I'm Feeling Lucky** | One-click auto-enhance button (`enhance=1` in the filter chain). |
| **Lifescape / Idealab** | The company and incubator that created Picasa (2002) before Google bought it in 2004; the installer still uses the *LifeScape* updater section `[LifeScapeUpdater]` and a Picasa 1 registry key. See [history](history-and-versions.md). |
| **Lighthouse (`lh`)** | Internal name of the Picasa Web Albums sync back end: `lighthouse://album/%s`, `UploadToLighthouse::*`, the per-account tables `albumdata_<account>_lh.pmp`, the ini key `IIDLIST_<account>_lh` `S[PPY:pmp-database.md]`. |
| **Name tag** | See *Face*; not the same as a *tag* (keyword). |
| **nerdview** | The camera/histogram data panel on the viewer (238 × 144 px; histogram 213 × 59) `S[PPY:picasa-nerdview-panel.md]`. |
| **Omaha** | Google's updater protocol; Picasa's update check posts to `clients2.google.com/service/update2` `S[PPY:picasa-indulas.md]`. |
| **Picasa Web Albums (PWA)** | Google's online photo service (2006–2016) for sharing Picasa albums; replaced by Google Photos. See [web albums](../features/web-albums.md). |
| **Picture Pile** | Collage theme, class `CPileTheme`. |
| **Pinky thumbs** | Internal name of the smallest cached thumbnail level (72 px longest side, store `thumbs2`, member `m_pinkyThumbs`). |
| **Slingshot** | Internal name of the stand-alone **Picasa Photo Viewer** component: separate resource pack `runtime\slingshot\respack.yt`, write queue `ioqueue\slingshot.ioq`, Tools command "Configure Photo Viewer" `I`. |
| **Star** | A one-bit favourite flag (`star=yes`); in 3.9 the DB side is `starlist.txt`. |
| **Sync to Web** | A per-folder/album option (Picasa 3.0+) that keeps a Web Album in step with the local one; see [web albums](../features/web-albums.md). |
| **Tag (keyword)** | A text label; stored in the image (IPTC *Keywords*) for JPEG and in `keywords=` otherwise; shown with a yellow tag icon. |
| **Tray (picture tray, "photo tray")** | The strip at the bottom-left of the main window holding a temporary selection with action buttons (code name `scratchback`; ~36.5 % of the window width) `S[PPY:picasa-fo-ablak-elrendezes.md]`. See [photo tray](../gui/photo-tray.md). |
| **`yt` prefix** | Class prefix in the binary (`ytWindow`, `ytSkia`, `ytDirScanner`, …) and file suffixes `.yt`, `.ytf`, `.yti`; the origin of "yt" is unexplained `?`. |
| **Warmify** | Effect that warms colours. |

## 2. File and data-format terms

| Term | Meaning |
|---|---|
| **`.picasa.ini`** (older: `Picasa.ini`) | Per-folder sidecar text file holding edits, stars, captions, keywords, albums and face rectangles for that folder's photos. See [ini](../storage/picasa-ini.md). |
| **`.picasaoriginals/`** | Hidden per-folder directory holding the backup of an original file when an edit is saved (Picasa ≤ 2: `Originals`). See [non-destructive editing](../storage/non-destructive-editing.md). |
| **`db3`** | The profile folder holding the Picasa 3 database (the Picasa 2 folder was `db2`); in the executable it appears as the path token `#db3\`. See [profile directory](../storage/profile-directory.md). |
| **PMP** | The community name for the column-store files `<table>_<column>.pmp` (one file per column, magic bytes `CD CC CC 3F`). See [PMP format](../storage/pmp-format.md). |
| **Column type code** | The `u16` after the PMP magic: 0 `ytString` (variable length), 1 u32, 2 double, 3 signed char, 4 u64, 5 u16, 6 C-string (variable), 7 signed int. |
| **`imagedata`, `albumdata`, `catdata`** | The main PMP tables: one row per photo / album / category-like object. See [PMP tables](../storage/pmp-tables.md). |
| **`thumbindex.db`** | Catalogue of folders and files with names, two FILETIMEs, size, type code and parent slot; the key to the row numbers used everywhere else. See [thumbindex.db](../storage/thumbindex-db.md). |
| **`*_index.db` / `*_0.db`** | A thumbnail store: the index (four parallel arrays) plus the file of concatenated image blobs (JPEG for the photo stores; `thumbs2`, `thumbs`, `bigthumbs`, `previews`, `albums`, `facetemplatesV2`, `profilephotos`). See [thumbnail cache](../storage/thumbnail-cache.md). |
| **`filetype` code** | Numeric content type (2 JPEG, 14 PNG, 18 RAW …). See [supported file types](supported-file-types.md#3-the-filetype-code-on-disk). |
| **`rect64`** | A rectangle packed in a 64-bit hex value: four 16-bit fields (left, top, right, bottom as fractions of 65535 of width/height, `left<<48 \| top<<32 \| right<<16 \| bottom`); leading zeros are stripped in text. Used for `crop64`, `crop=rect64(…)` and `faces=`. |
| **`filters=`** | The `;`-separated chain of edit operations in the ini, applied in order (e.g. `enhance=1;crop64=1,<rect64>;finetune2=1,…;`). See [filters reference](../storage/filters-reference.md). |
| **`finetune2`** | The Tuning-tab filter: `finetune2=1,<fill light>,<highlights>,<shadows>,#<colour temperature colour>,<unknown>` (floats plus one `#`-prefixed 32-bit hex colour); `finetune` is the older v1 `S[PPY:picasa-ini-format.md]`. |
| **`backuphash`** | Ini value marking when a photo was last backed up: the XOR of the four 16-bit words of a local-time OLE date. Also per backup set: `<set name>-backuphash`. |
| **`originfast` / `originslow` / `originhash`** | Content keys of a file: `originfast` = first 8 bytes (little-endian u64) of MD5(`u32le(size) ‖ first 16 834 bytes ‖ last 16 834 bytes`); `originslow` = first 8 bytes of MD5(whole file); ini `originhash` = their two 16-digit hex renderings concatenated `S[PPY:picasa-tartalomkulcs.md]`. |
| **`uid64`** | 64-bit photo id column in `imagedata` (also used for album/web ids); not the `originfast` key `?`. |
| **`IIDLIST_<account>_lh`** | Ini key listing the online ids of a photo per Web Albums account. |
| **`dbid`** | Identifier of a Picasa database/library, advertised for LAN sharing (`dbid=`). |
| **Contact id** | 64-bit hex person id (`%I64x`, 16 digits) used in `faces=` and as the key in `[Contacts2]`; `ffffffffffffffff` = "ignored" face. |
| **`[Contacts2]`** | Ini section of local people: `<contact id>=<full name>;<e-mail>;<gaia id>` (exactly three tokens, so a name-only entry ends `;;`). `[Contacts]` is the account-bound variant `<id>=<user>_lh,<hex id>`. |
| **Album token** | 32-hex-digit id of an `[.album:<token>]` section; photos reference it from an `albums=` key. |
| **`contacts.xml`** | Central people list (`contacts\contacts.xml`); with `facetemplatesV2.db` it holds what the ini cannot rebuild. See [contacts.xml](../storage/contacts-xml.md). |
| **`wordhash.dat`** | Persistent inverted word index used by search. |
| **`ioqueue\*.ioq`** | Write-ahead queue files (`slingshot`, `filesafe`, `albumsafe`); 0 bytes in captured profiles. |
| **`.fen`, `.tre`, `.ytf`, `.yti`, `.yt`, `.pbz`/`.pbf`** | UI-engine files: dialog description, layout/constraint language, pre-rendered font cache, plug-in DLL, resource pack, button bundle (ZIP of XML) / button definition. See [architecture §4.4](architecture.md#44-ui-engine-resource-pack-tre-custom-rendering). |
| **`ID_…` / `IDS_…`** | Command and string identifiers inside `Picasa3.exe` / `Picasa3i18n.dll` (e.g. `ID_FILE_REVERT`, `IDS_PERSIST_ERR`). |
| **`#tmp\`** | Path-template prefix (`#` = profile folder) of the temporary write area from which the database is copied into `#db3\`. |

## 3. Encodings used in these formats

| Name | Definition |
|---|---|
| **FILETIME** | 64-bit count of 100-ns ticks since 1601-01-01 UTC (Windows). Used in `thumbindex.db` and in `albumdata_inisync`. |
| **Variant time (OLE date)** | `double` counting days since 1899-12-30; fraction = time of day. Used for `albumdata.date` (e.g. 45244.7286 = 2023-11-14 17:29), the folder `date=` key and the `backuphash` input. |
| **`REFERENCE_TIME`** | DirectShow unit of 100 ns; used by `moviestart`/`movieend`. |
| **ASCIIZ** | Zero-terminated byte string. |
| **LE** | Little-endian. |
| **Confidence tags** | `V` verified, `S` sourced, `I` inferred, `?` unknown – see [conventions](../00-conventions-and-sources.md). |

See also [data encodings](../storage/data-encodings.md).

## 4. Hungarian → English mini glossary (for reading the PPY documents)

The PPY analysis documents are written in Hungarian. The words you need most:

### 4.1 Domain nouns

| Hungarian | English |
|---|---|
| fül | tab |
| sáv | bar / strip |
| fiók | drawer (right-hand pane) |
| képrács | thumbnail grid |
| képtálca, tálca | picture tray |
| mappakezelő | Folder Manager |
| időrend | Timeline |
| kollázs | collage |
| diavetítés | slideshow |
| arcfelismerés | face recognition |
| személy / személyek | person / People |
| névcímke | name tag |
| címke, kulcsszó | tag, keyword |
| képfelirat | caption |
| csillag, csillagozott | star, starred |
| vágás | crop |
| vörösszem | red-eye |
| nyomtatás | printing |
| feltöltés | upload |
| letöltés | download |
| mentés, biztonsági mentés | save, backup |
| katalógus | catalogue (the database as a whole) |
| adatbázis | database |
| oszlop, sor | column, row |
| rekord | record |
| bélyegkép | thumbnail |
| gyorsítótár | cache |
| háttérszál | background thread |
| szál | thread |
| várólista | queue |
| figyelő | watcher / observer |
| pásztázó, bejáró | scanner, directory walker |
| szkenner | scanner (the folder scanner, not the imaging device) |
| fájltípus-tábla | file-type table |
| gyorsbillentyű | keyboard shortcut |
| felugró, lebegő | pop-up, floating |
| beviteli mező | input field |
| jelölő, jelölőnégyzet | checkbox |
| párbeszéd(ablak) | dialog |
| vezérlő | control / widget |
| kapcsoló | switch (a preference flag; `Support*` keys) |
| alapérték | default value |
| mérve, mérés | measured, measurement |
| nálunk | "in our implementation" (the PicasaPy project; such passages are not about the original and are not carried into these docs) |
| eredeti | the original Picasa |
| bináris | the executable (`Picasa3.exe`) |

### 4.2 Evidence grades and status words

| Hungarian | English |
|---|---|
| bizonyítottsági fok | evidence grade |
| megerősített | confirmed |
| erős | strong |
| feltételes | conditional |
| következtetés | inference |
| nyitott, NYITVA | open |
| NINCS MEG | not found / unresolved |
| Ghidra-kör kell | a decompiler round is still needed |
| LEZÁRVA | closed (question answered) |
| BLOKKOLT | blocked |
| KÖTELEZŐ | mandatory (a normative specification page) |
| tájékoztató | informational |
| normatív | normative |
| MEGFEJTVE | decoded |
| IGAZOLVA | verified |

### 4.3 Correction markers

| Marker | Meaning |
|---|---|
| HELYESBÍTÉS / HELYESBÍTVE | correction / corrected – a later note overrides the text around it |
| PONTOSÍTÁS / PONTOSÍTVA | refinement |
| MEGDŐLT | refuted |
| TÉVES | wrong |
| ⛔ | negative result: the earlier claim is refuted |
| ⚠️ | caution: partial or limited statement |
| ✅ / ⭐ | confirmed / important result |
| NEGATÍV | negative answer (e.g. "this type is not a file format") |

**Rule of thumb:** when two passages disagree, prefer the one carrying the newest
correction marker and the more explicit measurement. This repository also treats
such conflicts in [conventions §5](../00-conventions-and-sources.md#5-known-inconsistencies-between-sources-kept-here-so-they-are-not-re-litigated).

### 4.4 Useful grammar hints

* Hungarian suffixes attach to code identifiers: `` `0x004fadb0`-ból `` = "from `0x004fadb0`"; `-ban/-ben` = "in"; `-hoz/-hez/-höz` = "to"; `-val/-vel` = "with".
* "a … kulcs" = "the … key"; "az eredetiben" = "in the original"; "mind" = "all".
* A number written `2 645` uses a space as thousands separator; `0,5` would be a decimal comma.
* Dates are ISO (`2026-09-05`); the parentheses after a heading often show the date of the finding.
* "#1234" in the PPY text is a PicasaPy tracker ticket, not a Picasa version.

## 5. English UI strings that are easy to misread

Hungarian equivalents are the official strings from `Picasa3i18n.dll`
`S[PPY:picasa-hu-terminology.md]` – given only as a lookup aid (the translations
are Google's copyright; they are not reproduced in bulk).

| English UI string | Official Hungarian | What it really does / why it is ambiguous |
|---|---|---|
| **Revert** (File menu, `ID_FILE_REVERT`) | Visszaállítás | Restores the *backed-up original file* over a saved edit **and deletes the edit keys** (`filters`, `rotate`, `flipped`, `textactive`) from the ini; enabled only for a saved image with a backup. Not the same as *Undo All Edits*. |
| **Undo All Edits** (`ID_PICTURE_REVERT`) | Összes szerkesztés visszavonása | Clears the *unsaved/non-destructive* edit chain; no file restore. |
| **Undo Save** | – | Button of the revert dialog; separate mode of the same routine; exact behaviour open (see [non-destructive editing](../storage/non-destructive-editing.md)). |
| **Hold** | Kijelölés megtartása | Keeps the selection in the *picture tray*; it does not lock or protect files. |
| **Tag** vs **Name Tag** | Címke vs Névcímke | *Tag* = keyword (yellow tag icon; text stored in the image for JPEG); *Name Tag* = face with a person assigned (`faces=` in the ini). Both are "tags" in casual speech. |
| **Caption** vs **Description** | Képfelirat vs Albumleírás/Mappaleírás | Caption belongs to a photo; description to an album or folder. |
| **Star** | Csillag | A photo flag, not a rating (Picasa has only on/off). |
| **Sync to Web** | – | Keeps a Web Album in step with the local album; needs the account and is dead since 2016. |
| **Straighten** | Kiegyenesítés | Rotates by a small angle to level the horizon (the editor then crops to the straightened area `I`). |
| **Fill Light** | Derítőfény | Lifts shadows; stored as the first value of `finetune2`. |
| **Neutral Color Picker** | Alapszínválasztás | Eyedropper that sets white balance from a grey point. |
| **Retouch** | Retusálás | Dust/blemish healing brush; creates a JPEG copy for RAW files `S[WEB]`. |
| **Warmify**, **Filtered B&W**, **Graduated Tint**, **Radial Tint** | Melegítés, Szűrt FF, Színátmenet, Sugaras árnyalás | Effect names; *Tint*, *Glow* are the older versions of effects that were redone. |
| **Geotag** | Geocímkézés | Assigns GPS coordinates to a photo (`lat`/`long` columns; see [places](../features/places-and-geotagging.md)); the Google Earth based geotag commands are disabled under Wine. |
| **Move to New Folder** | Áthelyezés új mappába | Moves the *files* on disk, not just a virtual grouping. |
| **Remove from Picasa** / **Delete from Disk** | – | The first only removes a folder from the library; the second deletes the files (to the Recycle Bin when one exists, after a confirmation unless *Delete from disk without confirmation* is ticked in Options). |
| `IDS_PERSIST_ERR` "Error persisting: %d" | "Fennálló hiba" | The Hungarian translation reads "persistent error": the English "persisting" means *writing the database to disk*. |

## Open questions

1. Origin and meaning of the "yt" prefix and of the code name *Slingshot* (the Photo Viewer) beyond the file-name evidence.
2. Whether `uid64` equals any other documented key.
3. The exact set of Picasa 3 UI strings that differ between Windows and Mac.
