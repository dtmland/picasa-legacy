# Supported file types

Which files Picasa 3 shows, how it classifies them, which are on or off by
default, what the **Options ▸ File Types** tab controls, and what the numeric
`filetype` code in the database means. This page corrects and extends the seed
list in [`overview.md`](../../overview.md) §6.3.

```text
Status: Draft
Applies to: Picasa 3.9.141.259 (Windows); Google Help text for 3.x on Windows and Mac
Sources: [OVW], [SUP], [PPY], [XKI], [WEB]
```

Related pages: [architecture](architecture.md) (claims #21–#27),
[platforms](platforms-and-editions.md), [glossary](glossary.md),
[PMP tables](../storage/pmp-tables.md), [thumbindex.db](../storage/thumbindex-db.md),
[options dialog](../gui/options-dialog.md), [import](../features/import.md),
[movie](../features/movie.md).

## 1. Summary

| Family | Extensions Picasa scans (union of Google Help and the executable) | On by default | Notes |
|---|---|:---:|---|
| JPEG | `.jpg` `.jpeg` `.jpe` | always | no switch exists; the tab header reads "Display JPEG files and:" |
| BMP | `.bmp` | yes | `SupportBMP` |
| GIF | `.gif` | **no** | `SupportGIF`; **not animated** (Google Help) |
| PNG | `.png` | **no** | `SupportPNG` |
| TGA | `.tga` | **no** | `SupportTGA` |
| TIFF | `.tif` `.tiff` | yes | `SupportTIF` |
| WebP | `.webp` | yes | `SupportWEBP`; present in 3.9 although absent from Google's list |
| Photoshop | `.psd` | yes | `SupportPSD` |
| RAW | 27 extensions (§4) | yes | `SupportRAW` |
| Video | `.avi .divx .mpg .mpeg .asf .wmv .mp4 .m4v .3gp .3g2 .mov .mod .tod .mmv .m2t .m2ts .mts .mkv .ty .tp .ts .m2v` (+ `.ogv`) | yes (OS-dependent) | `SupportMovies`; `.mov` additionally needs QuickTime (`SupportQuicktime`) |
| Audio | `.mp3 .wav .wma .ogg` | **no** | `SupportAudio`; hidden, no checkbox in the tab (`I`) |
| Other | `.url`, `.pal`, `.txt`, `.cpp .h .cc .htm …` | n/a | internal types (see §2); not photos |

Confidence: `S[SUP, PPY]`. The video, audio and "other" rows come from the
executable's tables (§2), not from Google's documentation.

## 2. The two tables inside the executable

`Picasa3.exe` contains two extension tables that were read directly from the
binary `S[PPY:picasa-idorend-viselkedes.md, pmp-database.md]`.

### 2.1 The 73-entry extension → type-code table

Located at `0x00d33418`, searched by the function at `0x00a4c140`: it takes the
text after the **last dot**, compares it case-insensitively with each table key
(`__strnicmp`, **prefix match** on the *input's* length, so `.j` matches
`.jpg`), returns the code of the first hit, `0` for empty input and `−1`
for no match. The reverse lookup is at `0x00a4c6e0`.

| Code | Extensions |
|---:|---|
| 2 | `.jpg .jpe .jpeg` |
| 3 | `.gif` |
| 6 | `.bmp` |
| 7 | `.psd` |
| 8 | `.avi .divx` |
| 9 | `.mov .mp4 .3gp .3g2 .m4v` |
| 10 | `.mpg .mpeg .ty .mts .m2t .m2ts .mmv .mkv .mod .tod .tp .ts .m2v` |
| 11 | `.wmv` |
| 12 | `.asf` |
| 13 | `.tif .tiff` |
| 14 | `.png` |
| 15 | `.mp3` |
| 18 | 27 RAW extensions (the table holds them; only `.raw .crw .cr2 .nef .dng` are named in the sources) |
| 21 | `.url` |
| 22 | `.tga` |
| 27 | `.txt` |
| 28 | `.cpp .h .htm .html .css .js .py .rc` |
| 29 | `.ogg .ogv` |
| 31 | `.webp` |

### 2.2 The 30-branch file-type switch

At `0x004fadb0` (jump table `0x004fb948`), built by `0x004e04a0` from the
twelve `Support*` preferences; each branch registers extensions through
`0x004fa590` into a list the scanner and the watcher compare against
(`0x004e2cc0`). The *stored* type value is the branch index **+ 2** (ten
independent matches against real databases).

| Branch | Extensions registered | Stored type |
|---:|---|---:|
| 0 | `.jpg .jpeg .jpe` | 2 |
| 1 | `.gif` | 3 |
| 4 | `.bmp` | 6 |
| 5 | `.psd` | 7 |
| 6 | `.avi .divx` | 8 |
| 7 | `.mov .mp4` | 9 by the +2 rule (but see §2.3) |
| 8 | `.mpg .mpeg .ty` | 10 |
| 9 | `.wmv` | 11 |
| 10 | `.asf` | 12 |
| 11 | `.tif .tiff` | 13 |
| 12 | `.png` | 14 |
| 13 | `.mp3` | 15 |
| 14 | `.wav` | 16 |
| 15 | `.wma` | 17 |
| 16 | dynamic list (filled by `0x00a4c720`) – the RAW extensions | 18 |
| 17 | `.pal` | 19 |
| 19 | `.url` | 21 |
| 20 | `.tga` | 22 |
| 25 | `.txt` | 27 |
| 26 | `.cpp .h .cc` | 28 |
| 27 | `.ogg` | 29 |
| 29 | `.webp` | 31 |
| 2, 3, 18, 21, 22, 23, 24, 28 | shared base case – **no extensions registered** | 4, 5, 20, 23, 25, 24, 26, 30 |

### 2.3 Where the two tables and the real data disagree

* **`.mp4` is stored as type 10, not 9.** Both tables give 9 for `.mp4`
  (branch 7 + 2 = 9; table code 9), yet in two real catalogues every sampled
  `.mp4` (1 770 + 17 files), `.mpg` (872) and `.mts` (3) carries **10**, and no
  type 9 row was observed `S[PPY:pmp-database.md]`. The PPY text itself
  marks the branch-7 row "10 ✔ measured" although 7 + 2 = 9. The xkikeg
  decoder (§3) names 9 "Mpeg4" and 10 "H264" (both with "??"), which fits
  H.264-in-MP4 being classified as 10 *by content*, but that is an inference `I`.
  **Rule for readers:** treat 8–12 as "video of some kind" and do not rely on
  9 vs 10.
* The 73-entry table lists more video containers (`.mkv .mod .tod .mmv …`) than
  the switch (only `.avi .divx .mov .mp4 .mpg .mpeg .ty .wmv .asf`). Which table
  the scanner consults for the *Movies* switch is not fully traced; both exist
  in the same binary `?`.
* **Classification is by content, not by extension.** In a large catalogue 33
  files named `.png` are stored as type 2 (JPEG), 26 `.jpg` + 4 `.jpeg` as type 14
  (PNG), and two of the six WebP rows are named `.jpg`/`.png`. A file with no or an unknown
  extension is classified as **1000** by `0x004e2c40` `S[PPY]`.

## 3. The `filetype` code on disk

Two places hold the code: the `filetype` column of `imagedata` (`u32`, the
second column after `parent`; see
[PMP tables](../storage/pmp-tables.md)) and the `type` field of each
`thumbindex.db` row ([thumbindex.db](../storage/thumbindex-db.md)). Values
measured on real databases `S[PPY:pmp-database.md]`:

| Code | Meaning | xkikeg `PicasaDB.hs` name | Verdict |
|---:|---|---|---|
| 0 | empty record (free slot) | `Empty` | agree |
| 1 | directory | `Directory` | agree |
| 2 | JPEG | `Jpeg` | agree |
| 3 | GIF | `Gif` | agree |
| 5 | **broken directory** (the walker could not process it) | `Directory` | partly: also a directory-like row |
| 6 | **BMP** | `Wbmp` | name differs: the executable's tables give `.bmp` → 6, not wireless BMP |
| 7 | Photoshop (`.psd`) | `Photoshop` | agree (table-based; not seen in catalogues) |
| 8 | AVI / DivX | `Avi` | agree |
| 9 | per the tables `.mov .mp4 …`; never observed | `Mpeg4` | unresolved (§2.3) |
| 10 | observed for `.mp4`, `.mpg`, `.mts` | `H264` | unresolved (§2.3) |
| 11 | WMV | – | not in xkikeg |
| 12 | ASF | – | table-based |
| 13 | TIFF | `Tiff` | agree |
| 14 | PNG | `Png` | agree |
| 15–17 | audio `.mp3`, `.wav`, `.wma` | – | table-based |
| 18 | any RAW (27 extensions) | `NikonRaw` ("not sure about other vendors") | xkikeg only saw Nikon; the code is for **all** RAW |
| 19, 21 | `.pal`, `.url` | – | table-based |
| 22 | TGA | – | measured (1 file) |
| 25 | **structural**, not a file format: it is produced by the switch's shared base case (branch 23, no extension); the walker groups it with directories and face templates; exact role unnamed | – | `S` |
| 27–29 | `.txt`, source-like files, `.ogg` | – | table-based |
| 30 | switch base case without extensions | `Xml` (0x1E) | xkikeg label unverified `?` |
| 31 | WebP | – | measured |
| 233 (0xE9) | – | `Empty` | seen only by xkikeg `?` |
| 1000 | unknown extension or no extension | – | classifier result `S[PPY]` |
| 1001 (`0x3E9`) | **face-template entry** in `thumbindex.db` – *not a file* (its parent field is not a parent slot; 412 rows = the 412 used slots of `facetemplatesV2_index.db`) | – | measured |

Notes: `Empty` and `Directory` rows are not photos. The folder "Adjust Date and
Time" setters accept only types `2, 3, 6–18, 21–24, 26, 27–29, 31` and `1001`
`S[PPY]`; the measured video types 8, 10 and 11 fall in that range, so videos
are ordinary catalogue items and count as "pictures" in the status-bar counters
`S[PPY:picasa-fo-ablak-elrendezes.md]`.

## 4. RAW formats

**Google's list** (Help article "Selecting file types", Windows and Mac)
`S[SUP: https://support.google.com/picasa/answer/15625]`:

| Maker | Extensions |
|---|---|
| Adobe | `.dng` |
| Canon | `.crw` `.cr2` |
| Casio | `.raw` |
| Fuji | `.raf` |
| Hasselblad | `.3fr` |
| Kodak | `.dcr` `.kdc` |
| Leica | `.dng` `.raw` |
| Minolta | `.mrw` |
| Nikon | `.nef` `.nrw` |
| Olympus | `.orf` |
| Panasonic | `.raw` `.rw2` |
| Pentax | `.pef` |
| Ricoh | `.dng` |
| Samsung | `.dng` |
| Sigma | `.x3f` |
| Sony | `.arw` `.srf` `.sr2` |

This list is more complete than the seed note (which stops at Ricoh and omits
Samsung, Sigma and Sony). The executable registers **27** RAW extensions in one
dynamic list (switch branch 16 / table code 18); the sources name only
`.raw .crw .cr2 .nef .dng`, so the full 27-name list is **not documented**
(open question 1).

**Decoding.** A **dcraw v9.19** derivative is embedded in `Picasa3.exe`
(function `0x008c07e0`, about 9 KB) with 265 lens names and a built-in AdobeRGB
profile `S[PPY:picasa-beepitett-konyvtarak.md]`. Newer camera models were added by
patch releases ("Updates to RAW support to include newer cameras", 3.9.137.x)
`S[WEB: Picasa release notes]`; Google also fixed memory-safety bugs in
RAW/TIFF/JPEG handling in that release.

**Preview and editing.** Whether Picasa shows the embedded camera JPEG first
is **not evidenced** `?`. Edits to a RAW file are recorded in the sidecar
`.picasa.ini` and the RAW file is never rewritten; actions that must change
pixels (red-eye, spot removal) produce a **JPEG** copy `S[WEB: Photography Stack
Exchange, 2010]` – cross-check against
[non-destructive editing](../storage/non-destructive-editing.md). RAW files
are classified as type 18 regardless of vendor.

## 5. Video and audio

* **Google's lists** `S[SUP]`: *for playback in Picasa* – `.mpg .mod .mmv .tod
  .wmv .asf .avi .divx .mov .m4v .3gp .3g2 .mp4 .m2t .m2ts .mts .mkv`; *for
  Movie Maker (Make a Movie)* – `.avi .asf .wmv .mpg .m2t .mmv .m2ts`.
* **Decoders are not shipped.** On Windows, thumbnails are made by the helper
  process `MovieThumb.exe` through DirectShow (null renderer, in-memory buffer,
  frame encoded to JPEG by libjpeg); whether a container works therefore depends
  on the DirectShow filters installed. `.mov` needs Apple QuickTime: `qtsupport.dll`
  loads `QuickTime.qts`, and the checkbox is greyed out and `SupportQuicktime` set
  to 0 when the QuickTime registry keys (`SOFTWARE\Apple Computer, Inc.\QuickTime\`,
  `SOFTWARE\Apple Inc.\Apple Application Support\`) are absent `S[PPY]`.
* **Default of the Movies switch is an OS check**, not a user choice: the
  registered default is true on Windows NT 5.1 (XP) or newer (`GetVersionExA`,
  `0x00981af0`) and false on 2000/9x `S[PPY:picasa-fo-ablak-elrendezes.md]`.
* **Observed in a Wine test profile** (single measurement, `I`): after the
  fixture's `.avi` was indexed with *Movies* on, a `.wmv` and an `.mp4` were
  stored but did not appear as tiles; the `.avi` row (type 8) was emptied when
  *Movies* was switched off. That points to codec/decoder dependence
  rather than a pure extension rule.
* **Movie thumbnails** and playback: see [movie](../features/movie.md);
  non-destructive trim uses ini keys `moviestart` / `movieend`.
* **Audio** (`.mp3 .wav .wma .ogg`) exists as internal types 15–17 and 29;
  `SupportAudio` defaults to 0 and the tab has no checkbox for it `I`.

## 6. The Options ▸ File Types tab

Reached through **Tools ▸ Options ▸ File Types** (Windows) or
**Picasa ▸ Preferences ▸ File Types** (Mac) `S[SUP]`. The Options window has eight tabs
(General, E-Mail, File Types, Slideshow, Printing, Network, Web Albums, Name
Tags). Measured on a clean Windows build (Wine) `S[PPY:picasa-fo-ablak-elrendezes.md]`:

| Row | Label (verbatim) | Preference | Default |
|---|---|---|---|
| header | "Display JPEG files and:" | – | – |
| 1 | `.BMP` | `SupportBMP` | on |
| 2 | `.GIF` | `SupportGIF` | **off** |
| 3 | `.PNG` | `SupportPNG` | **off** |
| 4 | `.TGA` | `SupportTGA` | **off** |
| 5 | `.TIF, .TIFF` | `SupportTIF` | on |
| 6 | `.WEBP` | `SupportWEBP` | on |
| 7 | `.PSD (Photoshop)` | `SupportPSD` | on |
| 8 | `RAW formats (Supported Formats)` – the words *Supported Formats* are a link | `SupportRAW` | on |
| 9 | `Movies (.AVI, .MPG, .ASF, .WMV)` | `SupportMovies` | computed (OS check) |
| 10 | `Quicktime Movies (.MOV)` | `SupportQuicktime` | computed; **unchecked and disabled** without QuickTime |

Preferences live in the registry under `…\Picasa2\Preferences\`; defaults are
registered at `0x006e0cb0`. Behaviour:

* **Disabling a type** removes its records from the in-memory catalogue and
  sends a change notification; it does **not** delete photo files and, as far
  as the sources show, does not delete the database rows (`0x004fb9c0`).
* **Enabling a type** queues a re-scan on the scanner thread
  (`0x004efb40` → `0x004e31a0`); the OK button is not blocked.
* The switches are read by four places: the **File ▸ Open filter**
  (`CAcquireUI::picsfilter`, `picsmovfilter`, `allfilesfilter`; `0x00520220`),
  the import/acquire mask (`0x0051ceb0`), the table builder (`0x004e04a0`) and
  the start-up database branch (`0x004183c0`), plus the watcher comparison.
* **GIF/PNG/TGA are not a plain gate:** a real catalogue with `SupportPNG` = 0
  nevertheless contains 125 PNG files and 206 BMP; whether the folder
  *scanner* consults the mask is open `?`. Measured extension mix of a
  2 776-photo catalogue: 2 416 `.jpg`, 206 `.bmp`, 125 `.png`, 17 `.mp4`, 8
  `.jpeg`, 3 `.tif`, 1 `.webp`.
* Windows and Mac keep separate, nearly duplicated checkbox lists.
* Exclusions independent of type: `runtime\filters.txt` and the hard-coded folder
  names `thumbs`, `RECYCLER`, `Originals`, `.picasaoriginals` (see
  [library and folders](../features/library-and-folders.md)).

## 7. Limits

* **No maximum image dimension, megapixel or file-size limit for local files**
  appears in Google's documentation or in the analysed binary; none is
  documented here `?`.
* **Upload limits** (Web Albums / Google+ Photos): Google's 3.9.137 release
  notes mention "file size limits for uploads: 50 MB or 100 MP" `S[WEB: Picasa
  3.9.137 release notes, picasa.google.com/ver/…]`. The Web Albums service is
  retired (see [history](history-and-versions.md)).
* Practical limits (RAM for very large TIFF/PSD) are not sourced.

## 8. Corrections to the seed list (`overview.md` §6.3)

| Seed statement | Correction |
|---|---|
| ".jpg/.jpeg … always scanned" | Right; `.jpe` also. |
| ".gif … can be enabled in options" | Right (off by default); GIFs are **not animated** `S[SUP]`. |
| ".png … can be enabled in options" | Right (off by default) – but see §6: PNG files appear in real catalogues anyway. |
| Missing | `.tga` (off by default), `.webp` (on), `.jpe`. |
| RAW list stops at Ricoh | Add Samsung `.dng`, Sigma `.x3f`, Sony `.arw .srf .sr2`. |
| "mp4 supported in later builds" (video section) | All 3.9 builds' tables list `.mp4` and many other containers (§2, §5); support depends on the system decoders. |

## Open questions

1. The full list of the 27 RAW extensions registered in the dynamic list (call `0x00a4c720`); only five are named in the sources.
2. The true stored type of `.mp4`/`.mov`: 9 or 10, and what, if anything, writes 9.
3. Does the folder scanner consult the `Support*` mask for PNG/GIF/TGA (125 PNG catalogued with the switch off)?
4. Meaning of type 30 (xkikeg: `Xml`) and 233 (`0xE9`); whether `.pal`, `.txt` and source-file types ever appear in a user catalogue.
5. Whether the RAW viewer uses the embedded JPEG preview, and which RAW formats get a JPEG copy when edited.
