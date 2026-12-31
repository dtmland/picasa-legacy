# Startup and shutdown

What happens from double-clicking `Picasa3.exe` to the first library view, how
the **first run** (initial scan) differs from a normal start, and what happens
when the user closes Picasa – including the warnings that can appear and what
becomes of background threads. Important correction to common belief: **the main
program has no system-tray icon and no "keep running in background" mode**; closing
the window ends the process (§6). Folder-scan semantics are in
[`library-and-folders.md`](library-and-folders.md); the profile directory in
[`../storage/profile-directory.md`](../storage/profile-directory.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141.259 unless stated) / Windows
Sources: [PPY:picasa-indulas.md], [PPY:picasa-elso-inditas.md],
         [PPY:picasa-bezaras-es-kilepes.md], [PPY:picasa-inditoikon-meres.md],
         [PPY:picasa-lebego-ertesito.md], [PPY:pmp-database.md], [OVW]
```

Confidence tags: [`../00-conventions-and-sources.md`](../00-conventions-and-sources.md).
`S[PPY]` = decompiled code / measured; English strings marked *inferred* were
only seen in the Hungarian resource.

## 1. Command line, launch gates and environment

### 1.1 Switches and verbs

| Switch / verb | Effect | Conf |
|---|---|---|
| `/nosplash` | Skip the splash window. | S |
| `/norestart` | Switch exists; effect inferred from its name (suppress a restart). | I |
| `/register`, `/unregister` | Switches exist; effect inferred from the names (register / unregister the application). | I |
| `/resamplefile` | Headless: resample one file and exit (no UI). | S |
| `/StiDevice <id>` | Launched by Windows when a camera connects; opens the import panel ([`import.md`](import.md)). | S |
| `email`, `print`, `locate` (verbs) | Shell verbs applied to files passed on the command line. | S |
| `picasa://…` | URL protocol handler. | S |
| `P2GetImageCmd` | Name of the shell "get image" command. | S |

The handler is at `0x004bc0c0`; the start wrapper at `0x00401060`; the program
body at `0x004051b0`. The previous arguments are kept in the registry value
`PreviousArgs`. `S[PPY]`

### 1.2 Launch gates and checks

* Registry root `SOFTWARE\Google\Picasa\`. Values `Picasa2Installing` or
  `Picasa2NoLaunch` refuse to start (installer / updater running). `S`
* Environment checks: minimum **800 × 600** and **16-bit colour**
  (`IDS_MIN_RES_MSG`), and an MMX check (`IDS_MMX_MSG`). `S`
* Paths: `Preferences\AppLocalDataPath` → `…\Google\Picasa2`; `AppPath` +
  `Picasa3.exe`; `Runtime` for the `runtime\` folder. `UseTraceFile` enables
  `picasatrace.txt`. `S`
* Localisation: loads `Picasa3i18n.dll` → `i18n\stringres.xml` and
  `langnames.xml`; then `runtime\filterdesc.xml` and `runtime\picnik_effects\`. `S`
* `singlecpu` forces CPU affinity to one processor; `LastUpdateCheck` is stored. `S`
* Under **Wine** (`wine_get_unix_file_name`, `0x00403640`) paths are mapped and
  the background face-detection thread is handled differently. `S`
* A GUID `{6319A989-7DDA-46C6-8F5F-DAE4E69E48D7}` is registered at start; its role
  (single-instance mutex vs update window class) is unmeasured. `?`

## 2. Normal start-up sequence

Ordered as in the code; times are not documented.

1. Parse command line; evaluate the gates of §1.2.
2. Read `Preferences` (window position, thumbnail scale, last view, …).
3. **Splash** (§2.1) on its own thread.
4. Locate the profile (`Google\Picasa2`) and **open the databases** (§3).
5. Discover older installations for migration (§4) – only if no `db3` exists.
6. **Initial-scan dialog** if it is the first run (§5).
7. Create the main window, restore size/position, show the last view
   (`LastAlbumSelected`, `LastViewRoot`).
8. Start background threads: folder watcher, scanner, thumbnail and face
   detection ([`library-and-folders.md`](library-and-folders.md) §5–§7).

Preference keys read or written at start: `skipinitialscan`, `ConfiguredSlingshot`,
`LastViewRoot`, `LastAlbumSelected`, `ReportStats`, `RIGHTDRAWEROFFSET`. `S`

### 2.1 Splash

* Enabled by `Preferences/usesplashscreen` (default 1) unless `/nosplash`. `S`
* A `WS_POPUP` + `WS_EX_TOOLWINDOW` window (`ytWindow` "splash"), centred, showing
  `runtime\splashbk.jpg` (640 × 235 px, 44 195 B, white background, Picasa 3
  emblem and the Google wordmark). Runs on its own thread (`SplashThread`) with a
  `PeekMessage` loop and `Sleep(100)`. Fade/close timing is unmeasured. `S` / `?`

### 2.2 Crash detection: `CleanExit`

The registry flag `CleanExit` is written at start-up (`0x00403fc0`) and again on
normal exit (`0x00404070`); if the next start finds it unset, the previous session
ended abnormally. What Picasa does with that knowledge (rebuild, prompt, nothing)
is not documented. `S` / `?`

## 3. Loading the databases

* `thumbindex.db` and the `db3` PMP tables are opened at start; the loader
  migrates older versions ([`../storage/thumbindex-db.md`](../storage/thumbindex-db.md),
  [`../storage/pmp-format.md`](../storage/pmp-format.md)). `S`
* Persistence of `db3` uses a **safe write through two folders** (a staging copy
  replaces the live one). `S`
* There is **no documented corrupt-database recovery wizard**. The only related
  dialog is `IDS_DB_DELETE_WARNING` with buttons **Delete database** / **Don't
  delete**, shown when **Ctrl + Shift + Alt** are held at start-up. Deleting
  `db3` and letting the library be rebuilt is the practical recovery
  ([`library-and-folders.md`](library-and-folders.md) §12). `S` for the dialog,
  `I` for the recovery

## 4. Migration from older installations

Only relevant when no current database exists:

* Windows.old: looks in `C:\Windows.old\Documents and Settings\$$\Local
  Settings\Application Data\Google\` and `C:\Windows.old\Users\$$\AppData\Local\Google\`
  (function `0x00406770`, Vista and later) for `Picasa2Albums` and `#db3\`. `S`
* Older Picasa (function `0x00406c00`): the Lifescape registry key
  `SOFTWARE\Lifescape Solutions Inc.\Picasa\Runtime\` (`AppPath`), the `#db2\`
  folder, flags `Preferences\p1import`, `p2import`, `p3import`, and old index files
  `index-thumbs.db` / `thumbs_index.db`. `S`
* The user is asked about this in the first-run dialog's migration variant (§5). `S`

## 5. First run: the initial-scan dialog

A single modal panel (`tre:initialscan`, 640 × 463 px) with a **Continue**
button; the Cancel button is hidden. It holds two text sets.

### 5.1 Variant A – older Picasa found (migration)

> "There is an older version of Picasa installed.  Would you like to update your
> existing picture library, or search your computer for pictures again?"

| Option | Explanation shown |
|---|---|
| **Update my existing picture library** | Keeps keywords and custom albums from Picasa 1. |
| **Search my computer for pictures again** | More complete; keeps edits and organisation, but **not** keywords; may take several minutes. |

Choosing *update* ends the dialog. Choosing *search* switches the same window to
Variant B (the handler returns "stay open").

### 5.2 Variant B – clean install

> "Picasa is ready to search for pictures on your computer"
> "Please choose from the following options:"

| Option | Text | Scan list written |
|---|---|---|
| Limited | **"Only search Documents, Pictures, the Desktop, and iPhoto Library"** – on Windows this is replaced at run time (`CInitialScanDialog::OnlySearchWin`) by **"Only search My Documents, My Pictures, and the Desktop"** | My Pictures, My Documents, Desktop (case-insensitively sorted) |
| Whole computer | **"Search my whole computer for pictures"** | Every fixed and remote drive root (`C:\` …) with an FAT/FAT32/NTFS file system, as `+C:\` lines |

Footer: "Searching for pictures never moves or copies files to new locations. You can
choose which folders are displayed by Picasa by using the Folder Manager tool
(available from the Tools menu)". `S[PPY]`

### 5.3 Result codes and consequences

| Result | Meaning |
|---|---|
| −1 | Dialog cancelled (closing the window aborts start-up) |
| 1 | Limited search – the same as the preference `skipinitialscan` |
| 2 | Whole computer |

The scan-list builder (`0x004fdd10`, called only from start-up) writes
`scanlist.txt` (`0x004f61c0`); the `+`/`-` line semantics, `watchedfolders.txt`
and the scanning rules are in [`library-and-folders.md`](library-and-folders.md)
§4–§5. The preference `DSChangeDetect` is read in the same routine. `S`

### 5.4 What the sources do not show

* **File-type association prompts** (making Picasa the default viewer, "Picasa
  Photo Viewer" choices) and a **"Scan Now"** button are **not documented** in the
  sources used here, even though they are commonly remembered from the installer
  and the first start. `?` Treat them as installer-time rather than start-up
  features until verified. `I`
* Progress text of the first scan, e.g. "Scanning …" counters, are described in
  the notifier / status area of [`../gui/library-window.md`](../gui/library-window.md).

## 6. No tray icon, no background mode

> **Correction of earlier notes.** The overview describes a tray icon and a
> background scanner continuing after "Exit". Binary analysis shows the opposite
> for the main program.

* `Picasa3.exe` imports a stub for `Shell_NotifyIconA` (`0x00c33c22`) but the
  global that holds the resolved pointer (`0x00d695c4`) is **never called**: the
  main program **creates no notification-area icon**. `S` (proven negative)
* A tray icon exists in the **separate** programs `PicasaPhotoViewer.exe` and
  `MovieThumb.exe`. `S`
* What the user sees on the desktop is the **Picasa Notifier** (`CNotifierPopup`):
  a topmost tool-window popup at the work-area edge (`SPI_GETWORKAREA` plus a
  144 px offset; styles `WS_EX_TOPMOST | TOOLWINDOW | WINDOWEDGE`) that shows
  messages such as "%1$d %2$s received" after an import. It is a transient popup, not a resident icon. `S`
* Closing the main window **ends the process**; the worker threads are terminated
  (§7.4). There is **no path** that keeps Picasa running hidden. `S`

Launcher icon resources, for completeness: icon groups 105 and 320 with 10 frames
each at 16, 32, 48 and 256 px (the 16 px frame is a square opaque tile, the larger
frames circles; the 256 px frame is PNG in group 105 and DIB in group 320). `S`

## 7. Shutdown

### 7.1 The ways to leave

| Action | Effect |
|---|---|
| Window **X** button (`globalbuttons/square_close_*`) | Sends `WM_SYSCOMMAND / SC_CLOSE` to the shutdown gate. |
| `File ▸ Exit` (`0x9c41`) | Posts the same `SC_CLOSE`. Identical to the X button. |
| `Esc` / back buttons in modes | **Step back one level** (see §7.2); never quits the application directly. |

Closing is therefore a three-level model:

1. **View exits** – `oneup/exit`, `editoneup/exit`, `overlays/exit` return from the
   viewer / editor / overlay to the library (the option `SingleClickExit`
   controls how many clicks).
2. **Tab close** – `<tabid>/close` for Collage / Movie project tabs; for a collage
   with changes it asks: "The current collage contains unsaved changes. Do you
   want to save or discard them before closing the tab? (Note: Picasa saves drafts
   in the "Collages" album.) To leave the tab open, click Cancel" with
   **Save Draft** / **Discard Changes** / **Cancel**.
3. **Application exit** – the gate below.

### 7.2 The gate (`0x0057c4e0`), in order

`0x005e4ac0` routes `SC_CLOSE` into the gate, which tries each step and may
**defer** (the next close press starts another round):

1. Close the current mode window (counter `0x00d67858`, 1–10 attempts).
2. Close an open modal dialog.
3. If application flag `[app+0xdc0]` is set → silent deferral.
4. Import / editor branch (`0x005e45c0`): the warnings (b) and (c) below.
5. Close the preview/album view and defer (`0x579330`).
6. Exit state 3.
7. Web-operation warning (`WarnClosePlugins`) – warning (d).
8. Shut down.

Return codes: `0xF4240` deferred, `0xF4241` handled, `0xF4242` veto. `S[PPY]`

### 7.3 Conditional warnings

**Exit asks nothing by default.** Four conditional prompts exist; none can block
quitting permanently:

| # | When | Text (English) | Buttons | Conf |
|---|---|---|---|---|
| a | Uploads in progress (`0x0067fee0`) | "Uploads are in progress. Would you like to exit now? (Uploads will resume next time you run Picasa.)" | **Exit Now** / **Keep Going** | S |
| b | An import is pending (`IDS_WARNCLOSEACQUIRE`) | "Import pictures before closing Picasa?" (*inferred*) | **Import Pictures** / **Exit** | S |
| c | An edit tool has an unapplied change (`CThumbUI::ConfirmAbandonModifiedEdit`) – red-eye, crop, retouch, text overlay, face frame, Picnik, video preview | "Apply changes to current image before proceeding?" | **Apply Changes** / **Discard Changes** / **Cancel** | S |
| d | A web operation is running (`WarnClosePlugins`, `0x005e4240`) | "Closing Picasa will cancel unfinished operations. Do you really want to close?" (title "Warning", buttons "Close anyway" / "Don't close" – *inferred*) | – | S / I |

* The dialogs share the **"Don't ask again"** check box (`IDS_CLOSE_LAST_CHECK`).
* Closing the last open collection asks "Close your last collection? You are about
  to close your last collection. No thumbnails will be visible in the thumbnail
  area. Do you want to continue?" (*inferred*; suppress key
  `DoNotAskOnLastCollectionClose`). `S` / `I`
* `IDS_WARNCLOSEEDIT` and `exit_nag` are unused remnants. `S`
* "Save changes to disk?" (`CThumbUI::FileSave::message`, key `DoNotAskFileSave`) is
  the **file-write** confirmation for saving edits ([`editing-tools.md`](editing-tools.md)),
  not an exit dialog. `S`
* A hardware Back button (`WM_APPCOMMAND` back) cancels Picnik via
  `editpanel/picnikcancel` when Picnik is active. `S`

### 7.4 What is saved, what is killed

* **Saved at exit:** window geometry (`mainwinismax`, `mainwinpos=rect(%ld %ld %ld
  %ld)`), thumbnail scale (`Thumbscale`, `ThumbscalePeople`), and the last
  selection (`LastAlbumSelected`, `LastViewRoot`, `LastViewRoot2`), plus the
  `CleanExit` flag. `S`
* **Threads are terminated**, not asked to finish: the base thread class
  (`ytBaseThread`, teardown at `0x0097b420`) does `WaitForSingleObject` →
  `TerminateThread` → `CloseHandle`. A write in progress on a worker
  thread can therefore be cut – a plausible cause of occasional database damage
  after exit. `S` / `I`
* Edits are applied by the editor's own *Save* / *Apply* logic; pictures are
  **not** silently changed on exit.

## Open questions

1. Whether file-type association prompts or a "Scan Now" button exist outside the
   installer. `?`
2. What `CleanExit == false` triggers on the next start. `?`
3. Corrupt `thumbindex.db` / `db3` handling beyond `IDS_DB_DELETE_WARNING`. `?`
4. Verbatim English text of warnings (b) and (d) and the "last collection"
   dialog. `?`
5. Role of the `{6319A989-…}` GUID (single-instance guard?). `?`
6. Splash fade/close timing. `?`
