# Dialogs, windows and control rendering

A catalogue of the dialogs, small windows and notifications of Picasa 3 – what each one is made of, its exact English
strings, default values, validation and button order, its size where one was measured – plus the way the program draws
its own buttons, menus, input fields and drop-down lists. The Options dialog has its own page,
[`options-dialog.md`](options-dialog.md); the editor's panels are in [`editor-layout.md`](editor-layout.md). The behaviour
behind the dialogs (what *Rename* really does to files, what the Folder Manager scans, …) belongs to the feature pages,
for example [`../features/library-and-folders.md`](../features/library-and-folders.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY:picasa-fen-dialogs.md], [PPY:picasa-beviteli-mezok.md], [PPY:picasa-gomb-es-menu-rendszer.md],
         [PPY:picasa-lebego-ertesito.md], [PPY:picasa-bezaras-es-kilepes.md], [PPY:picasa-elso-inditas.md],
         [PPY:export-parbeszed.md], [PPY:picasa-mappakezelo.md], [PPY:picasa-importalas.md],
         [PPY:picasa-nyomtatas.md], [PPY:picasa-email-kuldes.md], [PPY:picasa-feltolteskezelo.md],
         [PPY:picasa-kepernyokep-rogzites.md], [PPY:picasa-exe-strings.md], [PPY:ui-audit-editor.md],
         [PPY:picasa-respack-format.md], [OBS] (measurements on 1:1 screenshots taken by the PPY authors)
```

Confidence tags: see [`../00-conventions-and-sources.md`](../00-conventions-and-sources.md) (V verified, S single source,
I inferred, ? unknown/disputed). The English strings in this page were read from the program's language resources or
from `.fen` files; where only the Hungarian text appears in the sources it is glossed in English and the row says
**HU only** – such wording is not to be quoted as the English UI text. All pixel values are px at 100 % DPI. A tag in a
column "Conf" applies to that row.

---

## 1. Overview and catalogue

Picasa builds its windows in four different ways. This is the key to reading the rest of the page.

| Kind | What it is | Looks like | Examples |
|---|---|---|---|
| **`.fen` dialog** | A small declarative XML file (`runtime/*.fen`) describing a native dialog; the engine turns it into real OS controls at run time (§2) | the platform's own look (Windows common controls) | Export, Rename, Properties, Move Database, Options |
| **Resource-pack window** | A window or panel laid out with Picasa's own layout files (`*.tre`) and drawn from `respack.yt` bitmaps | Picasa's flat grey skin | Folder Manager, first-run scan prompt, Upload Manager, Print panel, E-mail chooser, import panel |
| **Plain message box** | An OS message box or the generic `confirm.fen` | OS look | most Yes/No questions (§3, §4) |
| **HTML page** | A page shown in an embedded browser window | web look | Web Albums confirmation, geotag map panel, uninstaller pages |

### 1.1 `.fen` files (names and purpose)

`runtime/` contains the `.fen` files; no `.fen` file exists anywhere else in the program tree. The source states a total of
46 files, but its overview table names 31 files plus an 18-file group for the separate "Google Photos Backup" helper
(49 in total) – the count is unreconciled (open question 1). Conf: S.

| File | Window title (EN) or purpose | Section | Conf |
|---|---|---|---|
| `about.fen` | About Picasa | §3.3 | S |
| `addtogroup.fen` | add a contact to groups (Friends/Family/Co-workers); legacy, not used by the final contact manager | – | S |
| `album.fen` | Album properties | §6.1 | S |
| `auto_backup_prompt.fen` | Google Photos Backup (offer) | §6.3 | S |
| `autocomplete_errors.fen` | Autocomplete Errors | §6.2 | S |
| `cdchoose.fen` | choose a CD/DVD burner | §6.5 | S |
| `compacting.fen` | Compacting | §6.1 | S |
| `confirm.fen` | generic Yes/No/Cancel box (title from caller) | §3.1 | S |
| `confirmsync.fen` | Sync Album to Web | §6.3 | S |
| `contactmgr.fen` | People Manager (contact manager) | §6.2 | S |
| `customaspectratio.fen` | Add Custom Aspect Ratio | §6.1 | S |
| `eula.fen` | Please review the license terms before using Picasa | §6.5 | S |
| `export.fen` | Export to Folder | §5 | V |
| `genericlogin.fen` | Login | §6.3 | S |
| `gpuploader_*.fen` (18 files) | dialogs of the separate "Google Photos Backup" helper application, not of Picasa itself | – | S |
| `imageproperties.fen` | picture properties list (title not quoted) | §6.1 | S |
| `importweb.fen` | Import Albums from Web Albums | §6.3 | S |
| `input.fen` | generic one-line (or password) prompt | §3.2 | S |
| `move_database.fen` | Move Database | §6.1 | S |
| `moving_database.fen` | Moving Database | §6.1 | S |
| `newbackupset.fen` | new CD/DVD or disk backup set | §6.5 | S |
| `offsettime.fen` | Adjust Photo Date | §6.1 | S |
| `options.fen` | Options (eight tabs) | [`options-dialog.md`](options-dialog.md) | V |
| `orderprintsprefs.fen` | login/preferences for the photo-print ordering service | §6.3 | S |
| `poster.fen` | poster print settings | §6.4 | S |
| `quota.fen` | Low Storage | §6.3 | S |
| `refresh_contacts_progress.fen` | Refreshing Contacts | §6.2 | S |
| `rename.fen` | rename files (title from caller) | §6.1 | S |
| `reviewprint.fen` | review pictures before printing | §6.4 | S |
| `webexport.fen` | export as an HTML web page | §6.3 | S |
| `write_all_facetags.fen` | Write Face Tags | §6.2 | S |
| `youtube.fen` | upload a video to YouTube | §6.3 | S |

### 1.2 Windows that are not `.fen` files

| Window | Kind | Section | Conf |
|---|---|---|---|
| Folder Manager (`foldermgr`) | resource-pack window | §7.2 | V |
| First-run scan prompt (`initialscan`) | resource-pack window, modal | §7.1 | V |
| Close/exit confirmations | message boxes through the common wrapper | §8 | S |
| Choose Edits / Confirm Edit | message boxes with a check box | §4.6 | S |
| Import panel (`acquirepanel`) | a panel inside the library view, **not** a modal dialog | §9.5 | S |
| Print panel and Print options (`printpanel`, `printoptions`) | panel + resource-pack dialog | §9.2 | S |
| E-mail chooser (`choose_mail`) and the Gmail composer (`compose_mail`) | resource-pack windows | §9.1 | S |
| Upload Manager (`uploadmgr`) | resource-pack window | §9.3 | S |
| Floating notifier ("Picasa Notifier") | topmost mini window | §10 | V |
| Tag panel, Quick Tags configuration, Keywords | panel / resource-pack dialogs | §11 | S |
| Web Albums confirmation (`pwconfirm.html`), geotag panel scripts, uninstaller pages (34 languages) | HTML | §6.3 | S |

---

## 2. The `.fen` dialog system

**What "fen" means.** The sources do not document the abbreviation. PicasaPy guesses "form/frame engine"; a likely
reading is the German word *Fenster* ("window"), which would fit the file contents – **unconfirmed (`?`)**. What is
certain is what a `.fen` file is: Picasa's own small XML dialect (no XML declaration, no namespace, no schema) that
describes a dialog's *structure*, which the program turns into native Windows (or Cocoa) widgets at run time; the binary
contains classes such as `Fen::PathBox` and `Fen::Win32::Browse`. Conf: V.

* A `.fen` gives structure, labels and data bindings, **not positions or sizes** – widths such as `fit`, `fill`, `4em`,
  `3li` are relative. The real appearance (two columns, label right-aligned with a colon to the left of its control) is the
  engine's layout. Layouts are 2–4 levels deep. Conf: V.
* The dialog's window caption, the text of every label and the button captions are localized strings looked up by name.
* Because the controls are native, **the dialogs look like the OS and not like the rest of Picasa** (see §14).

### 2.1 Elements

| Element | Meaning | Main attributes | Conf |
|---|---|---|---|
| `window` | the dialog | `title`; `win_title` / `mac_title` (platform variants); `width`, `height` = `fit` / `fill` / `N em` / `N li` / px; `focus` (the control that starts focused, or `buttons`); `layout` | S |
| `group` | container | `layout=row` or `column`; `align`; `os=win` or `os=mac` (platform-only content) | S |
| `labelgroup` | rows of "label : control" with the labels aligned in one column | – | S |
| `buttongroup` | the button row, placed at the bottom, right-aligned | `default=accept` or `cancel` | S |
| `radiogroup`, `radio` | exclusive choice | | S |
| `tabs`, `tab` | tab control (used by Options) | | S |
| `label` | static text | | S |
| `edit` | text field | `filter=filename` or `digits`; `height=Nli` (multi-line); `scroll` | S |
| `password` | masked text field | | S |
| `check` | check box | | S |
| `button` | push button | `type=accept` (default/Enter), `cancel` (Esc) or `other`; `hidden`/`visible`; `mac_minsize` | S |
| `popup`, `item` | drop-down list | | S |
| `list`, `column` | multi-column list | `checkboxes`, `header` | S |
| `slider` | slider | `min`, `max`, `ticks` | S |
| `progress` | progress bar | | S |
| `separator`, `spacer` | divider, gap | | S |
| `image`, `appicon` | picture; the application icon | | S |
| `link` | hyperlink | | S |
| `browse` | file/folder chooser button | `prompt`; `win_filter` / `mac_filter` of the form `Description\|*.ext;*.ext` | S |
| `pathbox` | read-only path display | | S |
| `date`, `time` | date and time pickers (Windows control `SysDateTimePick32`, style `0x50810000`) | | S |
| `printpreview` | a small preview surface (print preview, thumbnails) | | S |
| `bind` | data binding between controls | `source`, `attr` = `enabled` / `title` / `value` / `visible`, `format`, `list` (pipe-separated), `transform=not` | S |
| `multi` | shows one child depending on an index (used by Export for the quality text) | | S |

* **Button types.** `accept` = default button (Enter); `cancel` = Esc; `other` = a neutral extra button. A button's
  `name` can encode an action with `::` (for example `confirmsync::disable`).
* **Dependencies** between controls (for example "slider enabled only while *Resize to* is selected") are expressed only with
  `bind` and `attr="enabled"`; the engine supports disabling this way and not by other means. Conf: S.
* Dialog-specific data that the program fills in at run time (counts, paths, the current date) is addressed by control name.

### 2.2 Non-`.fen` HTML dialogs

`pwconfirm.html` (the Web Albums confirmation) contains placeholders `%WEBALBUMDOWNLOAD%`, `%ALBUMTITLE%`,
`%IMAGECOUNT%`, `%THUMBURL%`, a `<FOREACHIMAGE>` loop and posts the action `confirm::deny`. The geotag panel
(`runtime/geotag/geopanelscript.html`, `…_v3.html`) and the web-export templates (`web/templates/*`) are HTML too. Conf: S.

---

## 3. Generic building blocks

### 3.1 `confirm.fen` – the generic question box

Layout: `window` with `width=fit` and `focus=buttons`; the application icon on the left, the question (`message` label,
24 em wide), an optional check box `remember` ("Don't ask again" – the text can be replaced by the caller), and the
button row **Yes** (`accept`) · **No** (`other`) · **Cancel** (`cancel`). Conf: S.

* The common wrapper takes (type, text, yes-label, no-label, …). **Type 1 with no labels = Yes / No** (resource names
  `il_Yes`, `il_No`); **type ≥ 2 adds Cancel** (`il_Cancel`). Callers can replace the Yes/No captions (see the delete
  dialog, §4.3). Conf: S.
* In one measured case (delete of a single image) **the keyboard focus starts on Cancel**, so pressing Enter does not delete.
  Conf: S (one observation).

### 3.2 `input.fen` – one-line prompt

A label `prompt` ("Prompt:" placeholder, replaced by the caller), an `edit value` **or** a `password` field (each 20 em wide;
the unused one is hidden at run time), buttons OK (`accept`) / Cancel; `default=accept`. Conf: S.

### 3.3 `about.fen` – About Picasa

Width 300; the application icon centred; one em of space; centred labels: `appname` "Picasa", `version` (filled at run
time), `trademarks`, `notices` (the Independent JPEG Group attribution), `copyright`; below, one small centred button
**"Third-party licenses..."** (`licenses`). Conf: S.

---

## 4. Confirmation and prompt dialogs

### 4.1 The "Don't ask again" family

Many questions carry a check box that suppresses the question next time. Each one has its own preference key (the exact
value types are in [`options-dialog.md`](options-dialog.md#2-where-the-values-live)). The check-box texts differ:

| Dialog | Check-box text (EN) | Key | Conf |
|---|---|---|---|
| Delete / Remove (§4.3) | "Don't ask again, always remove" | `DoNotConfirmDeleteFromDisk` (read to skip the dialog; write-back of the box not proven) | S |
| Save changes to disk (§4.2) | "Don't ask again" (`IDS_CLOSE_LAST_CHECK`; HU "Ne kérdezzen újra.") | `DoNotAskFileSave` | S |
| Close the last collection (§8.4) | the same text | `DoNotAskOnLastCollectionClose` (key name from PPY, unverified) | ? |
| Hidden-folders password offer | the same text | – | S |
| Revert (§4.2) | the same text | – | S |
| Choose Edits (§4.6) | "Don't ask again, always use the selected image" | `DoNotAskOnEnd2Up` (written only as 1) | S |
| Confirm Edit (§4.6) | "Don't ask me again, always apply changes." | `DoNotAskOnEndEditModality` | S |
| Folder sync (§6.3) | "Don't ask me again (always use current settings)" | – | S |
| Low-storage warning (§6.3) | "Don't warn me about this in the future." | – | S |
| E-mail chooser (§9.1) | "Remember this setting, don't display this dialog again." | `DoNotPromptForEmailPref` | S |
| Upload / import warnings | HU "A jövőben ne jelenjen meg ez a figyelmeztetés." (≈ do not show this warning in the future) – **HU only** | – | S |

No user interface resets a suppressed question; the only way back is editing the preference value. Conf: S.

### 4.2 Save to disk and Revert

* **Save changes to disk?** (`CThumbUI::FileSave::message`). HU text "Lemezre menti a módosításokat?" plus the note that the
  program makes a backup copy of the files (the originals are kept, see
  [`../features/editing-tools.md`](../features/editing-tools.md)). Suppress key `DoNotAskFileSave`. EN wording **not quoted
  in the sources**. Conf: S.
* **Revert dialog** (routine `0x0053b2e0`; 12 text pieces, HU known, EN not). Title `CThumbUI::FileRevert::title`; message
  pieces `message1` / `messageX` (one / several files), `changed1` / `changedX`, `message2`, `message1undo`, `continue`.
  Buttons: **Revert** (`revert`), **Undo Save** (`undosave`), a "revert anyway" button (`yesbutton`, HU "Visszaállítás
  ennek ellenére") and Cancel (`nobutton`). The prefix of the two button resources is misspelled `CThumUI::FileRevert::*`
  in the binary. Progress text `FileRevert::progress` ("Reverting files"); error `FileRevert::fileerr`. The three menu
  entries that lead here: *File ▸ Revert* (`AlbumPhoto::ID_FILE_REVERT`), *Undo All Edits* (`ID_PICTURE_REVERT`), *Undo
  Save*. Conf: S.
* `IDS_CONFIRMREVERT` (and a `_MULTIPLE` form), HU "Ezzel a művelettel eltávolít minden módosítást…" (≈ "This removes all
  changes…"); yes button HU "Szerkesztések eltávolítása" (≈ "Remove edits") – EN unconfirmed. Conf: S.

### 4.3 Delete / Remove confirmations

Built from the generic box (§3.1). The wording is chosen by routine `0x005fdc30` from three facts: what is deleted (kind
0 file/folder on disk, 1 album, 2 people album, 3 ignored people), whether the Recycle Bin is available ("bin"), and
single vs. multiple. Resource keys `DeleteMessage::…`. Conf: S.

| Situation | Window title | Message (EN) | Yes-button (EN) |
|---|---|---|---|
| Delete an album | Delete Album | `DeleteAlbum`: "…delete the album "%s"?" | Delete Album |
| Delete a folder (with a bin) | Delete Folder | `DeleteFolderWarnPC`: "…move the folder "%s" and its contents to the Recycle Bin?" | Delete Folder |
| Remove several images from an album | Remove Items | `RemoveMultiple`: "…remove the %d selected images from the current album?" | Remove Images |
| Remove one image from an album | Remove Items | (single form) | Remove Image |
| Remove people / one person | Remove People | (people forms) | Remove People / Remove Person |
| Ignore people / one person | Ignore People | (people forms) | Ignore People / Ignore Person |
| Delete several files (bin) | Delete Items | `DeleteMultiple`: "…send the %d selected items to the Recycle Bin?" | Delete Items |
| Delete several files (no bin) | Delete Items | `NoUndoMultiple`: "…delete %d selected files? (This cannot be undone.)" | Delete Files |
| Delete one file (bin) | Delete Items | `DeleteSingle`: "…send the selected file to the Recycle Bin?" | Delete Image |
| Delete one file (no bin) | Delete Items | `NoUndoSingle`: "…permanently delete the selected file? (This cannot be undone.)" | Delete File |

(The leading words of the messages, e.g. "Are you sure you want to", are elided in the sources, and the assignment of the six
window titles to the rows is partly inferred – the sources list the titles and the yes-buttons separately. The resource id of
the last yes-button is misspelled `DeletMessage::NoUndoSingleYesButton`.) Check-box text: **"Don't ask again, always remove"**
(`IDS_CONFIRM_REMOVE_CHECK_MESSAGE`). A pre-check of `DoNotConfirmDeleteFromDisk` = true skips the dialog and acts as "Yes".
Buttons: Yes-caption · No · Cancel as in §3.1. Conf: S.

### 4.4 Large selections and tags

`CThumbUI::keyword_warning_fmt`: "You have a fairly large number of items selected.\n\nAre you sure you want to apply this
tag to all %d items?" – raised when **more than 30** items are selected (30 → no question, 31 → question). Cancel aborts.
Conf: S.

### 4.5 Print quality

`CPrintDlg::toosmall` (HU: some pictures are too small for good-quality printing; remove them, print anyway, or undo and
change the print size) – **HU only**. "Remove low-quality pictures": if **all** rows are low quality the program asks "This will
remove all of your pictures and cancel printing. Would you like to continue?" with the buttons **Remove and Cancel** /
**Don't Remove**; with a mixed list it silently removes only the low-quality rows. See §9.2. Conf: S.

### 4.6 Editor confirmations

Three prompts concern edits; the editor layout around them is in [`editor-layout.md`](editor-layout.md).

**Choose Edits** (`CThumbUI::Confirm2up*`, 2-up mode). Message "The same image has two different edits. Which one would you
like to keep?". Buttons: **Left** / **Right** (side-by-side layout) or **Top** / **Bottom**, plus **Cancel**. Check box
"Don't ask again, always use the selected image" → `Preferences/DoNotAskOnEnd2Up` (DWORD, only ever written as 1). The
default button is the active half. Cancel returns the veto code `0xF4242` (2-up mode stays). Raised by one routine
(`0x0056aad0`) from six places: entering A B or A A, the `A` toggle, prev/next, filmstrip move, closing the program, and
`lb_preclick`. **"Back to Library" does not ask.** Decision table (modified = fingerprint differs from the fingerprint at load):

| First half | Second half | Outcome | Conf |
|---|---|---|---|
| modified | untouched | keep first, drop second | S |
| untouched | modified | keep second, drop first | S |
| untouched | untouched | drop both (reload) | S |
| modified | modified, equal | keep the active half | S |
| modified | modified, different | key `DoNotAskOnEnd2Up` set ⇒ keep the active half; otherwise show the dialog | S |

**Confirm Edit** (`IDS_ENDEDITMODALITY_*`, routine `0x005f8d80`). "Apply changes to the current image?" Buttons **Apply
Changes** / **Discard Changes** / **Cancel** (Cancel only when the fourth argument ≠ 0). Check box "Don't ask me again,
always apply changes." → `Preferences/DoNotAskOnEndEditModality` (REG_DWORD). Raised when a modal tool (Crop, Retouch,
Redeye, Text, Picnik) is open and modified and the user switches focus, changes mode, etc. Cancel = `0xF4242`. Conf: S.

**App-exit editing prompt** (`CThumbUI::ConfirmAbandonModifiedEdit`, `0x00c975fc`). "Apply changes to current image before
proceeding?" (HU "Alkalmazza a módosításokat a jelenlegi képre, mielőtt folytatná?"); buttons Apply Changes / Discard Changes /
Cancel. A variant `IDS_WARNCLOSEEDIT` ("…before quitting?") is an unused leftover. The handler (`0x005e45c0`) applies the
active tool's Apply button (`redeyeapply`, `cropapply`, `edittextapply`, `retouchapply`; for Picnik `picnikcancel`).
Conf: S.

---

## 5. Export to Folder dialog

`export.fen` (2411 bytes), window title **"Export to Folder"** (HU "Exportálás mappába", without trailing dots), `focus=name`,
`width=fit`. Opened from *File ▸ Export Picture to Folder…* (see
[`../features/export-and-sharing.md`](../features/export-and-sharing.md) for what is written). Conf: V.

### 5.1 Controls

| Row label | Control | Default / values | Notes | Conf |
|---|---|---|---|---|
| Export location: | `pathbox location` + button **Browse...** (`changeloc`) | `Picasa\Exports\` (`CExportPrefsDialog::deffolder`); the key `DefaultExportPath` stores the chosen folder | read-only path box | V |
| Name of exported folder: | `edit name` (`filter=filename`, fills the row) | name of the selected album/folder, else `export` (`exportname`) | text is selected on open | V |
| (same row) | check `addnumbers` "Add numbers to file names to preserve order" | default not stated (`ExportAddNumbers`) | numbering form `%0*d-%s`, folder export only | S |
| Image size: | radio group `sizeradio`: **Use original size** / **Resize to:** | **Resize to 800** in a clean profile (#6866; an earlier "Use original size" came from a profile with saved preferences) | the size row is enabled by `bind` on `sizeradio` | V |
| (same row) | `edit sizetext` (4 em, `filter=digits`) + label "pixels" + slider `size` (min 0, max 6, 7 ticks) | slider positions 320 · 480 · 640 · 800 · 1024 · 1200 · 1600; read default is index 3 (800) | the field accepts any digits; the slider snaps to the presets; a disabled size row keeps its value (e.g. 1100, a custom value) | V |
| Image quality: | popup `quality` (10 em): **Automatic** / **Normal** / **Maximum** / **Minimum** / **Custom** | item 0 (Automatic) is first; the stored default of `FileExportQualityType` is not stated | explanatory text to its right: see below | V |
| (same row, `multi`) | items 0–3 show an explanatory label; item 4 shows slider `qualslider` (0…20, 21 ticks) | | labels: "Preserves original image quality" · "Good balance of quality and size" · "Very large file size, preserves fine detail" · "Smallest file size, some quality loss"; for Custom the label reads "Custom (%d)" (`CExportPrefsDialog::qualcombo5`) and updates live | S |
| Export movies using: | radio `movies`: **First frame** / **Full movie (no resizing)** | First frame (0) | both radios are **disabled when the selection contains no video** (a run-time decision; the group's label stays black, only the radio group is greyed) | V |
| Watermark: | check `usewatermark` "Add watermark" + `edit watermark` | unchecked, field disabled in the measured screenshot | the field is enabled by `bind`; a small note below: "Stamp photos with your name, a web domain, or a copyright notice." | V |
| – | buttons **Export** (`accept`, name `export`) · **Cancel** | | right-aligned; **no Help button** | V |

### 5.2 Measured layout (HU build, Windows 11, 100 %, window 627 × 481 including frame)

| Item | x, y | w × h | Notes | Conf |
|---|---|---|---|---|
| title text | (11, 15) | – | close ✕ at x 597…606 | OBS |
| label column | right edge at x = 151 | – | control column starts at x = **158** (gap 7); right edge of fields ≈ 606 | OBS |
| `pathbox` | (158, 46) | 357 × 28 | | OBS |
| Browse… | (523, 49) | 82 × 21 | | OBS |
| `edit name` | (158, 79) | 448 × 26 | | OBS |
| `addnumbers` | (158, 112) | box 13 | label starts at x = 175 | OBS |
| size radios | (158, 139) and (158, 161) | box 13 | | OBS |
| `sizetext` | ≈ (157, 187) | ≈ 72 × 25 | | OBS |
| "pixels" label | (239, 194) | 45 × 14 | | OBS |
| size slider | (290, 187) | 318 × 25 | | OBS |
| `quality` popup | (157, 232) | 153 × 26 | the explanation sits at (315, 240) on the same row; the window never resizes | OBS |
| movie radios | (158, 286), (158, 307) | | | OBS |
| watermark check | (158, 335) | | field ≈ (158, 352), ≈ 448 × 26 | OBS |
| watermark note | y ≈ 390 | two lines | | OBS |
| **Export** | (429, 440) | 83 × 21 | | OBS |
| **Cancel** | (522, 440) | 82 × 21 | | OBS |

### 5.3 Quality mapping, persistence and after-effects

* **Quality popup → JPEG parameter** (handler `0x00739c3f`): Automatic = flag `+0xa40` = 1 with quality 85 (the source
  quantization tables are kept – conditional, S); Normal = 85; Maximum = 193 (`0xC1`); Minimum = 65 (`0x41`); Custom =
  slider × 5 (0, 5 … 100, default 85). Measured outputs (#4017): Maximum gives 4:4:4 sampling and an IJG quantization of
  q = 93; earlier claims of 4:2:0 / q = 100 were retracted. Conf: S.
* **Size mode `0x3E8` (1000)** means "use the custom size stored at `+0xa38`". Conf: S.
* **Persistence – only on OK; Cancel changes nothing.** Keys under `Preferences`: `DefaultExportPath`, `FileExportSize`,
  `FileExportCustomSize`, `FileExportQualityType` (0…4), `FileExportQuality` (default `0x55` = 85), `FileExportMovie`,
  `ExportWatermark`, `ExportWatermarkText`, `ExportAddNumbers`. Conf: S.
* **After Export:** the result goes to `<location>\<name>\`. If it exists the program asks (HU "A cél már létezik.
  Felülírja az új albummal?", title "Szeretné felülírni?" – **HU only**); **Yes deletes the previous album/folder first**.
  Error messages: `IDS_DESTDIRCANNOCREATE`, `CImageOutput::filewriteerr`, `scanfileerror`, `scanerror`, `removeerror`
  (HU only). Progress text `CImageOutput::exportprog`. The folder appears in the library under the category "Exported
  Pictures" (`IDS_EXPORTED_CATEGORY`). Small pictures are not enlarged; caption and keywords are carried into the output
  files; all exported files get the same timestamp. Conf: S.

---

## 6. Other `.fen` dialogs

### 6.1 File, album and database dialogs

**Rename** (`rename.fen`; title supplied by the caller; *File ▸ Rename…*, F2; also *Picture ▸ Batch Edit ▸ Rename*).

| Row | Control | Notes | Conf |
|---|---|---|---|
| "N file(s) selected for rename." | label with `bind` format | count from the selection | S |
| "Please enter a new name for these files:" | `edit newname` (25 em, `filter=filename`) | with one image the field is pre-filled with the current base name and selected (observed); with several it is empty | S |
| "Include in filename:" | check "Date" (`date`) · check "Image resolution" (`size`) | defaults from `Preferences/rename` values `RenameUseDate`, `RenameUseSize` (default off); whether a change is saved is unknown | S |
| "Example:" | `sample` (2 lines) | fixed sample values: date ` 08-01-2004 2-30-45 PM`, size ` 640x480`, `.jpg` appended | S |
| buttons | **Rename** (`accept`) · **Cancel** | | S |

Actual names: `:` and `/` in a date become `-`; the resolution is formatted `" %dx%d"`; on a name collision the program
tries `%s-%03lu` from `-001` up to `-4095`, then fails. Conf: S.

**Album properties** (`album.fen`; width `fit`):

| Row | Control | Notes | Conf |
|---|---|---|---|
| Name: | `edit name` (`filter=filename`) | | S |
| Date: | date picker + button **Automatic date** (`autodate`) | | S |
| Music: | check `usemusic` "Use music for Slideshow and Movie presentation:" + `browse music` | filter `Music files\|*.mp3;*.wma` (Mac: `*.mp3;*.m4a`); the browse control is enabled only while the check is set | S |
| Place taken (optional): | `edit location` | | S |
| Description (optional): | `edit caption`, 3 lines | | S |
| buttons | OK (`accept`) · Cancel | | S |

**Picture properties** (`imageproperties.fen`): labels "Filename:", "Location:" (`pathbox`), "Size:", "Date:"; a 20-line list
with columns **Property** / **Value** (15 em each); navigation **Prev** · "x of x files" · **Next**; one centred **OK** (type
`cancel`, `default=cancel`). Conf: S.

**Adjust Date and Time** (`offsettime.fen`). Menu *Tools ▸ Adjust Date and Time…* (`ID_TOOLS_ADJUST_TIMESTAMP`, `0x9e0e`,
handler `0x0057d7f0`); disabled with no selection; no shortcut, no context-menu entry. Conf: S.

| Item | Detail | Conf |
|---|---|---|
| Title | "Adjust Photo Date" for one item, "Adjust Photo Date - %d items" for more (`0x00cb40ac`) | S |
| Controls | thumbnail `thumb`; "Current photo date" with `currentdate` + `currenttime`; the new date with `newdate` + `newtime`; radio `adjust_type` with two modes – a relative offset or one fixed target time; OK / Cancel; `width="fit"` | S |
| Initial values | all four date/time controls start from the same timestamp of the first selected object | S |
| Mode → worker | offset mode runs the worker `0x00490580`, fixed-time mode `0x00490c10` (`AdjustTimeThread`); which radio index is which mode, and the default radio, are **unknown** (a PPY note says it starts in relative mode) | ? |
| Effect | rewrites the EXIF date of JPEGs and the index field `imagedata_date` | S |

**Move Database** (`move_database.fen`): two warning labels (restart required; do not use a network or removable drive);
"Current Database location:" (`pathbox current_location`); "New Database location:" (`pathbox new_location`, 25 em) with
**Browse...** (`changeloc`) and **Default** (`defaultloc`); buttons **Move on next restart** (`accept`) / **Cancel**;
`focus=new_location`. **Moving Database** (`moving_database.fen`): "Picasa is moving the database." and a progress bar.
**Compacting** (`compacting.fen`): the application icon, an explanation (20 em), "Compacting...", a progress bar and a single
**Cancel**. Conf: S.

**Add Custom Aspect Ratio** (`customaspectratio.fen`): "Dimensions:" (two 3 em number fields `width`, `height` separated by
`  x  `), "Name:" (13 em `title`), "Example:" (`   4 x 6   Small print`), **OK** (disabled while empty) / **Cancel**;
`width="fit"`. Conf: S.

### 6.2 People and face dialogs

Behaviour: [`../features/faces-and-people.md`](../features/faces-and-people.md).

* **People Manager** (`contactmgr.fen`; 80 lines, the second-largest file). Left column: "Search:" (`edit search`), the
  contact list (250 px wide, 17 lines, vertical scroll, no header), buttons **Delete Person** / **New Person**. Right
  column: a 32 × 32 thumbnail (`printpreview`), `count`, a label "Online Contact" (width 100) with a 16 × 16 Google+ icon;
  "Name:" (`fullname`, 250); "Email(s):" (`emails`, 3 lines); check `sync` "Sync Face Tags with Web Albums"; read-only rows
  "Album ID:", "Contact ID:", "Focus ID:", "Subject ID:", "Focus Obfuscated GAIA ID:", "Mobile Obfuscated GAIA ID:"; a `status`
  label with a **Revert** button. Bottom: separator, **Manage Online Contacts** (`online`), **Refresh Contacts**
  (`refresh_contacts`), **OK** / **Cancel**. Conf: S.
* **Write Face Tags** (`write_all_facetags.fen`, `focus=onlyselection`): a warning text and the buttons **Write Selected**
  (`onlyselection`) · **Write Faces** (`allwithfaces`) · **Write All** (`allfiles`) · **Cancel**. Conf: S.
* **Refreshing Contacts** (`refresh_contacts_progress.fen`): "Picasa is refreshing online contact information." + progress bar
  + button **Refresh in Background** (`accept`). Conf: S.
* **Autocomplete Errors** (`autocomplete_errors.fen`): a label and a 5-line list with a header and the columns **Contact** (12 em),
  **Error** (24 em), **Status** (8 em); OK. Raised when contact names pasted from the clipboard cannot be resolved. Conf: S.

### 6.3 Web album and online-service dialogs

Picasa Web Albums, the Google+ contact sync, Picnik, YouTube upload and the photo-print order service no longer exist;
these dialogs are documented for completeness (see [`../features/web-albums.md`](../features/web-albums.md)).

| Dialog | Content | Conf |
|---|---|---|
| **Login** (`genericlogin.fen`) | status line; "Email:" (`username`) with link "Create an account..."; "Password:" (`password`) with link "Forgot your password?"; check "Save Password"; text "Login secured by SSL"; buttons **Log in** (`accept`) / **Cancel** | S |
| **Sync Album to Web** (`confirmsync.fen`) | "Upload this album to Web Albums and keep it in sync?"; "Current settings:" with Size, Visibility ("Unlisted"), "Sync starred photos only"; check `dontask` "Don't ask me again (always use current settings)"; buttons **Change Settings...** (left), **Sync** (`accept`), **Cancel** | S |
| **Low Storage** (`quota.fen`, `focus=buttons`) | application icon, `message`, link `learnmore`, check `remember` "Don't warn me about this in the future."; buttons **Upgrade** (`accept`) / **OK** (`cancel`) | S |
| **Import Albums from Web Albums** (`importweb.fen`) | explanatory text; `albumcount` ("You have 100 web albums online."); radios "Import all albums" / "Import selected albums:"; a 6-line check-box list with the columns Name (15 em) and Date (15 em), enabled through `bind`; a note that only new images are downloaded; OK / Cancel | S |
| **Google Photos Backup** (`auto_backup_prompt.fen`, `width=30em`) | a 72 × 72 image, a bold title and text; buttons **Get Google Photos Backup** (`accept`, `yesbutton`) / **No Thanks** (`cancel`, `ignorebutton`) | S |
| **YouTube** (`youtube.fen`) | title, description, category and tag fields; check "Make public"; legal texts | S |
| **Web export** (`webexport.fen`) | size and movie pop-ups, a title field, the destination `pathbox` + Browse, a template list with a live `printpreview` | S |
| **Print-service preferences** (`orderprintsprefs.fen`) | login for the print-ordering service and an album name | S |
| **Web Albums confirmation** (`pwconfirm.html`) | HTML page with the album title, image count, thumbnails and an action link | S |

### 6.4 Poster and print review

* **Poster** (`poster.fen`): an enlargement pop-up (200 %…1000 %), a paper-size pop-up and a check "Overlap tiles". Conf: S.
* **Review pictures before printing** (`reviewprint.fen`, `layout=row`): left a picture list with delete buttons, right a
  `printpreview`, information text and OK / Cancel. Conf: S.

### 6.5 License, backup-set and CD dialogs

* **EULA** (`eula.fen`): title "Please review the license terms before using Picasa", `width=32em`, the license text with two links
  (Terms of Service, Privacy Policy), a check box `sendstats` (usage statistics) and the buttons **I Agree** (`accept`, name
  `ok`) / **Cancel**. Conf: S.
* **New backup set** (`newbackupset.fen`) and **CD burner choice** (`cdchoose.fen`): CD/DVD backup, see
  [`../features/backup.md`](../features/backup.md). Conf: S.

---

## 7. First-run dialog and the Folder Manager

### 7.1 First-run scan prompt (`initialscan`)

A **modal window with the main window as its parent** – not a panel of the main window. Canvas **640 × 463**. It is shown by
`0x0040e410`; its handler is `0x005b77c0`. Two text sets exist in one panel and are chosen by the discovery routine
(`0x00406c00`): `Text1` (an older installation was found) and `Text2` (clean install). The decision looks at the Lifescape
registry key `SOFTWARE\Lifescape Solutions Inc.\Picasa\Runtime\` (values `AppPath`, `#db2\`, `#db3\`, flags `p1import` /
`p2import` / `p3import`) and, on Vista and later, at a `Windows.old` migration. Conf: S.

**`Text1` – migration variant** (EN)

* Title "Picasa". Text: "There is an older version of Picasa installed.  Would you like to update your existing picture
  library, or search your computer for pictures again?" (a hidden line "Please choose from the following options:").
* Radio **"Update my existing picture library"** – note "Choose this option if you use keywords or custom albums in Picasa 1,
  and you want to preserve these in Picasa 3."
* Radio **"Search my computer for pictures again"** – note "Choose this option for a more complete search of your computer,
  which includes extended picture information.  It will preserve your existing edits and organization, but it will not
  preserve keywords.  This search may take several minutes."
* Footer: "Searching for pictures never moves or copies files to new locations. You can choose which folders are displayed by
  Picasa by using the Folder Manager tool (available from the Tools menu)". Button **Continue**.

**`Text2` – clean-install variant** (EN)

* Headline "Picasa is ready to search for pictures on your computer"; "Please choose from the following options:".
* Radio **"Only search My Documents, My Pictures, and the Desktop"** – on Windows the code overwrites the label with this text
  (`CInitialScanDialog::OnlySearchWin`); the layout file itself holds the Mac text "Only search Documents, Pictures, the Desktop,
  and iPhoto Library". Note "Choose this option if you only store your pictures in these folders."
* Radio **"Search my whole computer for pictures"** – note "Choose this option if you have pictures stored in various folders
  across your computer, especially if you have pictures stored on more than one hard drive."
* The same footer; button **Continue**.

**Geometry (canvas 640 × 463)**

| Element | Rectangle | Notes | Conf |
|---|---|---|---|
| `base` | 19 × 463 | left strip | S |
| `title` (logo) | 24 × 24 at (15, 13) | | S |
| `text1` | (48, 9)–(620, 36) | `m_displayfont24` | S |
| `text2` | (20, 63)–(620, 93) | `m_systemfont16` | S |
| `text2a` | (20, 103) | `m_displayfont14`, hidden | S |
| `radiogroup` | 600 × 203 at (20, 134) | | S |
| `radio_limited` | 30 × 30 at (35, 136) | label `text3` at (71, 138), `m_systemfont14`; note `text3a` (71, 163)–(620, 231) | S |
| `radio_complete` | 30 × 30 at (35, 236) | label `text4` at (71, 238); note `text4a` (71, 263)–(620, 337) | S |
| `connector` | 9 × 102 at (21, 150) | | S |
| `text5` | (20, 339)–(620, 408) | footer | S |
| `cancel` ("No") | 98 × 29 at (414, 423) | **hidden** – the prompt cannot be skipped | S |
| `ok` ("Continue") | 98 × 29 at (522, 423) | | S |

Radios sit on a 100 px pitch; the label starts 6 px after the radio; clicking a label fires the radio (`m_hit_childlabel`).

**Contract.** OK writes **1** (limited search) or **2** (whole computer) into the caller's slot; closing the window writes
**−1** and aborts the start (`0xF4242`). In the migration variant "Continue" without "search again" switches to the second
text set (`0xF4241`, the window stays open). Choice 1 scans My Pictures / My Documents / Desktop; choice 2 scans all FIXED
and REMOTE drives (FAT/FAT32/NTFS) – written as `+C:\` … lines to `scanlist.txt` through the same store the Folder Manager uses;
`skipinitialscan` behaves like choice 1. Another startup dialog is `IDS_DB_DELETE_WARNING` with buttons "Delete database" / "Don't
delete" (special-key start). **The first start does not open the Folder Manager.** Behaviour: see
[`../features/startup-and-shutdown.md`](../features/startup-and-shutdown.md). Conf: S.

### 7.2 Folder Manager (`foldermgr`)

Not a `.fen` file: a resource-pack window (`tre:foldermgr`); title string `foldermgr::title` "Folder Manager" (HU "Mappakezelő").
Behaviour of the options is in [`../features/library-and-folders.md`](../features/library-and-folders.md). Conf: V.

**Size.** Design canvas **550 × 450** = the starting size (screenshots: 581 × 518 base, 760 × 784 enlarged); there is **no
minimum size** (no `WM_GETMINMAXINFO` / `WM_SIZING` in any of the five window procedures). The split is exactly **50 %** at
run time (`XConstraint 1,.5,0`; the canvas shows 285 = 51.8 %). `left_side` is x 10…285 (275 × 386), `right_side` 285…545
(260 × 386). Conf: S.

| Element | Canvas rectangle | Behaviour on resize | Notes | Conf |
|---|---|---|---|---|
| `folder_list_label` "Folder List" | 218 × 14 at (18, 10) | fixed | | S |
| `foldertree` (list box) | 275 × 361 at (10, 35) | stretches both ways; bottom 60 px above window bottom | the folder tree | S |
| `instructions_text` | 232 × 73 at (302, 10) | fixed | EN: "For each folder, you can choose whether or not to have Picasa find pictures inside it.  You can also pick folders to watch for new pictures." | S |
| `status_decrect` | 231 × 172 at (303, 97) | fixed | group frame | S |
| `status_label` | 218 × 14 at (309, 103) | | "For the current folder:" | S |
| `status_group` (radios) | 217 × 97 at (310, 125); radios 24 × 24 at y 130 / 163 / 196 (pitch 33) | | **Scan Once** (`scan_once`, default; icon 18 × 14 at (340, 133); label at x 363) · **Remove from Picasa** (`remove`, icon 16 × 17) · **Scan Always** (`watch`, icon 17 × 18) | S |
| `line` | y 226 | stretches horizontally | separator | S |
| `frexclude` switch | 30 × 26 at (310, 235) | | labels "Face Detection On/Off" (`CFolderMgrDialog::hasfr` / `::nofr`; 218 × 14 at (349, 240)); icons `nofr_on` 20 × 19 / `nofr_off` 24 × 19; the label click flips the switch (`hidetarget`/`showtarget`) | S |
| `watched_label` | at (302, 284) | | "Watched Folders" | S |
| `watched_folders` (list) | 235 × 88 at (302, 309) | stretches; bottom −60 | | S |
| **OK** | 98 × 28 at (230, 410) | bottom-right (`m_offsetRB`) | | S |
| **Cancel** | 98 × 28 at (335, 410) | | spacing 105 | S |
| **Help** | 98 × 28 at (440, 410) | | opens `http://picasa.google.com/support/bin/answer.py?answer=11511&hl=<UI language>` (the article no longer exists) | S |
| `size` grip | 20 × 20 at (530, 434) | `Property winsize 1`: starts the Windows size loop from the bottom-right (bottom-left in RTL) | | S |

**Behaviour.** Changes are collected in internal lists and **applied only on OK** (the common closer `0x007c6430` runs the
applier `0x007c4df0` once); Cancel and Esc just close. Warnings (Yes/No boxes through the common wrapper, §3.1):

| Warning | Trigger | Answer | Conf |
|---|---|---|---|
| `CFolderMgrDialog::warning` (HU: watching a whole drive may slow the system; better choose sub-folders; "Are you sure?") | "Scan Always" on a drive root | **No switches the choice to "Remove from Picasa"** – it does *not* restore the previous state (an older PPY claim was wrong) | S |
| `CFolderMgrDialog::confirmfrexclude` (HU ≈ "Are you sure you want to remove all faces and name tags from the excluded folders?") | on OK, if excluded folders hold face data that would be deleted | Yes / No | S |
| `IDS_HOTFOLDER_CONFIRM` ("If you remove a watched folder, new items that you add to that folder on disk will not be automatically added to Picasa. Are you sure you want to do this?", title "Confirm Remove Watched Folder") and a "Setting Up Watched Folders" progress text | **dead strings**: version 3.9.141 never loads them (all 84 callers of the string loader were checked) | no confirmation when removing a watched folder | S |

The iPhoto / Apple Photos branch (a folder named "iPhoto Library" / "Apple Photos Library" uses a different list, gated by
`Preferences\iPhotoSupportEnabled` / `ApplePhotosSupportEnabled`) is not Windows-relevant. The detailed handling of the
watched-folders list was not read (`?`).

---

## 8. Closing and exit dialogs

### 8.1 Three levels

| Level | What closes | Dialog |
|---|---|---|
| 1 | a view (Edit view `editoneup/exit`, `oneup/exit`, `overlays/exit`) | none |
| 2 | a collage or movie tab with unsaved changes | "Confirm…" – text: the current collage contains unsaved changes; save or discard before closing the tab (drafts are saved to the "Collages" album); Cancel keeps the tab. Buttons **Save Draft** / **Discard Changes** / **Cancel** (HU "Piszkozat mentése" / "Módosítások elvetése" / "Mégse"). The collage handler is `0x0082c0a0`, the movie handler `0x006251f0` (no album note). EN strings: **HU only** in the sources |
| 3 | the program | conditional warnings (§8.2); otherwise no question |

Conf: S.

### 8.2 The four exit warnings

| | Raised when | Text | Buttons | Conf |
|---|---|---|---|---|
| (a) | uploads are in progress (`CUploadManagerThread`, `0x0067fee0`) | "Uploads are in progress. Would you like to exit now? (Uploads will resume next time you run Picasa.)" | **Exit Now** / **Keep Going** | S |
| (b) | an import is running (`IDS_WARNCLOSEACQUIRE`) | HU "A Picasa bezárása előtt importálja a képeket?" (≈ "Import the pictures before closing Picasa?") | HU "Képek importálása" / "Kilépés" – **HU only** | S |
| (c) | a modified editor tool is open | "Apply changes to current image before proceeding?" (§4.6) | Apply Changes / Discard Changes / Cancel | S |
| (d) | web operations are running (`WarnClosePlugins`) | title "Warning"; "Closing Picasa will cancel unfinished operations. Do you really want to close?" (or one plug-in-supplied message if all plug-ins agree; it never lists the operations) | HU "Bezárás ennek ellenére" / "Bezárás mellőzése" (≈ close anyway / don't close) – **HU only** | S |

A veto (`0xF4242`) returns the exit state from 3 to 2. `exit_nag` is a removed leftover with no effect.

### 8.3 Exit gate order (`0x0057c4e0`, reached by `WM_SYSCOMMAND/SC_CLOSE`; *File ▸ Exit* = command `0x9c41` posts the same)

1. If a view/mode window is open (global counter 1–10): post `SC_CLOSE` to close **it** first – so in the big view or the
   slideshow the ✕ button first leaves the view.
2. If a modal dialog is open: close it (`CloseModal` command or `WM_CLOSE`).
3. A flag at `[app+0xdc0]` ⇒ silent deferral.
4. Import / unapplied-edit warning (b), (c) via `0x005e45c0`.
5. `0x579330()` closes a preview/album view and defers.
6. Exit state := 3.
7. Plug-in warning (d), `0x005e4240`.
8. Shut down: save `mainwinismax`, `mainwinpos` (`rect(%ld %ld %ld %ld)`), `Thumbscale`, `ThumbscalePeople`, `LastAlbumSelected`,
   `LastViewRoot`, `LastViewRoot2`; write the `CleanExit` flag (set at start by `0x00403fc0`, cleared at exit by `0x00404070`).

Return codes: `0xF4240` deferred, `0xF4241` sent/not handled, `0xF4242` veto. Each press of ✕ peels off one blocker. Worker
threads are ended with `WaitForSingleObject` → `TerminateThread` → `CloseHandle`, which explains the known database corruption after
a hard exit. The main window has **no tray icon** (the symbol belongs to `PicasaPhotoViewer.exe` / `MovieThumb.exe`). Conf: S.

### 8.4 Other close-related prompts

* **Close your last collection?** (`IDS_CLOSING_LAST_COLLECTION_*`; HU title "Bezárja a legutóbbi gyűjteményt?"): "You are about to
  close your last collection. No picture will be visible in the thumbnail area. Continue?" plus a hint to double-click the
  name or its icon. Check box "Don't ask again". Conf: S.
* The shared "Don't ask again" box `IDS_CLOSE_LAST_CHECK` (HU "Ne kérdezzen újra.") is used by the FileSave prompt, the last-collection
  prompt, the hidden-folders password offer and the Revert dialog (§4.1).
* **Close controls:** main window ✕ = `globalbuttons/square_close_n/_h/_p`; tab ✕ = `tab/close_n/_p/_h` (10 × 10 glyph);
  `rightdrawerpanel/close`; `nav/close` (the floating navigator window); `toys/close`; modal `CloseModal`; tooltip
  `geo::close_tip` (HU "Ablak bezárása"); `EXIF::Close` (HU "Bezárás"); `WM_APPCOMMAND` browser-back (1) triggers
  `editpanel/picnikcancel` if Picnik is active. Conf: S.

---

## 9. E-mail, print, Upload Manager and other single-purpose dialogs

### 9.1 E-mail

Behaviour: [`../features/export-and-sharing.md`](../features/export-and-sharing.md). Helper program: `PicasaEmailScanner`.

**E-mail chooser** (`choose_mail`, a resource-pack window with 23 elements; HU title "Válasszon levelezőprogramot"):

| Element | Content | Conf |
|---|---|---|
| prompt | "Select how you want to e-mail your photos." | S |
| choice 1 (`mymail`) | big label "MAIL CLIENT", sub-text "Use my default email program." – writes `EmailPrepType` = 3 | S |
| choice 2 (`gsender`) | big label "Google Mail", sub-text "Use my Gmail or Google account." – writes `EmailPrepType` = 5 | S |
| link | "Don't have Gmail? Get a free account." → `http://mail.google.com` | S |
| check (`remember`) | "Remember this setting, don't display this dialog again." | S |
| buttons | **Help**, **Cancel**; the choice itself is presumably made by clicking one of the two big areas (inferred – no OK button is listed) | I |

Gate (`0x007420f0`): defaults `EmailPrepType` = 3 and `DoNotPromptForEmailPref` = 0, so the chooser appears at the first send in
a fresh profile. The remember handler (`0x0084f6b0`) **always** writes `DoNotPromptForEmailPref` and writes `EmailPrepType` only
when the box is ticked; the choice applies to the running session either way. Conf: S.

**Built-in Gmail composer** (`compose_mail`, 40 elements, `compose_mail.tre` 173 lines; dead since the cookie login no longer
works): header fields `to` ("To:"), `subject` ("Subject:"), `content`; an attachment strip (`piccontainer`, `preview`,
`discardimage` with tooltip "Remove selected image from attachment", `navleft`/`navright`); account `curuser`, `changeuser`
("Change User"), `logininfo`; text-direction toggles `ltr`/`rtl`; buttons **Send** and **Discard**. Messages (HU only known):
`IDS_EMAIL_ATTACHMENTLIMIT`, `_REMOVE_ATTACHMENT`, `_SENDEMPTY` (yes/no: Send / Don't send), `_DISCARD`, `_CLEARAC`,
`_SUCCESS`, `_FAILED`, `_SEND_ATTEMPT_FAILED`, `_OUTPUT_PROGRESS_MSG` (HU "Képek exportálása" ≈ exporting pictures), and five Gmail
login errors (`LOGINCOOKIES`, `LOGINERROR`, `LOGINFORBIDDEN`, `LOGININCORRECT`, `RELOGIN`). Conf: S.

### 9.2 Print panel and Print options

**Print panel** (`printpanel`; element groups): size buttons `3x5button`, `4x6button`, `5x7button`, `8x10button`, `walletbutton`,
`fullbutton`; preview (`preview`, `previewnumber`, `previewlabel_bg`, `printlayoutlabel` in `m_displayfont18_Reg`) with
`prevbutton`/`nextbutton`; copies (`numberprints`, `copieslabel`, `addprintsbutton`/`subprintsbutton`); `croptoggle` / `fittoggle`
("Crop to Fit"); printer (`printerlabel`, `printername`, `selectprinterbutton`, `psetupbutton` + `setuplabel`, `paperinfo`); actions
`pnowbutton` (throbs), `pcancelbutton`, `reviewnowbutton`; `captionoptionsbutton`; `statustext`; `phelpbutton` (stripped to an
invisible hit area); `froogle` (dead). Conf: S.

* **Printer Setup** (`psetupbutton`, tooltip "Open printer setup controls for the selected printer") opens the printer driver's own
  properties dialog (`DocumentProperties`, `0x00861750`) – not a Picasa window.
* **Quality feedback** per picture: `CPrintDlg::bestqual` / `goodqual` / `badqual` ("… (%d pixels per inch)").
* `froogle`: a confirmation (`ThumbUIPrint::FrooglePrompt`, HU: the printer name is sent to search for supplies) then opens
  `https://uploader.picasa.com/froogle.php?q=%s` (privacy-relevant; the Froogle service closed in 2013).

**Print options** (`printoptions`; `captionoptionsbutton` label HU "Szegély- és szövegopciók", tooltip "Configure borders and text for
Photos to be printed"). Buttons **Apply** / **OK** / **Cancel** (OK and Apply throb; skin `globalbuttons/ppaction_*`). English labels
are reconstructed from the Hungarian list – confirm before quoting verbatim:

| Group | Controls | Conf |
|---|---|---|
| Border | "Border Size" slider ("None" … "Maximum"); "Border Color"; "Even Width Border" (HU "Egyenletes szélességű szegély"); "Bottom only" (HU "Csak alul") | S |
| Captions | text source radios "No Text" / "Caption" / "File Name" / "Exif Data"; "Text Color"; "Font"; "Size"; "Wrap Text"; placement "Below Image" / "On Image" / "On Border" | S |
| Contact sheets | the group is disabled with the notice "These options are not available when printing contact sheets." | S |

Persistent defaults (loader `0x0085f7a0`): text 0, text placement 0, text font Arial, text size 12, text colour 0, wrap 0, border 0,
border size 10, border colour 0, border edge 0, even border 1. Further printing keys: [`options-dialog.md`](options-dialog.md).

### 9.3 Upload Manager (`uploadmgr`)

Class `CUploadManagerDialog`, engine `CUploadManager` (with a `ResampleThread`); strings from `i18n\uploadmgr.xml`; title
`uploadmgr::title` "Upload Manager" (HU "Feltöltéskezelő"). Entry points: *Tools ▸ Upload Manager...*
(`eMenuTools::ID_TOOLS_UPLOADMGR`) and the `activity/activitybutton` at the right edge of the window; both are inactive in a fresh
profile. Conf: S.

| Control | Caption (EN) | Effect | Conf |
|---|---|---|---|
| `pause` | Pause | pause the queue | S |
| `resume` | Resume | | S |
| `cleanup` | Clear Completed | removes rows in state 7 | S |
| `throttlechk` | (check box) | writes `Preferences\AutoBandwidthThrottle` **immediately**; default 0 – the only persisted control | S |
| `hide` | Hide | | S |
| `minibutton` | – | minimized view | S |
| per-row | view · cancel · retry · clear · error details (`upmgrlist-view/-cancel/-retry/-clear/-showerr`) | confirmations `uploadmgr::confirmremove` (HU "Biztosan eltávolítja ezt a feltöltést?") and `confirmabort` | S |

Format strings: "Uploading %1$d of %2$d", "%d items queued", "Approximate time remaining: %s", "Retry in %s", "Paused", "Completed"
(30 keys in the namespace, present in the HU file). The Picasa Web Albums service was discontinued in 2016.

### 9.4 Screenshot-capture tool

Not a dialog, but a user-visible feature that raises a notification (§10). A background thread (`Scrapture`) starts if `Preferences\EnableScreenCap`
≠ 0 (default 1) and polls the keyboard for **Print Screen** (or Print). Plain = the whole virtual screen; **Ctrl** = the foreground window;
**Alt** = the window under the cursor (Alt wins over Ctrl). Output: an uncompressed 24-bit BMP named `<window title or "Fullscreen capture"
(`Scrapture::defaultname`)> <locale date-time>.bmp`, collisions `%s-%03lu` from `-001`, in `Scrapture::capturepath` (default
`Picasa\Screen Captures\`, created recursively). The folder receives `P2category = Projects (internal)` in its `.picasa.ini` and the
main window is told, which shows the notification "Screenshot saved / click to view"; with no main window the file is opened with the
shell. Whether the mouse cursor is captured is unknown. Conf: S.

### 9.5 Import panel (`acquirepanel`)

A panel inside the library view (strings `CAcquireUI::*`, 51 keys; dispatcher `0x0051f070`). Behaviour: [`../features/import.md`](../features/import.md).

| Item | Text (EN) | Conf |
|---|---|---|
| Source / target | "Import from:", "Import to:", "/", "Folder title:" | S |
| Options | "Exclude Duplicates" (help "Exclude photos that are already imported into Picasa"), "Preview", "Import Tray", "After Copying:", share group "Nobody", `sync_options_button` "Options" (help "Online options") | S |
| Empty / hints | "No photos available"; rotate tooltips "Rotate the Photo clockwise / counter-clockwise"; "View the previous / next Photo"; "Add/Remove Star"; "Exclude/Include" | S |
| Buttons | **Import All** (`anowbutton`, throbs) · **Import Selected** (`import_selected`) · **Cancel** (`acancelbutton`) | S |
| Tip line (`importtiptext`) | "Enter new folder title or choose existing folder to continue" · "Click Import All or Import Selected" · "Import into separate folders for each date taken" · "Import into folder with today's date" | S |
| Source kinds | `Removeable` "Removable drive (%s)", `folderondisk` "Folder on disk", `WiaDev`, `devnone` "None" | S |
| Progress / errors | `loading1`, `copying` (positional `%2$d / %1$d` in HU), `finishing`, `cleanup`, `AcquiredFiles`, `eNoConnection`, `eAuthenticationErr`, `eFileErr`, `eAllErr` | S |

**Wipe-card warning** (delete originals after import; 12 resource keys `WipeCard*`, some misspelled such as `WipeCardSingleExlcuded`; **HU
only** in the sources): a WARNING header, "You chose to delete ALL FILES from the source media", counts of files deleted and not imported
(duplicates, excluded), a note on unrecognized files, and the final "Are you sure you want to remove ALL FILES? THIS CANNOT BE UNDONE".
A milder form: `confirmRemove::title` (HU "Eltávolítás jóváhagyása"), `confirmRemoveCopied::message` (HU "Biztosan eltávolítja az
importált fájlokat a kártyáról? A művelet nem vonható vissza."), yes buttons HU "Importált fájlok eltávolítása" / "Az összes fájl
eltávolítása", suppress text `dontwarn` (HU "A jövőben ne jelenjen meg ez a figyelmeztetés."). Conf: S.

---

## 10. Floating notifier ("Picasa Notifier")

A singleton window of class `CNotifierPopup` (creator `0x00657300`) created at start-up; each notification is a *cell*. Window name EN
"Picasa Notifier" (HU "Picasa Értesítő", `CNotifierPopup::window_name`). Conf: V.

**Cell geometry** (resource-pack module `notifier`, 11 layers; px):

| Layer | Rectangle | Notes | Conf |
|---|---|---|---|
| cell | **247 × 45** | fixed width; long text is clipped, not wrapped; two lines (event + hint) | V |
| `cellbase` | 13 × 45 | left strip | S |
| `basedecrect` | 21 × 45 at x 226…247 | right control strip | S |
| `close` | 11 × 11 at (231, 4) | top-right close glyph | S |
| `gripper` | 7 × 7 at (233, 19) | **plain drawing** – draw it, it is not a control | S |
| `collapse` | 11 × 11 at (231, 30) | loaded but **never drawn** (dead resource) | S |
| `chat` / `globe` | 20 × 21 at (9, 12) / 14 × 14 at (10, 14) | icon slots | S |
| `progressbase` / `progressfill` | 130 × 11 at (40, 10) / 125 × 6 at (42, 12) | | S |
| icons | `tab_notifier_icons/import32` (32 × 32), `import16` (16 × 16) | | S |

**Position.** From the work area (`SPI_GETWORKAREA`, so the taskbar is respected): the top edge is the work-area **bottom − 144 px**,
right-aligned; parking position left = 10000 (RTL −10001). Extended styles `WS_EX_TOPMOST | TOOLWINDOW | WINDOWEDGE`: always on top, no
taskbar button. Re-anchored when the work area changes (`0x00658200`). Conf: S.

**Behaviour.**

* Handles six messages only: `WM_LBUTTONDOWN`, `WM_SIZING`, `WM_MOVING`, `WM_SETCURSOR` (arrow only), `WM_CLOSE`, `WM_SHOWWINDOW`.
  There is no mouse-move/up handling ⇒ **no dragging**. A click hits one rectangle (the cell index is `(y − 2) / 45`); there is no separate hit
  test for the close, gripper or collapse glyphs. Conf: S.
* **Lifetime:** each cell has an absolute deadline `cell+0xb8` = now + requested lifetime in seconds (≤ 0 = none); the per-frame tick
  (`0x006575b0`, cell stride 200 bytes) removes expired cells; the clock is a high-resolution counter, not a Win32 timer. **The actual
  lifetime in seconds is unknown.** Setting the progress bar to 100 % does not remove the cell. Conf: S/?.
* **Animation:** a slide-in of 0.6 s (exponential easing, `0x0072df60`, u = 8·t) towards −1.0 cell width (−247 px), a 0.3 s slide-out;
  stacked cells shift up with the same 0.6 s easing (the vertical unit is the cell height 45). RTL differs (X taken from the other
  track). Conf: S.

**Texts.**

| Key | EN text | When | Conf |
|---|---|---|---|
| `CThumbUI::screensaved` + `clickview` | "Screenshot saved" + "click to view" | after a screen capture (§9.4); confirmed by a screenshot | V |
| `CThumbUI::DelayOpWaiting` | "Waiting..." | | S |
| `il_PopupNotifierRec::1` | "%1$d %2$s received" (picture / pictures) | new pictures detected by a directory-change notification (`FindFirstChangeNotificationW`) | S |
| `CAcquireUI::donenotifer` / `errornotifer` | HU "Az importálás elkészült" / "Hiba történt az importálás során" (**HU only**; keys misspelled "notifer") | import finished / failed | S |

The progress fill for intermediate import phases is unproven.

---

## 11. Tag panel, quick tags and keywords dialogs

**Tag panel** (library view; see [`../features/tags-captions-and-stars.md`](../features/tags-captions-and-stars.md)):

| Resource | EN text | Conf |
|---|---|---|
| `tagpanel/add_tag_label` | "Type in a tag to add:" | S |
| `addtag` tooltip | "Add tag to the currently selected items" | S |
| `quick_label` | "Quick Tags:" | S |
| `quick_config` tooltip | "Configure Quick Tags" | S |
| `TagPanel::tags` | "Tags" | S |
| `tag_info_single` / `tag_info_multiple` / `tag_info_whole_album` | "Tags in %s:" / "Tags in the current selection:" / "Tags in the current selection (whole album):" | S |
| `tip_fmt` / `remove_tip` / `emptytip` | "Add tag: %s" / "Remove this tag from the selected items" / "Click to configure quick tags" | S |
| `notify_some_errors` | "Some of the text you entered could not be added as a tag." | S |
| `notify_notext` | "Type in a tag (word or phrase) in the text box to the left of the button you just pressed.\n\nThen press the button again to add the tag to the selected items.\n\n(TIP: Press <ENTER> after you type in your tag to automatically add the tag without pressing the button)" | S |

Tag input is split at commas; the tag list is sorted by count (descending), then by name. A large-selection confirmation exists (§4.4).

**Quick Tags configuration** (title `QuickTagConfigDlg::title`; 31 elements; **ten** fields `edit_0…9` with backgrounds `base_0…9`):
instruction text "You can use Quick Tags to apply a tag with a single click. Type in tags below that you want to have one-click access to. By
default, the top two Quick Tags are used to track recently applied tags. Uncheck the checkbox below to manually set the top two tags."; check
`recent_checkbox` "Reserve top two buttons for recently used tags" (default **on**); check `autofill` "Autofill empty boxes above with commonly used
tags"; **OK** / **Cancel**. Conf: S.

**Keywords dialog** (`keywords.tre`): `keywords_label` "Tags:", `addkeywords_label` "Add Tag:", buttons "Add" (`addbutton`), "Remove" (`removebutton`),
"Done" (`closebutton`); read-only note `readonly_label` "Tags cannot be modified because one or more items are read-only." Conf: S.

---

## 12. Input fields

Picasa has **no text-field control of its own**. A text box is a native OS edit control (layer type `window:`, 37 uses) hosted inside a Picasa
layout and framed by a drawn rectangle `rect(ARGB): <name>_base` (the search frame colour is `#7F9DB9`). Optional siblings: `<name>_icon`,
`<name>_clr` (a clear ✕ that stays `m_hidden` until the field has text) and a `<name>autocomplete` list box. Conf: V.

| Field (element name) | Where | Notes | Conf |
|---|---|---|---|
| `search` | search bar | with autocomplete list | S |
| `taginput` | tag panel | | S |
| `addkeyword` / `keywordlist` | Keywords dialog | | S |
| `edit_0…9` | Quick Tags dialog | | S |
| `subfolder` | import panel | folder title | S |
| `line1` | text slide (collage/movie) | caption | S |
| `cdname`, `uploadaccount` | backup / upload | | S |
| `searchinput` | geotag search | | S |
| `inputtext` | movie | | S |
| `to`, `subject`, `content` | Gmail composer | | S |
| `title`, `description`, `comments` | upload / `buzzupload` | | S |
| `contact_edit` | upload / collaboration | | S |

**Vocabulary of the layout files** (counts of element types over the 140 `.tre` files): `superbutton` 259, `text` 235, `rect` 196, `button` 145,
`buttcon` 84, `static` 71, `decrect` 43, `window` 37, `clip` 128, `popuplist` 41, `vbutton` 25, `buttcontainer` 21 (radio group), `listbox` 13,
`butlink` 11, `colorpickerpanel` 7, `colorwheel` 3. Conf: S.

**Dialog pattern** (`foldermgr`): the root has `m_offsetB` + `m_scaleX`; groups are framed with `decrect(softbevel|flatbevel)`; separators are `line`;
OK/Cancel/Help are `m_offsetRB`; the resize corner `size` carries `Property winsize 1`.

**Radio buttons and check boxes.** A radio group is a `buttcontainer` of `buttcon` items drawn with `globalbuttons/rb2_n|p|h`; the default
item carries `Property setpressed 1`. A check box is the `buttcon_checkbox` template. The caption is a clickable child (`m_hit_childlabel`), so
clicking the text toggles the control. Drop-down items carry `Property itempadding <left> <top> <right> <bottom>` (§13).

**Behaviours not established:** undo in a native edit (whether `WM_UNDO` is routed), a maximum text length (none found in `0x009869a0` /
`0x0067f2a0`), and trimming of white space (leading is checked; trailing unproven). Tab order and validation messages are `.fen`/OS-driven for
`.fen` dialogs (the `filter` attributes `filename` and `digits` are the only validation the format offers – inferred from the element
list) and are not documented for the resource-pack windows (`?`).

---

## 13. Dropdown lists and tooltips

**Drop-down list** (`popuplist`; classes `CPopupList`, `ytPopupListNode`, `ytTextPopupListItem`): owner-drawn, used inside Picasa panels
(the *menu bar* and context menus are native, §14). About 41–43 `popuplist` layers exist (the sources give both counts); the control
height is **21 px** in 30 of 43 (others 19, 22, 23). Conf: S.

* **Item padding** `itempadding` is ordered left/top/right/bottom (confirmed in the binary). The most common value is `2 2 22 2` (15 uses), then
  `1 1 21 1` (4), `2 2 10 2` (4, font lists), `0 0 20 0` (4), `2 2 5 2` (3, size lists) and `2 3 23 4` (1, collage page format); ten distinct values
  over 36 active rows.
* **`maxrows`** (visible rows before scrolling): template list 17, `crop_aspect_menu` 16, `fontfamily` 9, `sizelist` and `printoptions/*` 7;
  `collagepanel/format_menu` and `thumbui/addtobuttcon` 0 = unlimited. Four width-sizing modes exist (details not read).
* **Panel art** (`listdecrect`, a 17 × 17 stretchable piece): rows 0–1 `#E8E8E8`, row 2 `#D6D6D6` soft shadow, row 3 `#BABABA` 1 px frame, rows 4–12
  `#E8E8E8` fill, rows 13–14 `#F8F8F8 → #F0F0F0` bottom highlight. Scrollbar art `scrollart/base_win` 15 × 25 (gradient `#B6B6B6 → #EDEDED`, right edge
  `#C8C8C8`), `nextalbum_*_win` 16 × 24; the Mac variants are separate.
* **Selected row colour `#7D8397`** (`0xFF7D8397`), confirmed in four places: popup list items, the "add to" list (`CAddToList`), the upload album
  list, and the web album panel. An unselected `CAddToList` row is `#FDFDFD`. The highlight uses `Property round 2` with ±4 px horizontal and +1 px
  bottom padding. Upload-list style values: 23 / 15 / 5 / 2, `#6D6D6D`, `#7D8397`, 14, `#000000`, 2, −2 (their meaning is not established, `?`).

**Tooltip** (`ytToolTip`; not a native tooltip and not a resource-pack image; `tooltips.tre` holds only `Tooltip <control>` + text pairs). Base font
Arial 12; fill `#F4F1E5`, border `#B7B5AC` (1 px), square corners, black text; a drop shadow on the **right and bottom edges only** (≈ 4–5 px), whose
source is not identified (a `CS_DROPSHADOW` link is unproven). Measured on one screenshot over a `#E8E8E8` background. Conf: S. See also
[`design-tokens.md`](design-tokens.md).

---

## 14. Button, menu and control rendering

### 14.1 What is native and what is drawn by Picasa

| Thing | Technique | Conf |
|---|---|---|
| Menu bar and right-click menus | **native Windows menus** (`CreatePopupMenu` at 36 call sites, `TrackPopupMenu`, `AppendMenuW`; no `LoadMenuW`; items are not owner-drawn; `GetMenuInfo` reads `MIM_MENUDATA` only) | V |
| In-panel drop-down lists | **owner-drawn** by Picasa (§13) | V |
| File chooser and message boxes | OS common controls (the manifest requests Common-Controls v6) | S |
| Everything else Picasa-styled (buttons, tabs, sliders, check boxes, radios, scrollbars) | bitmaps from `respack.yt`; no `uxtheme.dll`, zero `OpenThemeData` calls ⇒ the appearance is **identical on XP, Windows 11 and Wine** | V |
| Double-click speed | the system threshold (`GetDoubleClickTime` is not imported) | S |

### 14.2 The standard button

* `b1_decrect` is a **27 × 27 nine-slice**; the horizontal caps are exactly 8 px with a one-column repeat. Fixed-size variants: `b32`, `b48` (49 × 28),
  `b72`, `b88` (88 × 28), `b98`, `b132`, `b150`; heights 17 / 21 / 27 / 28 by family. Mini and special families: `b2_decrect` 19 × 17, `b3_decrect` 15 × 21
  (list header, quick tag), `ob1_decrect` 11 × 11 (outline), `checkbox2` 15 × 15 (the editor's own check boxes are 14 × 14), segments 23 × 23 / 19 × 23 /
  23 × 23, `thin_*_segment` 23 × 19, `b1_left/right_decrect` 23 × 27. Conf: S.
* **Normal:** frame 1 px `#BBBBBB`; outer spacing `#DEDEDE` / `#E0E0E0`; outer highlight `#F8F8F8` / `#F4F4F4`; corner radius ≈ 2.5 px (anti-aliased);
  fill a vertical neutral-grey gradient `#F9F9F9` (row 2) → `#F1F1F1` (6) → `#EAEAEA` (12) → `#DDDDDD` (18) → `#D0D0D0` (24).
* **Hover (`_h`):** only the top 2 inner rows and left 2 inner columns darken (row 2 `#D6D6D6`, row 3 `#EBEBEB`; column 2 `#C9C9C9`, column 3 `#E3E3E3`).
* **Pressed (`_p`):** a warm fill (row 2 `#A4A19D`, 3 `#B5B1AE`, 4 `#CBC6C2`, 6 `#E5E1DC`, 8 `#E9E4DF`, 16 `#E0DAD6`, 24 `#CBC6C2`).
* **Toggled (`_t`):** the normal fill with a gold frame `#C39B62` (inner `#DFCAAC` top, `#D9C09C` left, `#BF9860` bottom/right). Variants with `_t`: `b1_decrect`,
  `b48`, `b88`, `b98`, `b132`, `b88ck/b98ck/b88cn/b98cn`, `wl`, `cb`.
* **Disabled:** there is **no `_d` image**; a disabled node is drawn with alpha ÷ 4 (25 %) applied to every child (`0x009e2a60`, `Property disable 1`); alpha
  inherits multiplicatively with +128 rounding. The green primary button is not exempt. Conf: V.
* **Green button:** one image for all three states (`b1_decrect_green_n`), white text. Conf: S.

### 14.3 Styles and throbbing buttons

28 button *styles* exist; the style ↔ element binding lives in `respack.yt` (`layer:<panel>/superbutton(<style>, <arg>): <name>`), not in the `.tre` files.
The most used: `button_text_center` (76 buttons), `listheader_button` (51, no label), `button_notext` (32), `button_text_LC` (21), `buttcon_checkbox` (16),
`buttonmini_text_center` (13), `quicktag_button` (11), `drawer_tab` (9), `button_text_center_throb` (7), `button_tab` (7), `buttcon_plain` (6),
`button_text_LC_throb` (6), `buttcon_MS/LS/RS_text_RC`, `button_text_center_green` (2), `outline_button_text`, `button_icon_left`, `toggle_icon_left`,
`button_header_option`. Conf: S.

**"Throb" buttons** – primary action buttons whose toggled (`_t`) frame alternates with the normal one (a blinking highlight). Exactly **13**:
`acquirepanel/anowbutton` (Import All), `printpanel/pnowbutton`, `publish/backup_go`, `publish/replicate_go`, `publish/presentcd_go`,
`publish/webpublish_go` (style `button_text_LC_throb`), `collab/ok`, `collagepanel/sharebutton`, `compose_share/send`, `makemoviepanel/render`,
`printoptions/ok`, `thumbui/single_action_return`, `upload/ok` (style `button_text_center_throb`). A button throbs if and only if its style provides a 4th
(`_t`) image; the command `eThrobOff` stops it; there is no run-time condition. Conf: S.

### 14.4 Typography and text colours

| Macro | Definition | Conf |
|---|---|---|
| fonts (`fontmacros_win.tre`) | Praxis Semi Bold/Heavy (52 macros, the base face), Praxis LT Regular (4: 16 / 18 px, weight 400), Georgia (4), Arial Bold (1: 24 px) | S |
| `m_buttonfontC` | size 12, weight 400, tracking −1, leading 10, centred, `textwrap 1`, insets 5/5, vertically centred | S |
| text margins | `m_buttonfontL` 3/3; `LC` 8/32; `RC` 28/6; `RCsegment` 22/6; `RCmenu` 28/19; `Lmenu` 10/19; `m_tabfontC` 4/4 with `YConstraint .5,.5,2` | S |
| system fonts | `m_systemfont11` (11 / 400), `m_systemfont14` (14 / 700, leading 15), `m_systemfont16` (16 / 700), `m_systemfont17` | S |
| icon placers | `m_buttonicon` right −11; `m_buttoniconleft` left 9; `m_buttonicon_menu` right −10, +1 down | S |
| label colour | `#000000` at 80 % (`CC`), not solid black; state colour macros as in [`editor-layout.md` §10](editor-layout.md#10-reusable-components) | S |

### 14.5 Tabs

A separate cool-grey family, fixed **185 × 25**: normal `#CAD1D5 → #9CA3A7`; hover `#E1E4E6 → #C2C6C8`; pressed/active `#F7F7F7`; font
`m_displayfont14` with the text 2 px low; close glyph 10 × 10; `drawertab/{n,h,p}` are 56 × 25. Conf: S.

---

---

## 15. Source contradictions and corrections

| Topic | Conflict in the sources | Used here |
|---|---|---|
| Number of `.fen` files | "46" vs. 31 named files + an 18-file group | stated as unreconciled (§1.1) |
| Export default size | "Use original size" (profile with saved preferences) vs. "Resize to 800" (clean profile, #6866) | Resize to 800 |
| Export "Maximum" quality | 4:2:0 / q = 100 (retracted) vs. 4:4:4 / IJG q = 93 (#4017) | the measured values |
| Folder Manager, "No" on the drive warning | "restores the previous state" vs. disassembly: switches to "Remove from Picasa" | the disassembly |
| Watched-folder confirmation | documented as existing vs. dead strings in 3.9.141 | dead |
| Folder Manager split | 285 px on the canvas (51.8 %) vs. exactly 50 % at run time | 50 % |
| First-run radio text | layout file shows the Mac wording; the Windows code replaces it | Windows wording |
| Options tabs | eight tabs in the dialog; a PPY header says nine (see [`options-dialog.md`](options-dialog.md#7-source-contradictions-and-corrections)) | eight |
| `popuplist` count | 41 vs. 43 layers | "about 41–43" |
| Checkbox size | 14 × 14 in the editor vs. 15 × 15 `checkbox2` | both are real (different components) |

## Open questions

1. **File count.** The source says 46 `.fen` files, but its table names 31 files plus an 18-file `gpuploader_*` group; the real count in `runtime/` is unreconciled.
2. **Meaning of "fen".** The abbreviation is not documented; "Fenster" is only a guess.
3. **English texts known only in Hungarian**: the Save-to-disk prompt, the Revert dialog, the collage/movie close prompt, the import-running exit warning, the
   web-plug-in exit warning buttons, the wipe-card warnings, the Export overwrite prompt and the Folder Manager's two live warnings. Needed: an English UI capture.
4. **Adjust Date and Time:** which radio index is the relative offset, the radio default, modality and real window size.
5. **Notifier lifetime** in seconds and whether the progress bar is driven during intermediate import phases.
6. **Edit-control behaviour** (undo, maximum length, trailing-space trimming) and **tab order / validation** in the resource-pack windows.
7. Whether a check box that suppresses a question (Delete, Revert, last collection) writes its key at all – only the read path is proven for some.
8. Real sizes of most `.fen` dialogs (only Export was measured).

## Screenshots (planned)

* `dialog-export-en.png` – Export to Folder in an English UI at 100 % DPI, with a video in the selection (movie radios enabled) and without.
* `dialog-rename.png`, `dialog-album-properties.png`, `dialog-picture-properties.png`, `dialog-adjust-photo-date.png` (one and several items), `dialog-move-database.png`.
* `dialog-folder-manager.png` at the starting size and enlarged; `dialog-first-run-clean.png`, `dialog-first-run-migration.png`.
* `dialog-delete-confirm-*.png` – each of the ten delete/remove wordings; `dialog-confirm-edit.png`, `dialog-choose-edits.png`.
* `dialog-exit-*.png` – the four exit warnings and the collage-close prompt.
* `notifier-screenshot-saved.png`, `notifier-import-done.png` (stacked cells).
* `dialog-quick-tags.png`, `dialog-email-chooser.png`, `dialog-print-options.png`, `dialog-upload-manager.png`.
* `controls-button-states.png` – the standard button in normal / hover / pressed / toggled / disabled; `controls-dropdown.png`; `tooltip.png`.
