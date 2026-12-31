# Picasa legacy specification – documentation map

Everything here describes **Google Picasa 3** (the Windows desktop application,
final release line 3.9.141) as observed and reverse-engineered from the program
and its files. Start with [`00-conventions-and-sources.md`](00-conventions-and-sources.md):
it defines the confidence tags (`V` verified, `S` single-source, `I` inferred,
`?` unknown), the source identifiers used in citations and the list of known
contradictions between sources.

## Overview – what Picasa was

| Page | Content |
|---|---|
| [`overview/history-and-versions.md`](overview/history-and-versions.md) | Release history, version differences, the shutdown |
| [`overview/platforms-and-editions.md`](overview/platforms-and-editions.md) | Windows, Mac and Linux editions and how they differ |
| [`overview/architecture.md`](overview/architecture.md) | What is known about the program's internals, with an audit of the seed note [`overview.md`](../overview.md) |
| [`overview/supported-file-types.md`](overview/supported-file-types.md) | Image, RAW and video formats and how they are detected |
| [`overview/glossary.md`](overview/glossary.md) | Terms, Picasa's own UI vocabulary, Hungarian → English glossary for the PicasaPy sources |

## Storage – the files Picasa reads and writes

| Page | Content |
|---|---|
| [`storage/picasa-ini.md`](storage/picasa-ini.md) | The per-folder `.picasa.ini`: grammar, every section and key, life cycle, parsing and round-trip rules |
| [`storage/filters-reference.md`](storage/filters-reference.md) | The `filters=` / `redo=` edit chain and each filter's parameters |
| [`storage/non-destructive-editing.md`](storage/non-destructive-editing.md) | Edit, Save, Undo Save, Revert and the `.picasaoriginals` backup |
| [`storage/data-encodings.md`](storage/data-encodings.md) | `rect64`, variant time, FILETIME, number formats, colours |
| [`storage/pmp-format.md`](storage/pmp-format.md) | Byte layout of the `*.pmp` column files |
| [`storage/pmp-tables.md`](storage/pmp-tables.md) | The `imagedata`, `albumdata`, `catdata` tables: every column |
| [`storage/thumbindex-db.md`](storage/thumbindex-db.md) | `thumbindex.db`, the path index that numbers every file |
| [`storage/thumbnail-cache.md`](storage/thumbnail-cache.md) | `*_index.db` + `*_0.db` thumbnail, preview, album-cover and face-template stores |
| [`storage/contacts-xml.md`](storage/contacts-xml.md) | `contacts.xml`, the people list |
| [`storage/metadata-interop.md`](storage/metadata-interop.md) | What Picasa reads and writes inside image files (EXIF, IPTC, XMP) |
| [`storage/profile-directory.md`](storage/profile-directory.md) | Where everything lives on disk: profile folders, helper files, caches |

## Features – what the program does

| Area | Pages |
|---|---|
| Library | [`library-and-folders`](features/library-and-folders.md) · [`import`](features/import.md) · [`albums-and-collections`](features/albums-and-collections.md) · [`search-and-filtering`](features/search-and-filtering.md) · [`timeline`](features/timeline.md) · [`backup`](features/backup.md) · [`startup-and-shutdown`](features/startup-and-shutdown.md) |
| Metadata | [`tags-captions-and-stars`](features/tags-captions-and-stars.md) · [`faces-and-people`](features/faces-and-people.md) · [`places-and-geotagging`](features/places-and-geotagging.md) |
| Editing | [`editing-tools`](features/editing-tools.md) · [`effects`](features/effects.md) |
| Output | [`viewer-and-slideshow`](features/viewer-and-slideshow.md) · [`collage`](features/collage.md) · [`movie`](features/movie.md) · [`export-and-sharing`](features/export-and-sharing.md) · [`print`](features/print.md) · [`web-albums`](features/web-albums.md) |

## GUI – windows, geometry and interaction

Start with [`gui/README.md`](gui/README.md) (the overall window model and how the
geometry data were derived), then:

| Page | Content |
|---|---|
| [`gui/design-tokens.md`](gui/design-tokens.md) | Colours, fonts, spacing and other shared values |
| [`gui/library-window.md`](gui/library-window.md) | The main window: layout, sizes, states |
| [`gui/right-drawer.md`](gui/right-drawer.md) · [`gui/photo-tray.md`](gui/photo-tray.md) | Right-hand panel and the photo tray |
| [`gui/editor-layout.md`](gui/editor-layout.md) | The editor view at pixel level |
| [`gui/dialogs.md`](gui/dialogs.md) · [`gui/options-dialog.md`](gui/options-dialog.md) | Dialogs and the Options dialog |
| [`gui/menus.md`](gui/menus.md) · [`gui/context-menus.md`](gui/context-menus.md) | Menu bar and context menus |
| [`gui/keyboard-shortcuts.md`](gui/keyboard-shortcuts.md) · [`gui/mouse-and-selection.md`](gui/mouse-and-selection.md) | Input |
| [`gui/screenshots/`](gui/screenshots/README.md) | **Postponed:** the planned screenshot collection and capture protocol |

## Code and test data

* [`../implementations/python`](../implementations/python/README.md) – the Python
  reference library and `picasa-legacy` command-line tool.
* [`../spec/testvectors`](../spec/testvectors/) – language-neutral JSON vectors and
  `.picasa.ini` fixtures that every implementation should satisfy. Regenerate
  with `spec/testvectors/generate.py`.
* [`../scripts/check_links.py`](../scripts/check_links.py) – verifies relative links
  and anchors in the Markdown files.
* [`../archive`](../archive) – the third-party references this work started from
  (read-only; each keeps its own licence).

## Reading order

1. **Understand the data:** [`storage/picasa-ini.md`](storage/picasa-ini.md) → [`storage/pmp-format.md`](storage/pmp-format.md) → [`storage/thumbindex-db.md`](storage/thumbindex-db.md) → [`storage/pmp-tables.md`](storage/pmp-tables.md) → [`storage/thumbnail-cache.md`](storage/thumbnail-cache.md).
2. **Understand the behaviour:** the feature page for the area you care about; each ends with open questions.
3. **Rebuild the interface:** [`gui/README.md`](gui/README.md), then the page for each window.
