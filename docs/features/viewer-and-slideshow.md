# Viewer, slideshow and display modes

How Picasa 3 shows photos one at a time: the slideshow (plus its Timeline and
Flipbook siblings), the slideshow control bar and its transitions, the *Display
Mode* colour/gamma simulations, the companion "Picasa Photo Viewer", and the
video playback controls. Zoom/pan/fit behaviour of the editor canvas is
documented with the editor in [`editing-tools.md`](editing-tools.md) and
[`../gui/editor-layout.md`](../gui/editor-layout.md); this page only covers what
is known about viewing.

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY], [WEB], [OVW]
```

Confidence tags (`V`/`S`/`I`/`?`) are explained in
[`../00-conventions-and-sources.md`](../00-conventions-and-sources.md). `PPY`
statements come from the binary analysis in
[`PPY:picasa-diavetito-sav.md`], [`PPY:picasa-diavetito-sav-5550.md`],
[`PPY:picasa-megjelenitesi-modok.md`] and
[`PPY:picasa-menu-parancsok-viselkedes.md`]. Menu labels, string ids and
preference names are quoted exactly; GUI geometry lives in
[`../gui/`](../gui/) and is only linked here.

## 1. Overview

| Item | Fact | Conf | Source |
|---|---|---|---|
| Presentation modes | Three full-screen modes share one starter: **Slideshow** (`BigSlideshow2`), **Flipbook** ("Make Flipbook") and **Timeline** ("Make Timeline"). | S | PPY:picasa-diavetito-sav.md |
| Source of pictures | The current selection / Picture Tray. With an empty tray the message "You must have images in the Picture Tray to do this." appears. | S | PPY:picasa-diavetito-sav.md |
| Entry points | `View > Slideshow` (`ID_VIEW_SLIDESHOW`, cmd `0x9c9f`); folder/album context menu `View Slideshow` (`ID_ALBUM_SLIDESHOW`, `0x9c6d`); the **Play** button of the Photo Tray / folder header ("Play full-screen slideshow"). | S/V | PPY:picasa-menu-parancsok.csv; WEB (Help "Slideshows, photo collages & movies") |
| Settings location | `Tools > Options > Slideshow` tab plus the in-show control bar; both persist under `HKCU\SOFTWARE\Google\Picasa\Picasa2\Preferences\`. | S | PPY:picasa-diavetito-sav.md |
| Online help (archived) | Google's help describes the entry point as "At the top, click **Play full-screen slideshow**. Set your slideshow settings." | S | WEB: <https://support.google.com/picasa/answer/19539> |

## 2. Slideshow

### 2.1 Options > Slideshow tab

| UI string | Preference (under `Preferences`) | Default | Meaning | Conf |
|---|---|---|---|---|
| (display time, set in the bar) | `SlideshowEffectTime` | `3` (seconds) | Time each photo is shown | S |
| "Loop slideshow" | `LoopSlideshow` | `0` | Restart after the last photo | S |
| "Play music tracks during slideshow" | `PlayMP3Tracks` | `1` | Play music while the show runs | S |
| "Select a folder of music tracks:" + **Browse...** | `MP3SlideshowPath` | (empty) | Folder searched for tracks | S |
| (none) | `SupportAudio` | `0` | Exists as a key but has no control | S |

Source for the table: [PPY:picasa-diavetito-sav.md] (the settings are read at
`0x007fa7f0`). The tab layout (control positions) is in
[`../gui/options-dialog.md`](../gui/options-dialog.md). How tracks inside the
folder are ordered, whether they are shuffled and whether the music is
faded/looped is **unknown** (see *Open questions*).

### 2.2 Transitions

Picasa registers 22 transition classes (`CTransitions::*`) but the slideshow
popup offers only **seven** of them. The transition is stored as a DWORD index
0-6 in `Preferences\ThumbUISlideShow::transition`, default `2` (*Dissolve*).

| Stored value | Registration index | Internal id | English label | Conf |
|---|---|---|---|---|
| 0 | 0 | `cut` | Cut | S |
| 1 | 1 | `kenburns` | Pan and Zoom | S |
| 2 (default) | 2 | `dissolve` | Dissolve | S |
| 3 | 6 | `wiperight` | Wipe | S |
| 4 | 9 | `circleout` | Circle | S |
| 5 | 12 | `pushright` | Push | S |
| 6 | 15 | `rect` | Rectangle | S |

Source: [PPY:picasa-diavetito-sav-5550.md]. The popup is a subset of the
registry below (registration indices `0, 1, 2, 6, 9, 12, 15`). Which on-screen
direction "Wipe" and "Push" actually move is `?` (see *Open questions*).

The complete registry of transitions (used by the Movie Maker, see
[`movie.md`](movie.md), which offers more of them):

| # | Internal id | English name | # | Internal id | English name |
|---|---|---|---|---|---|
| 0 | `cut` | Cut | 11 | `pushleft` | Push - left |
| 1 | `kenburns` | Pan and Zoom | 12 | `pushright` | Push |
| 2 | `dissolve` | Dissolve | 13 | `pushtop` | Push - top |
| 3 | `dissolveblack` | Dissolve through black | 14 | `pushdown` | Push - bottom |
| 4 | `dissolvewhite` | Dissolve through white | 15 | `rect` | Rectangle |
| 5 | `wipeleft` | Wipe - left | 16 | `diagwipeur` | Wipe - up right |
| 6 | `wiperight` | Wipe | 17 | `diagwipedl` | Wipe - down left |
| 7 | `wipeup` | Wipe - top | 18 | `diagwipedr` | Wipe - down right |
| 8 | `wipedown` | Wipe - bottom | 19 | `diagwipeul` | Wipe - up left |
| 9 | `circleout` | Circle | 20 | `kenburnsaoi` | Pan and Zoom - face |
| 10 | `circlein` | Circle - inwards | 21 | `timelapse` | Time Lapse |

Conf: S [PPY:picasa-diavetito-sav-5550.md]. Notes:

* An earlier note in the source set counted 18 transitions; the registration
  listing found in the binary has **22** (`V` for the count, `S` for the order).
* `kenburnsaoi` ("area of interest", face aware) is registered; whether the
  slideshow uses it for face photos is `?`.
* **Pan and Zoom** (Ken Burns) interpolates with smoothstep `u^2 (3 - 2u)`
  where `u` is the normalised time `0..1` [S, PPY:picasa-diavetito-sav-5550.md].
* The Movie Maker stores its transition in `Preferences\makemovietransition`
  (see [`movie.md`](movie.md)); the slideshow and the movie share the same
  transition classes.

### 2.3 Control bar (`oneup.tre`)

The control bar is a skinned panel (`stripback`) at the bottom of the
full-screen slideshow. Geometry from the layout file (normative, px at 100 %):

| Element | Size (px) | Position / role |
|---|---|---|
| `stripback` (bar background) | 797 x 50 | centred horizontally, 20 px above the bottom edge |
| `oneup/caption` | 550 x 10 | above the bar; caption text of the current photo |
| `auto2` | full width | invisible click strip: a click toggles Play/Pause |
| `docbounds` | 800 x 83 | outer bounds of the control cluster |
| `exit` | 74 x 35 | left group |
| `transtype` (popup) | 143 x 21 | left group, transition selector |
| `timeline` | 157 x 35 | centre group, "Timeline" button |
| `prev` / `next` | 26 x 30 each | centre group |
| `auto` (Play/Pause) | 36 x 36 | centre group |
| `dtclip` | 103 x 44 | centre group, display-time control |
| `minusone` / `plusone` | 14 x 13 each | display time -1 s / +1 s (auto-repeat) |
| `rotateleft` / `rotateright` | 26 x 34 each | right group |
| `star` | 27 x 33 | right group |
| `captionbutton` | 54 x 33 | right group, two-state caption toggle |

Source: [PPY:picasa-diavetito-sav.md] (S; geometry measured from `oneup.tre`).
`slideshowctrls.tre` is a second, smaller bar (235 x 50) that contains only the
transition popup.

Behaviour (S unless noted):

* **Paused on-screen order**, left to right: Exit, zoom icon + slider (only
  shown at the end of the list while paused), Rotate left, Rotate right,
  Previous, Play, Next, Star, transition selector, caption-mode button,
  *Display Time*. (layout file plus run-time observation.)
* **Display Time** shows `%d second` / `%d seconds` and is clamped to
  **1..20 s** (an earlier note claiming 30 s is wrong).
* `prev` and `next` fire on **mouse-down**, not on release.
* The **caption button** is a two-state toggle (`caption_icon` /
  `caption_yesicon`); an earlier three-state claim was refuted.
* **Timeline vs. transition selector:** `timeline` and `transtype` are mutually
  exclusive. The Timeline button is shown only if
  `Preferences\BigSlideshow2` is true (default `1`) **and** the display depth is
  16 or 32 bit **and** the show was not itself started from the timeline;
  otherwise the transition popup is shown.
* English-only labels in the bar: "Timeline", "Exit", "Display Time".
* The action bound to `exit` (return to the library vs. close the window) is
  `?`.
* Space (or a click on the `auto2` strip) toggles play/pause [I from `auto2`;
  keyboard map: see [`../gui/keyboard-shortcuts.md`](../gui/keyboard-shortcuts.md)].

### 2.4 Captions, rotate, star during the show

| Control | Effect | Conf |
|---|---|---|
| Caption toggle | Shows/hides the photo caption text in `oneup/caption`. Persistence of the toggle is `unknown`. | S |
| Rotate left / right | Rotates the current photo (written like a library rotation, see [`non-destructive editing`](../storage/non-destructive-editing.md)). | I |
| Star | Toggles the star of the current photo, see [`tags-captions-and-stars.md`](tags-captions-and-stars.md). | I |

### 2.5 Timeline and Flipbook modes

* `Make Timeline` (`CThumbUI::MakeTimeline`) and `Make Flipbook`
  (`CThumbUI::MakeFlip`) are siblings of the slideshow started through the same
  dispatcher (`0x005e8a70`) [S]. The Timeline view of the main window
  ([`timeline.md`](timeline.md)) is a different feature.
* From inside a slideshow the **Timeline** button starts the full-screen
  *qshow* Timeline mode [S]. Its visual design (animated date strip) is not
  documented in any available source (`?`).
* The 2016-era help describes a "full-screen slideshow", "photo collages" and
  "videos" as the three presentation outputs (see [`collage.md`](collage.md) and
  [`movie.md`](movie.md)) [WEB].

## 3. Display Mode (View > Display Mode)

An exclusive 11-item radio group, **screen only** (no effect on files), **not
persisted** across runs. Default is *Automatic*
(`Preferences\RemoteDesktopCheck`, default `1`). Source:
[PPY:picasa-megjelenitesi-modok.md] (S; the pixel transforms are measured).

| # | Item | Effect on drawn pixels | Conf |
|---|---|---|---|
| 1 | Automatic | Chooses 24-bit, or 16-bit (dithered) when a Remote Desktop session is detected | S |
| 2 | 24-bit | Straight 24-bit output | S |
| 3 | 16-bit (dithered) | Reduces to 16-bit with dithering | S |
| 4 | Remote Desktop | Cheaper rendering suited to RDP | S |
| 5 | LCD Whitepoint | Multiplies channels by `246/256` | S |
| 6 | Projector Mode | Multiplies channels by `220/256` | S |
| 7 | Show overflow pixels | Pure-white pixels are shown as `#FF7F7F` | S |
| 8 | Mac Gamma (1.6) | Label says 1.6; the effective exponent is `0.6945` (about 1.45) | S |
| 9 | Linear Gamma (2.2) | Gamma 2.2 display | S |
| 10 | Sepia | Sepia tint | S |
| 11 | Black and White | `Y = (77 R + 151 G + 28 B) >> 8` | S |

Related preference: `EnableColorManagement` (littleCMS) [S]. The exact
Sepia matrix and the dither pattern of the 16-bit mode are `unknown`.
Contradiction recorded: the menu label says **1.6** while the measured effect
corresponds to **~1.45**; treat the label as cosmetic.

## 4. "Picasa Photo Viewer" (companion application)

`PicasaPhotoViewer.exe` (internal name *Slingshot*) is the lightweight viewer
registered as the Windows handler for image types when the user selects "Picasa
Photo Viewer" at install time or in `Tools > Configure Photo Viewer`
(cmd `0x9df0`). Source: [PPY:picasa-menu-parancsok-viselkedes.md] (S).

| Item | Fact | Conf |
|---|---|---|
| Full-screen startup | `Preferences\ViewerFullscreenStartup` default `1` | S |
| Control bar (left to right) | Zoom In, Zoom Out, Zoom 1:1, "Edit in Picasa" (tooltip "Launch Picasa"), Previous, Play Slideshow, Next, Quick Upload, Rotate CCW, Rotate CW, Star, More Options | S |
| Hand-off to the library | `WM_COPYDATA` with verb `locate` to a running Picasa; otherwise `ShellExecute` of Picasa with `/nosplash "locate" "<path>"` | S |
| Registry root | `HKCU\SOFTWARE\Google\Picasa\Picasa2\Preferences\` | S |

The viewer's rendering, zoom steps and keyboard map are not documented in the
available sources (`unknown`).

## 5. Video playback

Video behaviour depends on the host OS's media framework (DirectShow on
Windows); see [`movie.md`](movie.md) for the full video story (supported
formats, trim, snapshot, export).

### 5.1 Library video viewer (opening a clip)

| Control | Label / tooltip | Notes | Conf |
|---|---|---|---|
| `video_control_bar/setin` | "Create a new starting point" | sets the in point (trim) | S |
| `video_control_bar/setout` | "Create a new ending point" | sets the out point | S |
| `video_control_bar/trimslider` | | trim/scrub slider | S |
| `video_control_bar/moviemode1` | "Play full screen" | enters full-screen playback | S |
| `movieeditpanel/reset_trim` | | removes both trim points | S |
| `movieeditpanel/capture_frame` | "Take Snapshot" | saves the current frame as a JPEG (see [`movie.md`](movie.md)) | S |
| keyboard `/` | Pause/Play Movie | | S |

### 5.2 Movie Maker preview bar

Used for the Movie Maker preview (`video_control_bar2`): scrub slider, a `time`
label `HH:MM:SS / HH:MM:SS`, `volumeslider`, Play/Pause, **1to1** ("Show actual
movie size (don't stretch)") and **fullscreen** ("Play full screen"). Space =
play/pause, Enter = toggle full screen, Esc = leave full screen. Preferences:
`movievolume` 0..1000 (default `500`), `makemovie1to1` default `1`. [S,
PPY:picasa-create-features.md]

## 6. Screensaver, full-screen and multiple monitors

* **Screensaver.** `Create > Add to Screensaver...` (`ID_SCREENSAVER`, `0x9d5c`)
  adds the selected pictures to the *Google Photos Screensaver* (a separately
  installed program). For an **album** selection Picasa first asks "Are you sure
  you want to add all of the selected album's images?". Membership is kept as the
  token `]screensaver` (mapped to the `screensaver` key) and listed in
  `#db3\saverlist.txt` (plain text, written as `%s\n`, mode `w`). Afterwards
  Picasa looks up `HKLM\Software\Google\Google Photos Screensaver\AppPath` and
  runs `rundll32.exe desk.cpl,InstallScreenSaver <AppPath>`; if the value is
  missing it says "The screensaver hasn't been installed." `Tools > Configure
  Screensaver...` (`ID_TOOLS_CONFIG_SCREENSAVER`, `0x9dc9`) goes through the
  same handler. [S/V, PPY:picasa-menu-parancsok-viselkedes.md section 35.3]
* The screensaver program's own settings, idle threshold, effects and output
  are `unknown` (the separate executable was not available to the analysts).
* **Multiple monitors:** no source describes which monitor the full-screen
  slideshow uses or how Picasa spans monitors (`unknown`).
* **Preloading / next-photo prefetch:** the thumbnail-tile behaviour of the
  library viewer is described in [`../overview/architecture.md`](../overview/architecture.md);
  the slideshow's own preload strategy is `unknown`.

## 7. Preference key summary

| Key (under `Preferences`) | Type / default | Used by |
|---|---|---|
| `SlideshowEffectTime` | seconds, `3` | slideshow display time (1..20) |
| `LoopSlideshow` | bool, `0` | loop |
| `PlayMP3Tracks` | bool, `1` | music on/off |
| `MP3SlideshowPath` | string | music folder |
| `BigSlideshow2` | bool, `1` | Timeline button in the bar |
| `ThumbUISlideShow::transition` | DWORD 0-6, `2` | transition popup |
| `RemoteDesktopCheck` | bool, `1` | Display Mode "Automatic" |
| `EnableColorManagement` | bool | colour management (littleCMS) |
| `ViewerFullscreenStartup` | bool, `1` | Picasa Photo Viewer |
| `movievolume` | 0..1000, `500` | Movie Maker preview volume |
| `makemovie1to1` | bool, `1` | Movie Maker preview "actual size" |

All S [PPY:picasa-diavetito-sav.md, PPY:picasa-megjelenitesi-modok.md,
PPY:picasa-create-features.md].

## 8. Web corroboration

* Google's help page "Slideshows, photo collages & movies" confirms the Play
  full-screen slideshow entry and that slideshows, collages and movies are the
  three presentation outputs: <https://support.google.com/picasa/answer/19539>
  (archived help page, read via web search; the page text itself was not
  retrievable at the time of writing).
* No third-party source documents the 22 transition classes or the bar
  geometry; they are binary-analysis results (`S`).

## Open questions

1. Which direction do the slideshow popup items **Wipe** (`wiperight`) and **Push**
   (`pushright`) move, and is `kenburnsaoi` used by the Slideshow for photos with faces?
2. What does the bar's **Exit** button do exactly, and where are the caption
   toggle and display time persisted between sessions?
3. Music playback: track order, shuffle, cross-fade, looping, supported
   formats (the Movie Maker lists `*.mp3, *.wma`).
4. Single-photo viewer: zoom steps, pan, fit/actual-size shortcuts, preloading
   and multi-monitor behaviour are not covered by the available sources.
5. The screensaver companion program (`AppPath`): settings, idle time and
   effects.
6. The visual design of the full-screen **Timeline** mode and of **Flipbook**.

## Screenshots (planned)

* `gui/screenshots/slideshow-bar-paused.png` - bar paused, 1920x1080, measure
  the 797 x 50 strip.
* `gui/screenshots/slideshow-bar-playing.png` - playing, caption on.
* `gui/screenshots/slideshow-transition-popup.png` - the 7-item popup.
* `gui/screenshots/options-slideshow-tab.png` - Options > Slideshow.
* `gui/screenshots/view-display-mode-menu.png` - View > Display Mode (11 items).
* `gui/screenshots/photo-viewer-bar.png` - Picasa Photo Viewer control bar.
* `gui/screenshots/video-control-bar.png` - library video viewer with trim
  markers.
