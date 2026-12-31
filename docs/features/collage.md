# Picture Collage

Picasa's collage maker builds a single large JPEG from selected pictures. This
page documents the six collage types, the settings panel, direct manipulation,
the layout rules, the draft/finished life-cycle, the saved `.cxf` project file
and the `hascollage` database column.

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY], [WEB], [OVW]
```

Evidence: binary and resource analysis in
[`PPY:picasa-kollazs-felulet.md`], [`PPY:kollazs-eletciklus.md`],
[`PPY:picasa-create-features.md`], [`PPY:getmore-klipgyujto-mod.md`] and
[`PPY:pmp-database.md`]. Panel geometry is in [`../gui/`](../gui/), not here.
Tags: see [`../00-conventions-and-sources.md`](../00-conventions-and-sources.md).

## 1. Entry points

| Entry point | UI string / id | Conf |
|---|---|---|
| Menu | `Create > Picture Collage...` (`ID_COLLAGEMAKER`, cmd `0x9d62`) | S |
| Photo Tray / header | the **Create collage** button (`headerpanel/create_collage`; also the face header's `create_collage`), "Collage" tab (`collagetab`) | S |
| Editor | `editcollage` button "Edit Collage" (tooltip "Edit the collage from which this image was created") on a finished collage | S |
| Output bar | `outputlayout/button(collage)` | S |

Google's archived help describes it as: select the photos, click *Create photo
collage*, adjust appearance and content, click *Create collage*; collages are
saved in the folder "Collages" under `My Pictures > Picasa` (Windows) or
`Pictures > Picasa` (Mac) and appear under "Projects" (flat-folder view) [V,
WEB: <https://support.google.com/picasa/answer/19539>].

## 2. Collage types

Six types exist. Canonical key order (stored in `.cxf` and in
`Preferences\collage::theme`): `picturepile`, `picturegrid`, `regulargrid`,
`multiexp`, `contactsheet`, `framegrid`. The popup lists them in a different
order and some UI names differ from the keys:

| UI order | UI name | Key | Description string | Conf |
|---|---|---|---|---|
| 1 | Picture Pile (default) | `picturepile` | "Looks like a pile of scattered pictures" | S |
| 2 | Mosaic | `picturegrid` | "Automatically fit pictures into the page" | S |
| 3 | Frame Mosaic | `framegrid` | "A mosaic with a prominent center picture" | S |
| 4 | Grid | `regulargrid` | "Arrange pictures into regular rows and columns" | S |
| 5 | Contact Sheet | `contactsheet` | "Thumbnails with an informative header" | S |
| 6 | Multiple Exposure | `multiexp` | "Superimpose pictures over one another" | S |

(Third-party reviews describe "five types plus one that overlays images", which
agrees with this list [WEB: Softonic review
<https://www.softonic.com/articulos/mosaico-imagenes-picasa>].)

Defaults of a new collage (`CollageSpec`): title "Untitled", aspect ratio 4:3,
background opaque black `0xFF000000`, theme `picturepile` [S].

### 2.1 What each type allows

One handler (`0x00831750`) evaluates a capability bit-mask per theme [S]:

| Type | Borders | Spacing slider | Shadow checkbox | Selection | Free-placement ring | Shuffle | Scatter | Background options |
|---|---|---|---|---|---|---|---|---|
| Picture Pile | yes | no | yes (default **on**) | yes | yes | yes | yes | yes |
| Mosaic | no | yes | yes (default off) | yes | no | yes | no | yes |
| Frame Mosaic | no | yes | yes (off) | yes | no | yes | no | yes |
| Grid | no | yes | yes (off) | yes | no | yes | no | yes |
| Contact Sheet | yes | no | yes (default **on**) | yes | no | no | no | yes |
| Multiple Exposure | no | no | no | no | no | no | no | no (own handling) |

Rules:

* The border row and the spacing slider share one slot, so they are never
  visible together.
* If the spacing slider is visible and set to 0, the shadow checkbox becomes
  enabled automatically.
* **Set as Frame Center** exists only for Frame Mosaic.
* The canvas context menu is suppressed for Multiple Exposure.
* The Grid theme has no border selector.

## 3. Settings panel

The panel has two tabs: **Settings** and **Clips (N)**.

| Control | Values | Notes | Conf |
|---|---|---|---|
| Type popup | the six types | `Preferences\collage::theme` | S |
| Picture borders | None / White border / Polaroid camera | tooltips "Just the picture, no border" / "Simple white border" / "Looks like a familiar brand of polaroid camera"; per-picture override through the context menu "Change Border" | S |
| Grid Spacing | slider None..Max | Mosaic, Frame Mosaic, Grid | S |
| Background Options | **Solid Color** / **Use Image** radios, colour picker with eyedropper, "Use selected items" button | | S |
| Page Format | popup, see 3.1 | `collage::format` default `2` | S |
| Orientation | Portrait / Landscape | `collage::orientation` | S |
| Draw Shadows | checkbox | `collage::shadows` | S |
| Show Captions | checkbox | `collage::showcaptions`, default `1` | S |
| Set as Frame Center | button | Frame Mosaic only | S |

Background modes: solid colour, an image, or an *average colour*
(`collage::avgcolor`, written into `.cxf` as `solid`; when the preference is
set it overrides any mode; a per-image database attribute `imagedata_avgcolor`
supplies the average). The image background is always **one of the collage's own
pictures**, dimmed (brightness -0.15) [S].

### 3.1 Page format list

| Entry | Label | Conf |
|---|---|---|
| 1 | Manual | S |
| 2 | 5x8 | S |
| 3 | 9x13 "Small print" | S |
| 4 | 10x15 "Large print" | S |
| 5 | 13x18 | S |
| 6 | 20x25 | S |
| 7 | A4 "Full page" | S |
| 8 | 4x6 "Small print" | S |
| 9 | 5x7 "Large print" | S |
| 10 | 8.5x11 "Letter paper" | S |
| 11 | 8x10 | S |
| 12 | A4 paper | S |
| 13 | Square "CD Cover" (1:1) | S |
| 14 | 4:3 "Standard screen" | S |
| 15 | 16:10 "Widescreen monitor" | S |
| 16 | 16:9 "HDTV" | S |
| 17 | 5:3 "Widescreen Photo Frame" | S |
| 18 | Current display | S |
| 19+ | *Custom Aspect Ratios* group, plus "Add Custom Aspect Ratio..." | S |

Custom ratios are created in the `runtime/customaspectratio.fen` dialog and
stored under `Preferences\AspectRatios`; a trash icon deletes one. The page
format mapping to the on-disk aspect string is `format="15:10"` in `.cxf`
(section 7) [S]. Entry numbering above is the display order; the stored
`collage::format` index for each entry is not documented (`?`).

## 4. Canvas controls

| Control | Notes | Conf |
|---|---|---|
| Select All / Select None | Ctrl-A / Ctrl-D | S |
| Remove | `Del` | S |
| Set as Background | uses the selected picture as the background image | S |
| "Scramble Collage" | menu entry "Scatter Pictures" | S |
| "Shuffle Pictures" | re-orders the arrangement randomly | S |
| "View and Edit" | opens the picture in the editor | S |
| Rotation snap buttons (hidden by default) | 0, +90, 180, -90 degrees; stored as `-90.0`, not `270` | S |
| Z-order buttons (`z_order_group`) | four layer-order buttons in a vertical strip beside the canvas's right edge (the four `move_*` commands; the picture array is the layer order, the last element is on top) | S |

### 4.1 Context menus

| Context | Entries |
|---|---|
| Single image | Remove, Set as Background, Set as Frame Center, Change Border > None / White border / Polaroid camera, Align Rotation > 0 / 90 / 180 / 270 degrees, Bring to Top, Move to Bottom, View and Edit |
| Several images | Remove, Change Border, Align Rotation |
| Empty canvas | Select All, Select None, Shuffle Pictures, Scatter Pictures |

Source [S]: [PPY:picasa-kollazs-felulet.md].

### 4.2 Direct manipulation (Picture Pile)

* A selected image shows a **132 x 132 px "ring"** (move area plus one knob). The
  ring appears when the cursor is within 12 px, fades in over 0.25 s, waits 0.5 s
  after the cursor leaves and fades out over 0.5 s; it stays visible while
  dragging.
* Dragging moves the picture (opacity 0.9, no drag threshold) and brings it to
  the top. `Alt`+drag brings to top and does **not** clone.
* The knob rotates **and** scales; `Ctrl` disables rotation, `Alt` disables
  scaling. Read-outs: "Angle: %d" and "Scale: %d%%" (starts at 100).
* Dropping a picture on another **swaps** them. Pile scatter may let pictures
  overflow the page.

All S [PPY:picasa-kollazs-felulet.md].

## 5. Layout rules (original behaviour)

| Rule | Formula / value | Conf |
|---|---|---|
| Base size of one picture (pile, contact sheet, multi-exposure) | `s = 1 / sqrt(sqrt(n) - 1)`, clamped to <= 1; a single image = 33 % of sheet width | S |
| Pile scale | `pile_scale(i) = min(1, 1/sqrt(sqrt(i)-1))`, size `round(pile_scale(i) * 0.33 * W)` (1.0 for i<=4, 0.90 for 5, 0.68 for 10, 0.54 for 20, 0.41 for 50, 0.33 for 100) | S |
| Pile rotation | `deg = u * (18 x - 12.6)` | S |
| Re-arrangement animation | 0.8 s | S |
| Working image size by count | <=99 -> 2276 px; 100-199 -> 256; 200-349 -> 128; >=350 -> 64 | S |
| Internal sheet width | 1024 normalised units | S |
| Mosaic gap | `spacing * 0.45 * min(rect w, h)`; edge cells get the full gap, inner cells half; vertical gap scaled by W/H. Packing is a time-limited random search over guillotine trees; cost = unused area | S |
| Contact Sheet | header: title = album title, subtitle "N pictures, <albumDate>"; title font `round(f * 0.04 * H)`; grid starts at 6 % / 15 %; usable area 88 % x 79 % | S |
| Multiple Exposure | every picture is fitted to the whole page and blended with equal weight; progress text "Superimposing pictures" | S |
| Polaroid border | outer size = photo x 1.145 wide, x 1.374 tall; margin `0.0725 * w`; paper `#D9D9D9`; caption in the bottom band | S |
| White border | 5 % of the shorter side, colour `#EEEEEE` | S |

## 6. Clips tab and "Get more..."

The **Clips (N)** tab is the pool of pictures that are in the project but not
placed on the canvas. Buttons: "Get more..." (tooltip "Get more clips from the
Library"), `+` ("Add selected clips to the collage") and `-` ("Remove selected
clips from the tray"). "Get more..." switches to the Library while the collage
panel stays open: a message bar offers **Back to Collage** and the library
selection feeds the tray. The shared clip-collector mechanism is described in
[`export-and-sharing.md`](export-and-sharing.md) (section "Get More clip
collector"). [S, PPY:getmore-klipgyujto-mod.md]

## 7. Output and life-cycle

### 7.1 Draft and finished collage

| State | File(s) | Content | Conf |
|---|---|---|---|
| Draft ("In Progress...") | `<name>.jpg` + `autosave.cxf` | 640 px long edge, white "DRAFT" drawn in; the **Create Now** button finishes it; a draft cannot be shared or printed ("This collage isn't completely finished... click Create Now") | S |
| Finished | `<name>.jpg` + `<name>.cxf` | long edge exactly **5120 px**, JPEG quality **90** | S |
| Orphan autosave | `Recovered Autosave` (+ `autosave.jpg`) | a 640 x 480 uniform `#3F3F3F` placeholder, quality 85, text "DRAFT"; created when an orphan `autosave.cxf` is found at start-up | S |

Two placeholder families therefore exist: a draft collage has a real thumbnail,
an orphan autosave the grey placeholder (an earlier note that treated them as one
family was corrected).

### 7.2 Where the file goes and how it is named

* Folder `<Pictures>\Picasa\<localised "Collages">`; the folder's
  `.picasa.ini` holds only `[Picasa] P2category=Projects (internal)` (the
  claim that it also holds an `[encoding] utf8=1` block was refuted) [S].
* **Picasa never asks for a file name or folder.** The name is the title of the
  source folder/album (or the stored title when re-editing); fallback
  `collage`. A clash appends a number without a space: `name1`, `name2` (format
  `%s%lu`) [S].
* The files are written atomically (`.tmp` then rename), `.cxf` first and `.jpg`
  second. When saving is done the collage panel closes and the library
  *locates* the new collage in image view [S].
* Autosave: task "CollageAutosave" writes `autosave.cxf` regularly (preference
  `collage::autosave`) [S].

### 7.3 Dialogs and messages

| Situation | Text / buttons |
|---|---|
| Closing with unsaved changes | "Please Confirm..." - Save Draft / Discard Changes / Cancel |
| Creating from an earlier collage | "Replace Existing or Create New?" - Replace Existing / Create New / Cancel |
| Progress | "Creating Collage...initializing" -> "Creating Collage - %d%%" -> "Collage Finished! (click to view)" |
| Cancel while rendering | "Cancel collage creation?" - Cancel Collage / Don't Cancel |
| Main window while rendering | "Waiting for the collage to be created..." |
| All pictures removed | "Save Skipped" |
| Desktop-background aspect mismatch | "Format Mismatch Warning" - Set Anyway / Don't Set; tip "Choose 'Current display'" |
| Frame Mosaic without selection | "Selection Required" |

Source [S]: [PPY:kollazs-eletciklus.md].

### 7.4 Desktop background

The **Desktop Background** button (`makedesktop`) also corresponds to
`Create > Set as Desktop...` (`ID_WALLPAPER`, `0x9cd2`). It writes
`<Pictures>\Picasa\<"Backgrounds">\picasabackground.bmp` and sets
`HKCU\Control Panel\Desktop`: `Wallpaper` = that path, `WallpaperStyle` = `"0"`,
`TileWallpaper` = `"0"` [S]. (Other `Create` entries - Poster, Screensaver,
Gift CD - are in [`export-and-sharing.md`](export-and-sharing.md) and
[`print.md`](print.md).)

### 7.5 Preferences

`collage::theme`, `collage::format`, `collage::orientation`,
`collage::shadows`, `collage::showcaptions` (default 1), `collage::bgcolor`,
`collage::autosave`, `collage::avgcolor`, `AspectRatios` - all under
`HKCU\SOFTWARE\Google\Picasa\Picasa2\Preferences\` [S].

Picasa 2 leftovers (background Image/White/Gray/Black; save location Desktop /
Current folder / Screensaver folder / Choose folder; `savebutton`, `loadbutton`,
`addallclips`, `layer_up`, `layer_down`) are present in the resource pack but
dead in 3.x [S]. Reviewers of Google's help state the same behaviour in a
different wording [WEB:
<https://sites.google.com/site/picasaresources/picasa/create-picasa-collage-slideshow-movie>].

## 8. The `.cxf` project file

UTF-8 XML with CRLF line ends [S, PPY:kollazs-eletciklus.md]:

```xml
<!-- synthetic example; names and values are illustrative -->
<collage version="2" format="15:10" orientation="landscape" theme="picturepile"
         shadows="1" captions="1" albumUID="0123456789abcdef0123456789abcdef">
  <albumTitle>Holiday</albumTitle>
  <albumDate>...</albumDate>
  <background type="solid" color="FF000000"/>
  <spacing value="0.0"/>
  <node x="0.5" y="0.5" w="0.3" h="0.3" theta="0.17" scale="1.0">
    <theme>whiteborder</theme>
    <src>$My Pictures\Holiday\a.jpg</src>
    <uid>...</uid>
  </node>
</collage>
```

* `format` is the aspect string; `albumUID` is 32 hex characters. The
  `<background>` is `type="solid" color="AARRGGBB"` or
  `type="image"` with a child `<src>`.
* `<spacing value>` is 0.0..1.0. One `<node>` per picture; `x y w h` are
  normalised 0..1 (`%f`), `theta` is in radians; `<theme>` is `noborder`,
  `whiteborder` or `polaroid`; `<src>` uses the `$My Pictures\...` form.
* `orientation` is `portrait` or `landscape` (S); a sample A4-portrait file
  carries `format="297:210" orientation="portrait"`. The value vocabulary of
  `shadows` and `captions` (`1`/`0` assumed) is `I`; the parser names `albumID`
  as a second identifier next to `albumUID` (meaning `?`).

## 9. Relationship to the database: `hascollage`

* `db3\albumdata_hascollage.pmp` is a PMP column of type `0x03` with one byte
  **per album row**. Meaning: "this album folder has a saved
  `PicasaCollage.cxf`"; derived from file existence at album load/save [S].
  All values are 0 in the sample database.
* An earlier reading ("marks the source images that went into a collage") is
  superseded. PMP columns can differ in row count (the photo table had 2371 rows
  vs 2370 in `hascollage`), so do not assume a 1:1 join [S]. Format of PMP
  files: [`../storage/pmp-tables.md`](../storage/pmp-tables.md).
* The output folder's `P2category=Projects (internal)` puts the collage under
  *Projects* in the folder tree; see
  [`albums-and-collections.md`](albums-and-collections.md) and
  [`../storage/picasa-ini.md`](../storage/picasa-ini.md).

## 10. Contradictions found in the sources

| Topic | Disagreement | Resolution |
|---|---|---|
| Placeholder images | one section says drafts use a grey placeholder, another a real thumbnail | both exist: draft = thumbnail, orphan autosave = grey placeholder |
| `hascollage` | "marks source images" vs "album has `PicasaCollage.cxf`" | album-level (latest analysis) |
| Snap rotation | 270 vs -90 | stored as -90.0 |
| Folder `.picasa.ini` | `[encoding] utf8=1` vs only `P2category` | only `P2category` |

## Open questions

1. Value vocabulary of the `.cxf` `shadows`/`captions` attributes, the meaning
   of `albumID` vs `albumUID`, and the `<albumDate>` format.
2. Mapping of the stored `collage::format` index to the page-format list.
3. `hascollage` is described as "album has a saved `PicasaCollage.cxf`", while
   finished collages are saved as `<name>.cxf`; which file name the album-level
   flag really tests is not settled.
4. How the packing time limit of Mosaic is chosen and whether it makes
   layouts non-deterministic across machines.
5. Rendering details of Multiple Exposure blending (linear vs gamma-space).

## Screenshots (planned)

* `gui/screenshots/collage-settings-pile.png` - Settings tab, Picture Pile.
* `gui/screenshots/collage-settings-mosaic.png` - spacing slider visible.
* `gui/screenshots/collage-ring.png` - 132 x 132 free-placement ring.
* `gui/screenshots/collage-clips-tab.png` - Clips (N) tab.
* `gui/screenshots/collage-contact-sheet.png` - header layout, measure 6 %/15 %.
* `gui/screenshots/collage-draft-badge.png` - "DRAFT" placeholder and
  *Create Now*.
* `gui/screenshots/collage-page-format-popup.png` - 18+ entries.
