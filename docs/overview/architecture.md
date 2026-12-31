# Architecture and claims audit

Two things on one page: **(1)** a claim-by-claim audit of the architectural
statements in the repository's seed notes ([`overview.md`](../../overview.md),
tag `OVW`), checked against the binary analysis of `Picasa3.exe` 3.9.141.259 and
the other sources; and **(2)** the architecture that the sources actually
evidence – process model, threads, UI engine, image pipeline, database engine,
scanning, network surface and bundled libraries.

```text
Status: Draft
Applies to: Picasa 3.9.141.259 (Windows build; Mac/Linux where stated)
Sources: [OVW], [PPY], [SBK], [XKI], [FBU], [JFR], [WEB]
```

The seed notes came from an AI notebook (see
[conventions](../00-conventions-and-sources.md#41-material-vendored-in-archive-the-starting-references)).
They read well but several statements are **not true of the shipped binary**.
The most consequential errors are: no OpenGL anywhere, folder watching through
`FindFirstChangeNotification` (not `ReadDirectoryChangesW`), heavy use of the
Windows registry, and a thumbnail cache that is a family of custom `*_0.db` /
`*_index.db` files rather than one `thumbs.db`.

Related pages: [history](history-and-versions.md),
[platforms](platforms-and-editions.md),
[supported file types](supported-file-types.md),
[glossary](glossary.md).

## 1. Claims audit of the seed notes

**Verdicts.** *Corroborated* – evidence confirms it. *Partly* – the core is
right, details are wrong, simplified or unproven. *Contradicted* – evidence
says otherwise. *Unverified* – no source either way (absence in an incomplete
index is not proof, see §2).

### 1.1 Rendering (seed §1, §1.1, §1.2)

| # | Seed claim | Verdict | Evidence and source | What the docs now say |
|---|---|---|---|---|
| 1 | Picasa used **OpenGL for all UI rendering**, not DirectX/GDI | **Contradicted** (`V[PPY]` for the negative on the shipped build) | No `wgl*`, `opengl32`, Direct3D or GLSL references in `Picasa3.exe`; no shader byte-code or `d3dx`/`glsl` traces (0 hits) although a class `ShaderImageOperation` exists `S[PPY:filterdesc-registry.md]`. The UI is drawn by an in-house engine (`ytWindow`/`ytFrameWindow` window classes, a `ytDrawNode` tree and a `ytSkia` rendering class on top of bundled **Skia**) `S[PPY:picasa-kollazs-felulet.md]`; text uses GDI metrics (`GetTextExtentExPointA`) plus pre-rendered `.ytf` font caches `S[PPY:picasa-respack-format.md]`. | §4.4 below; [GUI overview](../gui/README.md) |
| 2 | The photo grid is a **3D canvas, each tile an OpenGL quad** | **Contradicted / Unverified** | The 3D-looking timeline is a **software 2-D composite**: an image-processor in `CThumbDB` (`0x00423780`) and an affine blitter (`0x009e6df0`), at most 4 stacked sheets `S[PPY:picasa-idorend-bemutato-kutatas.md]`. No GPU texture path was found. | [timeline](../features/timeline.md) |
| 3 | It avoided "the slow Windows GDI" | **Partly** | GDI is still used for text measurement; bitmaps are composed in software (Skia raster) `S[PPY]`. DirectDraw is *probably* used for the slideshow overlay (unconfirmed `I`). | §4.4 |
| 4 | OpenGL 1.x/2.x made the graphics pipeline portable to macOS/Linux | **Unverified** (premise false) | No OpenGL in the Windows build. The Mac edition is a separate build whose internals were not analysed (see #8). | [platforms](platforms-and-editions.md#4-macos) |
| 5 | On Linux Wine translated **WGL→GLX**; hardware-accelerated pan/zoom/crossfade "at native speed" | **Contradicted** (premise) / unverified (performance) | There is no WGL traffic to translate. What *is* evidenced about Linux: the Linux Picasa is the Windows `Picasa3.exe` under Wine, detected via `wine_get_unix_file_name`; Make Movie and clip export are disabled (`LinuxNomovie`; lifted by the hidden pref `EnableLinuxMovie`); `ShowUnixPaths` defaults to 1; the `winedisable.txt` list disables update check, FTP publish, screensaver, Google Earth and Photo Viewer commands `V[PPY:picasa-linux-mod.md, picasa-menu-leltar.md]`; heise confirms "Windows build + Wine" `S[WEB]`. | [platforms §3](platforms-and-editions.md#3-linux-via-wine) |
| 6 | The Mac port **did not use Wine**; Google "initially tried a Wine wrapper" and discarded it | **Partly** | A native Mac edition exists (Picasa 3 for Mac, Intel, 2009-01-05) and shares the PMP formats (`SBK`, Mac 3.9.0.522); nothing in any source says a Wine wrapper was ever tried `Unverified`. | [platforms §4](platforms-and-editions.md#4-macos) |
| 7 | Mac reused "core logic": the **C++ db3 engine, file watcher, photo processing** | **Partly / inferred** | Same `.pmp` and `db3` formats on Mac `V[SBK,PPY]` make a shared database layer plausible `I`; the Mac watcher and processing code were not analysed. | [PMP format](../storage/pmp-format.md) |
| 8 | Mac replaced **Win32/MFC UI with native Cocoa/Carbon** | **Unverified** | The Windows UI is not a Win32/MFC control UI: it is a custom toolkit (resource pack, `.tre` layout files, `.fen` dialog descriptions) – a design that is easy to port (`I`). The Mac build itself was not analysed. Mac `.app` helper bundles inside the Windows install are ordinary bundles with `Info.plist` and `.lproj` folders; they say nothing about the main app's toolkit `S[PPY]`. | §4.4 |
| 9 | Mac UI "hooked into the same cross-platform OpenGL pipeline" | **Unverified** (premise false) | see #1 | – |

### 1.2 Database engine (seed §2)

| # | Seed claim | Verdict | Evidence and source | What the docs now say |
|---|---|---|---|---|
| 10 | Not a standard relational DB (no SQLite) | **Corroborated** (`I` for absence) | The bundled-library inventory (§4.9) contains no SQLite; data are `.pmp` column files plus custom indexes `S[PPY:picasa-beepitett-konyvtarak.md]`. | §4.6 |
| 11 | Custom **columnar** format, one file per column, shared table prefix | **Corroborated** | `imagedata_<column>.pmp` etc. `V[SBK,P3M,PPY]`; every file starts with the bytes `CD CC CC 3F` (little-endian `0x3FCCCCCD`) followed by a `u16` column-type code; the binary's column templates carry the type as `0x13320000 + code` (8 types). Real profile: 302 `.pmp` files. The `.pmp` extension is a community name; it does not occur literally in the exe `S[PPY:pmp-database.md]`. | [PMP format](../storage/pmp-format.md), [PMP tables](../storage/pmp-tables.md) |
| 12 | Example columns `imagedata_name / _path / _date / _size` | **Partly** | `imagedata` has **44** registered columns (37 in the schema list + `name`, `size`, `crop64`, `text`, `tags`, `lat`, `long`); there is **no** `path` or `date` column – the path comes from the `parent` link to a folder row, and dates are four columns (`creation`, `modified`, `updated`, `tagdate`). `star` is not a registered column (stars live in `starlist.txt`; `imagedata_star.pmp` is legacy) `S[PPY:pmp-database.md]`. | [PMP tables](../storage/pmp-tables.md) |
| 13 | "Raw contiguous array of fixed-width records; row N across the parallel files" | **Partly** | Fixed-width types (u16/u32/u64/double/int8/int32) are raw and contiguous; **strings are variable-length** (types 0 and 6), so a row is "same index in each file", not a fixed-width record `S[PPY, SBK]`. | [PMP format](../storage/pmp-format.md) |
| 14 | **Dual-layer truth**: `.picasa.ini` sidecar is truth, central DB "merely an optimized cache"; Picasa writes the ini first | **Partly** | Edits (`filters`, `crop`, `star`, `caption`, `keywords`, 3.9 albums) are in the ini and are re-read when the ini is newer than the DB (`albumdata_inisync` stores the ini's `FILETIME`; 99.5 % match; pref `AlbumIniSync`) `S[PPY]`. But faces/contacts live in `contacts.xml` and `facetemplatesV2.db`, watched folders in text files, preferences in the registry; and by 2014 a widely used plug-in stopped trusting the ini because "modern Picasa versions did not always keep INI files up to date" `S[JFR]`. "Ini written first" is **unevidenced**. | [ini](../storage/picasa-ini.md), [metadata interop](../storage/metadata-interop.md) |
| 15 | After deleting the DB, Picasa rebuilds the whole library "including edits and face tags" from sidecars | **Partly** | On corruption `.pmp` files are deleted and rebuilt from `.picasa.ini` + EXIF/XMP, keeping `scanlist.txt`, `thumbindex.db`, `thumbs_index.db`. Edits/stars/captions come back; **contacts, face templates and watch lists do not** from the ini alone `S[PPY:pmp-database.md]`. Face rectangles do appear in the ini (`faces=rect64(…),<contact id>;`) and `[Contacts2]` holds names `S[FBU]`, so partial recovery is possible `?`. | [faces](../features/faces-and-people.md), [backup](../features/backup.md) |
| 16 | Thumbnails live in **monolithic `thumbs.db`/`previews.db`**; a `.pmp` column maps id → byte offset; read via **`mmap`** | **Contradicted** (layout) / **Unverified** (mmap) | There are **four** independent stores, each an `<name>_0.db` (concatenated image blobs – JPEG for the four photo stores) + `<name>_index.db` (index, magic `0x3FCCCCCD`, entry count at +8, *four parallel arrays*, 20 + 12·N bytes) pair – `thumbs2`, `thumbs`, `bigthumbs`, `previews` – plus `albums`, `facetemplatesV2`, `profilephotos`; the shared `thumbindex.db` is a different file (magic `0x40466666`). The index is **not** in the `.pmp` files. They are *not* Windows `thumbs.db` OLE files. Memory-mapping is not evidenced `V[XKI,PPY]`. | [thumbnail cache](../storage/thumbnail-cache.md), [thumbindex.db](../storage/thumbindex-db.md) |
| 17 | Folder watcher uses **`ReadDirectoryChangesW`** (Windows) and **`inotify`** (Linux) | **Contradicted** (API) / Unverified (inotify) | `ReadDirectoryChangesW` and `SHChangeNotifyRegister` are **not imported**. The binary uses **`FindFirstChangeNotification`** (filter `0x17`, subtree TRUE, created at `0x007062b7`), `WaitForMultipleObjects` and `FindNextChangeNotification` (`0x007061c0–0x00706680`), then a **diff-based rescan** (`ytDirScanner`, `ytDirScannerChangeList`). Under Wine this is whatever Wine maps to inotify `I`. PPY's own earlier "no OS watching" statement was corrected. | [library and folders](../features/library-and-folders.md) |
| 18 | On change: targeted directory scan, then update the ini and the `.pmp` rows | **Partly** | A change signal (which carries no file names) triggers a directory re-scan and comparison against the stored folder tree; the DB is updated. That the **watcher itself writes the ini** is not evidenced – ini writes follow user edits. Debug CSVs `dirscanner-*.csv` (pref `WriteDirscannerCSV`) show the diff columns `Name, Creation Time, Access Time, Size, Type, Dirty, Valid` (the "Access Time" header is a mislabel for the last-write time, see [conventions §5](../00-conventions-and-sources.md#5-known-inconsistencies-between-sources-kept-here-so-they-are-not-re-litigated)). Exclusions: `runtime/filters.txt` plus hard-coded `thumbs`, `RECYCLER`, `Originals`, `.picasaoriginals`. | [library and folders](../features/library-and-folders.md) |

### 1.3 Image pipeline (seed §3)

| # | Seed claim | Verdict | Evidence and source | What the docs now say |
|---|---|---|---|---|
| 19 | **Image pyramid**: 100 px, 400 px, 1024 px levels | **Partly** (structure) / **Contradicted** (numbers) | Measured on a real database: four stores whose JPEGs have a longest side of **72 px** (`thumbs2`, "pinky"), **144 px** (`thumbs`), **288 px** (`bigthumbs`) and **640 px** (`previews`); aspect ratio kept `S[PPY:pmp-database.md]`. No 100/400/1024 levels. "Tiles" for zooming are unevidenced. | [thumbnail cache](../storage/thumbnail-cache.md) |
| 20 | Grid uses smallest thumbs; opening shows an intermediate preview while a worker prepares full resolution | **Partly** | The multi-level fall-back order exists in the code; "previews may be stale edited pixels" is observed. Background full-resolution preparation is plausible `I`. | [thumbnail cache](../storage/thumbnail-cache.md) |
| 21 | RAW via "highly optimized wrapper around open-source decoders" | **Corroborated** | The exe embeds **dcraw v9.19** (a 9 227-byte function at `0x008c07e0`) with strings for Nikon NEF compressed, Sony ARW compressed, Pentax PEF compressed, "DNG Version:", UFRaw, Bibble, Phase One, Sinar, Rollei, Imacon, Ixpress; 265 lens names; built-in AdobeRGB profile. Only the Adobe XMP Toolkit and Little CMS licence files ship (dcraw has none) `S[PPY:picasa-beepitett-konyvtarak.md]`. Which RAW extensions it accepts: [supported file types](supported-file-types.md#4-raw-formats). | [supported file types](supported-file-types.md#4-raw-formats) |
| 22 | Grid/viewer first use the **embedded JPEG preview**; a low-priority thread demosaics and swaps in the full image | **Unverified** | No source shows the order. | [supported file types §4](supported-file-types.md#4-raw-formats) |
| 23 | **Lossless JPEG rotation** by rewriting EXIF orientation and lossless block rearrangement | **Unverified** | IJG libjpeg is bundled (so jpegtran-style transforms are *possible*), but the in-app rotation is a **non-destructive ini state** `rotate=rotate(N)` until saved; how the saved file is written (EXIF tag vs. pixel transform vs. re-encode) is not evidenced. Release 3.6 added an option "preserve original JPEG compression" `S[WEB]`, suggesting re-encoding is otherwise the default for edits `I`. | [non-destructive editing](../storage/non-destructive-editing.md) |

### 1.4 Video (seed §4)

| # | Seed claim | Verdict | Evidence and source | What the docs now say |
|---|---|---|---|---|
| 24 | No bundled codecs; Windows uses **DirectShow**, Mac **QuickTime** | **Partly / Corroborated on Windows** | Windows: the helper `MovieThumb.exe` builds a DirectShow graph (null renderer + in-memory buffer, frame encoded with libjpeg; switches `/savemovie /playmovie /resamplefile`). `.mov` goes through the *system* QuickTime: `qtsupport.dll` (`CQuickTimeInterface`) loads `QuickTime.qts`; the option is greyed when QuickTime is missing `S[PPY]`. Mac QuickTime use is `Unverified`. Whether Windows 10 DirectShow decoders suffice for each container is not documented. | [movie](../features/movie.md), [supported file types §5](supported-file-types.md#5-video-and-audio) |
| 25 | Playback inside the OpenGL canvas using **VMR-7/9 or a sample grabber**, frames copied into a GL texture | **Unverified / Contradicted** (GL) | No VMR, `ISampleGrabber` or texture-bridge strings found (index incomplete, §2). Slideshow overlay likely uses DirectDraw `I`. | [viewer and slideshow](../features/viewer-and-slideshow.md) |
| 26 | Video thumbnails via **`IMediaDet`** in a background thread, frame ~1 s, resized, overlay icon | **Partly** | Thumbnails are made by the separate **process** `MovieThumb.exe`, JPEG-encoded; `IMediaDet` is not evidenced; frame position and overlay icon not decoded. | [movie](../features/movie.md) |
| 27 | **Non-destructive trim**: parameters in the ini, playback range only | **Corroborated** | ini keys `moviestart=` / `movieend=` (100-ns `REFERENCE_TIME` units); a clip-export command exists (folder "Exported Videos", disabled on Linux/Wine) `S[PPY, FBU]`. | [movie](../features/movie.md) |

### 1.5 Advanced features (seed §5)

| # | Seed claim | Verdict | Evidence and source | What the docs now say |
|---|---|---|---|---|
| 28 | **Neven Vision** technology integrated; acquired 2006 | **Corroborated** | `plugins/Red.dll` contains `CNevenVisionDLL::IFace` and `vbf_Cascade`, `vbf_BoostedClassifier`, `enn_BoostedClassifier`, `vde_LocalPoseDetector`, `epi_PoseEst`, `enn_MlpNet`, `erf_SlantDetector`, `vcf_PrecisionDetector`; the same DLL does red-eye (`vrd_*`); `red.cfg` is 2.28 MB. Google acquired Neven Vision on 2006-08-15 `S[WEB: InfoWorld]`. | [faces](../features/faces-and-people.md) |
| 29 | Face recognition runs **locally**; "geometry vectors (distances between eyes, nose shape…)" | **Partly** | Processing is local (preferences `BgFaceDetectThread` = 1, `FRSuggestionThreshold` = 85, `FRAddSuggesetions` [sic] = 1; templates in `facetemplatesV2.db`; people in `contacts.xml`). Detection is a boosted cascade with pose estimation; similarity uses `HOGSimilarityComputer`. The "geometric vector" description is a simplification, and the details format string is `conf(%.3f),pan(%.3f),leye(…),reye(…),mouth(…)` `S[PPY:picasa-arcfelismeres.md]`. `FREnableUploads` (default 1) exists; what it uploads is undecoded `?`. | [faces](../features/faces-and-people.md) |
| 30 | **Web Albums sync**: non-blocking upload queue; **two-way metadata sync** (web caption/geotag changes written back to `.pmp` and ini) | **Partly / Unverified** | Evidence for upload machinery: `PWA*` prefs, `picasa://uploadtogoogle`, `lighthouse://album/%s`, `UploadToLighthouse::*`, `confirmsync`, per-user `IIDLIST_<user>_lh` ini keys, `uid64`, `dbid`, `albumdata_<account>_lh.pmp`, and `plugins/expwebsites/expwebsites.yti`. Exit warns that closing kills the upload thread (consistent with a background uploader) `S[PPY]`. The **write-back** direction (web → local) is not evidenced. The service is gone since 2016/2018. | [web albums](../features/web-albums.md) |
| 31 | Filters = **instruction strings** such as `enhance=1;crop=rect(...)` | **Corroborated** (mechanism) / **Partly** (example) | The ini `filters=` value is a `;`-separated chain, e.g. `enhance=1;crop64=1,<rect64>;finetune2=1,…;` – the crop is `crop64=1,<hex>` / `crop=rect64(<hex>)`, **not** `rect(...)`. The text `rect(%ld %ld %ld %ld)` is only a log format `S[PPY:picasa-ini-format.md]`. | [filters reference](../storage/filters-reference.md) |
| 32 | The **OpenGL engine runs them as real-time pixel shaders** | **Contradicted** | Filters are native C++ per-pixel code (`CGenericFilter`, LUT blend modes, SIMD paths); no shader code. | [effects](../features/effects.md) |
| 33 | **Search-as-you-type fuzzy trie / inverted index**; hits point into `.pmp` arrays; the canvas drops tiles | **Partly** | `wordhash.dat` is a persistent **inverted word index** built by `thumblab\CIndexer.cpp` (error strings "excess data", "incorrect entity count"); no trie, no fuzzy matching, no `.pmp` pointer scheme was found; `HOGSimilarityComputer` is for face similarity, not text `S[PPY:pmp-database.md]`. Tile dropping on a GL canvas is false (#1). | [search and filtering](../features/search-and-filtering.md) |

### 1.6 System architecture (seed §6)

| # | Seed claim | Verdict | Evidence and source | What the docs now say |
|---|---|---|---|---|
| 34 | Custom **async thread pool**, UI priority, **work-stealing** workers, "OpenGL texture-binding pipeline" | **Partly / Unverified** | Evidence: a `ytBaseThread` base class and `ytAsyncQueue<T>` job-queue templates; threads mentioned in the analysis (`SplashThread`, `CFileSaveThread`, a folder-manager lazy loader, `BgFaceDetectThread`, an uploader); preference `singlecpu` forces CPU affinity. **No central pool or work stealing** was found (negative result, §2); thread teardown is `WaitForSingleObject → TerminateThread → CloseHandle` `S[PPY:picasa-bezaras-es-kilepes.md]`. The GL part is false (#1). | §4.3 |
| 35 | **No Windows Registry** for application state | **Contradicted** | Heavy use of `HKCU\SOFTWARE\Google\Picasa\Picasa2\Preferences\` (`AppLocalDataPath`, `AppPath`, `LastUpdateCheck`, `PreviousArgs`, `KeywordVersion`, `IDPersist`, `FixShortPathNames`, `AsynchronousPersist`, `singlecpu`, `UseTraceFile`, `AllowRemoteWeb`, `LANShareAlbums`, `LANPassword`, `DAVSupport`, `Support*`, `UITransitions`, `ShowTooltips`, `ForceThumbUpdate`, `p1import`…`p3import`, `CleanExit`, …), `…\Runtime\`, `…\PicasaNet\`; every Options-dialog control writes `Preferences\<controlname>`. The **photo metadata** is registry-free (it lives in ini + db), which is the true part of the claim. | [options dialog](../gui/options-dialog.md), [startup](../features/startup-and-shutdown.md) |
| 36 | **Self-healing index**: copying folders to a new PC preserves albums, stars, face tags and edits; fresh install rebuilds in minutes | **Partly** | Albums (3.9), stars, captions, keywords and edit chains survive because they are in the ini; face names/templates, watch lists and settings do not (#15). Absolute paths in some files break across drives/users; face data is tied to *file names* `S[WEB: PhotoLife]`. "In minutes" is unmeasured. | [library and folders](../features/library-and-folders.md) |

### 1.7 File types and editing (seed §6.3, §6.4)

| # | Seed claim | Verdict | Evidence and source | What the docs now say |
|---|---|---|---|---|
| 37 | Supported image/RAW/video lists; GIF/PNG "can be enabled in options" | **Partly** | The RAW list matches Google's Help page. Missing: `.tga`, `.webp`, audio, many video containers (`.m4v .3gp .3g2 .mod .tod .mmv .m2t(s) .mkv .divx .ogg …`). Defaults: GIF, PNG, TGA, audio **off**; BMP, TIF, WebP, PSD, RAW **on**. A real catalogue nevertheless contained 125 PNG, so the switch is not a plain gate. | [supported file types](supported-file-types.md) |
| 38 | **Non-destructive editing** lifecycle (edit → ini; *Save* → original moved to `.picasaoriginals`, edited JPEG written in place; *Undo Save* reverse) | **Corroborated** (core) / **Partly** (details) | *Save*: the original content goes to `.picasaoriginals/<file>` with unchanged mtime; `backuphash` stays in the ini section; a `.picasaoriginals/.picasa.ini` is created `S[PPY:paritas-ellenorzes-archiv-1.md job-315]`. Older installs use `Originals`; the code probes `.picasaoriginals`, then `Originals`, and numbered candidates `%s.%d.jpg/.mov/.wmv` (0–99). **Revert** is enabled only for saved images that have a backup (bit `0x80`); it restores the file *and deletes the edit keys `filters`, `rotate`, `flipped`, `textactive`* from the image's ini section, keeping `star`, `caption`, `faces`, albums, `backuphash`, `originhash` `S[PPY:paritas-ellenorzes-archiv-1.md #6967]`. | [non-destructive editing](../storage/non-destructive-editing.md) |
| 39 | Seed phase 3: after *Undo Save* the ini "retains your edit parameters" | **Contradicted for *Revert*** / open for *Undo Save* | `Revert` (File menu) removes the edit keys (above). The *Undo Save* button of the revert dialog calls the same routine in a different mode for images with `redeye`/`retouch`/`picnik` filters; its exact file-restore behaviour is open `?` `S[PPY]`. | [non-destructive editing](../storage/non-destructive-editing.md) |
| 40 | Seed `ini/format.md` (§6.5) | out of scope here | Audited by [`../storage/picasa-ini.md`](../storage/picasa-ini.md). | – |

### 1.8 Tally

* **Corroborated:** 10 (no relational DB), 11 (columnar `.pmp`), 21 (dcraw RAW), 27 (movie trim), 28 (Neven Vision), 38 (core of non-destructive saving).
* **Partly:** 3, 6, 7, 12–15, 18–20, 24, 26, 29–31, 33, 34, 36, 37.
* **Contradicted:** 1, 2, 5, 16 (layout), 17 (API), 32, 35, 39 (for *Revert*).
* **Unverified:** 4, 8, 9, 22, 23, 25 and the Mac/OpenGL, mmap, inotify and demosaic claims.

## 2. Method and limits of the evidence

* Almost all negative results come from static analysis of `Picasa3.exe`
  (32-bit PE, MSVC with RTTI, about 2.9 M instructions, SHA-256
  `644b7bec…ddc96`) by the PPY project, whose string-cross-reference index was
  measured to be **incomplete (about 26 % coverage)**. A missing string
  therefore *suggests* but does not prove absence `[PPY:binaris-regeszet-modszertan.md]`.
  The OpenGL negative is stronger than most: no GL/D3D reference was found anywhere
  in the executable or the library inventory, and a positive rendering engine (Skia,
  `ytSkia`) is identified instead.
* The presence of a resource key is not proof of a shipped control.
* Mac and Linux editions were not analysed; only the Windows binary and its
  install folder were.
* Where PPY pages disagree, the newer correction markers (`HELYESBÍTÉS`,
  `MEGDŐLT`, `TÉVES`, `⛔`) win. Inconsistencies found: the `.mp4` stored type
  (see [supported file types](supported-file-types.md#2-the-two-tables-inside-the-executable)) and the imagedata column count (37 vs 44).

## 3. What survives from the seed notes

Right: custom columnar database without SQL; sidecar-centric design;
`.picasaoriginals` mechanism; open-source RAW decoding; DirectShow/QuickTime
for video, non-destructive trim; Neven Vision face technology; instruction-chain
edits. Wrong or unproven: **OpenGL**, **mmap/`thumbs.db`**,
**`ReadDirectoryChangesW`**, **no registry**, shader-based previews, trie
search, work-stealing pool, Mac-via-Wine history, and the specific pyramid sizes.

## 4. Evidenced architecture

### 4.1 Process and module model

| Piece | Role | Conf |
|---|---|---|
| `Picasa3.exe` | The whole application: UI engine, library, editor, database, web server, uploader. 32-bit PE32 at base `0x00400000`. It runs from **one linear main function** (`0x004051b0`, 2 533 bytes): prepare → run → shut down; it writes the `CleanExit` marker at start (`0x00403fc0`) and exit (`0x00404070`) so the next launch can tell whether it crashed. | V[PPY] |
| `Picasa3i18n.dll` | ~26 MB of UTF-8 XML string tables, 41 languages | S[PPY] |
| `MovieThumb.exe` | helper **process** for video thumbnails/resampling (DirectShow) | S[PPY] |
| `qtsupport.dll` | optional QuickTime bridge | S[PPY] |
| `plugins\Red.dll` (+ `red.cfg`) | red-eye **and face detection** (Neven Vision classes) | V[PPY] |
| `plugins\*.yti` | native plug-in DLLs: `ytITivo.yti`, `CDVDR\CDVDR.yti`, `expwebsites\expwebsites.yti` (their `.pdb` paths show a `picasa39-stable\build\plugins\…` tree) | S[PPY] |
| `npPicasa3.dll` | browser detection plug-in only | S[PPY] |
| `PicasaPhotoViewer.exe`, `cdautorun\*` | companion programs | S[PPY] |
| `runtime\respack.yt` (3.7 MB), `runtime\slingshot\respack.yt` (372 KB) | UI resource packs | V[PPY] |

Start-up sequence (details in [startup and shutdown](../features/startup-and-shutdown.md)):
command-line parse (`0x004bc0c0`) → gates (`Picasa2Installing`, `Picasa2NoLaunch`,
800×600/16-bit, MMX) → registry preferences (`AppLocalDataPath`) → data folder
`Google\Picasa2` → optional splash (`runtime\splashbk.jpg`, thread
`SplashThread`) → database load (`0x0041ee10`, with version migrations
`gpsversion`, `colorspaceversion`, `rawversion`, `FixShortPathNames`) →
main window `S[PPY:picasa-indulas.md]`. There is **no tray icon**: the
`Shell_NotifyIcon` API is resolved but never called, so closing the main
window ends the process `V[PPY:picasa-bezaras-es-kilepes.md]`.

### 4.2 Registry and files

Preferences are registry values under `HKCU\SOFTWARE\Google\Picasa\` (§1 #35);
everything else is files in the profile. See
[profile directory](../storage/profile-directory.md).

### 4.3 Threads and queues

| Thread / queue | Evidence | Notes |
|---|---|---|
| UI thread | the single main function | message loop of the custom window classes |
| `SplashThread` | name in binary | splash screen |
| `CFileSaveThread` | class name | saving edited files; "Save to disk" |
| `BgFaceDetectThread` | name string in the binary; pref `BgFaceDetectThread` default 1 | background face detection |
| folder-manager lazy-load thread | background lazy loading of the folder tree (`SetEvent`, `0x007bf378`) `S[PPY:picasa-mappakezelo.md]` | loads folder children when a node is opened |
| `CSlice` | a class inheriting `ytBaseThread` and `IShouldExit`, with an embedded `CIndexer` (word index, `thumblab\CIndexer.cpp`) | search/ordering slice; the role of its thread is `?` |
| `ytAsyncQueue<T>` | template queue class, e.g. `ytAsyncQueue<ContactManager::DownloadJob>` | generic asynchronous job queues (here: contact photo download) |
| uploader | `UploadToLighthouse::*` | terminated on exit (after a warning) |
| write queues `ioqueue\slingshot.ioq`, `filesafe.ioq`, `albumsafe.ioq` | schema registration; **0 bytes** in a live profile | pre-write buffers flushed at exit (`I`); format unknown |
| directory scanner | `ytDirScanner(Windows)` | see §4.7 |

`ytBaseThread`'s destructor (`0x0097b420`) is `WaitForSingleObject` →
`TerminateThread` → `CloseHandle`: **a thread that does not stop in time is killed**.
This may explain database corruption after a hard exit `I`. The preference `singlecpu`
pins the process to one CPU. No thread pool or work stealing was found.

### 4.4 UI engine (resource pack, `.tre`, custom rendering)

* **Window system:** classes `ytWindow` / `ytFrameWindow` and a draw-node tree
  (`ytDrawNode`); rendering class `ytSkia` (vtable `0x00cd1944`, factory
  `0x00904e80`, 0x11c bytes) over **Skia** (46 `Sk*` classes with RTTI); bilinear
  sampling with 4-bit sub-pixel weights; text via GDI metrics and `.ytf` caches
  `S[PPY:picasa-kollazs-felulet.md]`.
* **`respack.yt`** (`S[PPY:picasa-respack-format.md]`): a `uint32` little-endian
  offset at +0 points to an index – a count *N* followed by *N* ×
  (ASCIIZ name, `uint32` offset); blocks carry no length. 2 909 entries =
  2 769 `layer:` bitmaps + 140 `tre:` layout files. Layer header (13 bytes):
  `int16 x0,y0,x1,y1`, `u16 opacity` (256 = opaque), `u16` reserved,
  `u8 encoding`; encodings 2 = solid BGRA (1 403), 1 = run-length
  `(count,B,G,R,A)` runs that cross rows (1 365), 0 = empty (1). Pixel order is
  BGRA. A `#` in a layer name is a type marker.
* **`.tre` layout language:** `#includeonce`, `#define m_xxx`, `elem: parent`,
  `XConstraint` / `YConstraint a,b,c` (constraint-based layout), 53 `Property`
  keys and `Handler`s; `*_text.tre` bind strings; `#` at line start is a
  comment `S[PPY:picasa-respack-format.md]`. Element names equal the ids in
  `Picasa3i18n.dll` and in the `.fen` dialog descriptions.
* **Fonts:** `<family>-<size>-<scale>-<weight>-<style>.ytf` pre-rendered glyph
  caches (header `100`, pt size, weight, italic, scale `f32`, family; 20-byte
  glyph records with the advance at +0x10; 256 glyphs; a kerning table). Shipped:
  Praxis (Semi Bold/Heavy, LT Regular) and Helvetica Neue Condensed/Medium
  Condensed (12 files); Arial and Georgia are rasterised at runtime into the
  profile's `runtime\` folder.
* **Dialogs:** `.fen` description files; Windows and Mac keep separate, nearly
  duplicated checkbox lists in the Options dialog.
* **Effects engine:** native C++ pixel filters (`CGenericFilter` and friends),
  with "Glimmer" effect operations (e.g. Glow, Drop Shadow, with SSE2 paths)
  separate from the base blend modes `S[PPY:filterdesc-registry.md]`.
* **Layout facts per panel:** e.g. the "nerdview" histogram/camera-data panel is
  238×144 with a 213×59 histogram `S[PPY:picasa-nerdview-panel.md]`; see
  [GUI design tokens](../gui/design-tokens.md).

### 4.5 Image pipeline

1. **Discovery** – scanner finds files by extension (table of 73 entries) and
   classifies them by *content* (a `.png` can be stored as type 2) – see
   [supported file types](supported-file-types.md).
2. **Decode** – IJG libjpeg, libpng+zlib, libtiff, built-in dcraw for RAW,
   Windows/QuickTime/DirectShow for video; ICC via Little CMS; XMP via the Adobe
   XMP Toolkit.
3. **Thumbnail levels** – 72/144/288/640 px stores (§1 #19) with a fall-back
   order from smaller to larger levels.
4. **Edit chain** – the `filters=` string in the ini is parsed into filter
   objects; the preview is computed in software; *Save* bakes the chain into a
   new JPEG and backs up the original.
5. **Output** – export, print, upload, movie.

### 4.6 The db3 engine

* **Layout:** a profile `db3\` folder holds one `.pmp` file per column – 302 in a
  large measured profile, 84 files in total (59 PMP columns + 25 others) in a small live
  one; eight column types by code: 0 `ytString` (variable), 1 u32, 2 double,
  3 signed char, 4 u64, 5 u16, 6 C-string (variable), 7 signed int
  `S[PPY:pmp-database.md]` (SBK/P3M read types 3 and 7 as unsigned – see
  [conventions §5](../00-conventions-and-sources.md#5-known-inconsistencies-between-sources-kept-here-so-they-are-not-re-litigated)).
  The magic `CD CC CC 3F` is the little-endian encoding of the float 1.6.
* **Tables:** `imagedata` (44 columns), `albumdata`, per-account album tables
  (`albumdata_<account>_lh.pmp`, `imagedata_<account>_lhlist.pmp`), `catdata`,
  `cacheindex_*` (6-column table for the web cache) and more – see
  [PMP tables](../storage/pmp-tables.md).
* **Companion files:** `thumbindex.db` (folder/file tree with FILETIMEs,
  type code and a parent slot), thumbnail stores (§1 #16), `tags.txt`,
  `facetags.txt`, `starlist.txt`, `saverlist.txt`, `scanlist.txt`,
  `repository.dat` (folder path catalogue), `wordhash.dat` (text index),
  `usernames.dat`, `backups.xml`/`replicates.xml` (backup sets), `contacts\contacts.xml`.
* **Persistence:** writes go to a `#tmp\` directory and are copied over `#db3\`
  by the writer `0x0041ba40`; on failure a `_lock.lck` file and an error message
  appear (`IDS_PERSIST_ERR`, "Error persisting: %d"). Three triggers: manual
  ("database saved" command), compaction (*Always Compact*, `compactpercentage`)
  and `AsynchronousPersist`. `#` in the paths is the exe's template prefix for the profile
  folder (resolved in `ytFileUtils.cpp`, `0x00991b00`) `S[PPY:biztonsagi-mentes.md]`.
* **Sync with ini:** `albumdata_inisync` stores each folder's `.picasa.ini`
  `LastWriteTime` (a `FILETIME`); a newer ini on disk makes Picasa re-read the
  folder (`Preferences\AlbumIniSync`).
* **Corruption:** `.pmp` files are deleted and rebuilt; `scanlist.txt`,
  `thumbindex.db` and `thumbs_index.db` are kept.
* **Dates:** four date-like columns in `imagedata`; albums store OLE *variant time*
  (a `double` counting days from 1899-12-30); other timestamps are `FILETIME`s;
  see [data encodings](../storage/data-encodings.md).

### 4.7 Scanning and watching

* **Scan list:** `scanlist.txt` (with a +/− drive list), `watchedfolders.txt`
  (*Scan Always* folders), `frexcludefolders.txt` (face detection off). The
  *Folder Manager* has three states per folder.
* **Watcher:** `FindFirstChangeNotification` with change filter `0x17` and subtree
  TRUE, `WaitForMultipleObjects`, `FindNextChangeNotification`; the reaction is a
  re-scan whose result is diffed (`ytDirScannerChangeList`); extension filter =
  the Support\* file-type table (`0x004e2cc0`).
* **File-type switch:** the Options OK handler (`0x004fb9c0`) drops records of
  disabled types **from memory only**; enabling a type triggers a re-scan
  (`0x004efb40 → 0x004e31a0`).
* **Exclusions:** `runtime\filters.txt` and hard-coded `thumbs`, `RECYCLER`,
  `Originals`, `.picasaoriginals`.

### 4.8 Network surface

| Surface | Detail | Conf |
|---|---|---|
| **Built-in HTTP server** | code at `0x004c0000–0x004cf000`, route table `0x004ca660`; debug page "Picasa %s Debug" refreshes every 60 s. Preferences: `AllowRemoteWeb` (0 local only; −1 LAN with automatic port; >0 custom port), `LANShareAlbums`, `LANPassword` (HTTP Basic, user `picasaserver`, realm "Picasa"), `DAVSupport` (WebDAV `OPTIONS`/`PROPFIND`), `EnableTester`. | S[PPY:picasa-beepitett-webszerver.md] |
| Routes | `/albumlist`, `/indexfeed`, `/globalfeed`, `/albumfeed%d`, `/album`, `/search`, `/msearch`, `/filesigs`, `/albumsigs`, `/ge?BBOX=` (KML), `/tags`, `/decimate`, `/albumdebug`, `/dbdebug`, `/repost`, `/upload`, `/uidebug`, `/focusalbum`; images `image/<id>.jpg?size=N`, `thumb/`, `sthumb/`, `original/` | S[PPY] |
| LAN sharing | the sharing dialog advertises `server=picasa`, `computer=`, `user=`, `httpport=`, `repl=1`, `dbid=` | S[PPY] |
| URL schemes | `picasa://` (`showimg`, `showimgtmp`, `importbutton`, `uploadtogoogle`, `downloadfeed`) and `lighthouse://album/%s` | S[PPY] |
| Update/info | Lifescape updater `updates.picasasoftware.com` in `runtime/defaults.ini`; a captured session showed only `clients2.google.com/service/update2` (Omaha, 258 POSTs) and `picasa-readme.blogspot.com/feeds/posts/default` (Atom, 91 GETs); the feed cache is in `Picasa2\cache\` | S[PPY:picasa-indulas.md] |
| Web Albums | `PWA*` prefs, `UploadToLighthouse`, `plugins/expwebsites` | S[PPY] |
| Telemetry | a statistics string with `proddisplay`, `distro`, `track`, `adminuser`, `appstate`; platform `%s (linux)`/`%s (wine)` | S[PPY:picasa-linux-mod.md] |

Picasa **works fully offline**; none of the above is needed to browse or edit
`S[PPY]`.

### 4.9 Bundled third-party libraries

| Library | Evidence | Use |
|---|---|---|
| **Skia** | 46 `Sk*` RTTI classes | 2-D rendering |
| **dcraw v9.19** | version string, 9 227-byte function | RAW decode |
| **libjpeg (IJG)** | strings | JPEG |
| **libpng + zlib** | strings | PNG |
| **libtiff** | strings | TIFF |
| **Expat** | strings | XML (`contacts.xml`, `.pbf`, resources) |
| **ICU** | strings | text/Unicode |
| **Little CMS** | licence file | colour management |
| **Adobe XMP Toolkit** | licence file | XMP metadata |

`S[PPY:picasa-beepitett-konyvtarak.md]`. Only Adobe XMP and Little CMS ship licence files.

## Open questions

1. How is each saved JPEG written (EXIF-only rotation, lossless transform, or re-encode)? Needs an A/B test of before/after bytes (`OBS`).
2. Do the Mac and Linux builds share any rendering code with Windows? The Mac build was never disassembled in our sources.
3. Is the embedded-JPEG-first RAW preview real? (`.rw2`, full 27-extension RAW list.)
4. Meaning/format of the three `.ioq` write queues (always 0 bytes in captured profiles).
5. What `FREnableUploads` uploads, and what the face data in `facetemplatesV2.db` contains per face.
6. Whether any web → local metadata write-back ever existed in Web Albums sync.
7. Exact thumbnail key/lookup between `thumbindex.db`, the `*_index.db` arrays and `imagedata` (see [thumbnail cache](../storage/thumbnail-cache.md)).
