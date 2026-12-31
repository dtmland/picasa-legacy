# Printing

How Picasa 3 prints: the embedded Print panel, the 17 print sizes, the quality
indicator, the "Border and text options" dialog, hidden printer-quality
preferences, the page layout rules, the contact sheet, the Poster command and
the discontinued *Order Prints* service.

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY], [WEB], [OVW]
```

Evidence: [`PPY:picasa-nyomtatas.md`] (binary analysis of the print panel),
[`PPY:picasa-menu-parancsok-viselkedes.md`] (Poster, section 35),
[`PPY:picasa-menu-parancsok.csv`] (command ids). Confidence tags:
[`../00-conventions-and-sources.md`](../00-conventions-and-sources.md). The
panel geometry is in [`../gui/`](../gui/); other output paths are in
[`export-and-sharing.md`](export-and-sharing.md) and
[`collage.md`](collage.md).

## 1. Entry points

| Command | Menu string / id | Shortcut | Notes | Conf |
|---|---|---|---|---|
| Print | `File > &Print...` (`ID_FILE_PRINT`, cmd `0xe107`; builder `0x00743700`) | Ctrl+P | opens the embedded panel (`printpanel.tre`, 61 elements); it is **not** a modal dialog | S |
| Print Contact Sheet | `&Print Contact Sheet...` (`ID_FILE_PRINTCONTACTSHEET`, `0x9cd0`) on the Folder/Album menu | Ctrl+Shift+P | see section 7 | S |
| Order Prints | `File > Order Prin&ts...` (`ID_FILE_EPROCESS`, `0x9c98`; resource key `orderprintsprefs`) and the tray button `outputlayout/orderbutton` | none | see section 9 | S |
| Make a Poster | `Create > Make a &Poster...` (`ID_POSTER`, `0x9d30`) | none | see section 8 | S |
| Contact Sheet collage | `Create > Picture Collage...` > Contact Sheet | - | creates an image, see [`collage.md`](collage.md) | S |

`Ctrl+T` is *not* Order Prints in the original: it opens the Tags panel
(`ID_CAPTAG`, `0x9d2c`); an earlier shortcut table that said otherwise is wrong
[S]. Shortcut map: [`../gui/keyboard-shortcuts.md`](../gui/keyboard-shortcuts.md).

## 2. Print sizes

`ytPrintSizes` defines **17** sizes (enum ids in this order):

| Id | Label | Physical size (long x short) | Conf |
|---|---|---|---|
| `e3x4` | 3 x 4 | 4.0 x 3.0 in | S |
| `e3x5` | 3.5 x 5 | 5.0 x 3.5 in | S |
| `e4x5` | 4 x 5 | 5.0 x 4.0 in | S |
| `e4x6` | 4 x 6 | 6.0 x 4.0 in | S |
| `e5x7` | 5 x 7 | 7.0 x 5.0 in | S |
| `e8x10` | 8 x 10 | 10.0 x 8.0 in | S |
| `e5x8cm` | 5 x 8 cm | cm value x 0.3937 in | S |
| `e9x13cm` | 9 x 13 cm | cm x 0.3937 | S |
| `e10x15cm` | 10 x 15 cm | cm x 0.3937 | S |
| `e13x18cm` | 13 x 18 cm | cm x 0.3937 | S |
| `e15x20cm` | 15 x 20 cm | cm x 0.3937 | S |
| `e20x25cm` | 20 x 25 cm | cm x 0.3937 | S |
| `eWallet` | Wallet | 3.5 x 2.5 in | S |
| `eCDSize` | CD Cover Size | **unknown** | ? |
| `ePassport` | Passport | 2.0 x 2.0 in | S |
| `eContact` | Contact Sheet | computed (grid) | S |
| `eFullPage` (id 0) | FullPage | computed from the printable area | S |

Source: [PPY:picasa-nyomtatas.md] (size lookup `FUN_00776e20`, listing at
`0x00743700`; the inch table is measured from the jump table). The English
label of `eFullPage` is the single word "FullPage" (untranslated in the
Hungarian resource too).

### 2.1 Quick-size buttons and the Options > Printing tab

* The panel has the quick-size buttons `3x5button`, `4x6button`, `5x7button`,
  `8x10button`, `walletbutton`, `fullbutton` and `photoindexbutton`; five
  configurable slots are stored as
  `Preferences\PrintSize0` .. `PrintSize4`; the last choice is
  `PrintLastSize`.
* **Defaults depend on the Windows measurement system** (`LOCALE_IMEASURE`):

| Measurement system | Five slots |
|---|---|
| metric | 10x15 cm, 13x18 cm, 15x20 cm, 20x25 cm, Contact Sheet |
| non-metric | Wallet, 3.5x5, 4x6, 5x7, 8x10 |

* `Tools > Options > Printing`: "Available print sizes:" has five popups
  (`print1`..`print5`, arranged 3 + 2), each listing the sizes, so the user
  chooses which five appear as buttons. Google's help says the same: "Under
  'Available Print Sizes', choose your print size layouts" [V, WEB:
  <https://support.google.com/picasa/answer/66969>].
* On a fresh install the panel opens with Full Page, **Crop to Fit** and 1
  copy [S].

## 3. The Print panel

Elements (original names in code font):

| Element | Behaviour | Conf |
|---|---|---|
| Preview | shows the current **page**; indicator `%d of %d` = current page / page count (`ThumbUIPrint::PrintCount`) with `prevbutton` / `nextbutton`; the index is clamped to the page count | S |
| `numberprints` | copies per picture, default 1 | S |
| `croptoggle` | "Crop to fit" / "Fit" toggle; Crop is the default | S |
| Printer area | `printername` (selected printer), "Select printer", `psetupbutton` "Printer Setup" (Windows `DocumentProperties`), `paperinfo` | S |
| `captionoptionsbutton` | "Border and text options" -> section 5 | S |
| Quality indicator and `statustext` | see section 4 | S |
| Buttons | **Print Now**, **Review Now** (when low-quality pictures exist), **Cancel** | S |
| Normal / Optimized switch | sets `PrinterQuality` to 1 for Optimized (section 6) | S |
| `froogle` | "Search for printer supplies on Froogle" -> `https://uploader.picasa.com/froogle.php?q=%s`; Froogle was shut down in 2013, so the link is dead | S/I |
| `phelpbutton` | help button exists but has no icon or label | S |

Copies are expanded as *images x copies* and laid out in the order A, A, B, B
(outer loop images, inner loop copies).

## 4. Quality indicator

Print quality is assessed per picture as pixels per inch of the chosen print
size. Preferences: `DPIWarning` = **150**, `DPISevere` = **100**.

| Band | Rule | Label | Conf |
|---|---|---|---|
| Best | dpi >= 150 | "Best Quality" | S |
| Good | 100 <= dpi < 150 | "Good Quality" | S |
| Low | dpi < 100 | "Low Quality" | S |

The comparison is inclusive at the lower edge (an earlier statement was
corrected). The panel's decision to offer *Review Now* is **count based**, not
DPI based: it counts "small" pictures against `DPIWarning`. Status strings:
"You are ready to print." / "Please review before printing.\n%1$d small
picture(s) found." / "Smallest picture: %d pixels/inch." The Review list is
ordered Low -> Good -> Best. **Remove all low-quality**: if *every* picture is
low quality, the confirmation reads "This will remove all of your pictures and
cancel printing. Would you like to continue?" with buttons Remove and Cancel /
Don't Remove [S].

## 5. "Border and text options" dialog (`printoptions`)

| Group | Control | Default | Conf |
|---|---|---|---|
| Border | checkbox `border` | off | S |
| | `bordersize` slider None..Max | 10 | S |
| | `bordercolor` | 0 | S |
| | "Even width border" (`evenborder`) | on | S |
| | `borderedge` "bottom only" | off | S |
| Text | caption source (`text`): None / Caption / File name / EXIF info | 0 (None) | S |
| | placement (`textplacement`): Below the image / On the image / On the border | 0 | S |
| | `textcolor` | 0 | S |
| | `textfont` | Arial | S |
| | `textsize` | 12 | S |
| | "Wrap text" (`wrap`) | off | S |
| Buttons | Apply / OK / Cancel | | S |

Contact sheets cannot use these settings: "These settings can't be used when
printing contact sheets." Layout of the dialog: [`../gui/dialogs.md`](../gui/dialogs.md).
Third-party tutorials describe the same dialog under the name "Border and Text
Options" [S, WEB: <https://picasageeks.com/tag/printing-with-picasa/>].

## 6. Printer-quality and resampling preferences

| Key | Default | Meaning | Conf |
|---|---|---|---|
| `PrinterQuality` | 2 | Options > Printing "Printer quality:" radio `Compatible (half-res)` = 2, `High Quality (full-res)` = 3; the panel's *Optimized* mode = 1; a special value 1001 exists | S |
| `PrinterUseTiles` | 0 | **does not** switch to tiled sending (disproved) | S |
| `PrintResamplerQuality` | 5 | radios "General (Lanczos-3)" = 5, "Extra sharp (Lanczos-8)" = 8 | S |
| `PrintProxyPreview` | 1 | "Previews: Use high quality previews (slower)" is the inverse of this key | S |
| `PrinterData` | | stored printer settings | S |
| `DPIWarning`, `DPISevere` | 150, 100 | quality bands | S |

All under `HKCU\SOFTWARE\Google\Picasa\Picasa2\Preferences\`. Printing uses GDI
(`StartDocA`, `StartPage`, `EndPage`, `EndDoc`) on a worker thread
(`CPrintJobThread`) [S].

## 7. Layout engine and contact sheet

* The grid layout function (`0x00778640`, one of eleven `ytPrinterHelper::Layout*`
  classes) places cells row-major. Cells = images x copies. Gaps between cells
  are distributed evenly; if a gap would be < 0.2 the cells shrink to **0.975**
  of their size. When the next row does not fit, a **new page** starts and the
  image/copy counters continue (the overflowing cell becomes the first cell of
  the next page). Each page gets its own gap computation, so a part-filled last
  page spreads its cells evenly [S].
* **Orientation:** both orientations are tried and the one that needs *fewer
  pages* wins; a tie keeps the original (w, h). If no layout fits a cell at all,
  layout 0 is tried [S].
* **Passport:** 2.0 x 2.0 in; the number of passport photos per sheet is decided
  by the copy count, which starts at **1** [S]. `Tools > Experimental > Passport
  photo...` prepares a print job at this size from a square crop around the one
  detected face (details in [`export-and-sharing.md`](export-and-sharing.md),
  section 10.1).
* **Contact sheet** has three entry points - the print size, the menu command
  and the collage type. The confirmation text `IDS_CONFIRM_CONTACTSHEET` reads
  "This will create a contact sheet of all the images in the album as a new
  image. Do you want to continue?"; a separate code path writes `ginormous.jpg`
  ("Making The Ginormous Contact Sheet!") but its resource namespace is marked
  `UNUSED!`, so it is dead. Which of the two menu paths the command `0x9c94`
  reaches is `?` [S].
* A third-party review (2011) describes the folder-menu *Print Contact Sheet*
  as going straight to the printer at **7 across x 6 down** per page with
  automatic page breaks, with captions from "Border and text options", while the
  collage Contact Sheet creates one JPEG [S, WEB:
  <https://picasageeks.com/tag/printing-with-picasa/>]. The 7 x 6 figure is not
  in the binary analysis (`?`).

## 8. Poster

`Create > Make a Poster...` (`ID_POSTER`, `0x9d30`, handler `0x00530c10`,
dialog `runtime/poster.fen`; a separate button "Make Poster" also exists for the
tray) splits the picture across an N x N grid of sheets [S].

| Setting | Values | Conf |
|---|---|---|
| Zoom | 200 % .. 1000 % (N = 2..10, N x N tiles) | S |
| Paper | locale dependent: metric `10x15` and `20x25`; US `4x6` and `8.5x11` (last choice kept in the `paper` preference) | S |
| "Overlap tiles" | checkbox, default off | S |
| Output | in the source folder, one JPEG per tile named `<column>-<row>-<basename>.jpg`, JPEG quality 90 | S |

The overlap geometry, DPI and cropping rules are `unknown`.

## 9. Order Prints (discontinued)

* The command and the tray button open a list of online print providers; a
  teaching page states: select pictures so they are in the Picture Tray, click
  **Order Prints** and a list of providers appears [S, WEB:
  <https://etc.usf.edu/techease/win/images/how-do-i-order-prints-using-picasa/>].
* The service flow (provider list, upload size, cart) is not documented in the
  analysed binary; the partner services were discontinued. Google Photos later
  offered no print ordering in the same form [WEB:
  <https://www.wikihow.tech/Order-Prints-of-Your-Google-Photos>].
* Print-related online helpers: the Froogle link (dead, see section 3).

## 10. Contradictions found

| Topic | Disagreement | Resolution |
|---|---|---|
| Print dialog labels | an earlier note said the 21 dialog labels are English-only | refuted in a later analysis |
| Metric quick-size row | an earlier default row for metric systems | corrected to 10x15, 13x18, 15x20, 20x25 cm, Contact Sheet |
| DPI bands | strict vs inclusive comparison | inclusive |
| `IDS_CONFIRM_CONTACTSHEET` | "creates a new image" vs third-party "goes straight to the printer" | probably two paths (`?`) |
| Order Prints shortcut | "Ctrl+T" in a shortcut table | Ctrl+T is the Tags panel |

## Open questions

1. Physical size of "CD Cover Size" and how the 16-item list on the Options tab
   relates to the 17 print sizes.
2. Whether videos and missing files are filtered from a print job.
3. Poster overlap geometry, DPI and crop rules.
4. The Order Prints provider flow and file-size rules.
5. Which code path the Print Contact Sheet command really uses and its grid.

## Screenshots (planned)

* `gui/screenshots/print-panel-fullpage.png` - Print panel, Full Page + Crop to Fit.
* `gui/screenshots/print-panel-quality-low.png` - "Please review before printing."
* `gui/screenshots/print-options-dialog.png` - Border and text options.
* `gui/screenshots/options-printing-tab.png` - five print-size popups.
* `gui/screenshots/poster-dialog.png`.
* `gui/screenshots/print-contact-sheet.png` - a printed sheet at 100 %.
