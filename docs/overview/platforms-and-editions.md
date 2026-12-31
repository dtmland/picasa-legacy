# Platforms and editions

Which operating systems Picasa ran on, how the Mac and Linux editions relate
to the Windows build, where each edition keeps its data, which languages
shipped, and how the program is installed, started and upgraded. The Windows
build **3.9.141.259** is the reference throughout.

```text
Status: Draft
Applies to: Picasa 3.9.141.259 (Windows) unless stated; Mac 3.9.x and the 2006–2012 Linux package where stated
Sources: [PPY], [SBK], [PDR], [WEB], [FBU], [OVW]
```

Related: [history and versions](history-and-versions.md),
[architecture and claims audit](architecture.md),
[supported file types](supported-file-types.md),
[startup and shutdown](../features/startup-and-shutdown.md),
[profile directory](../storage/profile-directory.md).

## 1. Overview

| Edition | Versions | Years | Nature | Conf |
|---|---|---|---|---|
| **Windows** | 1.x – 3.9.141.259 | 2002–2015 | The primary build: a 32-bit (PE32) MSVC/C++ executable `Picasa3.exe` with RTTI | V[PPY,WEB] |
| **macOS** | 3.x (beta 2009-01-05) – 3.9.141.306 | 2009–2015 | Separate native build, Intel Macs only, OS X 10.4+; same database formats | S[WEB: Ars Technica], V[SBK,PPY] for the formats |
| **Linux** | 2.x (2006), "3.0 beta" package | 2006–2012 | A **Windows build bundled with Wine**, never a native port | V[WEB: heise, Wikipedia; PPY] |

There is **no 64-bit build** of Picasa on any platform in the sources
(`Picasa3.exe` is a 32-bit PE) `V[PPY]`. Dates and version numbers:
[history](history-and-versions.md).

## 2. Windows

### 2.1 Supported Windows versions

| Picasa | Windows versions named by a source | Source |
|---|---|---|
| 2.0 (2005-01) | 98, Me, 2000, XP | [pcug.org.au](http://www.pcug.org.au/boesen/picasa2/picasa2_1.htm) (states that 2.1 dropped 98/Me) |
| 2.1, 2.5 | 2000, XP | same; [PC-Welt](https://www.pcwelt.de/article/1124490/picasa-2-5-nimmt-kontakt-zu-web-albums-auf.html) |
| 3.1 (2008-12) | XP, Vista | [Mynavi](https://news.mynavi.jp/article/20081218-a055/) |
| 3.9 | XP, Vista, 7 per Wikipedia; Softpedia lists "runs on Windows 10" | [Wikipedia](https://en.wikipedia.org/wiki/Picasa); Softpedia (search snippet) |

Windows 2000 is explicitly blocked for **Make Movie** in the 3.9 binary
(`Win2kNomovie`: "This feature is not supported for Windows 2000")
`S[PPY:picasa-linux-mod.md]`; the generic code still starts on 2000 `?`.

### 2.2 Start-up requirements and gates

From the start-up analysis `S[PPY:picasa-indulas.md]`:

* minimum display **800×600 at 16-bit colour**;
* a CPU with **MMX**;
* the program does not start while the registry flag `Picasa2Installing`
  is set (it is not started during installation), and the flag
  `Picasa2NoLaunch` disables start-up; who sets them (presumably the
  installer) is not documented `I`;
* a splash screen (`runtime\splashbk.jpg`, 640×235) unless
  `/nosplash` or the preference `usesplashscreen` = 0.

### 2.3 Windows integration points

| Component | Role | Conf |
|---|---|---|
| `Picasa3.exe` | main program; the same binary contains the Linux "About" text and the Wine branches | V[PPY] |
| `PicasaPhotoViewer.exe` | stand-alone viewer shipped in the install folder | S[PPY:picasa-program-resources.md] |
| `MovieThumb.exe` | helper used to produce video thumbnails and to resample movie files (switches `/savemovie /playmovie /resamplefile`) | S[PPY] |
| `qtsupport.dll` | loads the system QuickTime (`QuickTime.qts`) for `.mov` | S[PPY] |
| `npPicasa3.dll` | NPAPI browser plug-in that only lets web pages detect Picasa | S[PPY] |
| `cdautorun\PicasaCD.exe`, `PicasaRestore.exe` | CD/DVD "autorun" slideshow and restore tool (Windows) | S[PPY] |
| `plugins\Red.dll`, `ytITivo.yti`, `CDVDR\CDVDR.yti`, `expwebsites\expwebsites.yti` | native plug-in DLLs (red-eye + face detection, TiVo, DVD, web export) | S[PPY] |
| `picasa://` URL scheme and `/register` | registered with Windows so that links and the shell can drive Picasa | S[PPY] |

Shell verbs handled on the command line: `email`, `print`, `locate`
`S[PPY:picasa-indulas.md]`.

## 3. Linux via Wine

**What it was.** The Linux Picasa was the Windows program run by a bundled
Wine, not a Linux port. heise (2012) describes the last download as a
pre-configured "Windows 3.0 beta + Wine" package and says Google would
not ship a Linux 3.5 `S[WEB: heise]`
([article](https://www.heise.de/news/Google-Kein-Picasa-fuer-Linux-mehr-1545805.html)).
Availability began in June 2006 and ended with a deprecation notice on
2012-04-20 `S[WEB: Wikipedia, Linux-Magazin]`; installed copies kept working.
The seed notes claim Wine translated WGL to GLX with hardware-accelerated
OpenGL; the binary shows no OpenGL use – see
[claim audit](architecture.md#1-claims-audit-of-the-seed-notes).

**The Windows 3.9 binary knows when it runs on Wine** `V[PPY:picasa-linux-mod.md]`:

| Fact | Detail |
|---|---|
| Detection | `GetProcAddress(GetModuleHandle("kernel32"), "wine_get_unix_file_name")`; result cached in a byte at `0xd6fc60`; 13 functions repeat the probe; a second probe looks for `wine_get_unix_real_name` |
| Disabled | **Make Movie** and **movie-clip export** show the resource `LinuxNomovie` ("This feature is not supported for Linux") |
| Switch | the hidden preference `EnableLinuxMovie` (under `Preferences`) lifts the block |
| Paths | `ShowUnixPaths` is read only under Wine and **defaults to 1**: dialogs (backup, export) show UNIX paths instead of `Z:\home\…` |
| Dial-up | the `RasEnumEntriesA` (dial-up connections) call is skipped under Wine |
| Telemetry | the statistics string reports `%s (linux)` or `%s (wine)` with a `distro` field; other values `Linux_%s`, `Linux_Unknown` |
| About | `IDS_ABOUT_LINUX` "Picasa %s for Linux" + `IDS_BUILDNUMBER_LINUX` " (Build %s)", copyright 2003–2013 |
| Disabled commands | `runtime/winedisable.txt` lists 13 numeric menu-command ids that are disabled under Wine. Nine are resolved: *Check for Updates*, *Publish via FTP*, *Add to Screensaver*, *Configure Screensaver*, *View in Google Earth*, *Export to Google Earth File*, *Geotag with Google Earth*, *Remove geotags* and *Configure Photo Viewer* (Slingshot). The other four ids (40225, 40192, 40370, 40371) have no reference in `Picasa3.exe`. Printing, e-mail, CD burning, shell integration, scanner import and wallpaper are **not** disabled `S[PPY:picasa-menu-leltar.md §9]`; `BgFaceDetectThread` is handled differently under Wine `S[PPY:picasa-bezaras-es-kilepes.md]` |

**Running the Windows build under Wine today.**

* The WineHQ AppDB lists Picasa 3.9 with the top rating **Platinum**
  (search snippet of the [AppDB entry](https://appdb.winehq.org/objectManager.php?sClass=application&iId=2024); the rating applies to the Wine version tested there) `S[WEB]`.
* A community container, `rzbhatti/picasa.app` on GitHub, runs 3.9.141
  build 259 under Wine on Debian `S[WEB]`.
* Under Wine the profile lives in the prefix, for example
  `<prefix>/drive_c/users/<USER>/AppData/Local/Google/Picasa2` (newer Wine) or
  `…/Local Settings/Application Data/Google/Picasa2` (XP-style profile)
  `S[PPY:pmp-database.md]`.
* Expect movie features to be disabled unless `EnableLinuxMovie` is set; use the
  "Don't check for updates" option (see §9) because the update server is
  gone.
* It is a 32-bit program; the Wine build must be able to run 32-bit
  applications `I`.

## 4. macOS

| Fact | Value | Conf |
|---|---|---|
| First release | public beta 2009-01-05 ("Picasa 3 for Mac") | S[WEB: Ars Technica] |
| Hardware / OS | Intel Macs only, Mac OS X 10.4 or later (Picasa 3 user guide system-requirements) | S[WEB: [manual](https://manualzz.com/doc/22538732/google-picasa-photo-software-user-guide)] |
| Before that | only a Picasa Web Albums Uploader and an iPhoto plug-in | S[WEB] |
| Final version | 3.9.141.306 (Wikipedia); 3.9.0.522 is the build analysed by SBK; 3.9.11.6 (2012-09-12) listed by Tweakers | S |
| Database | the same PMP/`thumbindex.db` formats as Windows, found at `~/Library/Application Support/Google/Picasa3/db3` | S[SBK] |
| UI | Native Mac UI (menu bar, window chrome) is reported but no Cocoa/Carbon evidence was found; the Windows installer contains Mac `.app` helpers for *Picasa CD Slideshow* and *Picasa Restore*, with `.lproj` localisation folders in 37 languages and an Info.plist reading "Picasa 2.0.5.322 Labs © 2007-2009" | S[PPY:picasa-hu-terminology.md, picasa-program-resources.md] |
| Preferences | *Picasa ▸ Preferences* instead of *Tools ▸ Options* | S[WEB: Google Help "Selecting file types"] |
| Wine wrapper? | The seed notes claim Google "tried Wine, then dropped it": **no source** | see [audit](architecture.md#1-claims-audit-of-the-seed-notes) |

Whether the final Mac build still runs on current macOS (32-bit apps are not
supported by recent macOS releases) is not documented in our sources `?`.

## 5. Profile and data locations

### 5.1 Windows paths

| Item | Path | Conf |
|---|---|---|
| Program folder | `%ProgramFiles(x86)%\Google\Picasa3` (64-bit Windows, per third-party deployment guides); `…\Program Files\Google\Picasa3` on 32-bit | S[WEB: [silentinstallhq](https://silentinstallhq.com/picasa-silent-install-how-to-guide/)] |
| Data root | `%LocalAppData%\Google\Picasa2` = `C:\Users\<USER>\AppData\Local\Google\Picasa2` (Vista+) | V[PDR,PPY] |
| Data root on XP | `C:\Documents and Settings\<USER>\Local Settings\Application Data\Google\Picasa2` | S[PPY:picasa-indulas.md] (derived from the migration probe) |
| Database | `Picasa2\db3\` – `.pmp` files, `thumbindex.db`, thumbnail stores; in the executable the path template is `#db3\` | S[PPY], V for `db3` |
| Contacts | `Picasa2\contacts\contacts.xml` | S[PPY:pmp-database.md] |
| Watched folders / face-detection exclusions | `%LocalAppData%\Google\Picasa2Albums\watchedfolders.txt` and `frexcludefolders.txt` (written with mixed capitalisation in real profiles) | S[PPY:picasa-mappakezelo.md] |
| Where the data folder comes from | registry value `AppLocalDataPath` under `HKCU\SOFTWARE\Google\Picasa\Picasa2\Preferences` | S[PPY:picasa-indulas.md] |
| Registry | `SOFTWARE\Google\Picasa\Picasa2\Preferences`, `…\Runtime`, `SOFTWARE\Google\Picasa\PicasaNet` | S[PPY] |

More on the files in the profile: [profile directory](../storage/profile-directory.md),
[`.picasa.ini`](../storage/picasa-ini.md), [PMP format](../storage/pmp-format.md).

### 5.2 macOS

`~/Library/Application Support/Google/Picasa3/db3` `S[SBK]`; the `$HOME/Picasa3`
form appears in the metaSave README `S[MSV]`. Other Mac preference locations are
not documented `?`.

### 5.3 Per-folder data (all platforms)

`.picasa.ini` (hidden; `Picasa.ini` in old versions) next to the photos and a
hidden `.picasaoriginals` sub-folder (`Originals` in older versions) for
backups of saved originals `S[PPY, WEB]`. See
[non-destructive editing](../storage/non-destructive-editing.md).

## 6. Languages and localisation

| Fact | Value | Conf |
|---|---|---|
| Languages advertised | Picasa **3.1: 38 languages** (Mynavi); **3.8: 38 languages** (Softpedia, 2010-10-21); 2.5 was English only (PC-Welt) | S[WEB] |
| String resource DLL | `Picasa3i18n.dll`, about 26 MB: **1642** embedded XML `<resources>` documents, **183 572** `<stringres id=…>` entries, **4031** distinct ids, i.e. **41 language blocks**, the English base included | S[PPY:picasa-hu-terminology.md] |
| Language labelling | 40 blocks are identifiable through the id `options/item27.title` = "System Default (xx-XX)"; codes seen include `ar-sa, bg, da-DK, fi-FI, hu-HU, iw-IL, ja-JP, nl-NL, pl-PL, pt-BR, ru-RU, sk, sl-SI, sr, tr-TR, vi-VN, zh-CN, zh-TW`; for the remaining languages the order-based labelling is only an estimate | S |
| Second table | a `<tooltips>`+`<action type target>` resource with **784** labels/tooltips per language across **45** panels | S |
| Uninstaller pages | `i18n/uninstall_*.html` in 29 languages: bg, ca, cs, da, de, el, es, fi, fr, hi, hr, hu, id, it, ja, ko, lt, lv, nl, no, pl, pt-BR, ro, ru, sk, sl, sr, sv, th (Windows-1250 or similar legacy code pages, e.g. Hungarian) | S[PPY] |
| Mac helper apps | 37 `.lproj` folders in the CD-slideshow and Restore helper apps | S[PPY] |
| Button definitions | `.pbf` files carry `<tooltip_xx>` for da, de, en-gb, es, fi, fr, it, ja, ko, nl, no, pl, pt-br, ru, sv, tr, zh-cn, zh-tw | S[PPY:picasa-program-resources.md] |
| Right-to-left | `runtime/fliprtl.txt` exists; Arabic (`ar-sa`) and Hebrew (`iw-IL`) blocks are present | S[PPY], contents of the file `?` |
| Text encoding | UTF-8 XML in the DLL; ids in the `<stringres>` namespace equal the element names in the `.tre` layout files and `.fen` dialog descriptions | S[PPY] |

How the program chooses its language at run time (OS UI language, a
preference, or `/lang`-like switch) is not documented `?`. The "System
Default (xx-XX)" label suggests the Options dialog offers a language list `I`.

## 7. Installers and command line

### 7.1 Installer

* File: `picasa39-setup.exe` (about 13.0 MB), the 3.9.141.259 Windows
  installer; the only unambiguous copy known to us is the Internet Archive
  item `picasa-3.9.141.259` (uploaded 2021-07-27)
  <https://archive.org/details/picasa-3.9.141.259> (direct file:
  `https://archive.org/download/picasa-3.9.141.259/picasa39-setup.exe`) `S[WEB]`.
  Do not use unofficial "download portal" sites; verify the files after
  installation (see below).
* A third-party mirror lists SHA-256 `482c1a54…` for the installer; we have
  **not** verified it `?`. The `Picasa3.exe` that PPY extracted from the
  installer has SHA-256
  `644b7bec89a2e4d57d119d15aa36af1df12a4c3547b692bc0462af35a93ddc96`
  `S[PPY:picasa-exe-strings.md]`; compare your installed
  `Picasa3.exe` against it.
* The installer registers the program, the shell verbs and `picasa://`;
  the NSIS-like `/S` switch is used by deployment guides (below). The
  installer technology itself is not documented in our sources `?`.

### 7.2 Silent installation (third-party guides, not verified by us)

Sources: [SilentInstallHQ](https://silentinstallhq.com/picasa-silent-install-how-to-guide/),
[AppDeployNews](https://www.appdeploynews.com/app-tips/google-picasa-3-9/) `S[WEB]`.

| Purpose | Command / setting |
|---|---|
| Silent install | `picasa39-setup.exe /S /L` |
| Silent uninstall | `"%ProgramFiles(x86)%\Google\Picasa3\uninstall.exe" /S` |
| Disable update check | `HKCU\SOFTWARE\Google\Picasa\Picasa2\Preferences`: `AutoUpgradeCheck` = 0 and `AutoUpgradeAsk` = 0 |
| Update scheduling | `HKCU\SOFTWARE\Google\Picasa\Picasa2\Update`: `UpdateNext` = 0 |

### 7.3 Program command line (from the binary)

Parser at `0x004bc0c0` `S[PPY:picasa-indulas.md]`:

| Switch / verb | Meaning (as far as decoded) | Conf |
|---|---|---|
| `/nosplash` | no splash screen | S |
| `/norestart` | no restart (what is not restarted is not stated) | S |
| `/register`, `/unregister` | (un)register shell and protocol integration | S |
| `/resamplefile` | resize a single file without UI ("headless" mode) | S |
| `/StiDevice` | started as a Windows "Still Image" device handler when a camera is connected | S |
| `email`, `print`, `locate` | verbs: start directly into one action | S |
| `P2GetImageCmd` | image-fetch command used by shell integration | S |
| `picasa://showimg`, `showimgtmp`, `importbutton`, `uploadtogoogle`, `downloadfeed` | URL scheme; `lighthouse://album/%s` also exists | S |

The previous arguments are stored in the registry value `PreviousArgs`;
tracing is enabled by the `UseTraceFile` preference (writes `picasatrace.txt`).

### 7.4 Update mechanism

`runtime/defaults.ini` has a `[LifeScapeUpdater]` section pointing to
`updates.picasasoftware.com`; `update/LifeScapeUpdater/currentVersion.ini`
carries the installed version id (`3.9.141.259`); preferences
`LastUpdateCheck`, `AutoUpgradeCheck`, `AutoUpgradeAsk`, `AutoInfoCheck`.
A real network capture saw only Google's Omaha-type endpoint
(`clients2.google.com/service/update2`) and the readme blog feed
`S[PPY:picasa-indulas.md]`. Google's release notes for 3.9.141.255
admit "Check for Updates" does not work `S[WEB]`.

## 8. Sister applications and optional components

| Item | What it was | Conf / source |
|---|---|---|
| **Picasa Web Albums** | Google's photo hosting site (2006–2016); the desktop app uploaded and synced albums; now closed | V[WEB], [history](history-and-versions.md) |
| **Picasa Web Albums Uploader** (Mac, early Windows) | stand-alone uploader; Mac users had only this before Picasa for Mac | S[WEB: Ars Technica] |
| **Hello** | instant-messaging style photo sharing integrated with Picasa 2; service cancelled end 2006, project shut down 2008-05-15 | S[WEB: Wikipedia] |
| **Picasa Photo Viewer** | lightweight viewer (`PicasaPhotoViewer.exe`) used as the default image viewer, applies `.picasa.ini` edits on the fly | S[PPY, WEB] |
| **Picnik** | web photo editor integrated from 3.8; leftover `picnik_effects\` folder in 3.9 | S[WEB, PPY] |
| **Google+ / Google Photos link** | 3.9 added Google+ sharing; later builds decouple | S[WEB] |
| **Built-in HTTP server** | optional local/LAN server (`AllowRemoteWeb`, `LANShareAlbums`, `LANPassword`, `DAVSupport`) | S[PPY:picasa-beepitett-webszerver.md], see [architecture](architecture.md#4-evidenced-architecture) |
| **CD/DVD helpers** | `cdautorun\PicasaCD.exe`, `PicasaRestore.exe` and Mac `.app` equivalents | S[PPY] |

## 9. Upgrade and downgrade pitfalls

* **Install over the old version.** Google's final-version page: run the
  new installer over the existing install without uninstalling first; if
  the install fails, uninstall, set *Tools ▸ Options ▸ General ▸ Automatic
  Updates* to "Don't check for updates" and retry
  ([page](https://sites.google.com/site/picasaresources/picasa/update-picasa-to-latest-version)) `S[WEB]`.
* **One data folder for all versions.** The Windows data folder stays
  `Google\Picasa2` for every 2.x and 3.x build, so a newer build opens older
  data and migrates it: the database loader (`0x0041ee10`) upgrades
  per-feature version markers `gpsversion`, `colorspaceversion`,
  `rawversion`; the first start can import Picasa 1 (Lifescape registry key),
  Picasa 2 (`#db2`) and a Windows.old profile (Vista+ only; `0x00406770`).
  The flags `p1import/p2import/p3import` record what was imported
  `S[PPY:picasa-elso-inditas.md]`.
* **Downgrades are not covered by any source.** Known hazards (inference
  `I`): 3.8 and earlier stored albums in `.pal` files whereas 3.9 uses
  `[.album:token]` ini sections `S[WEB: lunarship]`/`S[FBU]`, so album
  membership created in 3.9 is probably not seen by 3.8; `[Contacts2]` and
  `filters=…finetune2=` may be ignored or mangled by older builds.
* **Forced shutdown can corrupt the database.** Shutdown terminates
  background threads (`TerminateThread`) and the `.pmp` files are written via
  `#tmp\` → `db3\`; on corruption the `.pmp` files are deleted and rebuilt
  from `.picasa.ini` + EXIF/XMP, keeping `scanlist.txt`, `thumbindex.db` and
  `thumbs_index.db`. **Faces, contacts and watch lists do not come back**
  from the ini alone `S[PPY:picasa-bezaras-es-kilepes.md, pmp-database.md]`.
* **Resetting.** Holding **Ctrl+Shift+Alt** during start-up raises the
  `IDS_DB_DELETE_WARNING` dialog that offers to delete the database `S[PPY:picasa-elso-inditas.md]`.
* **Moving a library.** Paths are absolute (`watchedfolders.txt`,
  `repository.dat`, drive/folder keys); face data belongs to a *file name*, so
  renaming or moving single files outside Picasa loses the face box
  `S[WEB: [PhotoLife](https://lunarship.com/picasa-faces-missing-after-moving-photos/), PPY]`.
  Copy whole folders, keeping the hidden files.
* **Windows.old.** Automatic data pickup works only on Vista and later.
* **Installed over Wine?** Use the prefix path (§3); `ShowUnixPaths` changes
  only what is displayed, not what is stored.
* **Dead services.** Sign-in, upload and sync fail since 2016/2018; the
  online features' failure modes are undocumented `?`.

## 10. Obtaining the final Windows build today

* Only the **Internet Archive** copy is cited here (§7.1). Google removed
  the download after the 2016 retirement
  ([support page](https://support.google.com/picasa/answer/6383491)).
* Check the installed `Picasa3.exe` against the SHA-256 in §7.1.
* Do not use sites that bundle installers with other software; this
  repository links to no such site.
* Legal status: Picasa 3.9 was freeware; this project does **not** redistribute
  the binary (see ground rule 5 in
  [conventions](../00-conventions-and-sources.md)).

## Open questions

1. Which Wine version/prefix settings (fonts, DirectShow filters, 32-bit mode) are needed for stable operation? (AppDB gives only a rating.)
2. How is the UI language chosen at run time and where is the language list stored?
3. Is the Mac build a Cocoa/Carbon app or something else; does the final Mac build (32-bit?) still run on current macOS?
4. What is the exact installer technology and the meaning of `/L`?
5. Meaning of `fliprtl.txt`, and what the four unresolved `winedisable.txt` ids (40225, 40192, 40370, 40371) were in earlier builds.
6. Does a 3.9 profile survive a downgrade to 3.8 (albums, contacts, `.picasa.ini` keys)?
7. Which online-dependent features still partly work after 2018 (map views, templates, update check)?
