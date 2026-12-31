# Conventions and sources

This page explains how the documents in this repository are written, how much
you can trust each statement, and where the information comes from. **Read it
once before relying on any other page.**

## 1. Ground rules

1. **Nothing here is an official Google specification.** Picasa was closed
   source. Everything is reverse-engineered by third parties (inspecting files,
   binaries, resource packs and behaviour). We re-state, cross-check and organise
   that work; we do not add facts out of thin air.
2. **Say how sure you are.** Every non-trivial claim carries a confidence tag
   (section 2). If a number or behaviour is not in any source, write
   `unknown` and list it under *Open questions* – never guess.
3. **Original Picasa UI strings stay in English** (e.g. `Folder Manager`,
   `I'm Feeling Lucky`). Some upstream sources are Hungarian; translate prose,
   keep identifiers, file names, constants and UI strings exact.
4. **Write in your own words.** Upstream projects carry licences (GPL-3.0 for
   several of them – see section 4). We summarise facts and cite the source; we
   do not paste or machine-translate their text. Short identifiers, constants,
   formulas and file-format layouts are facts and are reproduced exactly.
5. **Files, formats and observable behaviour only.** This project documents
   interoperability facts (file formats, key names, encodings, UI geometry and
   behaviour). It does not ship Google binaries, resource packs, or code
   decompiled from them.

## 2. Confidence tags

Use these tags in tables (column `Conf`) or inline in brackets.

| Tag | Meaning |
|---|---|
| **V** | *Verified* – at least two independent sources agree, **or** it was measured against real data/binaries by a source that shows its evidence, **or** our own test vectors reproduce it. |
| **S** | *Single source* – one source states it, no contradiction found. Name the source. |
| **I** | *Inferred* – a reasonable deduction or hypothesis; not directly evidenced. |
| **?** | *Unknown / disputed* – listed so nobody has to rediscover that it is open. State the competing views. |

Tags may be combined with the source id, e.g. `S[SBK]`, `V[P3M,PDR]`.

## 3. Document conventions

* Every page starts with a title, a one-paragraph scope, then a small header:

  ```text
  Status: Draft | Reviewed
  Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
  Sources: [ID], [ID] ...
  ```
* Pages end with **Open questions** (anything tagged `?` or `unknown`) and,
  for GUI pages, a **Screenshots (planned)** section (see
  [`gui/screenshots/README.md`](gui/screenshots/README.md)).
* Use relative links between pages. Use fenced code blocks for file contents
  and byte layouts. Integers in hex are written `0x...`; byte sequences as
  `3F CC CC CD` (file order) – always say which order you mean.
* Where a file format is described, give: layout table, field semantics,
  parsing algorithm, writing rules, quirks/edge cases, and at least one worked
  example. The reference implementation under
  [`../implementations/python`](../implementations/python) and the language
  neutral test vectors under [`../spec/testvectors`](../spec/testvectors)
  are the executable form of these pages.
* Pixel/geometry values: give the unit (px at 100 % DPI), whether the value is
  *normative* (from a layout/resource file) or *observed* (from a screenshot),
  and which window state it applies to.

## 4. Source catalogue

Ids are used in `Sources:` headers and confidence tags.

### 4.1 Material vendored in `archive/` (the starting references)

| Id | What | Location | Licence note |
|---|---|---|---|
| `FBU` | Franz Buchinger's reverse-engineered `.picasa.ini` structure (Picasa 3.8) plus the community comment thread (3.9.137 additions, `[Contacts2]`, `[.album:…]`, `redo`, `moddate` …) | [`archive/fbuchinger/`](../archive/fbuchinger) | Public domain (per file header) |
| `P3M` | `picasa3meta` Python 2 library (PMP, thumbindex.db, .picasa.ini, contacts.xml, exiv2) | [`archive/picasa3meta/`](../archive/picasa3meta) | GPL-3.0 |
| `MSV` | `metaSave` – example tool built on `picasa3meta` | [`archive/metaSave/`](../archive/metaSave) | GPL-3.0 |
| `PDR` | `PicasaDBReader` Java tools (PMP → CSV, face extraction) + blog post | [`archive/PicasaDBReader/`](../archive/PicasaDBReader) | MIT-style (see its `LICENSE`) |
| `SBK` | Sbktech, *The Picasa .pmp format* (Mac Picasa 3.9.0.522) + Java row reader | [`archive/Sbktech/`](../archive/Sbktech) | blog post, see source |
| `IMG` | `immich-go` Go parser of `.picasa.ini` (star, caption, albums) | [`archive/immich-go/`](../archive/immich-go) | see upstream |
| `JFR` | Jeffrey Friedl's *Picasa Face Import* Lightroom plug-in README (the Lua is compiled bytecode and not usable as a source) | [`archive/picasa-face-import-jfriedl.lrplugin/`](../archive/picasa-face-import-jfriedl.lrplugin) | donationware; README only |
| `OVW` | The repository's own seed notes: [`overview.md`](../overview.md) and [`ini/format.md`](../ini/format.md). Several claims there are unverified (they came from an AI notebook); the pages in `docs/` mark which survive cross-checking. | repo root | this repo |

### 4.2 External sources used by the documents

| Id | What | URL | Licence note |
|---|---|---|---|
| `XKI` | `xkikeg/PicasaDB` – Haskell/C++ reader for `thumbindex.db` entries (timestamps, file type, 26-byte block decoded) and `*_index.db` / `*_0.db` thumbnail cache | <https://github.com/xkikeg/PicasaDB> | GPL-3.0 |
| `PPY` | `sanchomuzax/PicasaPy` – a modern re-implementation whose `docs/specs/` folder holds very detailed (Hungarian-language) specifications derived from binary analysis of Picasa 3.9, its resource pack (`respack.yt`) and real databases. Cite as `PPY:<file>.md`. Largely AI-assisted work; treat statements without shown evidence as `S`. | <https://github.com/sanchomuzax/PicasaPy/tree/main/docs/specs> | GPL-3.0 |
| `SUP` | Super User answer *What file format/database format does Picasa use?* | <https://superuser.com/questions/151146/> | CC BY-SA |
| `WEB` | Any other web page – always give the URL in the text | – | – |
| `OBS` | An observation or measurement: a test vector, a synthetic file created for this repo, or – on the GUI pages – a pixel measurement on a screenshot **as reported in the PPY notes** (taken by the PPY authors; no screenshots are in this repository yet). Pages state which, and the method. | – | this repo / PPY |

**"The owner" / "the corpus".** Pages that rely on `PPY` sometimes mention "the
owner's" screenshots, database or ini corpus. That is the PicasaPy author's own
own Picasa installations (one large catalogue of about 140,000 files plus
small test catalogues; Hungarian and English UI builds). Counts such as "859 ini files" describe that one corpus, not Picasa
in general, so they carry at most `S` confidence. The raw data is not in this
repository, and personal content (paths, names, photos) is never reproduced.
Ticket numbers like `#6866` or job ids in citations point into the PicasaPy
tracker and are given only so the original evidence can be found.

The licence column is a reminder to **cite instead of copy**. The code in
`implementations/` is written from the format descriptions, not ported from
the GPL sources.

## 5. Known inconsistencies between sources (kept here so they are not re-litigated)

| Topic | Disagreement | Resolution used in these docs |
|---|---|---|
| `rect64` divisor | `FBU`/`OVW` and a VBA snippet divide by `65536`; `P3M`, `PDR` and `MSV` divide by `65535` | `65535` – it maps `ffff` to exactly `1.0` (a full-width crop is stored as `…ffff`). See [`storage/data-encodings.md`](storage/data-encodings.md). |
| `rect64` width | Examples show 15-digit values such as `rect64(5bf05d4f9bcfad1)` | The hex string has its leading zeros stripped; left-pad to 16 digits before decoding. |
| PMP field type `0x03` / `0x07` | `SBK`/`PDR`/`P3M` read them unsigned | Binary analysis (`PPY:pmp-database.md`) says signed (`int8`, `int32`). |
| PMP type `0x06` | `SBK` "string (possibly CSV)"; `P3M` "string" | Treated as a NUL-terminated string whose content is a comma-separated list (`XKI`). |
| `thumbs.db` | `SBK`/`OVW` describe the `.db` files as "the standard Windows `thumbs.db` format" / one big `thumbs.db` | The cache files are `thumbs_*`, `*_index.db` + `*_0.db` pairs with a custom index (`XKI`, `PPY`); not OLE2 compound files. See [`storage/thumbnail-cache.md`](storage/thumbnail-cache.md). |
| `thumbindex.db` vs `thumbs_index.db` | Easy to confuse | Completely different formats and magics. See [`storage/thumbindex-db.md`](storage/thumbindex-db.md). |
| `faces=` person id `ffffffffffffffff` | FBU thread: "recognised but not yet confirmed" suggestion | `ignored` face – live measurement on Picasa 3.9.141 (`PPY`); suggestions are not stored in the ini. See [`storage/picasa-ini.md`](storage/picasa-ini.md#74-faces). |
| Second `thumbindex.db` timestamp | PPY's diagnostic CSV header calls it "Access Time"; `XKI`/`PDR` call it modified | Last-write (modified) time – behaviour-based finding in `PPY`. See [`storage/thumbindex-db.md`](storage/thumbindex-db.md#4-the-two-timestamps). |

## 6. Contributing

* Prefer evidence: hex dumps, minimal `.picasa.ini` snippets, screenshots with
  scale, resource-file excerpts (short!).
* When you resolve a `?`, change the tag, cite the evidence, and add a test
  vector under [`../spec/testvectors`](../spec/testvectors) if the answer is
  machine checkable.
* Never commit personal photos, real face data, or real `contacts.xml`
  content. Anonymise samples (random names, synthetic ids).
