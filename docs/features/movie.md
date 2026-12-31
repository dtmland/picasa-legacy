# Movie Maker and video handling

How Picasa 3 turns photos (and clips) into a movie (`Create > Movie`), how the
resulting file is produced and stored, and how videos are handled in the
library generally: supported kinds, trimming, snapshots, webcam capture,
playback, export and upload.

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY], [WEB], [OVW]
```

Evidence: [`PPY:picasa-create-features.md`] (section 2, Movie Maker),
[`PPY:picasa-diavetito-sav.md`], [`PPY:picasa-menu-parancsok-viselkedes.md`]
(video editor, section 64), [`PPY:picasa-ini-format.md`] (trim keys),
[`PPY:export-parbeszed.md`], [`PPY:picasa-email-kuldes.md`]. Confidence tags:
[`../00-conventions-and-sources.md`](../00-conventions-and-sources.md). Panel
geometry: [`../gui/`](../gui/). Common transition list:
[`viewer-and-slideshow.md`](viewer-and-slideshow.md).

## 1. Entry points

| Entry | String / id | Conf |
|---|---|---|
| Menu | `Create > Movie` submenu with **From Selection...** (cmd `0x9d58`), **From Faces in Selection...** (`ID_FACES`, `0x9d59`), **From People Albums...** (`ID_FACESRANDOM`, `0x9d5a`) | S |
| Folder / album header | button "Create Movie Presentation" (`headerpanel/create_movie`) | S |
| Top-level tab | `panelroot/makemovietab` ("Movie Maker"); a sibling `panelroot/capturemovietab` is the webcam recorder (section 9) | S |
| Windows only | `Create > Export to TiVo(r) DVR...` (`ID_TIVO`, `0x9d61`, plugin `plugins/ytITivo.yti`) | S |

Google's archived help: select the photos, click *Create movie presentation*,
use the Movie maker "to alter movie settings, adjust audio and transition,
dimensions, add and edit text to slides, or add new photos", then *Create
movie* (or *YouTube* to create and upload) [V, WEB:
<https://support.google.com/picasa/answer/19539> and
<https://sites.google.com/site/picasaresources/picasa/create-picasa-collage-slideshow-movie>].
The latter notes the YouTube button no longer works and that movies are saved in
`Pictures > Picasa > Movies` on Windows 10 [S, WEB].

## 2. Movie Maker panel

The panel (`panelroot/makemoviepanel`; design canvas 800 x 534, preview 507 x
361, film strip 455 x 72) has **three tabs**: *Movie*, *Slide* (text slide) and
*Clips*. Geometry belongs to the GUI pages.

### 2.1 Movie tab

| Control | Values | Preference / field | Conf |
|---|---|---|---|
| Transition style | the transition list (see viewer page) | `Preferences\makemovietransition`; `.mxf` `defaulttrans` | S |
| Slide Duration | 1..300 s, default 4.0 | `Preferences\slideduration`; per slide `advanceinterval` | S |
| Overlap | seconds of transition overlap | per slide `transitiontime` | S |
| Dimensions | 7 sizes (below), default **640x480** | `Preferences\makemovieres` (index, default 1) | S |
| Show Captions | checkbox | `showcaption` | S |
| Show Dates | checkbox | `showdates` | S |
| Full frame photo crop | checkbox | `cropfit` | S |
| Remove Low Resolution Faces | checkbox (face movies) | `removelowresfaces` | S |
| Total Photos | read-only count | | S |
| Slide ordering | **Best Transitions** (default), Album Order, Chronological | `ordering` | S |

Dimensions list (index: size): 0: 320x240, 1: 640x480, 2: 800x600, 3: 1024x768,
4: 1600x1200, 5: 1280x720, 6: 1920x1080. For face movies the key
`Preferences\facemakemovieres` has default index `3` (1024x768) [S].

Audio: **Load...** / **Clear**, file filter `Music Files (*.mp3,*.wma)`. The
`audiooption` field has three values [S]:

| Value | Meaning |
|---|---|
| 0 | Truncate audio |
| 1 | Fit photos into audio |
| 2 | Loop photos to match audio |

The "time filter" (`burstmodethresh`, default 0) skips photos taken in bursts;
its unit and range are `?`.

### 2.2 Slide tab (text slide)

A text slide has a font (stored `Preferences\makemovie::textfont`), a size
(8..96), a style/template and a text box (initial sample text "Text"). The 12
styles [S]:

Centered; I'm Feeling Lucky; Caption; Caption - Classic; Gradient - Black;
Gradient - White; Transparent - Black; Transparent - White; Scrolling Credits;
Music Video - Left; Music Video - Right; Caption - Typewriter.

### 2.3 Clips tab and "Get More..."

The clip tray lists the project's photos and clips. The **Get More...** button
(`makemoviepanel/addclips`, tooltip "Get more clips from Photo Library") sends
the user to the Library with a return bar ("Back to Movie Maker"); see the
clip-collector description in
[`export-and-sharing.md`](export-and-sharing.md) [S].

### 2.4 Face movies

`From Faces in Selection...` builds a movie from the face rectangles of the
selection; `From People Albums...` uses all non-empty People albums in album
order [S]. Default title "People Movie". The panel adds a **recompute** button;
recomputing regenerates the movie and discards user-added text slides, which
the confirmation says: "This will generate a new movie removing all the text
slides you added. Are you sure?" (title "Please Confirm...", with "Do not ask
again" stored in `Preferences\CMakeFaceMoviePanel::askapplyconfirm`, default `0`)
[S]. A second gate `askapplyswitchconfirm` (default 0) asks to apply pending
options before rendering. The face rectangles come from `faces=` in
`.picasa.ini` ([`faces-and-people.md`](faces-and-people.md)); how the order of
faces inside a photo is chosen is `?`.

## 3. Preview

The preview bar has a scrub slider, a time label `HH:MM:SS / HH:MM:SS`, volume
slider, play/pause, "Show actual movie size (don't stretch)" (`1to1`) and "Play
full screen". Keys: Space = play/pause, Enter = toggle full screen, Esc = leave
full screen. `movievolume` is 0..1000 (default 500), `makemovie1to1` default 1.
Until the movie is rendered the preview carries a "DRAFT" watermark [S].

## 4. Project file (`.mxf`)

XML, root element `CTransTimeline`. Document fields: `curresolution`,
`musicfile`, `audiooption`, `facemovie`, `showcaption`, `cropfit`, `showdates`,
`removelowresfaces`, `ordering`, `burstmodethresh`, `albumid`, `defaulttrans`.
Each slide is a `trans` element with `transition`, `advanceinterval`,
`transitiontime`, `blacktime` and a `src` child (type = image, text slide or
video; `bkcolor`, `text`, `filename`, `textparm`, `facerect*`, `facemoviesrc`)
[S, PPY:picasa-create-features.md]. `Movies/autosave.mxf` is the autosave file;
an orphan autosave is renamed to "Recovered Autosave" at start-up [S].

## 5. Creating the movie

| Aspect | Behaviour | Conf |
|---|---|---|
| Button | **Create Movie** (a **YouTube** button creates the WMV first, then uploads; the movie editor panel has `movieeditpanel/export_youtube` "Upload to YouTube") | S |
| Output folder | `<Pictures>\Picasa\Movies` (localised name; the folder's `.picasa.ini` gets `P2category=Projects (internal)`); fallback `My Videos` | S |
| File name | default `slideshowmovie`; clash -> `%s%lu`; "Recovered Autosave" for a restored autosave; extension `.wmv` | S |
| Dialog | "Replace Existing or Create New?" when re-editing a movie | S |
| Encoder | Windows Media (`wmvcore.dll`) | S |
| Side file | `.mxf` project saved next to the movie | S |

No file-name prompt is documented for the movie; the name is generated as
above. The output is a `.wmv` file; bit rate and codec profile are `unknown`.

## 6. Video handling in Picasa (general)

### 6.1 Supported kinds

Picasa lists video support under `Tools > Options > File Types`. The video
rows are computed from the installed media frameworks (not simple checkboxes)
[S]:

| Row | Key | Default | Note |
|---|---|---|---|
| "Movies (.AVI, .MPG, .ASF, .WMV)" | `SupportMovies` | computed | DirectShow |
| "Quicktime Movies (.MOV)" | `SupportQuicktime` | computed | requires QuickTime to be installed |

The authoritative format list for the whole product (including `.mp4`,
`.m4v`, `.mpeg`) is in [`../overview/supported-file-types.md`](../overview/supported-file-types.md). In one
author's library of 859 files the 86 videos were `mp4` 52, `mpg` 29, `mov` 4,
`m4v` 1 [S, PPY:picasa-ini-format.md], so MP4 clips were handled by Picasa 3.9.

The seed notes assert that Windows playback and thumbnails go through
DirectShow (`IMediaDet`, VMR) and that macOS used QuickTime [OVW, unverified];
the binary analysis only confirms the DirectShow/WMV core
(`wmvcore.dll`) and the QuickTime option row.

### 6.2 Thumbnails, library and playback

* Video files show a still-frame thumbnail in the grid. The seed notes add a
  small overlay icon and a frame "near the 1-second mark" [OVW, unverified];
  the cache storage is in [`../storage/thumbnail-cache.md`](../storage/thumbnail-cache.md).
* Playback controls and keys: see
  [`viewer-and-slideshow.md`](viewer-and-slideshow.md) section 5.

### 6.3 Trimming (non-destructive)

The library video viewer offers **Create a new starting point** (`setin`) and
**Create a new ending point** (`setout`), a `trimslider` and `reset_trim`.
The trim is stored in the clip's own `.picasa.ini` section, **inside the
`filters=` chain**, not in the video file [S, PPY:picasa-menu-parancsok-viselkedes.md section 64,
PPY:picasa-ini-format.md]:

```ini
[clip.mp4]
filters=movieend=b40728fd;moviestart=80252d;
```

Worked example (real values from the analysed library, file name changed):
`moviestart=80252d` = 8,398,125 ticks = 0.84 s and `movieend=b40728fd` =
3,020,368,125 ticks = 302.04 s under the 100 ns reading. Another clip carries
only `moviestart=bf0df826;` (3,205,363,750 ticks = 320.5 s). Both fit in 32 bits.

| Field | Format | Conf |
|---|---|---|
| `moviestart=<hex>;` / `movieend=<hex>;` | variable-length hexadecimal, no zero padding, order free; read with `sscanf "%I64x"` (a 64-bit value) | S |
| Unit | 100 ns `REFERENCE_TIME`, absolute offset from clip start: `seconds = value * 1e-7` | I (strong) |
| Value `0` | no cut point; the filter is not created | S |
| Filter labels | `CTimeFilter::startname` "Start Point", `endname` "End Point" | S |

The alternative reading - a 32-bit fraction of the clip length - is considered
unlikely; a clip longer than about 7 minutes with a cut point above
`0xFFFFFFFF` ticks would settle it. Only 3 of the 86 clips in the reference
library had trim points, so the evidence is thin. The related general rule (the
`filters=` chain with `;`-separated tokens) is in
[`../storage/non-destructive-editing.md`](../storage/non-destructive-editing.md)
and [`../storage/picasa-ini.md`](../storage/picasa-ini.md).

### 6.4 Snapshot (`capture_frame`)

`movieeditpanel/capture_frame` ("Take Snapshot") saves the frame at the current
playback position as a JPEG. It is a panel button, not a menu command; no file
dialog appears. The file goes to `<Pictures>/Picasa/<localised "Captured Videos">`
(created on demand and marked with `P2category=Projects (internal)` when it is
new), written as `.jpg` with writer block `{1, 4, 85}` (quality 85); name
collisions use `%s-%03lu` with a counter up to `0x1000` (4096). The base name is
taken from a constructor field that was not traced (`?`, probably the clip's file
name). The position is converted from 100 ns units to seconds [S/I, PPY:picasa-menu-parancsok-viselkedes.md section 64.5].

### 6.5 Export and e-mail of movies

* **Export to Folder**: radio group "Export movies using:" - "First frame"
  (default) or "Full movie (no resizing)" (`FileExportMovie`); disabled when
  the selection has no movies. See [`export-and-sharing.md`](export-and-sharing.md).
* **E-mail**: "Send movies as:" "First frame" (default) / "Full movie"
  (`EmailMovie`).
* **HTML export**: movie mode First frame / Full movie (`WebExportMovie`); the
  template language has the conditions `isImage`, `isSimpleEmbed` (an `<embed>`)
  and `isExtendedEmbed` (an ActiveX Windows Media `<OBJECT>`).
* **Upload**: `Tools > Upload to YouTube` (`ID_TOOLS_YOUTUBE`, `0x9df8`) and
  the movie panel's YouTube button. YouTube's old upload API used by Picasa is
  not documented in the sources, and the integration is defunct (see
  [`web-albums.md`](web-albums.md) for the shutdown timeline).
* **TiVo**: `Create > Export to TiVo(r) DVR...` hands photos to the plug-in
  `ytITivo.yti`; its output format is `unknown`.

### 6.6 Print, collage and slideshow

Whether videos are filtered out of print jobs (see [`print.md`](print.md)) and
whether the slideshow plays video clips inline are both `unknown`.

## 7. Webcam capture

The sibling panel `CCaptureMoviePanel` (`panelroot/capturemovietab`) records
webcam video to `<Pictures>\Picasa\Captured Videos` and can take still
snapshots (`snapshot`/`snapshot.jpg`); it is a different code path from the
video-frame capture in 6.4 [S]. Its settings are `unknown`.

## 8. Contradictions found

| Topic | Disagreement | Resolution |
|---|---|---|
| Video trim | an early note said the video viewer only plays; a later analysis found `setin`/`setout`/`reset_trim`/`capture_frame` | trimming and snapshot exist in the original |
| Trim unit | milliseconds vs frames vs 100 ns | 100 ns (I) |
| Snapshot names | the camera `snapshot` strings vs video `capture_frame` | two distinct features |

## Open questions

1. Unit of `moviestart`/`movieend` (100 ns assumed) - needs a long clip with a
   large cut point.
2. Output container/bit rate of the WMV encoder profile for each dimension
   preset.
3. Base file name used by the video snapshot and the base name rules for
   `Captured Videos`.
4. How "Best Transitions" ordering chooses effects and how the burst-mode
   threshold is expressed.
5. Whether the slideshow plays video clips inline.

## Screenshots (planned)

* `gui/screenshots/moviemaker-movie-tab.png` - Movie tab at 800 x 534.
* `gui/screenshots/moviemaker-slide-tab.png` - text-slide tab with the 12
  styles.
* `gui/screenshots/moviemaker-clips-tab.png` - clip tray with "Get More...".
* `gui/screenshots/video-viewer-trim.png` - setin/setout/trimslider.
* `gui/screenshots/options-file-types.png` - Options > File Types tab.
* `gui/screenshots/face-movie-recompute-dialog.png`.
