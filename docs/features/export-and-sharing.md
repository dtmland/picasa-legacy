# Export, e-mail and sharing

Everything Picasa 3 does to get pictures *out* of the library: Export Picture
to Folder, E-Mail, the HTML gallery export and its template language, FTP
publishing, Gift CD, Google Earth export, the poster/wallpaper/screensaver
items of the `Create` menu, the "Get More" clip collector, the Upload Manager
queue, and the built-in local web server. Online services that no longer exist
(Web Albums, Blogger, YouTube, Order Prints) are listed here and detailed on
[`web-albums.md`](web-albums.md), [`movie.md`](movie.md) and
[`print.md`](print.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY], [WEB], [OVW]
```

Evidence: [`PPY:export-parbeszed.md`], [`PPY:picasa-export-mappaba.md`],
[`PPY:picasa-email-kuldes.md`], [`PPY:ajandek-cd-kimenet.md`],
[`PPY:picasa-web-template-nyelv.md`], [`PPY:picasa-feltolteskezelo.md`],
[`PPY:getmore-klipgyujto-mod.md`], [`PPY:picasa-beepitett-webszerver.md`],
[`PPY:picasa-menu-parancsok-viselkedes.md`] and
[`PPY:picasa-fo-ablak-elrendezes.md`]. Confidence tags:
[`../00-conventions-and-sources.md`](../00-conventions-and-sources.md). Dialog
geometry is in [`../gui/dialogs.md`](../gui/dialogs.md) and
[`../gui/options-dialog.md`](../gui/options-dialog.md); it is not repeated
here. Preferences live under `HKCU\SOFTWARE\Google\Picasa\Picasa2\Preferences\`.

## 1. Command inventory

| Menu | Item | Id / cmd | Section |
|---|---|---|---|
| File | `&E-Mail...` | `ID_FILE_EMAIL` | 3 |
| File | `Export Pi&cture to Folder...` | `ID_FILE_EXPORTTOFOLDER`, `0x9c81` | 2 |
| File | `&Print...`, `Order Prin&ts...` | see [`print.md`](print.md) | - |
| File | `Import from Picasa Web Albums...` | `ID_GETMYSTUFF` | [`web-albums.md`](web-albums.md) |
| Folder / Album | `E&xport as HTML Page...` | `ID_FILE_EXPORTASWEBPAGE` (Folder menu cmd `0x9c94`; context menus use `Album::ID_ALBUM_MAKE_WEB`, `0xa0cb`) | 6 |
| Folder / Album | `&View Slideshow` | `0x9c6d` | [`viewer-and-slideshow.md`](viewer-and-slideshow.md) |
| Create | `Create a &Gift CD...` | `ID_BURNCD`, `0x9d51` | 8 |
| Create | `&Picture Collage...` | `ID_COLLAGEMAKER`, `0x9d62` | [`collage.md`](collage.md) |
| Create | `Publish to &Blogger...` | `ID_EXPORT_SENDTOBLOGGER` | 4 |
| Create | `Make a &Poster...` | `ID_POSTER`, `0x9d30` | [`print.md`](print.md), 10 |
| Create | `Add to &Screensaver...` | `ID_SCREENSAVER`, `0x9d5c` | 10 |
| Create | `Set as &Desktop...` | `ID_WALLPAPER`, `0x9cd2` | 10 |
| Create | `&Movie` > From Selection... / From Faces in Selection... / From People Albums... | `0x9d58`, `0x9d59`, `0x9d5a` | [`movie.md`](movie.md) |
| Create (Windows) | `&Export to TiVo(r) DVR...` | `ID_TIVO`, `0x9d61` | 10 |
| Tools | `Upload to Google &Photos`, `Upload to &YouTube`, `Upload to a Collaborative Web Album`, `Batch Upload...` | `0x9df7`, `0x9df8`, `0x9df9`, `0x9d3a` | 5 |
| Tools | `&Upload Manager...` | `ID_TOOLS_UPLOADMGR`, `0x9d9d` | 5.2 |
| Tools > Experimental | `Publish via FTP...` | `ID_FTPWEB`, `0x9d54` | 7 |
| Tools | `Export to Google Earth File`, `Geotag With Google Earth...`, `Clear Geotags`, `View in Google Earth...` | `0x9db0`, `ID_PICTURE_GEOTAG`, `ID_VIEW_EARTH` | 9 |
| Tools | `Write faces to XMP...` | - | 11 |
| Tools | `Configure Screensaver...`, `Configure Photo Viewer...`, `Configure Buttons...`, `Passport photo...` | `0x9dc9`, `0x9df0` | 10 |

All S [PPY:picasa-menu-parancsok.csv, PPY:picasa-menu-parancsok-viselkedes.md].
The Photo Tray carries the same functions as buttons (see
[`../gui/photo-tray.md`](../gui/photo-tray.md)); the output row
`outputlayout` hosts Print, E-mail, Export, uploads and the collage button.

## 2. Export Picture to Folder

Menu `File > Export Pi&cture to Folder...` (also the tray's **Export** button).
Archived Google help: select the photos, click **Export** in the photo tray,
choose settings in the "Export to Folder" window [V, WEB:
<https://support.google.com/picasa/answer/39513>]. Another reviewer's summary:
the result is "a new copy ... with all edits applied", the size number sets the
**longer** side, and Picasa never changes the original [S, WEB:
<https://sites.google.com/site/picasaresources/picasa/export-photos-from-picasa>].

### 2.1 Dialog (`runtime/export.fen`)

A two-column form with right-aligned labels; initial focus is the name field
with its text selected. Buttons: **Export** (default) and **Cancel**. Settings
are saved **only when OK is pressed**; Cancel writes nothing.

| Field | Behaviour | Default / key | Conf |
|---|---|---|---|
| Export location + **Browse...** | folder that will contain the new folder | stored `DefaultExportPath`; else the localised `Picasa\Exports\` folder (`CExportPrefsDialog::deffolder`) | S |
| Name of exported folder | filename-filtered; empty means the localised word "export" (`CExportPrefsDialog::exportname`); final path `<location>\<name>\` | the selected folder/album name | S |
| "Add numbers to file names to preserve order" | prefixes names (see 2.3); effective only for folder export (mode 8) | `ExportAddNumbers` = 0 | S |
| Image size: "Use original size" / "Resize to:" | number field (digits only) bound to a 7-notch slider **320, 480, 640, 800, 1024, 1200, 1600** px; free values allowed (`FileExportCustomSize`); row disabled while "Use original size" is chosen but keeps its value; small images are **not** upscaled (`UpsizeSmallImages` = 0, no UI) | clean profile shows "Resize to: 800" (measured); `FileExportSize` index = 3 | S/V |
| Image quality popup | Automatic / Normal / Maximum / Minimum / Custom (2.2) | `FileExportQualityType` 0..4, `FileExportQuality` | S |
| "Export movies using:" | radio "First frame" / "Full movie (no resizing)"; the whole group is disabled when the selection holds no movie (movie type codes 8, 9, 10, 11, 12, 23, 29) | `FileExportMovie` = 0 (First frame) | S |
| "Add watermark" + text field | text enabled only when checked; hint "Stamp photos with your name, a web domain, or a copyright notice." | `ExportWatermark`, `ExportWatermarkText` | S |

### 2.2 Image quality

| Popup item | Help text beside it | Stored | Measured JPEG output | Conf |
|---|---|---|---|---|
| Automatic | "Preserves original image quality" | flag, quality 85 | source quantisation tables and sampling carried over | S (measured) |
| Normal | "Good balance of quality and size" | 85 | IJG q85, 4:2:0 | S (measured) |
| Maximum | "Very large file size, preserves fine detail" | 193 (internal) | IJG q93, 4:4:4 | S (measured) |
| Minimum | "Smallest file size, some quality loss" | 65 | IJG q65, 4:2:0 | S (measured) |
| Custom | 21-notch slider 0..100 in steps of 5, label "Custom (%d)" | slider x 5 (default 85) | Custom(85) = q85 4:2:0 | S (measured) |

How the internal value 193 maps to q93 is unresolved (`?`); some older samples
showed 4:4:4 q93 whose selected setting could not be established. Note that
the "Automatic" setting only preserves quality for pictures that Picasa
re-encodes; see 2.4 for unedited files.

### 2.3 Output files

* **Numbering** (`%0*d-%s`): 1-based index, zero-padded to the digit count of
  the number of selected pictures, a hyphen, then the full original file name:
  7 pictures give `1-x.jpg`; 12 give `01-x.jpg`; 178 give `001-x.jpg` [S].
* **Existing destination:** "The destination already exists. Overwrite with the
  new album?" (title `overwritetitle`); answering Yes **deletes the previous
  contents** of that folder - there is no merge [S].
* **Errors:** `IDS_DESTDIRCANNOCREATE` (destination can't be created),
  `CImageOutput::filewriteerr` (disk full / write-protected), plus `scanfileerror`,
  `scanerror`, `deleteerror`, `removeerror` [S].
* **Progress:** the shared output engine shows "Exporting to Folder"
  (`CImageOutput::exportprog`); the e-mail path shows "Exporting to E-mail" [S].
* **Metadata:** the destination `.picasa.ini` holds only `caption` and
  `keywords` (comma-joined) per image - no `filters`, `crop` or `star`. All
  exported files get one timestamp (creation, access, write): the moment the
  export started [S].
* **Library registration:** the exported folder is added under the category
  **Exported Pictures** (`IDS_EXPORTED_CATEGORY`; `.picasa.ini` `[Picasa]
  P2category=Exported Pictures`). Indexing goes through the watched-folder
  mechanism plus a `]history:export` token; there is no direct index call. See
  [`albums-and-collections.md`](albums-and-collections.md) and
  [`../storage/picasa-ini.md`](../storage/picasa-ini.md).
* **After export:** the destination folder is opened in Explorer
  (`ShellExecute "open"`, conditional) [S].

### 2.4 What happens to the pixels

| Case | Behaviour | Conf |
|---|---|---|
| Unmodified JPEG | `CopyFileW` byte copy. "Modified" test (`0x004296a0`): active text, non-empty `filters`, valid `crop64`, `flipped > 0` -> 1; `rotate n mod 4 != 0` -> 2 | S |
| Whether the size setting forces a re-render of an unedited JPEG on this branch | unconfirmed (an earlier finding said resizing applies) | ? |
| Edited picture | re-rendered; output carries Picasa EXIF, APP13 and XMP blocks and optimised Huffman tables | S |
| Non-JPEG source | output format unknown | ? |
| Watermark | drawn with Arial, weight 600, size `max(12, max(w, h) / 50)` px (4000 x 3000 -> 80, 1600 x 1200 -> 32, 640 x 480 -> 12), margin = font size on all four sides, opaque white; none if the image height < 32 px. Corner and opacity not established | S/? |
| Web uploads | the same watermark code is used with `PWAWatermark` | S |

## 3. E-mail

### 3.1 Chooser dialog (`choose_mail`)

Text "Select how you want to e-mail your photos." with two options and a link:

| Option | Element | Stored `EmailPrepType` |
|---|---|---|
| "MAIL CLIENT - Use my default email program." | `mymail` | 3 |
| "Google Mail - Use my Gmail or Google account." | `gsender` | 5 |
| link "Don't have Gmail? Get a free account." | opens <http://mail.google.com> | - |

Checkbox "Remember this setting, don't display this dialog again."
(`DoNotPromptForEmailPref`, default 0, so the dialog appears on the first
send). Buttons: Help, Cancel [S]. On the
Options tab an "Outlook" radio reads "Use this: Microsoft Outlook".

### 3.2 Options > E-Mail tab

| Control | Key | Default | Conf |
|---|---|---|---|
| "E-mail program:" - "Let me choose each time I send pictures" / "Use my computer's default e-mail program" / "Use my Google account" | `EmailPrepType`, `DoNotPromptForEmailPref` | 3 / 0 | S |
| "Size for multiple pictures:" 8-notch slider 160, 320, **480**, 640, 800, 1024, 1200, 1600 px (longer side; 0 = original) | `EmailExportSize` | 480 | S |
| "Size for single pictures:" "Same as multiple (%s pixels)" / "Original size" | `EmailSinglePicture` 0/1 | 0 | S |
| "Send movies as:" "First frame" / "Full movie" | `EmailMovie` | First frame | S |
| "Output format: Send inline photos and captions (Outlook only)" | `UseHTMLMailer` | - | S |

Rules: a single picture with `EmailSinglePicture` = 1 is sent at original size
(size 0); holding **Shift** while sending also sends original size [S].

### 3.3 Attachment preparation

| Branch | Behaviour | Conf |
|---|---|---|
| Default mail program (mode 3) | writes to `temp\email\` with a forced full re-render: an unmodified JPEG is **re-encoded** (JPEG quality 85, baseline, optimised Huffman, 4:2:0) - never the raw file; non-JPEG becomes `.jpg` q85 4:4:4; WebP stays WebP q75; edits, rotation and flips are baked in; video: raw copy when `EmailMovie` is on, otherwise a still frame with a video badge (bottom-left, 4 px margin) | S |
| Gmail composer (mode 5) | uses the `PrepareCollection` engine: original size when `option_imagesizelimit` = 0; unmodified JPEG sent raw; edited pictures re-rendered at `jpegquality` 85; a JPEG that is only rotated is rotated losslessly; flipped pictures re-rendered; non-JPEG -> `.jpg` (`convertnonjpeg` default 1); video raw if `preservemovies` | S |

A shared option struct (16 `option_*` keys) is used by Gift CD, e-mail and
upload.

### 3.4 Built-in composer (`compose_mail`, 40 elements)

Fields: To, Subject, message body, attachment thumbnails with navigation and a
per-attachment discard ("Remove selected image from attachment"), an LTR/RTL
toggle, the signed-in user with "Change User", Send and Discard. Messages: the
size-limit warning ("The attached images are too large ... Tools > Options
...smaller pictures"), remove-attachment confirmation, "The message body is
empty. Are you sure you want to send it?" (Send / Don't send), discard
confirmation, "E-mail sent", a failure text and five Gmail login errors.
Progress: "Exporting to E-mail". The separate executable `PicasaEmailScanner`
supports address lookup. The composer relied on a cookie-based Gmail login that
no longer works [S/I]; the chooser itself is still shown. See
[`web-albums.md`](web-albums.md) section 5.

Archived Google help for the default-program route asks the user to set the
default mail program in Windows (Control panel > Internet options > Programs >
Set your default programs, or the mail preferences) [S, WEB:
<https://support.google.com/picasa/answer/39513>].

## 4. Blogger / BlogThis!

`Create > Publish to Blogger...` (`ID_EXPORT_SENDTOBLOGGER`; button
`custombutton/blogger` from `buttons/core-lh2.pbz`) posts the selected pictures
through verb `hybrid` to `https://photos.blogger.com/picasa-post.g`. The
service endpoint is defunct [S/I]. The post layout (HTML template, image size)
is `unknown`.

## 5. Uploads

### 5.1 Overview

Upload commands (Web Albums / Google Photos, YouTube, collaborative albums,
batch upload) are listed in [`web-albums.md`](web-albums.md) (account, options,
timeline, what stopped working). The Photo Tray's upload button and the Folder
header's "Sync to Web" belong to the same family.

### 5.2 Upload Manager (`Tools > Upload Manager...`)

Class `CUploadManagerDialog` over the engine `CUploadManager` with a
`ResampleThread`; strings come from `i18n\uploadmgr.xml` (30 strings). The
activity button (`activity/activitybutton`) at the right edge of the main window
opens it too [S].

| Element | Behaviour |
|---|---|
| Buttons | Pause, Resume, "Clear Completed" (removes completed items, state 7), Hide, bandwidth-throttle checkbox, a minibutton |
| Bandwidth throttle | `Preferences\AutoBandwidthThrottle`, default 0, written immediately |
| Per-item actions | view, cancel, retry, clear, show error details |
| Confirmations | "Are you sure you want to remove this upload?"; an abort confirmation |
| Status strings | "Uploading %1$d of %2$d", "%d items queued", "Approximate time remaining: %s", "Retry in %s", "Paused", "Completed" |

## 6. Export as HTML page

Command `Folder > E&xport as HTML Page...` (also on album context menus); no
toolbar button and no keyboard shortcut. It requires a selected folder or album
("You must select a Folder or Album to export") [S, PPY:picasa-menu-parancsok-viselkedes.md,
PPY:picasa-web-template-nyelv.md].

### 6.1 Dialog (`runtime/webexport.fen`)

| Field | Values / default | Key | Conf |
|---|---|---|---|
| Web page title | initial value unknown | - | ? |
| Target folder + Browse | default `Personal\Picasa HTML Exports`; subfolder naming unconfirmed | `WebExportPath` | S/? |
| Template list + description + live preview (`printpreview`) | one of 7 templates | `WebExportTemplate` | S |
| Image size (5 items) | Original (0), 1024, 800, **640** (default), 320 | `WebExportSize` = 3 | S |
| Movies | First frame (default) / Full movie | `WebExportMovie` | S |
| Buttons | Export / Cancel | - | S |

Cancel during export asks "Want to Cancel?" (Cancel Operation / Don't Cancel)
and then reports "Export Cancelled"; whether partial output is removed is `?`.
Output structure: `thumbnail/` and `image/` folders plus the template files;
afterwards the default browser is probably opened (conditional, `?`).

### 6.2 Shipped templates

Seven: `blackbg`, `blackfrm`, `greybg`, `greyfrm`, `whitebg`, `whitefrm` and
`xml` ("Raw XML-formatted text for further translation."). The program ships
its own documentation in `web/documentation/index.html` and
`web/templates/TemplateNotes.txt` [S].

### 6.3 Template language (`.tpl`)

* **Header:** mandatory first line `#templatefile -v "1.0" -n "Name" -d
  "Description"`.
* **Commands:** `define <name> <value>` (the last definition wins), `include
  <file>`, `loop <file>`, `targetloop <tpl> <include>`, `copy <src>\ [<dst>\]`,
  and `#` comments. The column parameters of `loop`/`targetloop` are "not
  implemented" - there is **no pagination**.
* **Substitution** of `<%name%>` values:

| Group | Variables |
|---|---|
| Album | `albumNumber`, `albumName`, `albumCaption`, `albumDate`, `albumItemCount`, `exportDescription` |
| Item | `itemNumber`, `itemName`, `itemNameOnly`, `itemOriginalPath`, `itemWidth`, `itemHeight`, `itemSize`, `itemCaption`, `itemThumbnailImage`, `itemThumbnailWidth`, `itemThumbnailHeight`, `itemLargeImage`, `nextImage`, `prevImage`, `nextThumbnail`, `prevThumbnail`, `firstImage`, `lastImage`, `lastThumbnail` |
| Target page | `referrer`, `nextTarget`, `prevTarget`, `firstTarget`, `lastTarget`, `outputIndex` |
| Settable defines | `exportFileName`, `imageWidth`, `imageHeight` (0 = original), `thumbnailWidth`, `thumbnailHeight`, `bgColor`, `shadowedThumbnails`, `shadowedImages`; undocumented: `fgColor`, `noImageExport` |

* **Conditions:** `<%if isNextImage%> ... <%endif%>`; `!` negates; there is no
  `else`; blocks nest. Names: `isNextImage`, `isPrevImage`, `isFirstImage`,
  `isLastImage`, `isNextTarget`, `isPrevTarget`, `isFirstTarget`,
  `isLastTarget`, and for videos `isImage`, `isSimpleEmbed` (emits `<embed>`),
  `isExtendedEmbed` (an ActiveX Windows Media `<OBJECT>`).
* **Output names:** `index.html`; `target.html`; `index<N>.html` for
  `targetloop`; frame templates produce `index.html`, `thumbnails.html`,
  `caption.html` and `imageset.html`.

All S [PPY:picasa-web-template-nyelv.md].

## 7. Publish via FTP (`Tools > Experimental`)

`Publish via FTP...` (`ID_FTPWEB`, `0x9d54`) reuses the HTML-export dialog in
FTP mode, then an account chooser (add / edit / delete / verify) and the
WinINet-based `CFtpSync` (calls `FtpOpenFileA`, `InternetWriteFile`,
`FtpCreateDirectoryA`, `FtpSetCurrentDirectoryA`, `FtpFindFirstFileA`,
`FtpDeleteFileA`, `FtpRemoveDirectoryA`) [S, PPY:picasa-menu-parancsok-viselkedes.md].

| Item | Detail |
|---|---|
| Account keys (AccountMGR) | `ftpUser`, `ftpPass`, `ftpDomain`, `ftpRoot`, `webUrl`, `secure` (default 0) |
| Port | fixed 21; no port setting |
| Messages | "Please specify a name!", "This user name already exists!", "You have successfully verified the connection!", "Unable to verify the connection. Please check your settings.", "Initializing connection...", "Uploading images...", "Cleaning up remote files...", "Verifying Domain...", "Verifying root path..." |
| Unknown | the registry path of the accounts, the meaning of `secure`, the use of `webUrl`, the stale-file deletion rule, the exact account-dialog labels |

## 8. Gift CD

Entry points: `Create > Create a Gift CD...` (`ID_BURNCD`), the main window mode
button `thumbui/cdmode` ("Gift CD", tooltip "Create a CD/DVD with a built-in
slideshow for friends and family") and `publish/presentcd_go`; the header-bar
`create_cd` buttons are commented out of the layout [S].

The `publish` panel (106 elements; three modes: Gift CD, backup, replication
upload; `web_group` hidden) shows "Selection and Settings", "Photo Size", "Name
the Gift CD" and the **CD Name** field (limit 16 characters), checkboxes
"Include Slideshow" (`CDSlideshow`, default 1), "Erase Media" and "Include
Picasa" (`CDSlideshowInclSetup`, default 1), and buttons Go / Help / Eject /
Cancel. "Include Slideshow" also sets `option_convertnonjpeg` (non-JPEG files
are converted when the viewer is included). The backup mode always adds the
restore viewer (see [`backup.md`](backup.md)) [S].

Disc root contents: `PicasaCD.exe` + `Picasa CD Slideshow.app` + `cdgo.ui` /
`cdgo.tre`; `PicasaRestore.exe` + `Picasa Restore.app`; `setup.exe` +
`Download Picasa.url` (`URL=http://www.google.com/picasa`); and a generated
`autorun.inf`:

```ini
[autorun]
open=<PicasaCD.exe path>
icon=<icon path>,0
SHELL=OPEN
```

(literally `[autorun]\r\nopen=%s\r\nicon=%s,0\r\nSHELL=OPEN\r\n`). Folder names
are localised (`Backup` / `Pictures`). Gift-CD branch defaults measured at the
call sites: `option_jpegquality` 85, `thumbsize` 0, `createhtml` 0 [S].

Completion: dialog "CD Done" - "Burn complete! Would you like to eject or show
the CD?" with Eject CD / Show CD. The burn is performed through the Windows
IMAPI2 interfaces inside the plug-in `CDVDR.yti` (`MsftDiscRecorder2`,
`MsftDiscFormat2Data`, `IDiscRecorder2::EjectMedia`); Picasa itself issues no
`DeviceIoControl`. Debug leftovers in the binary (Daemon Tools mount,
`d:\cdtemp\temp.iso`) are not user-visible [S].

*Contradiction:* a 2009 tutorial says "Click Burn Disc to burn the CD" in the
Gift CD dialog [WEB: <https://pcsplace.com/google/how-to-back-up-pictures-and-create-gift-cds-of-photos-in-picasa/>],
while a blog post reports that Picasa "does not write/burn a physical disc, it
generates an ISO file" in the version tested [WEB:
<https://www.prasadgupte.com/blog/bulk-image-compression-gift-cd-in-picasa/>].
The binary analysis (IMAPI2 plug-in) fits the first; the ISO behaviour may be a
different build (`?`).

## 9. Google Earth, geotags and KML

| Command | Behaviour | Conf |
|---|---|---|
| `Export to Google Earth File` (`ID_EXPORT_EARTH`, `0x9db0`) | writes a KML file only | S |
| `Geotag With Google Earth...` (`ID_PICTURE_GEOTAG`, `0x9db4`) | geotagging through Google Earth (flow not analysed) | S/? |
| `Clear Geotags` (`ID_PICTURE_GEOUNTAG`, `0x9db5`) | removes the stored coordinates | S |
| `View in Google Earth...` (`ID_VIEW_EARTH`, `0x9d9e`) | writes the KML **and** opens it; when Earth is missing an "InstallEarth" warning offers "More Info..." (<http://earth.google.com>) and Cancel, with separate install/update messages | S |
| Local web server endpoint `/ge?BBOX=` | serves KML for a bounding box (section 12) | S |

Geotag storage is `geotag=<lat>,<lon>` in `.picasa.ini`; see
[`places-and-geotagging.md`](places-and-geotagging.md) and
[`../storage/picasa-ini.md`](../storage/picasa-ini.md). The KML schema written
by the export is `unknown`.

## 10. Other `Create` items

| Item | Behaviour | Conf |
|---|---|---|
| **Poster** | see [`print.md`](print.md) section 8 | S |
| **Set as Desktop** (`ID_WALLPAPER`, `0x9cd2`) | sets the selected picture as the Windows wallpaper (the collage "Desktop Background" button shares the code, writing `picasabackground.bmp` and the `HKCU\Control Panel\Desktop` values, see [`collage.md`](collage.md)) | S |
| **Add to Screensaver** (`ID_SCREENSAVER`, `0x9d5c`) | adds pictures to the Google Photos Screensaver list (`]screensaver` token, `#db3\saverlist.txt`) and runs `rundll32.exe desk.cpl,InstallScreenSaver <AppPath>` (registry `HKLM\Software\Google\Google Photos Screensaver`, value `AppPath`); see [`viewer-and-slideshow.md`](viewer-and-slideshow.md) | S |
| **Export to TiVo(r) DVR** (Windows) | plug-in `plugins/ytITivo.yti`; output unknown | S/? |
| **Passport photo...** (`ID_PASSPORT`; `Tools > Experimental`) | see 10.1 | S |
| **Configure Photo Viewer / Buttons** | options for the companion viewer and the tray buttons; see [`../gui/options-dialog.md`](../gui/options-dialog.md) | S |

The CD-related factory entry is Gift CD (section 8); the poster is in
[`print.md`](print.md). The `Create` menu contains no other entries in 3.9.141.

### 10.1 Passport photo

Works on exactly **one** detected face: with none the dialog "Try another
picture?" / "Can't find any faces" (one OK button) is shown; the multiple-face
message `Passport1` ("There appear to be multiple faces.") exists as a resource
but is not used by the executable. On success a **square** crop is computed
around the face rectangle: top = face top - face height / 3, bottom = face
bottom + 0.6 x face height (crop height = 1.933 x face height), centred on the
face and clamped to the image; coordinates are rounded with an unidentified
FPU mode. The result is not written to a file: it prepares a **print job**
("Preparing to print", `outputlayout/pbutton`) at the Passport size (2.0 x 2.0
in, see [`print.md`](print.md)) [S, PPY:picasa-menu-parancsok-viselkedes.md].

## 11. XMP and metadata export

`Tools > Experimental > Write faces to XMP...` (`ID_WRITE_XMP_FACES`, `0x9e2a`)
asks Picasa to write the face tags into the image files. The same
`PersistFaceToFile` routine (`0x004852e0`) runs automatically after a face is
named when its gate setting is on (default **on**). It runs as a cancellable
batch with the progress texts "Writing face tags", "Done writing face tags" and
"Cancelled writing face tags", and the errors "Face tag write failed for read
only file: %s" and "Face tag write failed for: %s" [S, PPY:picasa-arcfelismeres.md].
The schema is in [`../storage/metadata-interop.md`](../storage/metadata-interop.md)
and [`faces-and-people.md`](faces-and-people.md). Exported (edited) JPEGs carry
Picasa EXIF/APP13/XMP blocks (section 2.4). A separate `.xmp` sidecar export is
not present in the analysed material (`?`); all other metadata stays in
`.picasa.ini`.

## 12. "Get More" clip collector

Mode shared by the Collage and Movie Maker panels [S, PPY:getmore-klipgyujto-mod.md]:

* **Entry points:** `collagepanel/getmoreclips` (Collage > Clips tab, "Get
  more...", tooltip "Get more clips from the Library") and
  `makemoviepanel/addclips` ("Get More...", "Get more clips from Photo Library").
* The Library tab opens **while the project panel stays open**. A message bar at
  the bottom holds a return button in one of three variants: "Back to Collage"
  (`collagepanel::back_to_collage`), "Back to Movie Maker"
  (`CMakeMoviePanel::back_to_slideshow`), "Back to Previous Tab"
  (`thumbui::back_to_previous_tab`).
* Bar text: "Select items to add to your project's clips tray, then press the
  "Back" button to return to your project". There is **no separate Add button**:
  the Library selection fills the Picture Tray, which feeds the project.
* The close cross only hides the bar (tooltip `Cancel "Get more"`); it does not
  leave the mode. The bar (x 296..798, y 479..519 on the design canvas) covers
  the output-button row, so Print, E-mail, Export and upload are unreachable
  while the mode is active. The return button has a fourth, "throb" visual
  state. Geometry: [`../gui/photo-tray.md`](../gui/photo-tray.md).

## 13. Built-in local web server

Picasa 3 runs its own HTTP server (code at `0x004c0000`-`0x004cf000`) with
WebDAV, HTTP Basic authentication, RSS feeds, debug pages and LAN sharing. It is
off by default [S, PPY:picasa-beepitett-webszerver.md].

### 13.1 Settings

| Key | Values | Conf |
|---|---|---|
| `AllowRemoteWeb` | 0 = local only (default, off); -1 = LAN sharing on an automatic port; positive = custom port | S |
| `LANShareAlbums` | 0 = "Share only what I say"; 1 = all created albums plus specified folders | S |
| `LANPassword` | Basic authentication password; the user name is fixed `picasaserver`; realm "Picasa" | S |
| `DAVSupport`, `EnableTester`, `UIProfiling` | debug/feature switches | S |

The "Network sharing options" dialog (RT_DIALOG 300) offers "Enable Picasa
Sharing", "Enable Network Backup and Sync with this password:", the two radios
above, "Use a custom port:", "Open in Web Browser" and OK/Cancel, in the groups
"Default Permissions" ("For anybody on my network (with no password):") and
"Technical details". The automatic port is an ephemeral one (`bind(0)`); a
port-80 conflict shows the message "This computer has another service running
on port 80. Sorry, but this feature won't work." The share is reachable as
`\\localhost\picasa` (WebDAV roots `picasa` and `picasa@640`) [S].

### 13.2 URLs and endpoints

URL shape `http://localhost:<port>/<realm>/...` with realms `/public` and
`/tester`.

| Endpoint | Purpose |
|---|---|
| `/albumlist`, `/indexfeed`, `/globalfeed`, `/albumfeed%d`, `/album` | album lists and RSS/Atom feeds |
| `/search`, `/msearch`, `/tags` | search and tag lists |
| `/filesigs`, `/albumsigs` | file/album signature lists (sync) |
| `/ge?BBOX=` | KML for a bounding box |
| `/decimate`, `/albumdebug`, `/dbdebug`, `/uidebug`, `/repost`, `/upload` | debug and upload helpers |
| `/focusalbum?album=%d` | bring an album forward in the UI |
| `/favicon.ico` | icon |
| `image/<id>.jpg?size=N`, `thumb/<id>.jpg?size=-N`, `sthumb/`, `original/<name>` | images (`imgmax=`, `imgdl=1` options) |

`/albumsigs` returns `dbid`, `version`, `used`, `date`, `description`,
`location`, `name`, `filename`; `/filesigs` returns `origin`, `filename`,
`cdate`, `mdate`, `size`, `rot`, `flip` (always empty), `filters`, `caption`,
`lat`, `long` [S].

### 13.3 Network announcement and URL scheme

The announcement record is `server=picasa`, `computer=`, `user=`, `httpport=`,
`repl=1`, `dbid=` - it leaks the host and user name. The `picasa://` scheme
understands `showimg`, `showimgtmp`, `importbutton/?url=` (the prompt "Launch
Picasa and import buttons?"), `uploadtogoogle` and `downloadfeed?url=` (the
"Download album" link of an album page) [S].

Unknown: the eligibility rules for "Share only what I say", the upper bound of
the custom port, and the exact response schemas.

## 14. Contradictions found

| Topic | Disagreement | Resolution |
|---|---|---|
| Export "Maximum" | stored internal value 193 vs measured q93 | open (`?`) |
| E-mail attachments | one note said unmodified JPEGs are attached raw; another measured a q85 re-encode | mode 3 re-encodes, mode 5 (Gmail) sends raw |
| Export to folder re-render | resizing applies vs byte copy for unedited JPEGs | unconfirmed (`?`) |
| Gift CD | ISO only vs burn through IMAPI2 | see section 8 |
| Folder-menu command `0x9c94` | HTML export vs Print Contact Sheet | ambiguous (`?`) |
| Screensaver registry hive | `Software\Google\Google Photos Screensaver` with and without `HKLM` | `HKLM` per the menu-behaviour analysis |

## Open questions

1. Does the Export size setting force re-rendering of unedited JPEGs, and what
   is the output format for non-JPEG sources?
2. Watermark corner and opacity; the mapping of the stored quality value 193 to
   q93.
3. FTP account storage location and the `secure` flag meaning.
4. KML written by Google Earth export; Blogger post layout; TiVo output.
5. Eligibility rules for LAN sharing ("Share only what I say") and the response
   schemas of the web server endpoints.

## Screenshots (planned)

* `gui/screenshots/export-dialog.png` - Export to Folder at 100 %.
* `gui/screenshots/export-quality-popup.png` - the five quality choices.
* `gui/screenshots/email-chooser.png` - `choose_mail` dialog.
* `gui/screenshots/options-email-tab.png`.
* `gui/screenshots/html-export-dialog.png` - template list and preview.
* `gui/screenshots/gift-cd-panel.png`.
* `gui/screenshots/upload-manager.png`.
* `gui/screenshots/getmore-bar.png` - message bar with the return button.
* `gui/screenshots/network-sharing-options.png`.
