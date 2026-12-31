# Search and filtering

How Picasa finds pictures: the live **search box**, the **filter buttons** beside
it (stars, faces, movies, geotagged, uploaded), the **age slider**, **colour
search**, **similarity search**, **duplicate search**, and the *Search Result*
state that replaces the folder view. It also documents the index file that backs
search, `db3\wordhash.dat`. Folder-list sorting is in
[`library-and-folders.md`](library-and-folders.md) §8.2; per-album picture order in
[`albums-and-collections.md`](albums-and-collections.md) §4. Layout of the search
bar is owned by [`../gui/library-window.md`](../gui/library-window.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141.259 unless stated) / Windows
Sources: [PPY:picasa-kereses-modok.md], [PPY:picasa-szinkereses.md],
         [PPY:picasa-hasab-csoportfejlecek.md], [PPY:pmp-database.md],
         [PPY:album-sorrend.md], [PPY:picasa-importalas.md] (duplicates),
         [WEB] https://support.google.com/picasa/answer/156339?guide=16027,
         [OVW]
```

Confidence tags: [`../00-conventions-and-sources.md`](../00-conventions-and-sources.md).

> **Coverage note.** The original's text-matching rules (which fields are
> searched, operators such as `camera:` or `date:`) are **not** documented in the
> sources used for this page. They are listed as open questions rather than
> guessed. What *is* documented, from the binary: the filter buttons, the age
> slider's formula, the colour classifier and the index file.

## 1. The search state

Search is one **state** of the library, not a separate window:

| Element | Resource | Behaviour | Conf |
|---|---|---|---|
| Search box | `searchcontainer/searchbutton` (a toggle) + text field | Typing filters the picture area as you type; the toggle is *on* while a search is active. | S |
| **Back to View All** | `searchoptions/viewallbutton`, tooltip "Exit Search Mode" | Leaves the search and returns to the folder/album that was open. | S |
| "Search Result:" | `label_searchresult` (hidden), `searchresult` | The header line of the result view. | S |
| Result view | – | Shows pictures from *all* folders; it behaves like a **virtual folder** (token `]search` exists in `albumdata`). The view is re-run through one central routine (`0x0065b840`) whenever a filter button changes. | S / I |

The search bar is `searchoptions.tre`; thirteen items in it are **commented out**
in the shipped file (`similarrect`, `loadsim`, `clearsim`, `savetoalbum`,
`digicam`, …) – remnants of earlier designs, kept alive only via hotkeys/menus
(§6). `S[PPY]`

## 2. The index: `wordhash.dat`

`db3\wordhash.dat` is an **inverted index**: a dictionary of words, each with a
list of `thumbindex` record numbers. The class is `CIndexer`
(`.\thumblab\CIndexer.cpp`). `S`

* Format: float version `1.6`, entity count, pooled NUL-terminated words, then for
  every word an offset and a posting list of row numbers (byte layout in
  [`albums-and-collections.md`](albums-and-collections.md) §4.1).
* The word space is **shared** by several kinds of tokens:

| Token form | Use | Conf |
|---|---|---|
| `]album:<token>` | Ordered list = display order of a folder or album. | S |
| `]hidden`, `]star` | Hidden / starred pictures. | S |
| `color:red` … | The colour search buckets (§5). | S |
| plain words | Presumably caption/keyword/file-name words; the exact fields are **not** proven. | ? |

* Because it holds picture **order** as well as search words, it is *not* a pure
  cache – deleting it loses manual order. `S`
* The seed notes (`overview.md`) describe an in-memory trie/inverted index; the
  recovered design is an on-disk pooled dictionary with posting lists. `S`
* Integrity errors reported by the loader: "Inconsistent dictionary.PoolSize()",
  "wordhash.dat: incorrect entity count", "wordhash.dat file: excess data". `S`

## 3. Filter buttons

The search container has **six** toggles (resource names under
`searchcontainer/`):

| Button | Resource | Filter | Conf |
|---|---|---|---|
| Search | `searchbutton` | Master toggle – text/age/colour search active. | S |
| Starred | `starsearch` | Only starred pictures (`]star`). | S |
| Faces | `facesearch` | Only pictures that contain faces. | S |
| Movies | `moviesearch` | Only video files. | S |
| Geotagged | `geotagsearch` | Only pictures with GPS coordinates. | S |
| Uploaded | `webview` | Pictures uploaded to a web album (`]history:upload`). | I |

The buttons combine (logical AND) and each one re-runs the search. Tooltips and
EN captions are in the string table; the verbatim texts were not extracted. `?`
In `searchoptions.tre` the `facesearch` and `dupesearch` buttons are **hidden**
(the faces filter is reached from the People UI; the duplicate search from the
menu, §7). `S`

See also [`tags-captions-and-stars.md`](tags-captions-and-stars.md),
[`faces-and-people.md`](faces-and-people.md),
[`places-and-geotagging.md`](places-and-geotagging.md).

## 4. The age slider ("Filter by date range")

A slider `timeslider/scaleslider` (97 × 13 px, inside `searchcontainer/timecontainer`)
limits results to pictures **not older than** a chosen age. Although the label
reads *Filter by date range*, it is an **age** filter from now back, not a
from–to range. `S`

Let `s ∈ [0, 1]` be the slider position (float stored in the search state,
default `0.0`).

* `s == 0` → **no filter**.
* Otherwise: `days = 2^(13·(1 − s)) + 1`; cutoff = *now* − `days` days; only
  pictures with a date **later than the cutoff** pass. `S`
* Label: "Pictures up to **%d** days/weeks/months/years old." with the unit chosen
  by: `days < 30` → days; else `weeks < 10` → weeks; else `months ≤ 12` or
  `years == 0` → months; else years. `S`

| `s` | `days` (≈) | Label |
|---|---|---|
| 0.02 | 6 842 | 18 years |
| 0.10 | 3 328 | 9 years |
| 0.20 | 1 352 | 3 years |
| 0.30 | 550 | 1 year |
| 0.40 | 224 | 7 months |
| 0.50 | 91 | 3 months |
| 0.60 | 38 | 5 weeks |
| 0.70 | 15.9 | 15 days |
| 0.80 | 7.1 | 7 days |
| 0.90 | 3.5 | 3 days |
| 1.00 | 2 | 2 days |

The unit switches at `s ≈ 0.3382` (years → months), `0.5302` (months → weeks) and
`0.6263` (weeks → days). `S` The date compared is the picture's metadata date
(first FILETIME of the `thumbindex` record). `S`

The slider is **unrelated** to the Timeline view ([`timeline.md`](timeline.md)).

## 5. Colour search

Picasa classifies every picture into one or more of **seven colour words** and
stores them as index tokens, so the colour search is just a word lookup.

| Token | Colour |
|---|---|
| `color:red` | red |
| `color:orange` | orange |
| `color:yellow` | yellow |
| `color:green` | green |
| `color:blue` | blue |
| `color:purple` | purple |
| `color:pink` | pink |
| `color:black`, `color:white`, `color:gray` | achromatic pictures (all three are written together) |

`S[PPY:picasa-szinkereses.md]`

### 5.1 The classifier

Function `0x009dbd10` (name table `0x00424c20`, caller `0x00425f60`). The raster is
most likely the cached thumbnail (strong inference, not proven). For each pixel
(BGRA):

1. `MAX = max(R,G,B)`, `MIN = min(R,G,B)`, `Δ = MAX − MIN`. If `MAX == 0` skip.
2. Saturation `S = Δ·255 / MAX`. If `S ≤ 50` skip (grey/white/black pixel).
3. Hue `H1530` on a 0–1529 circle; `H = H1530 / 6` (0–254); bucket
   `b = H / 10` (0–25).
4. The bucket's weight grows by `S` (saturation-weighted vote).

Buckets map to colour names:

| `b` | Colour |
|---|---|
| 0 and 24 | red |
| 1–3 | orange |
| 4 | yellow |
| 5–11 | green |
| 12–17 | blue |
| 18–21 | purple |
| 22–23 | pink |
| **25** | **no colour** – a measured gap (hue ≈ 250–254) |

The **largest** bucket wins; ties go to the **higher index**. There is no absolute
threshold. If no pixel passes the saturation test the picture is tagged with the
three achromatic words. `S`

The `avgcolor` field of `imagedata_avgcolor.pmp` is **not** an input of the colour
search (it is the average colour used for placeholders). `S`

> UI note: a colour chooser (swatches) lives in the search box; its layout is a
> GUI matter. The seed notes mention it; no further behaviour is documented.

## 6. Similarity search

* `Ctrl+F7` loads a sample picture (`loadsim`), `Ctrl+F8` clears it (`clearsim`).
  The result state is titled **"Similarity Search Results"**. `S`
* The visible buttons for this were commented out of `searchoptions.tre`; it is a
  development-time or hidden feature in 3.9. `S`
* **Tools ▸ Save Search Results…** (`ID_SAVESEARCH`) saves the current result as
  an album ([`albums-and-collections.md`](albums-and-collections.md)). `S`

## 7. Duplicate search

`Tools` item `ID_DUPES` ("Display duplicate files" – English label not verified
against the resource) – command `0x9d57` – sets `searchbutton = 1` and
`dupesearch = 1`, and re-runs the search. Duplicates are decided by the same
content value `originfast` (MD5) used by import
([`import.md`](import.md) §7). It performs **no file operations**; the user must
delete files manually. `Ctrl+F6` shows the `dupesearch` toggle. `S`

## 8. Sorting

| Where | Options | Conf |
|---|---|---|
| Folder list (left) | Sort by date / name / size, with group headers; see [`library-and-folders.md`](library-and-folders.md) §8.2 | S |
| Pictures inside a folder/album | One-shot reorder: Name, Date, Size, Reverse (`Sort::` submenu); manual drag order; **not stored as a mode** | S |
| Search results | No separate sort command is documented; the result order is not specified | ? |

## 9. What is *not* known

* Which fields feed the plain-word search (file name, caption, keywords, folder
  name, EXIF camera model, tags).
* Whether there is a query syntax (quoted phrases, `-` exclusion, `date:`,
  `camera:` operators).
* Behaviour at the start of typing (debounce, minimum length).
* Date-range from–to filters other than the age slider.
* Whether the *Uploaded* filter uses `]history:upload`.

## Open questions

1. Indexed text fields and operator syntax of the search box. `?`
2. Sort order of search results. `?`
3. Whether the colour search runs on the thumbnail cache or the full image, and the
   cause of the `b = 25` gap (a decompiler artefact vs a real hue gap). `?`
4. Verbatim English tooltips of the five filter buttons and of the `ID_DUPES` menu
   item. `?`
5. The full list of tokens stored in `wordhash.dat` for a normal library (only
   `]album:…`, `color:*`, `]hidden`, `]star` were confirmed). `?`
