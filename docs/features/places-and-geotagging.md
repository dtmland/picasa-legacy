# Places and geotagging

How Picasa 3 attaches a geographic location to a picture: the **Places** panel
with its embedded Google Maps page, the Tools ▸ Geotag submenu and its Google
Earth dependency, the `geotag=` key in `.picasa.ini`, the `lat` / `long` /
`geoview` columns of the db3, what Picasa reads from and writes into the EXIF
GPS block, and what stopped working when the Google services changed. It ends
with a recipe for tools that want to read the locations without Picasa.

Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY:picasa-helyek-panel.md], [PPY:pmp-database.md],
[PPY:picasa-ini-format.md], [PPY:picasa-metaadat-tulajdonsagok.md],
[PPY:picasa-menu-parancsok-viselkedes.md], [PPY:picasa-imagedata-rekord.md],
[FBU], [IMG], [OVW], [WEB] (two community pages, URLs in §10)

Related pages: [`../storage/picasa-ini.md`](../storage/picasa-ini.md) (file
syntax), [`../storage/pmp-tables.md`](../storage/pmp-tables.md) (column list),
[`../storage/metadata-interop.md`](../storage/metadata-interop.md) (EXIF GPS in
the JPEG saver), [`search-and-filtering.md`](search-and-filtering.md) (the
*Geotagged* filter button), [`library-and-folders.md`](library-and-folders.md)
(folder `location` text), [`export-and-sharing.md`](export-and-sharing.md)
(KML/Google Earth export), [`../gui/right-drawer.md`](../gui/right-drawer.md)
(Places panel geometry), [`../gui/menus.md`](../gui/menus.md).

Confidence tags: **V** verified (several independent sources or a measurement),
**S** single source, **I** inferred, **?** unknown. `[PPY]` here means the
Hungarian research specs that analysed the 3.9.141 binary and a 859-file
`.picasa.ini` corpus; nothing in this page is a design for a re-implementation.

---

## 1. Quick facts

| Fact | Conf | Source |
|---|---|---|
| A location is **one latitude/longitude pair** (decimal degrees, WGS-84 assumed). No altitude, no place name, no accuracy field is stored by Picasa's own geotag. | V | [PPY], binary format string `%lf,%lf` + 84/84 corpus lines |
| The per-folder `.picasa.ini` holds it as `geotag=<lat>,<lon>` with **exactly six decimals**. | V | [PPY] |
| The central db3 holds it too, in `imagedata` columns `lat`, `long` (doubles) and `geoview` (a KML `<LookAt>` string). | V | [PPY:pmp-database.md] |
| The Places panel is a **local HTML page in an embedded browser control** (the Internet Explorer engine: S) that loads the **Google Maps JavaScript API v3** over the network. | V | [PPY], page header in `geopanelscript_v3.html` |
| *Geotag With Google Earth…* needs a **Google Earth COM server** registered on the PC; without it Picasa shows an "install Google Earth" dialog instead. | V | [PPY], registry-key check in the binary |
| The panel's "clear" removes the ini key only; the menu command *Clear Geotags* is a different, "harsher" operation. Whether the menu command rewrites the files' EXIF GPS is **inferred from its warning text**. | S/I | [PPY] |
| On JPEG export/"Save a copy" Picasa writes its geotag into the EXIF GPS tags when it differs from the source. | S | [PPY] (binary reading, not measured live) |
| Since about March 2016 the Places panel no longer loads on current Windows setups (old IE engine vs. changed Google Maps API); community patches exist. | S | [WEB] (§12) |

---

## 2. Where location data lives

| Place | Form | Written when | Conf |
|---|---|---|---|
| `.picasa.ini` of the folder, section `[<file name>]` | `geotag=<lat>,<lon>` line (see §3) | Places-panel set/clear; Google Earth geotagging (I) | V |
| db3 `imagedata_lat.pmp`, `imagedata_long.pmp` | f64 degrees, only rows that have a value | on geotagging ("sparse" columns) | V |
| db3 `imagedata_geoview.pmp` | string, KML `<LookAt>` fragment | with the coordinates | V |
| Image file, EXIF GPS IFD | GPS tags (`GPSLatitude`, `GPSLatitudeRef`, …) | **read** on scan; **written** by the JPEG saver on export / save-a-copy if different | S (write side) |
| Folder / album text `location=` | free text such as `City, State, Country` | user types it in folder/album properties | V (§7) |
| `[Picasa] gpsversion` | integer schema/analysis counter | by Picasa | S (identified in the binary, not observed in a live ini) |

There is **no** sidecar file for locations and no web-service state for them
that the sources document.

---

## 3. The `geotag=` key in `.picasa.ini`

```
[IMG_0001.JPG]
geotag=38.706944,-9.136111
```

(The coordinates are an illustrative synthetic pair; the real corpus values
are not reproduced here.)

| Property | Value | Conf |
|---|---|---|
| Key name | `geotag`, written in the per-image block **after** `caption` and `keywords` and **before** `faces`: the writer order is `caption, keywords, geotag, faces, originhash, star, onlinechecksum, photoid, origloc` | V[PPY] |
| Value | `<latitude>,<longitude>`, one comma, no space | V |
| Numeric format | C `%lf,%lf` → **always 6 decimals, trailing zeros kept** (`38.706940`, not `38.70694`); decimal point in all 84 corpus lines (behaviour under other Windows locales not examined) | V |
| Sign | negative for S and W (ordinary decimal degrees) | I |
| Field count | exactly two; no altitude. Corpus: 84 lines, none with three fields | V |
| Reader | `sscanf("%lf,%lf")`: tolerant, accepts fewer decimals. The ini page of this repo notes the key is dropped if it does not have exactly two fields | V / S |
| Corpus | 84 `geotag=` lines in 859 `.picasa.ini` files; all on `.jpg`; **0 of 86 video sections** carry one | V[PPY] |
| Value range checks (±90 / ±180) | not documented; no sample outside the range | ? |

Write side details a writer-compatible tool should honour: keep the six
decimals, keep the key position, and write CRLF line endings
([`../storage/picasa-ini.md`](../storage/picasa-ini.md)).

The ini reader groups `geotag` with the **metadata** keys (together with
`rating star caption keywords faces albumlist hidden screensaver suppress
onlinechecksum`). The reader has no word-index call for it; whether `geotag`
influences any search token other than the *Geotagged* filter (§10) is not
verified. [PPY:picasa-ini-format.md, S]

---

## 4. The Places panel

### 4.1 Role and where it sits

The panel (UI title string `GeoPanel::title`, "Places"; Hungarian UI: "Helyek")
is one of the right-hand "drawer" panels next to People and Tags; geometry and
tab order are in [`../gui/right-drawer.md`](../gui/right-drawer.md). It shows a
Google map with markers that the native side (re)builds in a batch
(`beginAddingMarkers` … `endAddingMarkers`) and tells the page how many pictures
are selected (`setNumSelected`); pictures can be dragged from the grid onto the
map to give them that location. Which set the markers are built from (selection
or all shown pictures) is not stated; the clear button's count follows the
selection (§4.4). [PPY, S]

The panel has no resource-pack (`respack.yt`) geometry for the map itself: the
content is a web page, labels come from the page and from JavaScript variables
the native side injects. Around the map, the native resource layout has: a
title (`places_icon`, header text), an info line (`geo_info`), a map-type popup
(`map_menu`, a `popuplist`), a short list (`geolist`; its content is not
described in the sources), the map node (`mapnode`), a "loading" overlay
(`loading_base`/`loading_title`/`loading_icon`), and the address row (label
`search_label`, field `searchinput`, a `search` button). Pixel sizes are in
[`../gui/right-drawer.md`](../gui/right-drawer.md). [PPY:jobb-fiok-meretek.md, V
for the names; ? for what `geolist` shows]

### 4.2 Operations

| UI gesture | Command sent native-ward | Effect | Conf |
|---|---|---|---|
| Drop pictures on the map, confirm "Move/Put photo(s) here?" | `geotag:<checksum>,<lat>,<lon>` | **sets** `geotag=<lat>,<lon>` in the ini. The matching db3 update (`lat`/`long`/`geoview`) is not described in the sources (I) | V (command and ini effect), I (gesture mapping) |
| Info-window button **Erase location info**; panel button **Clear N Geotag(s)** | `cleargeotag:<checksum>` | **removes the ini key only**; the file's EXIF GPS is not touched | V (effect), I (gesture mapping) |
| Info-window link **Search for these photos in Picasa** | `showphotos:<checksum>` | toggles the grid search button `searchcontainer/geotagsearch` and re-filters the grid; the grid then shows `geotagged` | S (the handler address `0x00652950` is attributed by neighbourhood and the `geo::search_tip` label; no direct call edge) |
| `addmarker.png` button | `picasa.notifyPicasa('addMarker')` | sends the `addMarker` click to the native side; the resulting behaviour is not described | S / ? |
| Address search box | JS `picasa.search(...)` (§5) | the page geocodes the text with Google Maps | S |

The info window uses two wordings for the same drop: **"Move"** is shown when
the dropped pictures already have a location (the location is *moved*), **"Put"**
when they have none. [PPY, S]

The native command interpreter is function `0x006520d0` (a virtual command
handler); the three prefixes are matched literally and parsed with
`sscanf("%u,%f,%f")` / `sscanf("%u")`. The `%u` field is a **checksum that
identifies the marker group**, the same number the native side sent as the 3rd
argument of `addMarker`. [PPY, V]

### 4.3 Confirmation dialogs (measured thresholds)

| Operation | String id | Asks when | Counts | Conf |
|---|---|---|---|---|
| Change a location | `GeoPanel::geotag_warning_change` | **more than 20** items selected (`cmp ebx,0x14; jbe`) | the whole selection | V |
| Clear locations | `GeoPanel::geotag_warning_clear` | **more than 5** *geotagged* items (`cmp esi,5; jbe`) | only the selected items that have a location | V |

Texts (English UI):

* change: `You have more than a few items selected.` / `Are you sure you want to change the location of all %d items?`
* clear: `You have more than a few items selected.` / `Are you sure you want to clear the locations for all %d items?` — the `%d` is the number of **geotagged** items, not of the selection.

Below the thresholds nothing is asked; the action runs immediately. [PPY, V]

### 4.4 Labels

| Where | Text | Conf |
|---|---|---|
| Panel clear button (`GeotagPanel::clearbutton`, a template) | `Clear %d Geotag(s)` | V |
| Menu item | `Clear Geotags` (constant) | V |
| Search field | `Search for address:` | S |
| Drag ghost | `Place %d photos here` | S |
| Info window: `geo::search_tip` | `Search for these photos in Picasa` | S |
| `geo::erase_button` / `geo::erase_tip` | `Erase location info` / `Erase map coordinates(i.e., GPS information) from these photos` | S |
| `geo::photo_here` / `photos_here` | `1 photo here:` / `%d photos here:` | S |
| `geo::move_photo_here` / `move_photos_here` | `Move photo here?` / `Move %d photos here?` | S |
| `geo::put_photo_here` / `put_photos_here` | `Put photo here?` / `Put %d photos here?` | S |
| `geo::close_tip` | `Close this window` | S |
| Fallback inside the page | `Picasa failed to initialize Google Maps.` | V |
| Grid label while the Geotagged filter is on | `geotagged` (`CThumbUI::sgeotag`) | V |

`Erase map coordinates(i.e., GPS information)` in the tooltip speaks of "GPS
information", but the cleared datum is the Picasa location (the ini key): see
§6.3.

---

## 5. The embedded Google Maps page and its bridge

### 5.1 Page and engine

* The native side loads `runtime\geotag\geopanelscript_v3.html` with a
  `file://` URL and the query `?hl=<language code>`; the language code is
  handed on to the Maps API. For right-to-left languages the native side
  injects `document.getElementById('map_canvas').dir='rtl';`. [PPY, V]
* The page includes
  `http://maps.googleapis.com/maps/api/js?client=google-picasa-client&sensor=false&v=3`
  (Google Maps JavaScript API **v3**, Picasa's own client id, plain HTTP).
  **The panel therefore needs Internet access**; offline there is no map, only
  the `errorDiv` fallback text. [PPY, V]
* The host is an embedded browser control (`WebBrowserPicasaPlugin`), i.e. the
  system Internet Explorer engine, not a Picasa-private renderer. [PPY, S]

### 5.2 Native → JavaScript calls (format strings)

| Call | Arguments | Meaning | Conf |
|---|---|---|---|
| `picasa.beginAddingMarkers();` | – | start a marker batch | S |
| `picasa.addMarker(%f,%f,%d,%d);` | lat, lon, **checksum**, index | add one marker | S |
| `picasa.endAddingMarkers(%s);` | `true`/`false` | end of the marker list (meaning of the flag ?) | S/? |
| `picasa.setNumSelected(%d);` | count | tells the page the selection size (drives wording / button counts) | S |
| `picasa.updateMarker("%d","%s");` | checksum, thumbnail URL | set the thumbnail shown in the marker's info window | S |
| `picasa.newPlaceMarker("%s","%s");` | two strings | "new place": the native side adds a place (called from the same routine as `search`) | S |
| `picasa.search('%s', '%s', '%s');` | three strings | geocode the address typed by the user | S |
| `picasa.setMapType(%d);` | map type | **no effect in the v3 page** (§5.4) | V |
| `picasa.beginDragAndDrop(%d,%d);`, `updateDragAndDrop(%d,%d);`, `endDragAndDrop(%s,%d,%d,"%s","%s");` | screen x/y and drop result | pictures dragged from the grid over the map | S |

Thumbnails reach the page as local `file:///…%d.bmp` files rendered by the
native side. [PPY, S]

### 5.3 JavaScript → native

There is no separate API: the page clicks a hidden element; the native
`WebBrowserPicasaPlugin` receives `elementEventNotify(id, "click")`. The page
passes data in attributes of `<div id="hiddenDiv" style="display:none"
checksum="-1" markindex="-1" latlng="">`: `checksum`, `markindex`, `latlng`.
These feed the `geotag:` / `cleargeotag:` / `showphotos:` commands of §4.2.
[PPY, V]

### 5.4 Map type preference: dead in v3

The registry value `Preferences\maptype` (0 = road, 1 = satellite, 2 = hybrid,
3 = terrain) was applied by the v2 page; in the v3 page `picasa.setMapType` is
an **empty function**, so the saved value has no effect. [PPY, V negative finding]

---

## 6. The Tools ▸ Geotag submenu and Google Earth

### 6.1 Commands

| Menu item (EN) | Id | Command code | Handler | Conf |
|---|---|---|---|---|
| Geotag With Google Earth… | `ID_PICTURE_GEOTAG` | `0x9db4` | `0x600580` (keyboard shortcut **Ctrl+Shift+G**, dispatcher `0x005e6547`; Ctrl+G without Shift does nothing) | V |
| View in Google Earth… | `ID_VIEW_EARTH` | `0x9d9e` | dispatcher body `0x5cc831` (shares it with Clear Geotags in the table; how the two are told apart is not captured) | V / ? |
| Clear Geotags | `ID_PICTURE_GEOUNTAG` | `0x9db5` | `0x600670` (confirmation key `ClearGeoTag::warn`) | V |
| Export to Google Earth File | `ID_EXPORT_EARTH` | `0x9db0` | `0x5ccce6` (KML/KMZ export; see [`export-and-sharing.md`](export-and-sharing.md)) | V (existence) |

Menu geometry: [`../gui/menus.md`](../gui/menus.md).

### 6.2 Google Earth dependency

*Geotag With Google Earth…* first checks the registry key
`HKCR\CLSID\{8097D7E9-DB9E-4AEF-9B28-61D82A1DF784}\LocalServer32` (the Google
Earth COM object; check function `0x703980`). If the server is missing (or too
old) Picasa shows an **InstallEarth** dialog (keys
`InstallEarth:message_install` / `InstallEarth:message_update`):

> In order to use the geotagging features in Picasa, you will need to
> install/upgrade to the latest version of Google Earth. Click 'Learn More…' to
> go to the Google Earth home page.

Buttons: *Cancel*, *Continue/Launch*, *Learn More…* (opens
`http://earth.google.com`). In a **live run** of Picasa 3 under Wine without
Google Earth, Ctrl+Shift+G produced exactly this "Warning" dialog, with the
buttons *Learn More…* and *Cancel* ([PPY:picasa-gyorsbillentyuk.md], V; the
screen text there reads "install Google Earth" without "/upgrade"). When the
COM server is present the selected pictures are handed to the geotag object.
What the user does in Google Earth and how the position comes back is not
described in the sources. [PPY, V for the check/dialog; the rest ?]

### 6.3 Clear Geotags

Confirmation (Yes/No): `You are about to erase all geographic location
information (i.e., latitude and longitude) from the selected photos.`
The [PPY] analysis calls this a **different, harsher operation** than the panel
button ("the panel writes the `.picasa.ini`, this one writes the files"). The
binary shows the confirmation (key `ClearGeoTag::warn`) and the handler; the
statement that the **EXIF GPS block of the file is erased in place** rests on
that wording alone. Tag: **I**, unmeasured. Picasa's usual editing is
non-destructive ([`../storage/non-destructive-editing.md`](../storage/non-destructive-editing.md)),
so whether this command really rewrites the originals is an **open question**
(§Open questions 1).

---

## 7. Location text (not coordinates)

`location=` is a key of the `[Picasa]` section (folder) and of
`[.album:<token>]` sections (albums), e.g. `location=City, State, Country`
(42 occurrences in the corpus). It is **free text** that the user types in the
folder or album properties; it has no relation to `geotag=` and Picasa does not
derive one from the other in any source examined. [PPY, FBU, V for the key; ?
for derivation] See [`library-and-folders.md`](library-and-folders.md) and
[`albums-and-collections.md`](albums-and-collections.md).

---

## 8. db3 columns

| Column | Type | Content | Conf |
|---|---|---|---|
| `imagedata_lat` | f64 | latitude, degrees | V |
| `imagedata_long` | f64 | longitude, degrees | V |
| `imagedata_geoview` | string | KML camera fragment, e.g. `<LookAt><longitude>-9.136111</longitude><latitude>38.706944</latitude><range>143.802000</range><tilt>0.000000</tilt><heading>0.000000</heading></LookAt>` (illustrative values; the layout and 6-decimal formatting are as observed) | V |

* Record fields: `lat` at record offset `+0xb70`, `long` at `+0xbd8` (only
  useful for binary analysis). All columns are registered for every image record,
  videos included. [PPY, V]
* **`geoview` non-empty ⇔ the picture is geotagged.** In one catalogue
  (3,338 images, 65 `.pmp` columns) `lat`, `long` and `geoview` are each
  non-empty in 219 rows. A per-row comparison over 515 rows found 219 rows with
  both, **0** with only `geoview`, **0** with only coordinates, 296 with neither,
  and **0** with a non-empty `geoview` but coordinates (0, 0). So **(0°, 0°) is a
  valid stored location** and the emptiness of `geoview` is the "not geotagged"
  flag. V[PPY:pmp-database.md]
* Whether `lat`/`long` always equal the coordinates inside `geoview` was not
  compared. ?
* The `range`, `tilt`, `heading` values are the KML camera of the map view when
  the location was set ([PPY]); the sample has `tilt` 0 and `heading` 0. S
* Videos: the columns exist for every record, but the sample's 2,712 videos
  include no geotagged one, and the ini corpus has none either, so video
  geotagging is **unmeasured**. [PPY:pmp-database.md §15, ?]
* The location columns are *sparse*: they get a value only once the picture has
  been geotagged (as `caption`, `tags`, `tagdate` and `originslow` get theirs on
  tagging/editing). V[PPY:pmp-database.md]

Column list and types: [`../storage/pmp-tables.md`](../storage/pmp-tables.md).

---

## 9. EXIF GPS: reading and writing

### 9.1 What Picasa reads

The metadata reader knows the whole EXIF GPS IFD: 31 GPS tags
(0x0000–0x001e) held in Picasa's internal metadata dictionary under keys
`0x8b`–`0xa9` (a dictionary key, not the EXIF tag number; see
[`../storage/metadata-interop.md`](../storage/metadata-interop.md)), and
a dedicated **geocode reader** at `0x009f15e5` that reads keys `0x8c`, `0x8d`,
`0x8e` (`GPSLatitudeRef`, `GPSLatitude`, `GPSLongitudeRef`). GPS
coordinates are the 3 × RATIONAL (degrees, minutes, seconds) type, and the
destination coordinates `GPSDestLatitude/Longitude` are known too. [PPY, V]

What is **not** established: whether a picture whose EXIF already carries GPS
(e.g. from a camera or phone) shows up on the Places map **without** any ini
entry, i.e. whether the scanner copies EXIF GPS into `lat`/`long`/`geoview`. The
sources prove only that the GPS tags are *read* (the geocode reader). The ini
corpus has `geotag=` on 84 pictures only; a library full of camera-GPS photos
need not have the key. **?**

### 9.2 What Picasa writes into files

Apart from the *Adjust Date and Time* tool (which rewrites the date in the
source JPEG's EXIF, see [`tags-captions-and-stars.md`](tags-captions-and-stars.md)),
the measured writer of embedded metadata is the **JPEG saver** used by export,
e-mail/CD preparation and *Save a copy*
([`../storage/metadata-interop.md`](../storage/metadata-interop.md)). For the
geotag its rules are (binary `0x0045c8c1`–`0x0045c961`, no runtime
measurement; **S**):

1. The Picasa geotag is written into the GPS tags **when it differs from the
   value in the source file**; when they are equal nothing changes.
2. Missing-only fill: `GPSVersionID = 2,2,0,0` and `GPSAltitudeRef = 0` are
   added if absent. (An IFD that holds nothing but its version tag is removed. I,
   strong, unmeasured.)
3. Picasa's geotag has no altitude, so no `GPSAltitude` value is written (I);
   only the `GPSAltitudeRef = 0` filler above.
4. No source shows that placing a picture on the map also rewrites the
   **original** file's GPS tags at that moment; the panel handler is described as
   writing the ini (V) and the only measured file-GPS writer is the saver (S).
   I therefore treat the original as unchanged until export (I).

Conflict rule: on export the Picasa value overwrites the file's GPS when they
differ. Which of the two the **display** prefers is not established for the
original. A priority "`geotag=` over EXIF GPS-IFD" found in the research notes
is the behaviour chosen for a re-implementation, not a measured Picasa fact. ?

### 9.3 Other GPS-related metadata

* `[Picasa] gpsversion` — schema counter, written alongside similar counters
  (`contactsversion`, `frversion`, …). S
* A web album upload carries no location text in any evidence examined.
  The `overview.md` statement that captions/geotags sync both ways with the web
  is **unverified** (§12).

---

## 10. The search/filter side

* The search container has a **Geotagged** toggle (`searchcontainer/geotagsearch`)
  that restricts the grid to pictures with a location; the grid label is
  `geotagged`. Combined with the other toggles by AND. Details:
  [`search-and-filtering.md`](search-and-filtering.md). S/V
* Entering the mode from the map info window (`showphotos:`, §4.2) uses the same
  toggle and forces a re-filter through the 64-bit search counter. V
* No search word-index token for `geotag` is known. ?

---

## 11. Reverse geocoding and the address box

* The panel's *Search for address:* box hands the typed text to the map page
  (`picasa.search(...)`), which has the Google Maps API in it, and a place
  marker is created (`newPlaceMarker`). Forward geocoding is therefore most
  likely done **in the web page by Google**, not in Picasa. I
* **Reverse geocoding** (coordinates → city/country text) is **not documented**
  in the sources: no ini or db3 key holds a place name derived from a geotag,
  and nothing found shows Picasa writing IPTC City/Country or XMP location
  fields. The info-window strings contain only counts and thumbnails, no
  address. Treat Picasa as **not** writing place names (negative evidence from
  absence). I

---

## 12. What no longer works

| Item | Status | Conf | Source |
|---|---|---|---|
| Places panel / map | Since about **March 2016** the integrated geotag panel stops loading on Windows. Picasa embeds an old IE engine; in its final build the standard mode is incompatible with the Google Maps API. A commonly cited workaround forces the embedded browser into IE compatibility mode. | S | [WEB] <https://sites.google.com/site/picasaresources/picasa/the-geotag-window-in-picasa-isn-t-working> |
| Map HTML replaced | A 2026 community fix swaps the panel's HTML/JS for **Leaflet + OpenStreetMap** because Google changed the Maps JS API repeatedly (a "browser not supported" message appears). | S | [WEB] <https://www.picxl.de/picasa3-maps-fehlerbehebung/> |
| Google Earth link | Not tested; the check depends on a registered Google Earth COM server (§6.2). | ? | – |
| Web sync of locations | Not evidenced; Picasa Web Albums is shut down (see [`web-albums.md`](web-albums.md)). | ? | – |
| Offline use | The map needs the Internet. Locations already stored (ini, db3, EXIF) are unaffected and fully readable. | V | – |

Practical consequence for migration: **the data is intact even though the
editor UI is dead**; read `geotag=` / `lat` / `long` and the EXIF GPS.

---

## 13. Recipe: reading locations without Picasa

1. For each picture, take (a) EXIF GPS of the file (convert D/M/S rationals to
   decimal; apply the `Ref` letters; ignore `0/0` rationals), (b) `geotag=` from
   the folder ini section keyed by the file name (case-insensitive), (c) the
   db3 `lat`/`long`/`geoview` row if available.
2. Treat `geotag=` / db3 as the **user's explicit intent in Picasa** and the
   EXIF GPS as the camera's reading. Whether Picasa itself gave one precedence
   is unknown (§9.2); a tool should report both and let the user choose, or
   prefer the ini value.
3. Accept values with fewer decimals; write six decimals when producing
   `geotag=`.
4. Do not infer a location from `location=` text (§7).
5. If you need GPS in the files for other software: write `GPSLatitude/
   Longitude` (+Ref) with a rational encoding and `GPSVersionID 2.2.0.0` like
   Picasa does; add no altitude unless you have it.

### Pitfalls

| Pitfall | Detail |
|---|---|
| (0,0) is a legal location | the geotag flag in the db3 is a non-empty `geoview`, not non-zero coordinates |
| 6-decimal text only on write | the reader uses `sscanf`, so values with other lengths are probably read fine (I) |
| Clear (panel) vs Clear Geotags (menu) | removing the ini key does not remove EXIF GPS; check both |
| Videos | no geotagged video was found in any sample; do not expect `geotag=` for them |
| `location=` | folder/album text, not a place of a photo |
| A running Picasa does not re-read a changed ini | edit with Picasa closed ([`../storage/picasa-ini.md`](../storage/picasa-ini.md)) |
| Corpus bias | 84 geotagged pictures out of thousands: a "no `geotag=`" picture can still have camera GPS |

---

## 14. Claims in `overview.md` checked here

| `overview.md` statement | Verdict |
|---|---|
| §5.2 (line 145): "**Two-Way Metadata Sync:** If a caption or geotag changed on the web, Picasa's background sync engine downloaded the diff, updated the central `.pmp` database, and rewrote the local `.picasa.ini` sidecar." | **Unverified.** No source examined shows a web-to-local caption/geotag download. The panel writes the ini (V) and the db3 (I); web-album sync is a separate subject ([`web-albums.md`](web-albums.md)). Tag `?`. |
| The ini is "rewritten" and the db3 "updated" from outside events | The db3 is the live store and the ini is an output file that a running Picasa does not re-read (see [`../storage/picasa-ini.md`](../storage/picasa-ini.md)); the sentence's direction of data flow is doubtful. |

---

## Open questions

1. **Does the original photo's EXIF GPS get written/erased in place** by
   *Clear Geotags* or by the panel? (§6.3, §9.2) – needs a before/after byte
   comparison of a read-only test file.
2. **Is camera EXIF GPS imported into `lat`/`long`/`geoview` on scan**, so that
   photos show on the map without a `geotag=` line? (§9.1)
3. **Which of ini `geotag=`, db3 `lat/long`, EXIF GPS wins** when they disagree,
   in the display and in the export? (§9.2)
4. Do `lat`/`long` always equal the `geoview` coordinates; what produces the
   `range` value? (§8)
5. Video geotagging; reverse geocoding; what *View in Google Earth* and
   *Geotag With Google Earth* exchange with the COM server. (§6, §11)
6. Is the web-album geotag round trip real (Picasa Web Albums had a map)? No
   evidence; see [`web-albums.md`](web-albums.md).
