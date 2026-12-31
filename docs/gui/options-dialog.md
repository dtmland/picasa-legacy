# Tools ▸ Options dialog

The application-wide preferences window of Picasa 3 for Windows (`Tools ▸ Options...`, the last entry of the Tools
menu). This page lists every tab, every control with its exact English label, the registry value that stores it, its
default, and what the setting does, as far as the sources show. Controls that exist only on the Mac build are marked.

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141.259 unless stated) / Windows unless stated
Sources: [PPY:picasa-fen-dialogs.md], [PPY:picasa-exe-strings.md], [PPY:picasa-fo-ablak-elrendezes.md],
         [PPY:picasa-beviteli-mezok.md], [PPY:picasa-email-kuldes.md], [PPY:picasa-nyomtatas.md],
         [PPY:picasa-kepernyokep-rogzites.md], [PPY:picasa-feltolteskezelo.md], [PPY:picasa-bezaras-es-kilepes.md],
         [PPY:picasa-mappakezelo.md], [WEB] https://support.google.com/picasa/answer/15625/selecting-file-types
```

Confidence tags (`V`/`S`/`I`/`?`) are those of [`../00-conventions-and-sources.md`](../00-conventions-and-sources.md).
Almost everything below comes from one reverse-engineering effort ([PPY]) that read the executable's dialog handler and
the dialog template; `S` is therefore the default and `V` is used where a screenshot, the template and the executable
agree. Binary addresses are given only as pointers for people who want to re-check a claim.

---

## 1. Dialog facts

| Fact | Value | Conf |
|---|---|---|
| Template | `runtime/options.fen` – a declarative dialog description (see [`dialogs.md` §2](dialogs.md#2-the-fen-dialog-system)), 262 lines | V |
| Number of tabs | **8**. (A request for this page said "seven"; a header comment in the PPY dialog catalogue says "9". The template has eight `<tab>` elements.) | V |
| Tab order in a fresh profile | **General · E-Mail · File Types · Slideshow · Printing · Network · Web Albums · Name Tags** | V (screenshot of a fresh profile + template) |
| Window size | **584 × 345 px**, fixed (observed in two Windows captures; the outer size including the frame is assumed) | S |
| Class / handler | `CGeneralPrefsPage` handler at `0x006e1100` (9494 bytes); default-value registrar at `0x006e0cb0` | S |
| Buttons | OK and Cancel at the bottom (standard accept/cancel pair; no Help button is described) | S |
| OK | Writes **all** control values, applies them (the logging level is applied to the running logger at once) | S |
| Cancel | Discards the edits; the cancel path of the dialog object is an empty routine | S |
| Menu entry | `Tools ▸ Options...`; the Tools menu of a fresh Windows profile reads: Folder Manager..., Upload Manager... (grey), People Manager..., Configure Photo Viewer... (grey), Configure Screensaver... (grey), Back Up Pictures..., Batch Upload..., Adjust Date and Time..., Upload ▸, Geotag ▸, Experimental ▸, Configure Buttons..., Options... | V |

**Dependent behaviour.** Some controls are enabled or labelled through `<bind>` rules of the template (for example the
"Browse..." part of the slideshow music row is enabled only while the music check box is on, and the label of the
"Same as multiple (%s pixels)" radio follows the e-mail size slider). See [`dialogs.md` §2](dialogs.md#2-the-fen-dialog-system)
for how `<bind>` works.

**OK side effects that go beyond writing a value**

* File Types: after OK, a rescan request is sent to the scanner thread. Disabling a type drops the already registered
  records of that type from the in-memory item set immediately (this is not a file deletion); enabling queues a request
  that adds them again. Observed: with *Movies* switched off an AVI row disappears from the view and returns within about
  3 s after switching it on again. What happens to the persistent database is `?`. Conf: S.
* Language: a confirmation question is shown first, and the change only takes effect at the next start
  (see [§5](#5-language-selection)).
* *Clear cache files*: clears two in-memory thumbnail caches once and writes `0` back, so the box is not sticky
  (see [§4.1](#41-general)).

## 2. Where the values live

All preferences of Picasa 3 for Windows are **registry values**, not files:

```text
HKEY_CURRENT_USER\SOFTWARE\Google\Picasa\Picasa2\Preferences\<ValueName>
```

* The full path is a literal string in the executable (base `SOFTWARE\Google\Picasa\` + product `Picasa2` + section
  `Preferences`). A real Picasa data folder inspected by the PPY authors contained no `.ini`/`.xml`/preferences file for
  these options. Conf: V (path), S (absence of a file).
* A reader takes `(default, section, name)` and returns the stored value or the supplied default; a writer stores a
  DWORD (or string). The registrar routine `0x006e0cb0` only **declares** 39 defaults (31 booleans, 8 integers); it does
  **not** write defaults into the registry, so a fresh profile has no values until something is saved. Conf: S.
* Seven sub-sections exist below `Preferences`: `HotFolders`, `Plugins\`, `Buttons\Exclude`, `Buttons\UserConfig`,
  `AspectRatios`, `PrinterData`, `RSSDownload`. Conf: S.
* Value names are case-insensitive registry names but are written below as the program spells them – including the
  program's own misspelling `FRAddSuggesetions`.

**When values are written.** The OK handler writes (confirmed list): `AutoUpgradeCheck`, `AutoUpgradeAsk`,
`PrinterQuality`, `PrintResamplerQuality`, `PrintProxyPreview`, `PWADefaultSize`, `BgFaceDetectThread`,
`FRAddSuggesetions`, `FREnableUploads`, `FRSuggestionThreshold`, `FRSortThreshold`; a second path in the same routine
writes `UITransitions`, `ShowTooltips`, `SingleClickExit`, `autoexclude`, `LoopSlideshow`, `PlayMP3Tracks`,
`SupportRAW`, `SupportTGA` and `disposepreviews`. The remaining controls write through the same routine; the table in
[§6](#6-value-index) lists each value once. The two "do not confirm" check boxes of the General tab are **written by the
confirmation dialog itself**, not by Options (see [§4.1](#41-general)). Conf: S.

> **Security note.** `ProxyPass` (Network tab) is a password stored as plain registry data under HKCU. Whether it is
> obfuscated is `?`.

---

## 3. Layout of the tabs

The template (`options.fen`) defines structure and bindings but **no pixel positions**; windows are laid out by the
native dialog engine (two columns: a right-aligned label with a colon on the left, the control on the right; groups
introduced by a caption). Only one tab has measured geometry: File Types ([§4.3](#43-file-types)). Do not invent pixel
positions for the other tabs; use the control order given in the tables below (resource order, which is also the tab
order). Conf: S.

---

## 4. Tabs

Column legend: **Value** = registry value name under `Preferences`; **Def** = default when the value is missing;
`✓`/`✗` = checked/unchecked; **Conf** = confidence.

### 4.1 General

| Control (exact label) | Kind | Value | Def | Effect / notes | Conf |
|---|---|---|---|---|---|
| `Use special effects` | check | `UITransitions` | ✓ (1) | Turns the interface transitions/animations on or off. | S |
| `Show tooltips` | check | `ShowTooltips` | ✓ (1) | Master switch for the application's own tooltips. (Mac label: "Show help tags".) | S |
| `Single-click to exit Edit View` | check | `SingleClickExit` | ✗ (0) | Chooses which left-button event on the **video preview window** triggers "Back to Library" (`thumbui/albumview`). For still images the way back is the Enter key; the option does not change that path. | S |
| `Detect duplicates while importing` | check (`autoexclude`) | `autoexclude` | ✓ (1) | Presumably the default of the import panel's "Exclude Duplicates" check box (see [`../features/import.md`](../features/import.md)). | I |
| `Clear cache files` | check | `disposepreviews` | ✗ (0) | On OK, clears two in-memory thumbnail caches once and writes `0` back. Nothing is cleared at exit. | S |
| `Delete from disk without confirmation` | check | `DoNotConfirmDeleteFromDisk` | ✗ (0) | When set, deleting from disk skips the confirmation dialog (see [`dialogs.md` §4.3](dialogs.md#43-delete--remove-confirmations)). The value is also written by the "Don't ask again" box of that dialog. | S |
| `Remove from album without confirmation` | check | `DoNotConfirmRemoveFromAlbum` | ✗ (0) | Same for removing items from an album. | S |
| `Send anonymous usage stats to Google` | check | `ReportStats` | ✗ | Not in the default registrar; the reader's default is −1, so the box is checked **only if the value is exactly 1**. The EULA dialog has a similar check box (`sendstats`). The statistics service is long gone. | S |
| `Privacy...` | link (`privacy`) | – | – | Opens a help URL taken from the template (the page itself no longer exists). | S |
| `Automatic updates:` (Windows) | pop-up | `AutoUpgradeCheck` + `AutoUpgradeAsk` | see below | Three items, mapped to two values: `Update automatically` = (check 1, ask 0), the default; `Ask before downloading updates` = (1, 1); `Don't check for updates` = (0, any). | S |
| `Language:` (Windows) | pop-up (`language`) | `ytHLocal::lang`, `ytHLocal::langchange` | −1 = not set | See [§5](#5-language-selection). Disabled (value forced to 1) on non-NT Windows. | S |
| `Save imported pictures in:` + `Browse...` | path (`importdest`) | – (stored in the shared watched-folder store; value name not identified) | unknown | Destination folder of the import panel's "Import to:" root. On OK the value goes into the shared folder store that the Folder Manager also uses. Whether `scanlist.txt` is written directly is `?`. | I |
| *(Mac only)* `When a camera is connected, launch:` + Mac file-type block | pop-up (`plugInCameraActionChoice`) | – | – | Not part of the Windows dialog. | S |

Additional facts:

* The two "do not confirm" boxes have no write-back path from Options that was proven; the confirmation dialog writes
  them (`confirm.fen` "Don't ask again", see [`dialogs.md` §4.3](dialogs.md#43-delete--remove-confirmations)).
  Conf: S for "dialog writes", `?` for "Options writes".
* `ShowTooltips`: the tooltip engine's appearance is described in [`dialogs.md` §14](dialogs.md#14-button-menu-and-control-rendering).

### 4.2 E-Mail

| Control (exact label) | Kind | Value | Def | Notes | Conf |
|---|---|---|---|---|---|
| `E-mail program:` | radio group (`mailprog`), 3 radios | `EmailPrepType` + `DoNotPromptForEmailPref` | see below | | V |
| ‣ `Let me choose each time I send pictures` | radio | `DoNotPromptForEmailPref` = 0 | **selected** | The "choose how you want to e-mail" dialog (see [`dialogs.md` §9](dialogs.md#9-e-mail-print-upload-manager-and-other-single-purpose-dialogs)) is shown before every send. | V |
| ‣ `Use my computer's default e-mail program` (`defaultmail`) | radio | `DoNotPromptForEmailPref` = 1, `EmailPrepType` = 3 | | Hand the pictures to the system mail client. A localized build showed a variant "Use: <detected program name>" (observed: "Microsoft Outlook"). | S |
| ‣ `Use my Google account` | radio | `DoNotPromptForEmailPref` = 1, `EmailPrepType` = 5 | | Use the built-in Gmail composer. The login mechanism no longer works. | S |
| `Size for multiple pictures:` | slider (`picsize`) with value text | `EmailExportSize` | **480** | 8 stops: 160, 320, 480, 640, 800, 1024, 1200, 1600 px, shown as `%s pixels` next to the slider (list resource `160\|320\|480\|640\|800\|1024\|1200\|1600`). One slider only. The default 480 is the **third** stop (not the second stop of the export dialog's list). | V (screenshot + three independent default reads) |
| `Size for single pictures:` | radio group (2) | `EmailSinglePicture` | 0 | `Same as multiple (%s pixels)` (0, default; the `%s` is live-bound to the slider) / `Original size` (1). The original size is a radio, not a slider stop. | V |
| `Send movies as:` | radio group (2) | `EmailMovie` | 0 | `First frame` (0, default) / `Full movie` (1). | S |
| `Output format:` | group (`labelgroup57`) | – | – | contains the next row | S |
| ‣ `Send inline photos and captions (Outlook only)` | check | `UseHTMLMailer` | unknown | Windows only. | S |

**Radio ↔ value mapping.**

| Radio | `DoNotPromptForEmailPref` | `EmailPrepType` |
|---|---|---|
| Let me choose each time | 0 | unchanged (default 3) |
| Use my computer's default e-mail program | 1 | 3 |
| Use my Google account | 1 | 5 |

The send gate reads both values before every send: defaults are `EmailPrepType` = 3 and `DoNotPromptForEmailPref` = 0,
so **on a fresh profile the chooser dialog appears at the first send**. The chooser's "Remember this setting, don't
display this dialog again." box writes `DoNotPromptForEmailPref` always and `EmailPrepType` only when it is ticked; the
choice is used for the running session either way. Conf: S (decoded twice by the same source).

Not in the registrar: `EmailSinglePicture`, `EmailMovie`, `UseHTMLMailer`, `EmailPrepType`, `DoNotPromptForEmailPref`,
`EmailExportSize` – their defaults come from the code that reads them. The tab title resource is `IDS_EMAIL_PREFS`
("E-mail"). Related message text: "The attached pictures are too large…" tells the user to lower the size in
Tools ▸ Options (key `IDS_EMAIL_ATTACHMENTLIMIT`, English wording unknown).

### 4.3 File Types

The tab is headed `Display JPEG files and:` – there is **no JPEG check box**; JPEG is always shown. Ten check boxes
follow, in this order:

| # | Label (exact) | Value | Def | Notes | Conf |
|---|---|---|---|---|---|
| 1 | `.BMP` | `SupportBMP` | ✓ | | S |
| 2 | `.GIF` | `SupportGIF` | ✗ | | S |
| 3 | `.PNG` | `SupportPNG` | ✗ | | S |
| 4 | `.TGA` | `SupportTGA` | ✗ | | S |
| 5 | `.TIF, .TIFF` | `SupportTIF` | ✓ | | S |
| 6 | `.WEBP` | `SupportWEBP` | ✓ | WebP is recognized by 3.9.141 (an older claim that it is not supported was refuted). | S |
| 7 | `.PSD (Photoshop)` | `SupportPSD` | ✓ | | S |
| 8 | `RAW formats` + link `(Supported Formats)` | `SupportRAW` | ✓ | The link is a help link to the list of supported RAW formats (its target is not documented). | S |
| 9 | `Movies (.AVI, .MPG, .ASF, .WMV)` | `SupportMovies` | computed: ✓ on Windows XP or later | | S |
| 10 | `Quicktime Movies (.MOV)` | `SupportQuicktime` | computed | **Disabled and unchecked** unless QuickTime is installed (registry probe of `SOFTWARE\Apple Computer, Inc.\QuickTime\` / `SOFTWARE\Apple Inc.\Apple Application Support\`); the program writes 0 in that case. | S |

Values without a control: `SupportAudio` (default 0), `SupportTXT`.

* **Effect.** At startup the values build the table of recognized extensions; the open-file dialog filter
  (`picsfilter`, `picsmovfilter`, `allfilesfilter`) and the import code read the same switches. The official help text says: tick the file types
  Picasa should *detect and display* (Tools ▸ Options ▸ File Types; on the Mac Picasa ▸ Preferences ▸ File Types).
  Conf: V [WEB] https://support.google.com/picasa/answer/15625/selecting-file-types
* **Not a plain "index this format" switch.** A real catalogue contained PNG and BMP items although `SupportPNG`
  defaults to off; the exact scope of the switches (scanner vs. viewer vs. import filter) is unresolved (see
  [`../features/library-and-folders.md`](../features/library-and-folders.md) and
  [`../overview/supported-file-types.md`](../overview/supported-file-types.md)). Conf: `?`.
* A migration write happens only if the stored database version is not 0 or 15. Conf: S.
* The official help additionally lists formats for "playback in Picasa" (.mpg, .mod, .mmv, .tod, .wmv, .asf, .avi,
  .divx, .mov, .m4v, .3gp, .3g2, .mp4, .m2t, .m2ts, .mts, .mkv) and the RAW families (Adobe .DNG; Canon .CRW/.CR2;
  Casio .RAW; Fuji .RAF; Hasselblad .3FR; Kodak .DCR/.KDC; Leica .DNG/.RAW; Minolta .MRW; Nikon .NEF/.NRW; Olympus .ORF;
  Panasonic .RAW/.RW2; Pentax .PEF; Ricoh .DNG; Samsung .DNG; Sigma .X3F; Sony .ARW/.SRF/.SR2). Conf: S[WEB].

**Measured layout** (screenshot 1280 × 1024, original Windows build; observed, not normative):

| Element | Value |
|---|---|
| Panel frame | x 358–923, y 376–648 (≈ 565 × 272 px) |
| Header text `Display JPEG files and:` | x 547–658, y 388–397 |
| Check box | 13 × 13 px, x 546–558; its label starts at x = 564 |
| Row pitch | 17 px (18 px between the PSD row and the RAW row); centre of the first row y = 406 |

### 4.4 Slideshow

| Control (exact label) | Kind | Value | Def | Notes | Conf |
|---|---|---|---|---|---|
| `Loop slideshow` | check | `LoopSlideshow` | ✗ | | S |
| `Play music tracks during slideshow` | check | `PlayMP3Tracks` | ✓ | | S |
| `Select a folder of music tracks:` + `Browse...` | folder path | `MP3SlideshowPath` | unknown | The path/browse part is enabled only while the music check box is on (`<bind>` on enabled). | S |

Behaviour of the slideshow itself: [`../features/viewer-and-slideshow.md`](../features/viewer-and-slideshow.md).

### 4.5 Printing

| Control (exact label) | Kind | Value | Def | Notes | Conf |
|---|---|---|---|---|---|
| `Available print sizes:` | **five** pop-ups `print1`..`print5`, in two columns (3 + 2) | `PrintSize0`..`PrintSize4` (value = item index 0–15) | by locale, see below | Each pop-up holds the same 16 items (table below). The five choices are the "five quick selectors" the print panel offers (that they are the panel's size buttons is inferred). | S/I |
| `Previews:` / `Use high quality previews (slower)` | check | `PrintProxyPreview` | ✓ (1) | The check box is the **inverse** of the stored value: checked = no proxy preview. | S |
| `Printer quality:` (Windows) | radio (2) | `PrinterQuality` | 2 | `Compatible (half-res)` (2, default) / `High Quality (full-res)` (3). | S |
| `Print resampler quality:` | radio (2) | `PrintResamplerQuality` | 5 | `General (Lanczos-3)` (5, default) / `Extra sharp (Lanczos-8)` (8). | S |

Pop-up items (index: label (internal size code)):
`0` Wallet (5) · `1` `3.5 x 5` (2) · `2` `4 x 6` (1) · `3` `5 x 7` (3) · `4` `8 x 10` (4) · `5` `5 x 8 cm` (6) ·
`6` `9 x 13 cm` (7) · `7` `10 x 15 cm` (8) · `8` `13 x 18 cm` (9) · `9` `15 x 20 cm` (10) · `10` `20 x 25 cm` (11) ·
`11` `CD Cover Size` (12) · `12` `Contact Sheet` (13) · `13` `Passport` (14) · `14` `3 x 4` (15) · `15` `4 x 5` (16).
The "Full Page" size (code 0) is not in the menu; the print panel has its own button for it. Conf: S.

Defaults when `PrintSize0..4` are missing depend on the Windows measurement system (`LOCALE_IMEASURE`):

| System | Defaults, pop-up 1 → 5 |
|---|---|
| Metric (value `'0'`) | `10 x 15 cm`, `13 x 18 cm`, `15 x 20 cm`, `20 x 25 cm`, `Contact Sheet` |
| otherwise (US) | `Wallet`, `3.5 x 5`, `4 x 6`, `5 x 7`, `8 x 10` |

Conf: S (one decoded conditional). An older PPY page lists different metric labels; the decoded list above is preferred.

Hidden values (no control): `DPIWarning` (default 150; the low-resolution warning threshold of the print panel),
`PrinterUseTiles` (no effect found). Print panel behaviour: [`../features/print.md`](../features/print.md).

### 4.6 Network

| Control (exact label) | Kind | Value | Def | Notes | Conf |
|---|---|---|---|---|---|
| `Proxy username:` (Windows) | text | `ProxyUser` | unknown | | S |
| `Proxy password:` (Windows) | password | `ProxyPass` | unknown | Stored in the registry (see the security note in [§2](#2-where-the-values-live)). | S |
| `Automatically detect network settings` | check (`autoProxy`) | `Conn:ProxyMethod` | unknown | Selects the proxy method; the numeric mapping is `?`. | S |
| `Network log level:` | pop-up (`loglevel`) | `LogLevel` (REG_DWORD) | **2** | 5 visible items, see below. Applied to the logger immediately on OK. | S |
| `Log:` | read-only path box (`log`) | – | – | Shows the log file `network.log` in the local application-data folder (`%LocalAppData%\Google\Picasa2\`). No Browse button. | S |

Log levels (index → meaning): 0 `Disable Logging`; 1 errors; 2 HTTP stream summary ("Minimal log information",
default); 3 request/response headers and redirects; 4 detail incl. non-image bodies and sizes (also logs face traffic);
a hidden sixth item `Log all (insecure)` (5) appears only if the hidden option `NetworkPrefs::LogInsecure` is on.
Stored values above 5 are clamped to 5. The exact English item texts for 1–4 are unknown (descriptions are paraphrased).
Conf: S.

### 4.7 Web Albums

**Tab title.** The title is `Web Albums` in a fresh profile and **`Google Photos`** when the cached flag
`Preferences\LastUserESState` is set (resource key `CGeneralPrefsPage::WebAlbumsTabEs`). The same flag decides the menu
captions "Upload to &Picasa Web Albums..." vs "Upload to Google &Photos..." (see [`menus.md`](menus.md)). Conf: S.

| Control (exact label) | Kind | Value | Def | Notes | Conf |
|---|---|---|---|---|---|
| `Default upload size:` | pop-up, 5 items | `PWADefaultSize` (`PWADefaultSizeES` for the Google Photos variant) | **1600** (ES: 2048) | Items: `Original size (slowest upload)` · `Best for web sharing (2048px)` · `Recommended: 1600 pixels (for prints, screensavers and sharing)` · `Medium: 1024 pixels (for sharing)` · `Small: 800 pixels (for blogs and webpages)`. The stored number for "Original" is unknown. | S |
| `When syncing large files, upload previews first` | check | `PWAStriped` | ✗ | | S |
| group `JPEG Quality:` – `Preserve original image quality (uses more storage)` | check | `PWAUseHiQualityJPEG` | ✗ | | S |
| group `Syncing:` – `Sync starred photos only` | check | `PWAStarred` | ✗ | | S |
| `Don't confirm every sync (use the above settings)` | check | `confirmsync::disable` | – | Suppresses the "Sync Album to Web" confirmation (see [`dialogs.md` §6.3](dialogs.md#63-web-album-and-online-service-dialogs)). Not in the registrar. | S |
| group `Name Tags:` – `Include with photo uploads` | check (`enablefruploads`) | `FREnableUploads` | ✓ | | S |
| group `Watermarks:` – `Add a watermark for all photo uploads:` + text field | check (`haswatermark`) + edit | `PWAWatermark` | unknown | Field help: "Stamp photos with your name, a web domain, or a copyright notice." | S |

Values without a control: `PWASyncOrder` (1), `PWAShareAccess` (0). The service itself was discontinued by Google in
2016 [PPY:picasa-feltolteskezelo.md]; the tab remains in the program. Behaviour: [`../features/web-albums.md`](../features/web-albums.md).

### 4.8 Name Tags

| Control (exact label) | Kind | Value | Def | Notes | Conf |
|---|---|---|---|---|---|
| `Enable face detection` | check (`enablefacedetection`) | `BgFaceDetectThread` | ✓ | Starts/stops the background face detection thread. Also gated by a Wine-detection check in the code. | S |
| `Enable suggestions:` | check (`enablefacesuggestions`) | `FRAddSuggesetions` (sic) | ✓ | Name suggestions for detected faces. | S |
| `Suggestion threshold:` | slider (`facethresh0`) | `FRSuggestionThreshold` | **85** | 10 stops, 50–95 in steps of 5; 20 em wide; the current value is shown beside it (bound). | S |
| `Cluster threshold:` | slider (`facethresh1`) | `FRSortThreshold` | **85** | same scale; controls how strictly similar faces are grouped. | S |
| `Store name tags in photo` | check (`persistfacetofile`) | `PersistFaceToFile` | unknown | Writes the tags into the image file's metadata (see [`../features/faces-and-people.md`](../features/faces-and-people.md)). | S |
| `Upload people album thumbnails to Google Contacts` | check (`uploadcontactphotos`) | – | – | Service defunct. | S |

Value without a control: `AutoInfoCheck` (1).

---

## 5. Language selection

The `Language:` pop-up (Windows) is built from an ordered table of 41 languages and a first item `System Default`
(printed as `System Default (xx-XX)`-style text, the language of the system).

| Aspect | Fact | Conf |
|---|---|---|
| Item texts | native language names from the shipped language list; Arabic, Persian and Hebrew are shown as `(BETA) %s` | S |
| Fonts | Vietnamese, Thai, Simplified/Traditional Chinese, Japanese and Korean appear only if the system can display them (holding Shift with the window in front bypasses the check) | S |
| Stored value | numeric code 0…44 in `ytHLocal::lang`; −1 = never chosen (the program then decides from the system locale) | S |
| Selection | OK → confirmation question `CGeneralPrefsPage::LangChange` (a localized sample reads: "Change the language of Picasa's interface? The change takes effect the next time the program is opened.") → writes `ytHLocal::langchange` = code | S |
| Switch-over | at exit `lang := langchange`; the next start loads that language and clears `langchange` | S |

Language codes seen (code: language): 1 English (US), 13 English (UK), 2 French, 3 Italian, 4 German, 5 Spanish,
6 Chinese (simplified), 7 Chinese (traditional), 8 Japanese, 9 Korean, 10 Dutch, 11 Portuguese (Brazil), 12 Russian,
14 Swedish, 15 Danish, 16 Norwegian, 17 Finnish, 18 Bulgarian, 19 Catalan, 20 Croatian, 21 Czech, 23 Greek, 24 Hindi,
25 Hungarian, 27 Indonesian, 28 Latvian, 29 Lithuanian, 30 Polish, 31 Romanian, 32 Serbian, 33 Slovak, 34 Slovenian,
35 Filipino, 36 Thai, 37 Turkish, 38 Ukrainian, 39 Vietnamese, 40 Portuguese (Portugal), 41 Arabic, 42 Hebrew, 43 Persian.
(0 means "system"; codes 22, 26 and 44 are not assigned in the sources.) Conf: S.

**First-start offer.** If `lang` has never been stored, the system language is one of es, fr, it, de, ja, zh, ko, ru,
pt, nl or fa, and the OS is Windows NT or later, Picasa asks once ("Picasa is now available in your system's native
language. Would you like to switch Picasa from English to this language?", title `Confirm`, buttons Yes/No on the generic
confirm dialog). Yes → `lang` = 0 (system language); No → 1 (English); the answer is applied to the current start. If the system language is English the value
is set to 0 silently; any other language sets 1 silently. The "Don't ask again" box of the generic dialog is ignored
here. Conf: S.

---

## 6. Value index

All values below `HKCU\SOFTWARE\Google\Picasa\Picasa2\Preferences`. "Reg" = declared in the default registrar.

| Value | Type | Def | Tab | Reg |
|---|---|---|---|---|
| `AutoUpgradeCheck` | bool | 1 | General | yes |
| `AutoUpgradeAsk` | bool | 0 | General | yes |
| `AutoInfoCheck` | bool | 1 | (none) | yes |
| `UITransitions` | bool | 1 | General | yes |
| `ShowTooltips` | bool | 1 | General | yes |
| `SingleClickExit` | bool | 0 | General | yes |
| `disposepreviews` | bool | 0 | General | yes |
| `DoNotConfirmDeleteFromDisk` | bool | 0 | General | yes |
| `DoNotConfirmRemoveFromAlbum` | bool | 0 | General | yes |
| `autoexclude` | bool | 1 | General | yes |
| `ReportStats` | int | −1 (unchecked) | General | no |
| `ytHLocal::lang` / `ytHLocal::langchange` | int | −1 | General | yes (lang) |
| `EmailPrepType` | int | 3 | E-Mail | no |
| `DoNotPromptForEmailPref` | bool | 0 | E-Mail | no |
| `EmailExportSize` | int | 480 | E-Mail | no |
| `EmailSinglePicture` | int | 0 | E-Mail | no |
| `EmailMovie` | int | 0 | E-Mail | no |
| `UseHTMLMailer` | bool | unknown | E-Mail | no |
| `SupportBMP`, `SupportTIF`, `SupportWEBP`, `SupportPSD`, `SupportRAW` | bool | 1 | File Types | yes |
| `SupportGIF`, `SupportPNG`, `SupportTGA`, `SupportAudio` | bool | 0 | File Types (Audio: none) | yes |
| `SupportMovies`, `SupportQuicktime` | bool | computed | File Types | yes |
| `SupportTXT` | bool | unknown | (none) | no |
| `LoopSlideshow` | bool | 0 | Slideshow | yes |
| `PlayMP3Tracks` | bool | 1 | Slideshow | yes |
| `MP3SlideshowPath` | string | unknown | Slideshow | no |
| `PrintSize0`..`PrintSize4` | int | locale | Printing | no |
| `PrintProxyPreview` | bool | 1 | Printing | yes |
| `PrinterQuality` | int | 2 | Printing | yes |
| `PrintResamplerQuality` | int | 5 | Printing | yes |
| `DPIWarning` | int | 150 | (none) | no |
| `ProxyUser`, `ProxyPass`, `Conn:ProxyMethod` | string/int | unknown | Network | no |
| `LogLevel` | DWORD | 2 | Network | no |
| `PWADefaultSize` | int | 1600 | Web Albums | yes |
| `PWADefaultSizeES` | int | 2048 | Web Albums | yes |
| `PWAStriped`, `PWAUseHiQualityJPEG`, `PWAStarred` | bool | 0 | Web Albums | yes |
| `PWASyncOrder` | bool | 1 | (none) | yes |
| `PWAShareAccess` | int | 0 | (none) | yes |
| `PWAWatermark` | string | unknown | Web Albums | no |
| `confirmsync::disable` | bool | unknown | Web Albums | no |
| `FREnableUploads` | bool | 1 | Web Albums | yes |
| `BgFaceDetectThread` | bool | 1 | Name Tags | yes |
| `FRAddSuggesetions` | bool | 1 | Name Tags | yes |
| `FRSuggestionThreshold` | int | 85 | Name Tags | yes |
| `FRSortThreshold` | int | 85 | Name Tags | yes |
| `PersistFaceToFile` | bool | unknown | Name Tags | no |

The registrar declares 39 defaults in total: 31 booleans (the 20 non-`Support*` booleans marked "yes" in the table, plus
the 11 `Support*` values `TIF`, `WEBP`, `BMP`, `PSD`, `RAW`, `GIF`, `PNG`, `TGA`, `Audio`, `Movies`, `Quicktime`) and 8
integers (`ytHLocal::lang`, `PrinterQuality`, `PrintResamplerQuality`, `PWADefaultSize`, `PWADefaultSizeES`,
`PWAShareAccess`, `FRSuggestionThreshold`, `FRSortThreshold`). Fifteen values are read by the dialog but not declared: `ReportStats`,
`PersistFaceToFile`, `confirmsync::disable`, `MP3SlideshowPath`, `PWAWatermark`, `EmailSinglePicture`, `EmailMovie`,
`UseHTMLMailer`, `EmailPrepType`, `DoNotPromptForEmailPref`, `EmailExportSize`, `ProxyUser`, `ProxyPass`,
`Conn:ProxyMethod`, `LogLevel`. Conf: S.

### 6.1 Other `Preferences` values (not set from this dialog)

| Value | Meaning / where documented | Conf |
|---|---|---|
| `DoNotAskOnEnd2Up` | "Don't ask again, always use the selected image" of the 2-up "Choose Edits" dialog ([`dialogs.md` §4.6](dialogs.md#46-editor-confirmations)); written only as 1 | S |
| `DoNotAskOnEndEditModality` | "Don't ask me again, always apply changes" of the "Confirm Edit" dialog | S |
| `DoNotAskFileSave` | "Don't ask again" of the "Save changes to disk?" prompt | S |
| `DoNotPromptForEmailPref` | see E-Mail | S |
| `rename` sub-values `RenameUseDate`, `RenameUseSize` | defaults of the two check boxes in the Rename dialog | S |
| `FileExportSize`, `FileExportCustomSize`, `FileExportQualityType`, `FileExportQuality`, `FileExportMovie`, `ExportWatermark`, `ExportWatermarkText`, `ExportAddNumbers`, `DefaultExportPath` | Export dialog memory ([`dialogs.md` §5](dialogs.md#5-export-to-folder-dialog)) | S |
| `EnableScreenCap` | default 1; 0 disables the background screenshot hot-key listener (Print Screen = whole virtual screen, Ctrl+Print Screen = foreground window, Alt+Print Screen = window under the cursor; saves a 24-bit BMP to `Picasa\Screen Captures\`, raises the "Screenshot saved" notifier) | S |
| `EnableColorManagement` | colour-management menu switch | S |
| `iPhotoSupportEnabled`, `ApplePhotosSupportEnabled` | enable the iPhoto / Apple Photos library handling in the Folder Manager | S |
| `LastUserESState` | cached "is Google Photos variant" flag; changes the Web Albums tab title | S |
| `AutoBandwidthThrottle` | the Upload Manager's bandwidth-throttle check box; written immediately, default 0 | S |
| `skipinitialscan` | skips the first-run scan question (same effect as choosing the limited scan) | S |
| `CleanExit`, `mainwinismax`, `mainwinpos` (`rect(l t r b)`), `Thumbscale`, `ThumbscalePeople`, `LastViewRoot`, `LastViewRoot2`, `LastAlbumSelected`, `RIGHTDRAWEROFFSET` | window and view state saved at exit ([`dialogs.md` §8](dialogs.md#8-closing-and-exit-dialogs)) | S |
| `HotFolders` (sub-key) | the watched folders of the Folder Manager | S |
| `DigicamPictureThreshold`, `DigicamPictureThreshold2`, `ConfirmThresholdCount`, `ShowHidden`, `usefileloadcache`, `ShowUnixPaths`, `BenchmarkDB`, `DSChangeDetect`, `RTL`, `ConfiguredSlingshot`, `p1import`/`p2import`/`p3import`, `Do unreasonably slow consistency checks` | hidden or internal switches seen in the executable's string table, without a UI; behaviour not documented | ? |

---

## 7. Source contradictions and corrections

| Topic | Disagreement | Used here |
|---|---|---|
| Number of tabs | assignment text "seven"; PPY dialog-catalogue header "9"; template has 8 `<tab>` elements | **8** |
| Metric print sizes | older PPY print page lists other labels | decoded 16-item list (§4.5) |
| WebP support | an early PPY note claimed Picasa ignores WebP | `SupportWEBP` exists, default on |
| PNG/GIF default | `SupportPNG`/`SupportGIF` default off, yet PNG items exist in real catalogues | scope of the switch is open (§4.3) |
| E-mail size list | an early estimate `640, 800, 1024, 1600, original` was replaced by the measured 8 stops | 160…1600, default 480 |
| Web Albums tab title | "Web Albums" vs "Google Photos" | runtime flag (§4.7) |

## Open questions

1. **Scope of the `Support*` switches.** Do they only control the open/import file filters and the viewer, or also
   whether the background scanner records items of that type? (`SupportPNG` default 0 vs. PNG items in a real catalogue.)
2. **Defaults and encoding of the values not in the registrar**: `UseHTMLMailer`, `PersistFaceToFile`, `PWAWatermark`,
   `MP3SlideshowPath`, `ProxyUser`/`ProxyPass` (is the password obfuscated?), `Conn:ProxyMethod`, and the stored number for
   the "Original size" upload choice.
3. **`importdest`**: the value name and the exact store (is `scanlist.txt` written?). Also whether the "do not confirm"
   check boxes of the General tab are written by Options or only by the confirmation dialogs.
4. English texts of the language-change confirmation, of log levels 1–4, and the label of the second e-mail radio on an
   English build (the localized build shows the detected program name).
5. Pixel geometry of every tab except File Types; whether the window is resizable (observed: fixed).

## Screenshots (planned)

* `options-general.png` – General tab, Windows 10/11, 100 % DPI, fresh profile, EN UI; measure label/field columns,
  group spacing and the pop-up widths.
* `options-email.png`, `options-filetypes.png`, `options-slideshow.png`, `options-printing.png`, `options-network.png`,
  `options-webalbums.png`, `options-nametags.png` – the other seven tabs, same state; for File Types also with
  QuickTime absent (check box greyed).
* `options-language-popup.png` – the open Language list (with the first item) and the confirmation question.
* `options-webalbums-google-photos.png` – tab title when the Google Photos flag is set.
* `options-printing-metric.png` – defaults on a metric-system profile.
