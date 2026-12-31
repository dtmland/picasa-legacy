# History and versions

How Picasa came to exist, which releases there were, what each release
changed that matters for file formats, and what happened when Google retired
it. Dates were checked against web sources in this session; where only a
secondary or a single source exists the date is tagged accordingly, and where
nothing could be found it is marked `?`.

```text
Status: Draft
Applies to: Picasa 1.x – 3.9.141 (all platforms); format-change rows apply to the Windows build unless stated
Sources: [WEB], [PPY], [FBU], [JFR], [SBK], [PDR], [P3M], [OVW]
```

Related pages: [platforms and editions](platforms-and-editions.md),
[architecture and claims audit](architecture.md),
[supported file types](supported-file-types.md),
[glossary](glossary.md), [conventions and sources](../00-conventions-and-sources.md).

## 1. How to read the version numbers

* Final Windows build: **3.9.141.259** (`Picasa3.exe`, the build the PPY binary
  analysis is based on) `V[PPY,WEB]`. The final Mac build listed by Wikipedia is
  **3.9.141.306** `S[WEB]`; the Mac build analysed by `SBK` is **3.9.0.522**
  `S[SBK]`.
* Four-part form `major.minor.build.revision`. The third component grows
  across the whole 3.x line: roughly 57 (3.0 beta, 2008) → 70–71 (3.1) → 79 (3.5)
  → 95–105 (3.6) → 115–117 (3.8) → 135–141 (3.9, 2011–2015). Download sites
  such as OldVersion list these as `NN.NN` pairs (for example `79.74`); we
  quote them in that notation and do not expand them `S[WEB: oldversion.com]`.
* The user-visible product name never changed from "Picasa"; major versions
  are 1, 2 (2.0–2.7) and 3 (3.0–3.9). The `Picasa2` profile folder name was
  kept by every later version (see [platforms](platforms-and-editions.md#51-windows-paths)).
* The "About" text inside the Windows 3.9.141.259 binary contains copyright
  years **2003–2013** `S[PPY:picasa-linux-mod.md]`, which is one year later than
  the 2002 first release given by Wikipedia (see §2 and Open questions).

## 2. Timeline

Conf column: `V` two or more independent sources agree, `S` single source,
`?` could not be verified. Every URL below was returned by the search tool in
this session; the pages could not be fetched directly, so wording was taken
from search snippets only.

| Date | Event | Conf | Source |
|---|---|---|---|
| 2002-10-15 | First public release of Picasa by **Lifescape**, incubated by Idealab; the name blends "Pablo Picasso" and "mi casa" | S | [Wikipedia: Picasa](https://en.wikipedia.org/wiki/Picasa) |
| 2003 | Copyright start year in the shipped About string | S | `[PPY:picasa-linux-mod.md]` |
| 2004-05 | Blogger partnership with Picasa (pre-acquisition); after the Google deal Picasa became free | S | [looksback.com/picasa](https://looksback.com/picasa) |
| 2004-07 (exact day `?`, 13th in secondary sources) | **Google acquires Picasa** (Wikipedia: "July 2004") | V (month), `?` (day) | [Wikipedia](https://en.wikipedia.org/wiki/Picasa); [The Ledger, 2004-07-14](https://www.theledger.com/story/news/2004/07/14/google-buys-online-photo-manager/26122929007/); [looksback.com/picasa](https://looksback.com/picasa) |
| 2005-01-18 | **Picasa 2.0** announced: Hello integration, Gmail/Blogger upload, IPTC captions | V | [Google press release](https://googlepress.blogspot.com/2005/01/google-releases-improved-photo_18.html); [Ars Technica](https://arstechnica.com/uncategorized/2005/01/4531-2/) |
| 2005 – 2006 | Picasa 2.1 and later 2.x point releases; 2.1 dropped Windows 98/Me (2.0 still ran on 98/Me/2000/XP) | S (2.1 requirement) | [pcug.org.au](http://www.pcug.org.au/boesen/picasa2/picasa2_1.htm); release dates of 2.1–2.2 `?` |
| 2006-06 | **Picasa for Linux** (a Windows build packaged with Wine) offered; Picasa Web Albums first appears (blog post "It's all about the photos"; Wikipedia gives 2006-06-06 for PWA) | S | [Wikipedia: Picasa](https://en.wikipedia.org/wiki/Picasa); [Google blog 2006-06](https://googleblog.blogspot.com/2006/06/its-all-about-photos.html); [Wikipedia: PWA](https://en.wikipedia.org/wiki/Picasa_Web_Albums) |
| 2006-08-15 | Google buys **Neven Vision** (face-recognition company) | S | [InfoWorld](https://www.infoworld.com/article/2190497/google-buys-photo-company.html) |
| 2006-09-15 | **Picasa 2.5** (build 32.91) — first release with upload to Web Albums per PC-Welt (2006-09-19); Windows 2000/XP, English only | V | [OldVersion](https://www.oldversion.com/software/picasa/); [PC-Welt](https://www.pcwelt.de/article/1124490/picasa-2-5-nimmt-kontakt-zu-web-albums-auf.html) |
| 2006-12-07 | **Picasa 2.6** with the Web Albums upload button released together with the Japanese Web Albums | S | [ITmedia](https://www.itmedia.co.jp/bizid/articles/0612/07/news122.html) |
| end 2006 | Google Hello service cancelled; the Hello project shut down 2008-05-15 | S | [Wikipedia: Picasa](https://en.wikipedia.org/wiki/Picasa) |
| 2007-03-07 | Web Albums free quota raised from 250 MB to 1 GB | S | [Wikipedia: PWA](https://en.wikipedia.org/wiki/Picasa_Web_Albums) |
| 2007-04-24 | **Picasa 2.7** (build 36.37) | S | [Softpedia](https://news.softpedia.com/news/Updated-Picasa-Published-For-Free-Download-53322.shtml) |
| 2008-04-27 | Last Linux release per Wikipedia: "2.7.3736" | S, **conflicts** with heise (see §5) | [Wikipedia: Picasa](https://en.wikipedia.org/wiki/Picasa) |
| 2008-09-02 | **Picasa 3.0 beta** and a redesigned Web Albums: name tags on the web, "Sync to Web", new editing tools | V | [Picasa blog](https://googlephotos.blogspot.com/2008/09/announcing-picasa-30-and-new-version-of.html); [Google blog](https://googleblog.blogspot.com/2008/09/introducing-picasa-30-and-big-changes.html) |
| 2008-10-30/31 | Picasa 3.0 final silently replaces the beta (no Mac version yet) | V | [Genbeta](https://www.genbeta.com/imagen-digital/picasa-3-deja-de-ser-beta); [Lifehacker AU, 2008-11-01](https://au.lifehacker.com/news/25521/picasa-3-leaves-beta) |
| 2008-12-16 | **Picasa 3.1** (Windows XP/Vista, 38 languages, Sync to Web) | S | [Mynavi](https://news.mynavi.jp/article/20081218-a055/) |
| 2009-01-05 | **Picasa for Mac** (Picasa 3, Intel Macs, OS X 10.4+) public beta. *(The brief's "2008?" is wrong.)* | S | [Ars Technica](https://arstechnica.com/gadgets/2009/01/macworld-ars-google-officially-releases-picasa-for-mac/) |
| 2009-09-22 | **Picasa 3.5**: **name tags** (desktop face recognition, "Unnamed People"), Google Maps geotagging, Tags panel, redesigned import; Mac and Windows | V | [Picasa blog](https://googlephotos.blogspot.com/2009/09/announcing-picasa-35-now-with-name-tags.html); [Google blog](https://googleblog.blogspot.com/2009/09/picasa-35-now-with-name-tags-and-more.html) |
| 2009-12-08 | **Picasa 3.6**: collaborative albums, suggested name tags, per-folder face-detection toggle in Folder Manager, date-taken import folders, custom crop sizes, "preserve original JPEG compression" option. German coverage (heise) 2010-02-25 | S | [Picasa blog](https://googlephotos.blogspot.com/2009/12/picasa-36-now-with-collaborative-albums.html); [heise](https://www.heise.de/news/Picasa-verbessert-Verwaltung-und-Upload-940208.html) |
| 2010-08 | **Picasa 3.8** (3.8.115.45 on 2010-08-12): Picnik integration, batch upload, Face Movie; 38 languages (Softpedia 2010-10-21) | S | [Picasa blog 2010-08](https://googlephotos.blogspot.com/2010/08/); [Softpedia](https://news.softpedia.com/news/Picasa-3-8-Is-Now-Available-in-38-Languages-162210.shtml); [OldVersion](https://www.oldversion.com/software/picasa/) |
| 2011-12-08 | **Picasa 3.9** (first build 135.70): Google+ sharing/tagging, 24 new filters, larger free storage via upload size options | V | [Picasa blog](https://googlephotos.blogspot.com/2011/12/picasa-39-now-with-google-sharing-and.html); [Softpedia](https://news.softpedia.com/news/Picasa-3-9-Adds-Google-Integration-Bigger-Free-Storage-Limits-and-24-New-Filters-239628.shtml) |
| 2012-04-20 | **Picasa for Linux deprecated** (blog post by Google; no downloads or updates; installed copies keep working) | V | [Wikipedia: Picasa](https://en.wikipedia.org/wiki/Picasa); [Linux-Magazin, 2012-04-23](https://www.linux-magazin.de/news/google-stellt-picasa-fuer-linux-ein/) |
| 2013-12-13 – 2014-06-10 | 3.9.137.69 … 3.9.137.141 | S | [SnapFiles history](https://www.snapfiles.com/apphistory/picasa_history.html) |
| 2014-08-12/13 | 3.9.138.150/151 | S | [SnapFiles](https://www.snapfiles.com/apphistory/picasa_history.html); [Tweakers](https://tweakers.net/downloads/33209/picasa-39-build-138.html) |
| 2015 | 3.9.140.239/248: `picasaweb.google.com` no longer redirects to Google+ Photos; `Defaults.ini` and the `buttons` folder restored in 248 | S | [Picasa Resources release notes](https://sites.google.com/site/picasaresources/picasa/release-notes) |
| 2015-05-28 | **Google Photos** launched | V | [Google blog](https://blog.google/products-and-platforms/products/photos/picture-this-fresh-approach-to-photos/); [Wikipedia](https://en.wikipedia.org/wiki/Google_Photos) |
| 2015-10 | 3.9.141.255 (decoupling from Google+ Photos, RAW security patches; release notes admit "Check for Updates" still not functional) | S | [Picasa Resources release notes](https://sites.google.com/site/picasaresources/picasa/release-notes); [Tweakers](https://tweakers.net/downloads/35557/picasa-39141255-39141.html) |
| 2015-10-09 (Softpedia: 2015-10-15) | **Final Windows release 3.9.141.259**; final Mac release 3.9.141.306 | S | [Wikipedia: Picasa](https://en.wikipedia.org/wiki/Picasa); Softpedia's 2015-10-15 date came from a search snippet whose URL was not retained |
| 2016-02-12 | **Retirement announced** | V | [Picasa blog 2016-02](https://googlephotos.blogspot.com/2016/02/); [TNW](https://thenextweb.com/news/r-i-p-picasa-google-shutters-aging-photo-service) |
| 2016-03-15 | Desktop-app support ends; app "will continue to work as it does today" but gets no updates | V | same two sources; [Google Help](https://support.google.com/picasa/answer/6383491) |
| 2016-05-01 | Picasa Web Albums retirement begins (albums migrate to Google Photos; an album-archive page followed on 2016-08-02) | S | [Google Help](https://support.google.com/picasa/answer/6383491) |
| 2018-03-26 | Google Help update: the desktop app **no longer works online** (no upload, download, online albums, deleting online items) | S | [Google Help](https://support.google.com/picasa/answer/6383491) |
| 2019-01 | PWA Data API and Slideshow Widget scheduled for deprecation | S | [Google Help](https://support.google.com/picasa/answer/6383491) |

## 3. Release-by-release notes

| Line | What is known | Conf |
|---|---|---|
| **1.x** (Lifescape, 2002–2004) | Registry key `SOFTWARE\Lifescape Solutions Inc.\Picasa\Runtime\` is still read by the 3.9 binary to find an old Picasa 1 data folder (`AppPath`) – the only direct evidence of 1.x internals. No release list or build numbers were found. | S[PPY:picasa-elso-inditas.md]; builds `?` |
| **2.0–2.7** (2005–2007) | Google era begins. Hello integration, Gmail/Blogger upload and IPTC captions in 2.0; Web Albums upload from 2.5/2.6. The Picasa 2 database folder was `#db2\`; the 3.9 binary can migrate from it. | S |
| **3.0–3.1** (2008) | Web Albums "Sync to Web" and name tags on the web (3.0 beta/3.1). The current database folder is `#db3\`; that it was introduced with 3.0 is an inference (`#db2` = Picasa 2, `#db3` = Picasa 3). | S (features), I (db folder) |
| **3.5** (2009-09) | Desktop face detection/recognition ("name tags"), Google Maps geotagging, Tags panel. This is the earliest plausible origin for `contacts.xml`/`facetemplatesV2.db` and the `[Contacts2]` ini section (see §4). | V (release), I (format link) |
| **3.6** (2009-12) | Suggested name tags; per-folder "face detection" toggle; "preserve original JPEG compression" option. | S |
| **3.8** (2010-08) | Album membership still stored in separate `.pal` files (per a secondary source); Picnik effects (`picnik_effects\` folder is still in the 3.9 install). | S |
| **3.9** (2011–2015) | Albums move into `.picasa.ini` as `[.album:<token>]` sections; Google+ integration; later builds decouple it again. | S/I |

## 4. Version → file-format / feature change table

Only changes that are attested by a source are listed. "Introduced in" is the
earliest version for which a source shows the behaviour, **not** a proven
introduction version.

| Feature / format element | Earliest attested | What changed | Conf | Evidence |
|---|---|---|---|---|
| Per-folder sidecar `Picasa.ini` (no leading dot) | Picasa 2.x | Old name; the Lightroom plug-in (JFR) still tests the dot-less file "as old Picasa versions used that format". The renaming to `.picasa.ini` – version unknown. | S, introduction `?` | [JFR README](../../archive/picasa-face-import-jfriedl.lrplugin/README.md) |
| Backup folder for originals | ≤ 2.x `Originals`, 3.x `.picasaoriginals` | The 3.9 binary probes `.picasaoriginals` first, then `Originals`, and creates `.picasaoriginals` when neither exists. Sequential names `%s.%d.jpg`/`.mov`/`.wmv` are probed 0–99. A blog page whose text appears copied from Wikipedia says Picasa 2 and earlier kept backups in `Originals`. | S[PPY:paritas-ellenorzes-archiv-1.md] + S[WEB: [picasaas.blogspot.com](https://picasaas.blogspot.com/2013/06/features.html)] | Version of the switch `?` |
| Database folder `#db2` → `#db3` | 3.0 | First start of 3.9 can migrate a `#db2\` (Picasa 2) database; flags `p1import`/`p2import`/`p3import` in `Preferences` record which source was imported | S[PPY:picasa-elso-inditas.md], mapping to 3.0 is `I` | [Startup](../features/startup-and-shutdown.md) |
| Profile folder on Windows | always `Google\Picasa2` | The directory name was never bumped to `Picasa3` on Windows; the Mac build uses `~/Library/Application Support/Google/Picasa3/db3` | V[PDR,SBK,PPY] | [PDR blog](../../archive/PicasaDBReader/blog.md); [SBK README](../../archive/Sbktech/README.md) |
| `[Contacts]` → `[Contacts2]` ini section | "at some version" | The ini writer (3.9) emits `[Contacts2]` lines `%s;%s;%s`; the `[Picasa]` key `contactsversion` marks the layout. Introduced between 3.0 and 3.9; plausibly 3.5 with name tags (**inference**) | S[FBU], version `?` | [FBU comments](../../archive/fbuchinger/) |
| `[.album:<token>]` sections and `albums=` token list on image sections | observed with 3.9.137 | Album definitions (name, token, description, date) and membership live in the ini; replaces the `.pal` files used up to 3.8 | S[FBU] + S[WEB: [lunarship.com](https://lunarship.com/get-picasa-albums-without-picasa/)] | The type-19 extension `.pal` is still in the 3.9 exe's file-type table `[PPY:picasa-idorend-viselkedes.md]`; see [supported file types](supported-file-types.md) |
| Face data | 3.5 (name tags) | Faces in the ini as `faces=rect64(…),<contact id>;…`; people in `contacts.xml`; templates in `facetemplatesV2.db`; ini keys `frversion`, `contactsversion`, `P2category` | S/V[PPY, FBU, P3M] | [faces](../features/faces-and-people.md) |
| `star=yes` and `starlist.txt` | 3.9 binary | The 3.9 binary keeps the star list in `starlist.txt` in the profile; `imagedata_star.pmp` is a legacy column that is **not** among the 44 columns the 3.9 binary registers. The ini key `star=yes` is older (FBU documents it for 3.8). | S[PPY:pmp-database.md], S[FBU] | [PMP tables](../storage/pmp-tables.md) |
| `crop=` forms | before 3.9 → 3.9 | The old five-number `crop=` is replaced by `crop=rect64(<hex>)` and the `crop64=1,<rect64>` chain item | S[PPY:picasa-ini-format.md] | [ini](../storage/picasa-ini.md) |
| `finetune` → `finetune2` | before 3.9 | `finetune=` (v1) is the older form of the Fill Light/Highlights/Shadows/Color-temperature panel; 3.9 writes `finetune2=` | S[PPY:picasa-ini-format.md] | [filters](../storage/filters-reference.md) |
| `moviestart=` / `movieend=` | 3.9 binary | Non-destructive video trim (see [architecture](architecture.md)) | S[PPY] | [movie](../features/movie.md) |
| 24 new filters, Google+ share | 3.9 | Blog post 2011-12-08 | V[WEB] | [effects](../features/effects.md) |
| Upload size option "best for web sharing"/original size | 3.9 | Blog post / Softpedia | S[WEB] | [export and sharing](../features/export-and-sharing.md) |
| `AutoUpgradeCheck` / `AutoUpgradeAsk` update prefs and `updates.picasasoftware.com` (Lifescape updater) | 3.9 binary | Update check was in the product until the end but "still not functional" in 3.9.141.255 | S[PPY:picasa-indulas.md]+[WEB] | [Startup](../features/startup-and-shutdown.md) |
| `plugins/expwebsites/expwebsites.yti` (partner-upload engine) | 3.9 binary | Still shipped after the Web Albums shutdown | S[PPY] | [web albums](../features/web-albums.md) |
| PMP reading in the Lightroom plug-in | plug-in v20141120.58 | The plug-in switched from reading `.picasa.ini` to the `.pmp` database because "modern Picasa versions did not always keep INI files up to date" — evidence that by 2014 the ini was not authoritative for faces | S[JFR] | [metadata interop](../storage/metadata-interop.md) |

## 5. Platform sub-histories

* **Linux.** Available from June 2006 as a *Windows build run by a bundled
  Wine*, never a native port (heise). Wikipedia lists the last Linux release as
  2.7.3736 (2008-04-27), while heise says the final offering was "3.0 Beta for
  Linux" — a pre-configured Windows 3.0 beta plus Wine — and that no Linux 3.5
  would follow. These do not agree and we could not settle which is right (`?`).
  Deprecation: 2012-04-20 (blog post by Google; reported by
  [Linux-Magazin](https://www.linux-magazin.de/news/google-stellt-picasa-fuer-linux-ein/)
  and [heise](https://www.heise.de/news/Google-Kein-Picasa-fuer-Linux-mehr-1545805.html)).
  The 3.9.141.259 Windows binary still contains the Wine-detection code and
  Linux "About" strings `S[PPY:picasa-linux-mod.md]`.
  Details: [platforms-and-editions](platforms-and-editions.md#3-linux-via-wine).
* **macOS.** No Mac version before 2009-01-05 (beta); Intel only, OS X 10.4+.
  Before that, Mac users had only the Picasa Web Albums Uploader / an iPhoto
  plug-in `S[WEB: Ars Technica]`. Whether it was ever a Wine wrapper
  (seed claim) is unverified; see [architecture](architecture.md#1-claims-audit-of-the-seed-notes).
* **Windows.** XP, Vista, 7 officially; Softpedia lists Windows 10 for the final
  build `S[WEB]`. 2.0 ran on 98/Me/2000/XP; 2.1 dropped 98/Me.

## 6. The 2016 retirement and what kept working

* **What Google said** (support page
  [answer 6383491](https://support.google.com/picasa/answer/6383491) and
  [the 2016-02 announcement](https://googlephotos.blogspot.com/2016/02/)):
  the desktop app keeps working as it did on 2016-03-15, no further updates;
  it is no longer offered for download; Picasa Web Albums data move to
  Google Photos; from 2018-03-26 the app can no longer talk to the online
  service. API/widget deprecation was scheduled for January 2019.
* **What kept working (inferred from Google's statement plus PPY's real-install
  log):** local functions that need no Google service – browsing, editing,
  `.picasa.ini` handling, local face recognition, collages, print, export,
  backup to disk, and the built-in HTTP server if enabled. PPY states that
  "Picasa works fully offline". A network log of a real 3.9.141.259 install
  recorded only the Omaha-style update check
  (`clients2.google.com/service/update2`) and the readme blog feed
  (`picasa-readme.blogspot.com/feeds/posts/default`) `S[PPY:picasa-indulas.md]`.
  Features that call online maps (geotag map views) or online templates were
  not tested by any source (`?`).
* **Does not work:** Web Albums upload/sync, sign-in, "Sync to Web", Google+
  sharing, online name-tag sync, and automatic updates `S[WEB, PPY]`.
  Behaviour when the old endpoints are gone (timeouts, error dialogs) is not
  documented in our sources.
* **Pitfall for installers:** Google's "final version" page says to install
  over an existing copy; if that fails, uninstall, set *Tools ▸ Options ▸
  General ▸ Automatic Updates* to "Don't check for updates" and retry
  [Google Sites](https://sites.google.com/site/picasaresources/picasa/update-picasa-to-latest-version).
  More in [platforms-and-editions](platforms-and-editions.md#7-installers-and-command-line).

## 7. Community tools and re-implementations

Picasa was closed source and Google never published a file-format
specification. The following projects (cited in
[`../00-conventions-and-sources.md`](../00-conventions-and-sources.md)) are the
basis of this repository; none is a fork of Picasa itself.

| Project | What it provides | Id |
|---|---|---|
| `picasa3meta`, `metaSave` | Python readers for PMP, `thumbindex.db`, `.picasa.ini`, `contacts.xml` | `P3M`, `MSV` |
| `PicasaDBReader` | Java PMP → CSV and face extraction; documents the Windows profile path | `PDR` |
| Sbktech note | Mac 3.9.0.522 `.pmp` format description | `SBK` |
| `xkikeg/PicasaDB` | Haskell reader for `thumbindex.db` and the thumbnail cache | `XKI` |
| Franz Buchinger's `.picasa.ini` notes + comment thread | Structure of the ini (3.8) and later additions (3.9.137) | `FBU` |
| Jeffrey Friedl's Lightroom plug-in | Imports Picasa face tags into Lightroom (README is the only readable part) | `JFR` |
| `immich-go` | Reads `star`, `caption` and albums from `.picasa.ini` when importing | `IMG` |
| [`picasa2digikam`](https://github.com/Philipp91/picasa2digikam) | Script that migrates `.picasa.ini` and `contacts.xml` to digiKam; notes that Picasa's yellow "tags" live inside the image files and that face tags can be pushed into XMP by a Tools-menu command | `WEB` |
| `sanchomuzax/PicasaPy` | A re-implementation whose `docs/specs/` contains binary-analysis notes of 3.9.141.259; used here only as a source of evidence | `PPY` |
| `rzbhatti/picasa.app` (GitHub container) | Runs 3.9.141.259 under Wine in Debian — evidence the final build runs on current Linux | `WEB` |

The seed notes also list PicasaOpenMap, picasasnap, FlyPhotos and others
`[OVW]`; they were not reviewed for this page.

## Open questions

1. **Exact acquisition day** (13 July 2004 appears in secondary sources only) and the **first Picasa release date** (Wikipedia 2002-10-15 vs. © 2003 in the binary).
2. **Introduction versions** of `.picasa.ini` (dotted), `.picasaoriginals`, `#db3`, `[Contacts2]`, `[.album:…]` – only observed-in versions are known.
3. Picasa 1.x and 2.0–2.4 builds and dates; Picasa 3.0 final build number (only beta builds 57.44/57.52 seen).
4. Linux: last release 2.7.3736 (Wikipedia) vs "3.0 Beta for Linux" (heise).
5. Mac 3.9.0.522 (SBK) release date; relation of Mac 3.9.0.x to Windows 3.9.13x.
6. Whether Picasa 2.x wrote the `Originals` backup and `Picasa.ini` *exactly* as Wikipedia-derived text says (it also claims "`.picasaoriginals` on Mac OS X" for Picasa 2).
7. Date of the last working update check; the update-check server's behaviour after 2016.
