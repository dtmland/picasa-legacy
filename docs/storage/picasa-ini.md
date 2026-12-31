# The per-folder `.picasa.ini` file

The canonical specification of the small text file Picasa keeps in every image
folder it has stored something for: folder metadata, per-photo edits, stars,
captions, face rectangles and album membership. This page covers the *file*
(naming, encoding, grammar, sections, keys, parsing and writing rules). The
filter chain inside `filters=` is in [`filters-reference.md`](filters-reference.md); the
save/undo life cycle is in [`non-destructive-editing.md`](non-destructive-editing.md);
the binary encodings (`rect64`, 6-decimal floats, hex colours, variant-time
dates) are owned by [`data-encodings.md`](data-encodings.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [FBU], [P3M], [MSV], [IMG], [JFR], [OVW], [PPY], [WEB]
```

Confidence tags (`V` verified, `S` single source, `I` inferred, `?` unknown) are
explained in [`../00-conventions-and-sources.md`](../00-conventions-and-sources.md).
`[PPY:x.md]` means `docs/specs/x.md` of the PicasaPy repository; most of its
numbers come from a private corpus of **859** real `.picasa.ini` files (18,801
sections, 17,791 photo sections, 46,893 key lines, 1,178 distinct key names; the
name count is inflated because several key names embed user names or backup-set
names). They are quoted as "corpus" below.

## 1. What the file is

* A plain-text, INI-shaped file, one per folder, listing **only** what Picasa
  cannot or does not want to store inside the image files. It is the *portable*
  half of Picasa's metadata; the other half lives in the central database
  (`db3`, see [`pmp-format.md`](pmp-format.md), [`thumbindex-db.md`](thumbindex-db.md)).
  The database can be rebuilt from the ini files plus the metadata embedded in
  the images (EXIF/IPTC/XMP) `S[PPY:picasa-ini-format.md]`; the reverse is not
  true (§8).
* The file belongs to the **folder**, not to the library: moving a folder moves
  its history, copying the folder to another machine carries stars, edits and
  faces with it. Picasa never stores an absolute path inside it (a section
  header is a bare file name).
* Origin of the format: the first public description is Franz Buchinger's
  (Picasa 3.8, public domain) `[FBU]`; it was extended by commenters up to
  3.9.137 and by binary analysis `[PPY]` up to 3.9.141.

## 2. File naming, location, attributes

| Property | Value | Conf / source |
|---|---|---|
| Name (3.x) | `.picasa.ini` | V[FBU,OVW,PPY] |
| Name (very old versions) | `Picasa.ini` (no leading dot). Jeffrey Friedl's importer (v20110206.21) additionally looks for it "as old versions used that". No live sample exists in the corpus. | S[JFR] |
| Location | in the image folder itself; **one file per folder, never recursive** | V |
| Attributes | normally carries the Windows *hidden* attribute | S[OVW] |
| Original-copies folder | an extra `.picasa.ini` inside `.picasaoriginals/` (or the older visible `Originals/`), holding the **pre-edit** state of the saved pictures (see [`non-destructive-editing.md`](non-destructive-editing.md)). Same grammar, different semantics (§9.3). 52 such files in the corpus. | V[PPY] |
| Created when | lazily, when the first datum for any file or the folder is stored (star, caption, edit, face, folder name …). Folders in which Picasa never stored anything have none. | I |
| Timestamp role | the file's `LastWriteTime` is remembered per folder in the database and drives re-reading (§8.2). | V[PPY] |
| Companion lists | `starlist.txt` in `db3` also lists every starred file (absolute paths, CRLF); stars therefore exist twice | S[PPY:pmp-database.md] |

Naming rule for readers: look for `.picasa.ini` first, then `Picasa.ini`, and
treat both with the same grammar. A reader should not rely on the hidden bit
(copy tools drop it).

## 3. Encoding and line endings

| Aspect | Finding | Conf |
|---|---|---|
| Character encoding | **UTF-8** on English-language Windows. | S[FBU comments, 2022] |
| Other locales | A commenter assumes "a different encoding to support the character set for the file names"; this is unverified. A legacy, non-UTF-8 file containing `Nyári` exists in the corpus, so an ANSI code-page fallback is real. | ? |
| BOM | Files with a UTF-8 BOM exist in the wild. A strict parser must skip `EF BB BF`; `immich-go` does not (its first `[Picasa]` header is then not recognised and every key of that section is silently dropped, §10.4). | V[IMG,PPY] |
| `[encoding]` section | `[encoding]` + `utf8=1` is a header block that **only the export/CD-preparation writer** emits (the `option_inifile` mode used by "Gift CD"/backup-style exports): the literal `[encoding]\r\nutf8=1\r\n[Picasa]\r\n`. 0 of 859 ordinary folder files carry it. FBU commenters saw `encoding` among "sections seen in the wild", i.e. copies made by that path. Readers must accept and preserve it; its presence means "treat the rest as UTF-8". | V[PPY] / S[FBU] |
| Line endings | **mixed CRLF and LF in one file are normal.** The original writer emits `key=value\r\n` (format `"%s=%s\r\n"`). Files edited or merged by third-party tools contain LF. | V[PPY] |
| Final newline | not guaranteed | I |
| Section/key text | section headers contain file names in the same encoding as the values | I |

A key-agnostic *line-based* parse followed by a serialisation that re-emits
each line with its own ending is **byte-identical on all 859 corpus files**
`V[PPY]`; the round-trip algorithm in §11 is built on that.

## 4. Grammar

The grammar is a line grammar. Everything not matching a production is
"other" and must be preserved (§10).

```ebnf
file            = [ BOM ] , { line } ;
line            = ( section-header | key-line | comment-or-blank | other ) , EOL ;
EOL             = CR LF | LF ;                    (* lone CR not observed *)

section-header  = "[" , section-name , "]" ;       (* text between the first "[" and the LAST "]" on the line *)
section-name    = special-name | album-name | file-name ;
special-name    = "Picasa" | "Contacts" | "Contacts2" | "encoding"
                | "photoid" | "(null)" ;           (* also seen: legacy "LifeScape", §5.9 *)
album-name      = ".album:" , token ;              (* token = 32 lowercase hex digits *)
file-name       = 1*( any char except EOL ) ;      (* the physical name inside the folder, extension included *)

key-line        = key , "=" , value ;              (* split at the FIRST "=" *)
key             = 1*( any char except "=" , EOL ) ;(* may contain spaces: "BKTag My Backup Set-backuphash" *)
value           = *( any char except EOL ) ;       (* may contain "=" ";" "," "[" "]" and leading/trailing spaces; may be empty *)
comment-or-blank= *( SP | TAB ) | ( ";" | "#" ) , * any ;   (* comments: not produced by Picasa, tolerance only *)
other           = any line not matching the above ;
```

Typed value grammars used by the keys of §6 (`HEX` = `0-9a-f`, Picasa writes
lowercase):

```ebnf
rect64          = "rect64(" , 1*16 HEX , ")" ;       (* leading zeros stripped; left-pad to 16 digits before decoding *)
contact-id      = "0" | 1*16 HEX ;                   (* "ffffffffffffffff" = ignored face *)
face            = rect64 , "," , contact-id ;
faces-value     = face , { ";" , face } , [ ";" ] ;
token-list      = token , { "," , token } ;          (* albums= *)
geotag-value    = float6 , "," , float6 ;            (* latitude, longitude *)
rotate-value    = "rotate(" , digit , ")" ;          (* 0..3 *)
flipped-value   = "flipped(" , digit , ")" ;         (* bitmask 1=horizontal 2=vertical *)
star-value      = "yes" ;
filters-value   = { filter-entry } ;                 (* see filters-reference.md *)
filter-entry    = name , "=" , flag , { "," , param } , ";" ;
```

Structural facts that follow from the data:

* **Keys are not unique across the file** – the same key name appears in many
  sections. Within a section a key is expected once; whether Picasa ever
  writes a duplicate inside one section is `?`.
* **Values can contain `=`** (`filters=crop64=1,…`), `;` (filter chains, faces,
  `[Contacts2]` tokens) and `,`. Only the first `=` of a line separates key and
  value. A reader must therefore never split values further unless it knows the
  key's grammar.
* **Empty values exist** (`caption=`, `P2category=`, `[Contacts2]` `Name;;`).
  The original serialiser *removes or skips* a line whose value is empty
  when it writes, but it does read them `S[PPY]`.
* **No padding** around `=` is written. Tolerance of spaces around `=` by the
  original reader is `?`; third-party readers must not trim values (captions
  may legitimately start or end with a space) `S[IMG]` (it does not trim).
* **Order is not significant** – neither section order nor key order. Observed
  orders differ between files (`backuphash` before or after `filters`), so
  never depend on order; preserve it when rewriting (§11).
* **Case:** file names are physical names on a case-insensitive file system, so
  match section headers case-insensitively (exact match first, then case-fold)
  and keep the original spelling. The original key serialiser finds keys
  case-insensitively inside a section `S[PPY:picasa-ini-format.md]`. Filter
  *token names inside* `filters=` are **case-sensitive** and parsed more strictly
  (`filters-reference.md` §2).

## 5. Section kinds

| Section | Count in corpus | Role |
|---|--:|---|
| `[Picasa]` | 733 | folder (album) metadata, web-sync links |
| `[<file name>]` | 17,791 | one per photo/video file; edits, metadata |
| `[Contacts2]` | 244 | person id → name; local contacts |
| `[Contacts]` | 197 | person id → Picasa-Web contact reference |
| `[.album:<token>]` | 33 | user album (a collection of photos from any folder) |
| `[photoid]` | 17 | web photo id → file name map |
| `[(null)]` | few | blank, occasionally `albums=<token>`; an artefact |
| `[encoding]` | 0 (export path only) | `utf8=1` header |
| `[LifeScape]` | fossil | 2002 predecessor of `[Picasa]` (§5.9) |

### 5.1 `[Picasa]` – folder metadata

All keys optional. In the published examples `[Picasa]` comes first, then the contact
sections, then the photo sections `S[FBU]`; order is not significant.

| Key | Value grammar | Meaning | Example | Conf |
|---|---|---|---|---|
| `name` | text | folder display name shown in the library tree | `name=Harbour Walk` | V[FBU,IMG,PPY] |
| `description` | text | folder caption/description | `description=Default album for newly uploaded photos.` | V[FBU,IMG] |
| `location` | text | free-text place of the folder (set in the folder properties) | `location=City, State, Country` | V[FBU,IMG] |
| `date` | **OLE variant-time float**, `%f` = 6 decimals | the folder date (also stored in db column `albumdata_date`). Reader uses `atof`: an ISO date such as `2026-09-04` silently reads as `2026.0`. `0` is omitted; default sentinel `949998.0`. | `date=28653.387326`, `date=46269.390486` | V[FBU,PPY] |
| `category` | text | Picasa-2-era folder category | `category=Folders on Disk` | S[FBU,PPY] |
| `P2category` | text; may be empty | Picasa 3 category. Seen: `Folders on Disk`, `Downloaded Albums~<webuserid>`, `Projects (internal)`, `Exported Pictures`, `Hidden Folders` (showing it again writes back `Folders on Disk`), and ~139 user-defined classifications. If empty, `category` applies. | `P2category=Downloaded Albums~otheruserid` | V[FBU,PPY] |
| `<user>_lh` | decimal 64-bit id | the folder was uploaded to a Picasa Web album: `<web user name>_lh=<album id>` | `joedoe_lh=5620038667642797505` | V[FBU] |
| `name_lh` | decimal id | Web-album owner reference (the value is an id, the "name" is literal) | `name_lh=5593677179451574065` | S[FBU] |
| `link` | URL | Picasa Web Albums feed URL of the synced album (http/https). Preserve; do not rely on it (the service is gone). | `link=https://picasaweb.google.com/data/feed/back_compat/user/…` | S[FBU] |
| `contactsversion`, `frversion`, `gpsversion`, `colorspaceversion`, `rawversion` | integer | schema/analysis version counters (face recognition, geotag, colour space, RAW decoding). Named in the executable only; **no sample in the corpus**. Preserve if met. | – | ? |

### 5.2 `[Contacts]` – Web-linked people

```text
[Contacts]
d10a8325c557b085=joedoe_lh,cb989580bc43a91
```

`<person_id>=<user>_lh,<id>`. The left side is the 64-bit person id (16 hex),
the right side the Picasa-Web account tag plus the contact id (hex or small
integer) `S[FBU]`. Present when the user was signed in to a Google account.
Older files contain both `[Contacts]` and `[Contacts2]`; whether `[Contacts]`
is still *used* once `[Contacts2]` exists is `?` (open in the FBU thread).
Junk lines such as `05292=hsahp` (a reversed "BKTag All Pictures" string)
occur and are unexplained; preserve them `S[FBU]`.

### 5.3 `[Contacts2]` – local people

```text
[Contacts2]
1447b1ab3ef73a70=Alex Example;alex@example.invalid;
b8e4117cf1d6615b=Jordan Sample;;
```

`<person_id>=<full name>;<e-mail>;<gaia id>`.

* The reader demands **exactly three** `;`-separated tokens; otherwise the
  entry is dropped (the log message "unexpected number of tokens"). `Name;;`
  means empty e-mail and empty id `S[PPY]`.
* The id is written with `%I64x` – no zero padding, so a 15-digit id such as
  `632e71e2ffd6c6d` is normal `V`.
* A person is written here first, *then* referenced by `faces=`; if the contact
  write fails, the `faces=` line is not written `S[PPY]`.
* With `[Contacts2]` the ini is self-sufficient for names; `contacts.xml`
  (see [`contacts-xml.md`](contacts-xml.md)) is not needed to resolve them
  `S[FBU comment]`.
* A name containing `;` would break the three-token rule; how Picasa escapes it
  is `?`.

### 5.4 `[.album:<token>]` – user albums

```text
[.album:00f20de01a6ae500a676a7093fb00d53]
name=Birthday 2012
token=00f20de01a6ae500a676a7093fb00d53
date=2012-08-11T14:21:40+08:00
description=Optional text
location=City, State, Country
name_lh=5943079517704006497
```

| Key | Grammar | Meaning | Conf |
|---|---|---|---|
| `name` | text | album title | V[FBU,IMG,PPY] |
| `token` | 32 hex (md5-like, lowercase) | album id; repeats the header | V |
| `date` | **ISO 8601 with offset** (`2004-12-26T14:21:40+08:00`) | album date. *Not* a variant-time float, unlike `[Picasa] date`. | V[FBU] |
| `description` | text | album description | V |
| `location` | text | album place | V |
| `name_lh` | decimal id | Web-album owner reference | S[FBU] |

Photos reference albums with `albums=<token>[,<token>…]` in their own section.
Which folder's ini holds an album's section when its photos come from several
folders is unknown (`?`). **The manual
thumbnail order inside an album is not stored in the ini**: a drag-reorder leaves
the file untouched (measured); the real location is unknown, probably a db
file (`S[PPY:pmp-database.md]`, `?`).

### 5.5 `[photoid]`

```text
[photoid]
5593677297697706850=Filename.jpg
```

Web photo id to file name. Rare (17 files) and long. The ids in the published
sample have 19 digits, which cannot be a 64-bit *hex* number, so they are
**decimal** (unlike `IIDLIST_*`, which is hex) `I`. Meaning inferred from the lines `I`.

### 5.6 `[(null)]`

Usually empty; sometimes holds `albums=<32 hex>`. It looks like a photo
section whose file name was a null pointer when written, i.e. a bug artefact
`I`. Preserve; never create.

### 5.7 `[encoding]`

See §3. Single key `utf8=1`.

### 5.8 `[<file name>]` – photo and video sections

The bulk of the file. Header = the file's name inside the folder, e.g.
`[IMG_0001.JPG]`, `[2012-08-07 10.55.16.jpg]`, `[P7025200.ORF]`. Videos use the same
section type. Keys in §6. The section for a file exists while Picasa has data
for it; an image with nothing to store has none.

### 5.9 `[LifeScape]` (fossil)

A 2002-era file shows `[LifeScape]` with `date=37429.106389` and
`category=Other Pictures`: the ancestor of `[Picasa]`, proving that the
variant-time `date=` and the `category` key are the oldest parts of the format
`S[PPY:picasa-ini-format.md]`. Treat unknown section names as opaque and keep them.

## 6. Photo-section keys

Counts are line counts in the 859-file corpus where known. Write order in the
original serialiser, per photo: `caption → keywords → geotag → faces →
originhash → star → onlinechecksum → photoid → origloc`; edit keys are written
`flipped → rotate → filters → text → moddate` `S[PPY]`. Order on disk varies
(older files and files merged by tools differ); do not rely on it.

### 6.1 Metadata keys

| Key | Count | Value grammar | Meaning, rules | Example | Conf |
|---|--:|---|---|---|---|
| `star` | 3,095 | `yes` | the picture is starred. Absent otherwise (never `no`). Reader treats only exactly `yes` as true `S[IMG]`. | `star=yes` | V[FBU,IMG,PPY] |
| `caption` | 208 | text | caption. For **JPEG** Picasa stores it in IPTC (Caption-Abstract) and XMP `dc:description`; for **RAW and other non-JPEG** files it can only live here. In the `metaSave` sample a captioned JPEG has the caption in the database (`pmp.caption`), IPTC and XMP but **no** `ini.caption` line; in the one corpus measured, ini `caption=` lines were almost all web-synced items (see [`../features/tags-captions-and-stars.md`](../features/tags-captions-and-stars.md) §3). Empty value occurs. How a multi-line caption is encoded is `?`. | `caption=what is this` | V[FBU,P3M,MSV] |
| `keywords` | – | comma-separated list | tags; same JPEG-vs-other rule as caption (IPTC `Keywords` / XMP `dc:subject`). A keyword containing `,` and its escaping: `?`. Spaces inside keywords are legal. | `keywords=beer,empanadas,keyword with spaces` | S[FBU] |
| `albums` | 620 | comma-separated tokens | album memberships: each token names a `[.album:<token>]` section | `albums=65d12673f3b51e3fc3006f7cc3d01e54` | V[FBU,IMG] |
| `faces` | 4,973 | see §7.4 | face rectangles with person ids; 9,411 face entries | `faces=rect64(3f845bcb59418507),8e62398ebda8c1a5` | V |
| `geotag` | 84 | `<lat>,<lon>` as `%lf,%lf`, **exactly 6 decimals**, decimal point, `-` for S/W | location of the picture. The key is dropped if it does not have exactly two fields. See [`../features/places-and-geotagging.md`](../features/places-and-geotagging.md). | `geotag=33.770556,-84.293055` | V[FBU,PPY] |
| `hidden` | – | `yes` | picture hidden in the library (Picture > Hide). Hide writes, Unhide deletes the key. | `hidden=yes` | S[PPY] |
| `screensaver` | – | `yes` | picture selected for the Picasa screensaver; no live value known beyond `yes` | `screensaver=yes` | S[FBU] |
| `rating`, `suppress`, `bw`, `fix`, `albumlist` | – | unknown | key names that the ini *reader* recognises (reader group "metadata": `rating star caption keywords faces geotag albumlist hidden screensaver suppress onlinechecksum`; group "edits": `filters crop rotate bw fix text textactive backuphash`). `bw`/`fix` are Picasa-2-era edit keys, `albumlist` is the reader-internal name of `albums`. No sample or value format available. | – | ? |
| `width`, `height` | 172 | integer pixels | cached pixel size of the image. Why only some files carry it is unknown; safe to ignore, preserve when met. | `width=5184`, `height=3456` | S[FBU,PPY] |
| `edit_width`, `edit_height` | 0 | integer | in the executable only | – | ? |

### 6.2 Edit keys

All edit keys are rendered **non-destructively**: the image file is unchanged
until the user presses Save (see [`non-destructive-editing.md`](non-destructive-editing.md)).

| Key | Count | Value grammar | Meaning, rules | Example | Conf |
|---|--:|---|---|---|---|
| `filters` | 5,658 | `name=1[,param…];` repeated, no separator other than the trailing `;` | the **edit chain**; full catalogue in [`filters-reference.md`](filters-reference.md). Includes `crop64`, and for videos `moviestart`/`movieend`. Strict, case-sensitive; a bad entry aborts the rest of the chain. | `filters=enhance=1;crop64=1,45930000ba03defe;` | V |
| `redo` | 34 lines / 23 files | same grammar as `filters` | steps that were undone and can be redone. What triggers it is unknown: it never co-occurs with `originhash` and Save does not create it. Old files show legacy `unsharp` in it. | `redo=autocolor=1;` | S[FBU,PPY], trigger ? |
| `crop` | 761 | `rect64(<hex>)`; line omitted if the rect is zero | **mirror of the last `crop64=` in `filters`** (761 of 761). Legacy 5-int form `crop=%d,%d,%d,%d,%d;` is migrated on read to `crop64=1,<rect64>` (0 live samples). | `crop=rect64(6fc70000efa0ffff)` | V |
| `rotate` | 2,426 | `rotate(N)`, N = 0–3 (clockwise quarter turns) | quarter-turn rotation of the **original**; `rotate(0)` is written as the default and stays after rotating back. Values: `rotate(0)` 1,735 · `(1)` 451 · `(3)` 213 · `(2)` 27. Free-angle straightening is *not* here; it is `tilt` inside `filters`. | `rotate=rotate(1)` | V[PPY,FBU] |
| `flipped` | 0 | `flipped(N)`, bitmask 1 = horizontal, 2 = vertical, 3 = both | mirror. `N=0` is written as an **empty** value (so the line disappears). Application order is `image = rotate(flip(original))`. | `flipped=flipped(1)` | S[PPY] |
| `text` | – | length-prefixed block list, §7.5 | text overlays (the Text tool) | see §7.5 | V[FBU,PPY] |
| `textactive` | 173 | `0` / `1` | text overlay on/off. All 173 corpus lines are `0`; a measured text Apply on Picasa 3.9 wrote `text=` together with `textactive=1`, and Save writes `textactive=0|1` into the originals ini even for a picture without text `V[PPY]`. Does not trigger a `backuphash` refresh. | `textactive=1` | V |
| `moddate` | 181 | 16 lowercase hex = 8 bytes **little-endian FILETIME** (100 ns ticks since 1601-01-01 UTC) | modification time of the file as it was before the last Save; written into the *originals-folder* ini at Save and copied back by Undo Save. `1842276f6964dd01` = 2026-10-25 10:13:09 UTC; `8094e2826277cd01` = 2012-08-11 01:42:05 UTC. | `moddate=8094e2826277cd01` | S[PPY] (`FBU`: "unknown") |

### 6.3 Change-detection, identity and sync keys

| Key | Count | Value grammar | Meaning, rules | Conf |
|---|--:|---|---|---|
| `backuphash` | 14,700 | decimal integer 0–65535 | **a time-stamp fingerprint, not a content hash.** Writer `0x00454770`: `d = OLE date of local "now"` (double, days since 1899-12-30); split the 8 bytes of `d` into four little-endian 16-bit words `w0..w3`; `backuphash = w0 ^ w1 ^ w2 ^ w3`, written with `%d`. Re-stamped whenever rotate, caption, keywords, faces, crop, flipped or geotag change; **`textactive` does not**. Example: `d=46269.390486` → words `7ef1 7edc 97ac 40e6` → `55143`. | V[PPY] (formula measured), FBU: "not yet decoded" |
| `BKTag <set>-backuphash` | – | same number | per-backup-set copy, `<set>` is the set's display name (default localised: `My Backup Set`, `All Pictures`). Equality with plain `backuphash` means "backed up as of this change". See [`../features/backup.md`](../features/backup.md). Key contains spaces. | S[FBU,PPY] |
| `originhash` | 1,787 | 32 lowercase hex = `%016I64x(originfast)` + `%016I64x(originslow)` as concatenated **text** | content identity of the file **at first discovery**: `originfast` = first 8 bytes of MD5( uint32-LE(size) ‖ first min(size,16834) bytes ‖ last tail bytes ), tail = 16834 if size > 33668 else size − head; `originslow` = first 8 bytes of MD5(whole file); both read as little-endian u64. Save does **not** recompute it; it is disjoint from `.picasaoriginals` in the corpus (0 of 172). Picasa never reads it back by name. 91.7% of the owner's own folders reproduce it, 3/20 of `Downloaded Albums` (all mismatches fail on both halves). | S[PPY] (derived) |
| `onlinechecksum` | 380 | hex/opaque | checksum of the photo as uploaded to the web; not the pair of `originfast`; arrives with the web-download path | S[PPY] |
| `IIDLIST_<user>_lh` | 6,045 | 64-bit hex (≤16 digits) | the photo's id in the user's Picasa Web album (`<user>` = web user name, so the key name is data). Present on uploaded/downloaded pictures. The `_lh` suffix meaning is unknown. | V[FBU] |
| `photoid`, `origloc` | 0 | unknown | key names in the writer's per-photo order (`… onlinechecksum → photoid → origloc`); no sample, and the relation of `photoid` to the `[photoid]` section is unknown | ? |

### 6.4 Video keys

Videos have a normal `[file.avi]` section. Trim points are **not separate keys**:
they are entries of the `filters=` chain, `moviestart=<hex>;` and
`movieend=<hex>;` (UI "Start Point"/"End Point"), `%I64x`, unpadded, `0` = none,
free order. The 100-ns unit is probable but unconfirmed `S[PPY]`
(`filters-reference.md` §4.9; [`../features/movie.md`](../features/movie.md)).

## 7. Value micro-formats owned by this page

(Pure data encodings – `rect64`, float precision, colours, variant-time –
are specified in [`data-encodings.md`](data-encodings.md); only the one-line
reminders below are repeated.)

### 7.1 `rect64`

`rect64(<hex>)`: 64-bit value written as 1–16 hex digits; left-pad to 16, split
into four 16-bit words **left, top, right, bottom**, divide each by 65535 `V`
(the old community text says 65536; a full-width crop `…ffff` proves 65535).
`rect64(8c20842f6d7fed1)` (15 digits) decodes as
`(0.034211, 0.032258, 0.964233, 0.995392)`.

### 7.2 Variant-time date (`[Picasa] date`)

`days since 1899-12-30` as a double, printed `%f`: `date=41132.446875` =
2012-08-11 10:43:30 (local time `I`).

### 7.3 6-decimal floats

`%f` ⇒ exactly six decimals (`0.306743`, `-1.000000`, `33.770556`).

### 7.4 `faces=`

```text
faces=rect64(3f845bcb59418507),8e62398ebda8c1a5;rect64(9eb15e89b6b584c1),d10a8325c557b085
```

`faces-value = face { ";" face }`. Each face: `rect64`, a comma, a **contact id**:

| Contact id | Meaning | Frequency |
|---|---|--:|
| 15–16 hex digits | person; the key of an entry in `[Contacts2]` (or `[Contacts]`) | rest |
| `ffffffffffffffff` | the face was **ignored** by the user (corrected 2026-09 from an earlier "unconfirmed" reading; Rename writes a contact id; Un-ignore removes the line) | 1,995 |
| `0` | no person assigned | 696 |

* The rect hex part has 8–16 digits (16 in 8,612 of 9,411 cases): **left-pad to 16**.
* A face that was detected but not named and not ignored is **not written**
  (FBU: "when a face is detected but there is no suggestion, nothing will show up").
* Late Picasa 3.9 builds trust the database over the ini for faces
  (Jeffrey Friedl's importer from v20141120.58 reads the database "because
  modern Picasa versions did not always keep INI files up to date") `S[JFR]`.
* Neven Vision per-face feature data (`facerectdata`: `conf(%.3f),pan(%.3f),leye(..),reye(..),mouth(..)`)
  exists in the executable and in the db; it is **not** in the ini `S[PPY]`.
  See [`../features/faces-and-people.md`](../features/faces-and-people.md).

### 7.5 `text=` (text overlay)

```text
text=<nblocks>;<blocklen>;<textlen>;<text>;<font>;<geometry>;<style>;;<blocklen>;…
```

* Seven fields per block, then **two** terminating `;`. `<nblocks>` first, once.
* **Length-prefixed, not `;`-delimited**: the text may contain `;` – a newline is
  written as `&#010;`, which itself ends in `;`. Parse by `textlen`, not by
  searching for separators.
* `textlen` = **UTF-8 byte length of the decoded text** (newline = 1 byte).
* `blocklen = len(str(textlen)) + 1 + textlen + 1 + len(font) + 1 + len(geometry) + 1 + len(style) + 1`.
  Verified on an independent real sample (`text=1;136;11;sample text;Aharoni;…`): 2+1+11+1+7+1+35+1+76+1 = 136 `V`.
* `geometry = x,y,size,rotation` – four floats (`%f`): `x`, `y` normalised 0–1,
  the anchor is the text box's top-left; `x` relative to the image width; `y`
  and `size` relative to the image **height**; `size` = em-pixels ÷ image
  height (selectable sizes 8–96 ⇒ stored = value ÷ 360); `rotation` in **radians**.
* `style = v1,%u,%u,%f,%f,%f,%f,%u,%u,%u` – nine values after the version tag
  `v1` (older formats without `v1` are also read; only `v1` is written):

| # | Field | Meaning | Values seen |
|--:|---|---|---|
| 1 | fill colour | ARGB as unsigned decimal | `4294967295` (`ffffffff`), `4294899423` (`fffef6df`) |
| 2 | outline colour | ARGB as unsigned decimal | `4278190080` (`ff000000`) |
| 3 | constant | | `128.000000` |
| 4 | constant | | `1.000000` |
| 5 | outline weight | 0–1 (0.25 → 2 px, 0.5 → 6 px at the measured sizes; scales with em size, factor unmeasured) | `0.000000`, `0.250000`, `0.364486` |
| 6 | opacity slider | slider value stored **unchanged**, floored at 0.1; `n/256` values | `0.757813`, `0.878906` |
| 7 | font weight | 400 normal, 700 bold | `400`, `700` |
| 8 | packed | bits 8–15 = horizontal alignment (0 left, 1 centre, 2 right); bits 0–7 = fill mode (0 fill only, 1 outline only, 2 fill + outline); bits 16+ always 0 | `256`, `257`, `258`, `512`, `514` |
| 9 | flag word | base `0xC000` (49152); bit 0 = underline, bit 3 = italic; bits 14/15 unknown | `49152`, `49153`, `49160` |

A real sample: `text=1;136;11;sample text;Aharoni;0.279301,0.503929,0.033333,0.000000;v1,4294967295,4278190080,128.000000,1.000000,0.364486,0.878906,700,258,49152;;`
`[FBU]`. Details on the editor tool: [`../features/editing-tools.md`](../features/editing-tools.md).

## 8. Where each datum lives – ini, database, embedded metadata

| Datum | `.picasa.ini` | Central db (`db3`) | In the image file (EXIF/IPTC/XMP) | Notes |
|---|---|---|---|---|
| Star | `star=yes` | `starlist.txt` (+ internal flag; no `imagedata` column named `star`) | not known | both copies kept |
| Caption | `caption=` (primary for RAW/non-JPEG) | `imagedata.caption` | JPEG: IPTC Caption-Abstract + XMP `dc:description` | JPEG may have all three |
| Keywords/tags | `keywords=` (non-JPEG) | tag data (see [`pmp-tables.md`](pmp-tables.md)) | JPEG: IPTC Keywords, XMP `dc:subject` | |
| Faces | `faces=` + `[Contacts2]` | face-rect/ facerectdata in imagedata, `contacts.xml` | XMP regions only if the user enabled writing tags to XMP `S[FBU]` | db wins in late 3.9 `S[JFR]` |
| Geotag | `geotag=` | db fields (see [`pmp-tables.md`](pmp-tables.md)) | EXIF GPS when written to the file: `?` | |
| Edits (`filters`, `crop`, `rotate`, `flipped`, `text`) | yes – **only** persistent copy of the *recipe* | strings in the `imagedata` record (`filters`, `rotate`, `flipped`, `text`) | baked into pixels only after Save | |
| `backuphash`, `BKTag …` | yes | yes (same number) | – | |
| `originhash` | yes | `originfast`/`originslow` columns | – | |
| Folder name/description/date | `[Picasa]` | `albumdata_*` columns | – | `albumdata_date` = `date=` |
| Album membership | `albums=` + `[.album:]` | album tables ([`pmp-tables.md`](pmp-tables.md)) | – | manual order: not in ini |
| EXIF date taken, dimensions, thumbnails | `width`/`height` cache only | yes | EXIF | db-only mostly |
| Web-sync ids | `IIDLIST_*`, `<user>_lh`, `link`, `onlinechecksum`, `[photoid]` | yes | – | |
| Revertable flag, `edited`, `uid64` | no | `revertable`, `edited`, `uid64` | – | derived from originals folder |

The 44-field `imagedata` record knows from the ini only rotate, caption,
filters, backuphash, face rect and face data; everything else is db-only
`S[PPY:picasa-imagedata-rekord.md]`. See also
[`metadata-interop.md`](metadata-interop.md) and [`pmp-tables.md`](pmp-tables.md).

## 9. Life cycle

### 9.1 Who writes the file and when

The ini is written by one routine inside Picasa from the **database record**:
each time a photo's persistent state changes, its section is rewritten from the
record, key by key. Keys with empty values are skipped (removed), missing
keys appended at the section end, existing keys replaced in place.
Consequence: **unknown keys survive only if Picasa knows them** – the original
would drop an unknown key at the next rewrite `S[PPY]` (this is why a
third-party writer must be more conservative than Picasa, §11).

### 9.2 Changing the db from the ini (re-read / rebuild)

* The `LastWriteTime` of each folder's `.picasa.ini` is stored in
  `db3/albumdata_inisync.pmp` (PMP type `0x04`, u64 FILETIME, one row per
  folder). Preference `AlbumIniSync` (default 1) enables it. At the next folder
  scan, if the file is newer than the stored value the ini is re-read with
  *both* key groups (`flags = 3`: metadata **and** edits). 783 of 787 folders
  matched to ≤ 2 ms; 3 of the 4 mismatches had the ini newer `V[PPY]`. The
  image-file `mtime` is not part of this test.
* A **running** Picasa does not notice external ini edits until the *image
  file's* modification time changes; touching the image file made the edit
  appear immediately in an owner test `S[PPY, 2026-09]`. Treat the ini as an
  output file while Picasa is running.
* The same Picasa **overwrites** externally added keys the next time it writes
  that section (the section is re-emitted from the db record): measured by two
  single-variable tests `S[PPY]`.
* After deleting `db3` Picasa rebuilds it from the ini files plus embedded
  metadata `S[PPY]`. A user who restored old inis from backup could not get
  albums to refresh `S[FBU]` (unanswered).
* `FindFirstChangeNotificationW` (recursive) wakes the scanner when files change.

### 9.3 Section lifecycle for a file

| Event | Effect on the ini | Conf |
|---|---|---|
| first datum stored (star, caption, edit …) | section appended; most sections also carry a `backuphash` (14,700 stamps for 17,791 sections) | I |
| edit applied (Apply in an editor tool) | `filters=` (and `crop=`, `text=`, … ) is written **immediately**, before any Save; `backuphash` re-stamped; key order inside the section is not stable (job measurement: tilt Apply → `backuphash` + `filters`, file bytes unchanged) | V |
| **Retouch** / **Red-eye** Apply | the pixels are **baked into the file at Apply** (`.picasaoriginals/` copy and originals-ini section created at once); the main section keeps `backuphash` (+ `filters=retouch=1;`) | V (Retouch measured), S (Red-eye) |
| **Save** to disk | the previous `filters`/`crop`/`rotate`/`flipped`/`moddate`/`width`/`height`/`text`/`textactive` are copied to the section of the same file name in `.picasaoriginals/.picasa.ini`; the folder's section keeps only `backuphash` (job measurement: `backuphash=45837`, no `filters`, no `redo`). There is no "saved" flag in the ini. | V |
| **Undo Save** (editor button) | the chain, `text`, `textactive`, `moddate` move back from the originals ini to the folder's section, `backuphash` is re-stamped, the file is restored from `.picasaoriginals/` (bytes and mtime), the backup copy is deleted and the originals ini is emptied (file remains, 0 bytes); the edit stays live | V (measured for tilt/text), S (other chains) |
| **File ▸ Revert** | enabled only for revertable pictures; same restore path as Undo Save in the binary; differences unmeasured | S[PPY] |
| **Undo All Edits** | `filters=` removed (red-eye/retouch/picnik tokens stripped first), `backuphash=` added (measured: only `backuphash=37968` left) | S[PPY] |
| **Move to a new folder** inside Picasa | the section is copied to the destination folder's ini (stars, edits, faces, `albums=` come along) and removed from the source's ini; the old folder, even when empty, is not deleted; companion `.THM` follows | S[PPY:picasa-menu-parancsok-viselkedes.md] (strong) |
| **Rename** (F2, `rename.fen`) | whether the section header is renamed is not documented; a tool that renames files should rename the section too | ? |
| **Delete from Disk** | section removal: not documented | ? |
| file removed/renamed **outside** Picasa | probably leaves an orphan section; the library treats files, not sections, as authoritative | I |
| Save a Copy / export | **no ini is written** (measured); the copy inherits `originfast` in the db only | V[PPY] |

An `[Picasa]` section is created when the folder gets a name/date or is
uploaded; `[(null)]` and empty file sections show that blank sections are
tolerated.

## 10. Parsing algorithm and tolerance rules

### 10.1 Algorithm

```text
parse(bytes):
  text   <- decode(bytes)               # BOM-strip first; try UTF-8, else fall back to the ANSI code page
  doc    <- empty ordered document      # list of Line records, each keeps raw text + its own EOL
  cur    <- PREAMBLE                    # keys before any header are kept as "preamble"
  for raw_line in split_lines(text):    # split on LF; strip one trailing CR into the Line's EOL
      s <- raw_line
      if blank(s) or s starts with ";" or "#":     keep as Trivia; continue
      if s starts with "[" and contains "]":
            name <- s[1 : last index of "]"]       # NOT the first "]"  (see 10.3)
            cur  <- doc.section(name, create=True) # case-insensitive lookup, merge duplicates
            record header line; continue
      eq <- index of first "=" in s
      if eq > 0:  cur.add_key(s[:eq], s[eq+1:], raw)  # no trimming of the value
      else:       cur.add_other(raw)                  # e.g. "05292" junk without "="
  return doc
```

### 10.2 Typed read rules

* Look up keys case-insensitively; return the **last** occurrence if a key is
  repeated (the behaviour of the only third-party reader that defines it, `[IMG]`;
  the original is `?`) but keep all lines.
* `star`: true only for `yes`. `rotate`/`flipped`: regex `^rotate\((\d)\)$`; ignore
  anything else. `faces`: split on `;`, drop empty items, split each item at the
  last `,`; left-pad the rect. `albums`/`keywords`: split on `,`, keep case, drop empty items.
* `filters`/`redo`: parse with the strict chain parser of
  [`filters-reference.md`](filters-reference.md), but **retain the raw string** –
  an entry the parser rejects must still survive a write.
* `[Contacts2]` value: split into exactly three tokens at `;`; otherwise keep the
  raw line and show no contact.
* `[Picasa] date`: parse as float; if it contains `-` or `T` it is probably an
  ISO date from a third-party writer: treat as invalid (Picasa would read it
  as `2026.0`).
* Header spelling of the file name stays as found; match photos by
  case-insensitive file name.

### 10.3 What real files do that a strict parser chokes on

| Real-world input | Naive result | Rule |
|---|---|---|
| **Duplicate section** (the same `[IMG_0001.JPG]` twice) | `immich-go` **panics** ("unexpected duplicate picasa.ini section"); `picasa3meta` resets the section's keys and lists its name twice | merge into one logical section; later keys win; on write keep each line's position (§11) |
| **Duplicate key** inside a section | last wins in `[IMG]` | keep all lines, report the last |
| **Header without `]`** (truncated file) | `immich-go` slices at index −1 → panic | treat as an ordinary line |
| `[` or `]` **inside a value** (`caption=foo [bar]`) | `picasa3meta` regex `(?<=\[)[^\]]+` mistakes the line for a section header | a header must **start** the line and end with `]`; values never start a line |
| **File name containing `]`** (`[pic [1].jpg]`) | first-`]` parsers cut the name | use the last `]`; round-trip raw line (`?` how Picasa writes it) |
| **UTF-8 BOM** | `immich-go`: first header unrecognised, its keys dropped (section = "") | strip BOM, remember to re-emit it |
| **CRLF/LF mixture** | `bufio.ScanLines` copes; hand-written splitters leave `\r` in values | strip exactly one trailing `\r` per line and remember it |
| **Lines before the first header** | `picasa3meta` raises `IniStructError` | keep as preamble |
| **`[encoding]`/`[photoid]`/`[Contacts2]`/`[.album:…]` treated as files** | `immich-go` treats every unknown header as a file section | ignore sections that are not photos when looking up files |
| **Empty values** (`caption=`) | `key = ""` | allowed; do not delete the line on read |
| **Values with `=` or `;`** | split at the wrong `=` | split only at the first `=` |
| **Non-UTF-8 bytes** (legacy ANSI) | decode exception | fall back to the ANSI code page / latin-1 and remember the encoding; never re-encode silently |
| **Variable-length `rect64`** (15 digits) | wrong decode | left-pad to 16 |
| **ISO date in `[Picasa] date`** | read by Picasa as 2026.0 | never write one |
| **Version-specific junk** (`05292=hsahp`) | – | preserve as "other" |

### 10.4 Behaviour of the archived third-party parsers (for reference)

* **`immich-go` (Go, `[IMG]`)** – line parser: empty lines skipped, `[` starts a
  header with name `line[1:indexOf("]")]`, key/value split at the first `=`
  (requires position > 0), values not trimmed, later duplicate key overwrites.
  Reads only `[Picasa]`/`[.album:…]` `name`, `description`, `location` and per-file
  `star == "yes"`, `caption`, `albums` (split on `,`).
* **`picasa3meta` `iniinfo.py` (Python 2, `[P3M]`)** – regex header detection on every
  line (see above); for `faces` resolves names via `contacts.xml`; for `crop`
  parses `rect64(hex)` and divides by `0xffff`, yielding `cropxy`; docstring
  example `[IMG_0001.JPG]\nbackuphash=11776\ncaption=what is this`.
* **`metaSave` (`[MSV]`)** – prints `ini.crop=rect64(8c20842f6d7fed1)`,
  `ini.cropxy=0.034211,0.032258,0.964233,0.995392` and the `ini.filters`/`pmp.filters` equality.

## 11. Round-trip-safe writing algorithm

A writer that edits a user's real files must be *more* conservative than Picasa
(which drops unknown keys). Rules:

1. **Line model.** Keep every physical line as `(raw text, own EOL)` plus a
   parsed view. Unchanged lines are re-emitted byte for byte. This alone
   reproduces all 859 corpus files exactly.
2. **Edit only what you change.** To set `key` in section `S`: find the first
   line of `S` with that key (case-insensitive); replace **only the value part**
   of that line, keep the key's original spelling and the line's EOL. If absent,
   append `key=value` after the last key line of `S` (before any trailing blank
   lines), using the file's dominant EOL (CRLF if in doubt – Picasa's own).
3. **Remove** a key by deleting its line(s) (Picasa omits empty values rather than
   writing `key=`). Remove a section only when it has no remaining non-blank lines
   *and* it is one Picasa would not keep (never remove `[Picasa]` with unknown keys).
4. **New sections** go after the last photo section, before `[.album:…]` blocks
   if the file has them (any order is legal; this one mirrors typical files).
5. **Preserve** unknown keys, unknown sections, junk lines, comments, blank lines,
   section order and key order, BOM, encoding, final-newline state.
6. **Duplicate sections:** never merge on disk; write into the *first* section with
   that name (case-insensitive).
7. **Typed output:** `rotate(N)`, `flipped(N)` (omit when 0), `rect64(%llx)` (no
   padding), floats `%f` (6 decimals), booleans `yes`, `geotag=%lf,%lf`.
8. **Change detection.** After any edit Picasa would also re-stamp `backuphash`
   (§6.3 formula). A third-party writer should do the same so a running Picasa or
   a backup tool sees a changed fingerprint, and set the file's mtime to "now" so
   the `albumdata_inisync` check fires on the next cold scan. A running Picasa
   needs the image file touched too (§9.2) and may overwrite you.
9. **Atomicity.** Write to a temp file in the same folder, flush, rename over
   `.picasa.ini`; keep the hidden attribute.
10. **Never** write `[encoding]` into an ordinary folder, an ISO `[Picasa] date`,
    or `filters` entries with non-canonical case.

Edge test list for implementers: BOM + CRLF mix; duplicate sections; `[x]` in a
caption; empty `caption=`; 15-digit `rect64`; `faces` with `0` and
`ffffffffffffffff`; `filters=` with an unknown token followed by a valid one;
`text=` with a `;` in the text; key with spaces (`BKTag …`); a 15-digit contact
id; UTF-8 file name; `flipped=` empty.

## 12. Annotated examples (synthetic)

All values are invented. `…` marks omissions. Lines are CRLF in real files.

### 12.1 An ordinary folder with edits

```ini
[Picasa]
name=Harbour Walk
location=Lisbon, Portugal
description=Sample folder
date=41132.446875
[IMG_0001.JPG]
star=yes
filters=autolight=1;crop64=1,6fc70000efa0ffff;sepia=1;
crop=rect64(6fc70000efa0ffff)
rotate=rotate(1)
backuphash=21547
[IMG_0002.JPG]
filters=enhance=1;finetune2=1,0.444444,0.000000,0.000000,00000000,0.000000;
backuphash=60112
[IMG_0003.JPG]
caption=Sunset
keywords=harbour,evening
geotag=38.706944,-9.136111
originhash=033f1132c87469f2bb7c5f4e41c18e6b
backuphash=11776
[P7025200.ORF]
caption=RAW file: the caption can only live here
star=yes
backuphash=36003
```

* `[Picasa]`: folder name/place/description; `date` is a variant-time float
  (2012-08-11 10:43), **not** ISO.
* `IMG_0001.JPG`: starred; three-step chain (`autolight`, crop, `sepia`); `crop=`
  mirrors the last `crop64`; rotated 90° clockwise; `backuphash` is the
  time-stamp XOR of the last change.
* `IMG_0002.JPG`: `finetune2` with fill 0.444444 and neutral colour `00000000`.
* `IMG_0003.JPG`: caption/keywords/geotag also exist in IPTC/XMP/EXIF of the JPEG;
  `originhash` is the 32-hex text concatenation (first-discovery content id).
* `P7025200.ORF`: for RAW the ini is the only place for caption.

### 12.2 People, albums and web links

```ini
[Picasa]
P2category=Downloaded Albums~otheruserid
joedoe_lh=5620038667642797505
name_lh=5593677179451574065
link=https://picasaweb.google.com/data/feed/back_compat/user/otheruserid/albumid/…
[Contacts]
d10a8325c557b085=joedoe_lh,cb989580bc43a91
[Contacts2]
1447b1ab3ef73a70=Alex Example;alex@example.invalid;
632e71e2ffd6c6d=Jordan Sample;;
[.album:00f20de01a6ae500a676a7093fb00d53]
name=Birthday 2012
token=00f20de01a6ae500a676a7093fb00d53
date=2012-08-11T14:21:40+08:00
description=Example album
[photoid]
5593677297697706850=IMG_0010.JPG
[IMG_0010.JPG]
albums=00f20de01a6ae500a676a7093fb00d53,65d12673f3b51e3fc3006f7cc3d01e54
faces=rect64(3f845bcb59418507),1447b1ab3ef73a70;rect64(8c20842f6d7fed1),ffffffffffffffff;rect64(18fe0cc96f9357f5),0
IIDLIST_joedoe_lh=4dfe636c9cf4c302
onlinechecksum=0a1b2c3d4e5f6071
backuphash=40037
BKTag My Backup Set-backuphash=40037
```

* The `[Picasa]` block marks a folder downloaded from another user's web album
  (`P2category`), with Web album ids (`<user>_lh`, `name_lh`, `link`).
* `[Contacts]` and `[Contacts2]` coexist as in old files; `Jordan Sample;;` has no
  e-mail and no Gaia id; its id has only 15 hex digits (unpadded `%I64x`).
* `[.album:…]` has an ISO date with offset (contrast `[Picasa] date`).
* The photo lists two album tokens (only the first has a section here – a token
  without a section is legal when the album lives in another folder's ini).
* `faces=` holds three faces: a named person, an **ignored** face
  (`ffffffffffffffff`, 15-digit rect) and an unassigned face (`0`).
* `BKTag …-backuphash` equals `backuphash`: the picture is up to date in the
  backup set "My Backup Set".

### 12.3 Export-prepared folder with text, video trim and redo

```ini
[encoding]
utf8=1
[Picasa]
name=Export sample
[IMG_0020.JPG]
filters=autocolor=1;Vignette=1,35.000000,1.400000,0.000000,00000000;
redo=enhance=1;
text=1;134;11;Summer 2012;Arial;0.100000,0.800000,0.050000,0.000000;v1,4294967295,4278190080,128.000000,1.000000,0.250000,0.878906,700,258,49152;;
textactive=1
backuphash=2025
[CLIP_0001.AVI]
filters=moviestart=1c9c380;movieend=bebc200;
moddate=8094e2826277cd01
backuphash=777
```

* `[encoding]`/`utf8=1`: the export-writer header. Normal folders have none.
* `redo=enhance=1;`: an undone step; the chain in `filters=` no longer contains it.
* `text=…`: one block; `textlen` 11 = bytes of `Summer 2012`; `blocklen` 134
  (verified by the formula in §7.5); fill `ffffffff`, outline `ff000000`, outline
  weight 0.25, opacity 0.878906, bold (700), centred + fill-and-outline (258 =
  `0x102`), flag word `0xC000` (no underline/italic).
* The AVI section stores trim points as `moviestart`/`movieend` chain entries,
  3 s and 20 s if the 100 ns unit is right (unconfirmed); `moddate` is
  a FILETIME in little-endian hex (2012-08-11 01:42:05 UTC).

## 13. Differences between sources (resolved here)

| Topic | Disagreement | Used here |
|---|---|---|
| `rect64` divisor | 65536 [FBU, OVW] vs 65535 [P3M, PDR, binary] | 65535 |
| `[Picasa] date` | seed notes imply an ISO-style value | variant-time float; ISO only in `[.album:]` |
| `ffffffffffffffff` | "unconfirmed suggestion" (earlier PPY, FBU TODO) vs "ignored face" (measured) | ignored face |
| `[encoding]` | listed as an ordinary section | export-path header only |
| `moddate` | "unknown" [FBU] | FILETIME LE hex [PPY] |
| `originhash` | "recorded at save" (earlier PPY) | recorded at first discovery (derived; later PPY) |
| `overview.md` §6.4 | `crop=rect(…)`, `filters=1`, a "saved" flag in the ini | `crop=rect64(<hex>)`, a `;`-terminated chain, no flag; see [`non-destructive-editing.md`](non-destructive-editing.md) §9 |
| `ini/format.md` / `overview.md` examples | `ini/format.md` shows `; comments` after values; `overview.md` §6.4 shows `crop=rect(6867,b9a,908c,ed64)` | neither is a Picasa form: values carry no trailing comments and the crop key is `crop=rect64(<hex>)` |

## 14. Open questions

1. Exact reader behaviour of the original for **duplicate sections/keys**, spaces
   around `=`, comment lines, over-long lines (`?`).
2. **Encoding on non-English Windows** (ANSI code page vs always UTF-8); who
   writes BOMs.
3. What produces `redo=`; whether `backuphash` participates in the revert
   decision; whether Picasa accepts an ISO `[Picasa] date`.
4. Unit of `moviestart`/`movieend` (100 ns suspected).
5. Value format of `screensaver`, `rating`, `bw`, `fix`, `suppress`, `origloc`;
   bits 14/15 of the text flag word.
6. Multi-line captions and keywords containing `,` or `;`: escaping.
7. How a **file rename or Delete from Disk** inside Picasa changes the ini;
   what Picasa does with orphan sections.
8. Where the **manual album order** is stored.
9. Whether `[Contacts]` is still used once `[Contacts2]` exists; meaning of the
   junk `05292=hsahp…` lines and the `_lh` suffix.
10. Whether Picasa writes face regions/GPS into the image file in addition to the ini
    (see [`metadata-interop.md`](metadata-interop.md)).
