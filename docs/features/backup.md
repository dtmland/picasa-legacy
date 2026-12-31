# Backup (Backup Pictures, backup sets, restore disc)

*Tools ▸ Backup Pictures…* copies the library's pictures to **backup media** – a
CD/DVD burner, a folder or an external disk – in a **backup set** that remembers
which files are already safe. This page covers the sets, the incremental
mechanism (`BKTag … -backuphash` in `.picasa.ini`), the disc engine, the written
inventories (`files.txt`, `PicasaManifest.xml`), and restore. The same panel also
hosts *Gift CD* and web-upload modes; only Backup is described here
([`export-and-sharing.md`](export-and-sharing.md) for the others).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141.259 unless stated) / Windows
Sources: [PPY:biztonsagi-mentes.md], [PPY:picasa-ini-format.md] (backuphash, BKTag),
         [PPY:picasa-bezaras-es-kilepes.md] (name trap), [FBU],
         [WEB] https://gilsmethod.com/how-to-backup-your-pictures-with-picasa-3,
         [WEB] https://sites.google.com/a/iq4u.org/www/home/tutorials/digital-photography/picasa-store-and-organize/backup-photos
```

Confidence tags: [`../00-conventions-and-sources.md`](../00-conventions-and-sources.md).
`S[PPY]` rows come from decompiled code and sample files; the English UI strings
that were only seen in the Hungarian resource are marked *inferred*.

## 1. Overview

| Aspect | Behaviour | Conf |
|---|---|---|
| Entry | Menu `Tools ▸ Backup Pictures…` (`eMenuTools::ID_TOOLS_BACKUP`); starts the shared **publish bar** in *Backup* mode. | V[WEB] / S |
| Granularity | Picasa backs up **whole files** of the folders the user ticks; it does not back up the database. | S |
| Incremental | Yes – a per-set stamp in each picture's ini section tells Picasa which files changed since the last backup. | S |
| Targets | Writable CD/DVD (incl. dual-layer), an ISO image, or a **disk-to-disk** folder. | S / V[WEB] |
| Restore | A self-contained `PicasaRestore.exe` written to the backup disc (§10). | S |
| Scheduling | **No** automatic/scheduled backup is documented; the user starts it. | ? |

## 2. The backup panel (publish bar)

The bottom bar `publish` is shared by three modes switched by
`thumbui/publishswitcher`; the common buttons are `publish/selectall` ("Select
All"), `selectnone`, `cancel`, and the size chooser `picsize%d`.

| Mode | Own controls |
|---|---|
| **Backup** | `backup_go`, `backup_cancel`, `backup_eject`, `newbackupset`, `editbackupset`, `deletebackupset`, `backup_set_menu` |
| Gift CD | `presentcd_go`, `addmore` |
| Web upload / replicate | out of scope |

The mode number inside the burn panel object (`+0xd4` = 1/2/3) refers to the
three **web** sub-modes only, not to Backup. `S[PPY]`

### 2.1 State rules (`FUN_00670160`)

* The `backup_go` button is labelled **"Backup"** (`il_BurnPanel::bkbutton`) when a
  backup set is selected, and **"Burn"** (`burnbutton`) when none is; user guides
  describe the button as "Burn" / "Backup" accordingly. `S` / `V[WEB]`
* `deletebackupset` is **hidden** when there are ≤ 1 sets. `S`
* `backup_set_menu` is hidden when there are no sets. `S`
* Header text `backupcdheader`: "Create a Backup CD" (no set) versus "Create a Set
  or use an existing one". `S`
* Hint `publish/backuptext2` (English *inferred*): "Picasa now shows files that
  have not been backed up before." – web guides show check boxes appearing in the
  Folder List for choosing folders; how not-yet-backed-up files are marked is not
  documented. `backuptext3`: select folders to back up, or **Select All**. `S` /
  `V[WEB]` for the check boxes
* The 3 `buoptionbox1..3` option boxes exist in the layout but are dead code. `S`
* Remembered set: preference `LastBkSet`. `S`

Web guides show the same flow: *Tools ▸ Backup Pictures*, choose a set, tick the
folders in the Folder List, *Select All*, then press **Backup**/**Burn**.
`[WEB] https://sites.google.com/a/iq4u.org/www/home/tutorials/digital-photography/picasa-store-and-organize/backup-photos`

## 3. Backup sets

A **set** = a name + a destination + a content filter. The default name is
**"My Backup Set"** (`il_BurnPanel::bksetname`). `S` / `V[WEB]`
`[WEB] https://gilsmethod.com/how-to-backup-your-pictures-with-picasa-3`

### 3.1 The set dialog (`NewBkDialog`)

Title **"Backup Set"**; when editing: "Edit Backup Set" with the confirm button
"Change". Controls:

| Control | Meaning | Conf |
|---|---|---|
| `name` | Set name. A rename failure shows "The backup set cannot be renamed" (`il_NewBkDlgRenameError`). | S |
| `files` | **What to back up**: mode 0 = all files (`bkallfiles`), 1 = pictures only (`bkonlypics`), 2 = pictures with EXIF only (`bkonlyexif`) – the mapping is strong but not independently verified. | S / I |
| `type` / `typegroup` | **Backup Type**: *CD/DVD* or **"Disk-to-disk backup"**. | S / V[WEB] |
| `disk` | The folder/disk of a disk-to-disk set (button **Choose**). | S / V[WEB] |

Deleting a set asks: "Are you sure you want to delete the backup set "%s"?"
(`il_NewBkDialog_delete`; English *inferred* from the Hungarian). Deleting a set
removes only its definition and the BKTag stamps are left in the ini files. `S`/`I`

### 3.2 Storage: `db3\backups.xml`

All sets are in `db3\backups.xml`, root `<Picasa2Backups>`; a full rewrite is
made after clearing the read-only attribute (`wb`). Per set: `setname`,
`diskroot` (only when non-empty – a disk-to-disk set), `filter`, `type`.
`replicates.xml` (web "replicate" sets) has the same structure. `S[PPY]`

Illustration (reconstructed shape, names anonymised):

```xml
<Picasa2Backups>
 <backup>
  <setname>My Backup Set</setname>
  <diskroot>E:\Picasa Backup\</diskroot>
  <filter>0</filter>
  <type>1</type>
 </backup>
</Picasa2Backups>
```

> The exact child-element nesting and the numeric codes of `filter`/`type` were
> not captured from a real file; the element names and presence rules above are
> from the writer. `I`

Defaults: the default disk-to-disk folder is `\Picasa Backup\`
(`il_BurnPanel::DefBkFolder`; Wine-aware path mapping). `S`

## 4. Incrementality: `backuphash` and `BKTag`

Every backed-up picture gets two keys in **its section of the folder's
`.picasa.ini`**:

| Key | Meaning |
|---|---|
| `backuphash=<n>` | A 16-bit stamp of the file's **current state** (derived from its last-write time). Rewritten whenever the file changes. |
| `BKTag <set name>-backuphash=<n>` | The stamp of the file **as it was when the set last backed it up**, one key per set. |

* If the two values are **equal** the file is already backed up in that set; if
  they differ, or the BKTag key is missing, it **needs backup**. `S[PPY]`
* The stamp is a 16-bit XOR fold of the four 16-bit words of the OLE `DATE`
  (double) built from the file's local last-write time – the same formula for
  both keys. `S`
* The stamp update runs at the **end** of the write (progress state
  `WriteProgress::13` "Updating Backup Info"). `S`
* `originhash` (`fmt16(originfast) + fmt16(originslow)`, a content identity) is a
  *different* thing; do not confuse it with `backuphash`. `S`

Worked example, a live ini section of a picture already saved in set
"My Backup Set" (20 of 20 sections in the sample carried the same value):

```ini
[photo01__bw.jpg]
filters=bw=1;
backuphash=40037
BKTag My Backup Set-backuphash=40037
```

After the picture is edited again, `backuphash` changes (say to `51120`) while the
BKTag keeps `40037`; the next backup of that set copies the file again and sets
the BKTag to `51120`. `I` (consequence of the rule above)

Backup-related keys are described with the rest of the ini keys in
[`../storage/picasa-ini.md`](../storage/picasa-ini.md).

## 5. Capacity and splitting over several discs

The usable capacity is computed from the media's sector count:
**usable bytes = sectors × 2048 − reserve**, with a reserve of **4 096 000 B**
(2000 sectors) for DVD and **409 600 B** (200 sectors) for CD (function
`0x0066be90`). If the drive reports nothing, a fallback of **688 072 704 B**
(`0x29032800`) is used. Dual-layer DVD (media code `0x214`) is a fixed
**8 547 991 552 B**. `S[PPY]`

The media-type predicate "is DVD" is true for codes `0x204`, `0x206`, `0x207`,
`0x209`, `0x210`, `0x214`; only `0x214` is decoded, the others are unnamed. `S`/`?`
Media states the UI names: "Not Recordable Disc", "Recordable Disc",
"Incompatible Recordable Disc", "Blank Recordable Disc", "Unknown". `S`

When the selection does not fit, it is split **over multiple discs**, numbered
("This will be disc number %d of %d"; "Insert a blank disc into drive %c:\";
English partly *inferred*; keys `InitialCollect::*` (11) and `InsertNext::*` (13)).
Choosing an **ISO** target reports "This will create 1 ISO." / "%d ISO files". `S`

An erasable disc triggers the warning `EraseWarn` ("Erasable Disc", button
**Erase Disc**). Preference keys: `CDEraseFirst`, `CDLimitSize` (shared with Gift
CD). `S`

## 6. Progress and states

**Disc burning** – 21 write states (`WriteProgress::*`), including "Preparing to
write", "Erasing disc", "Writing… %.1f%% done", "Verifying…", "Finalizing disc",
"Disc is ready!", "Waiting for next disc", "Updating Backup Set", "Write
complete!" and an error "Error while writing CD" (English partly *inferred*). `S`

**Folder / disk-to-disk copy** – "Copying (%1$d/%2$d) files" → "Updating Backup
Info" → "Backup Complete". Background-task labels: "Backup in Progress", "CD in
Progress", "Preparing Files %d%%", "Not Enough Disk Space to Backup Files", "Disc
Done". `S`

Disc recognition uses writability codes `0x301`–`0x304` and format codes
`0xA1`–`0xFA`; their meanings were not decoded. `?`

## 7. Output inventory – what lands on the media

### 7.1 A backup **disc** (CD/DVD/ISO)

| Item | Content | Conf |
|---|---|---|
| Volume label / FS | `PICASA_CD`, ISO 9660 | S |
| `PicasaRestore.exe` | The restore program (1 091 912 B in the sample). | S |
| `Picasa Restore.app/` | Mac restore bundle. | S |
| `autorun.inf` | CRLF: `open=PicasaRestore.exe`, `icon=PicasaRestore.exe,0`, `SHELL=OPEN`. | S |
| `PicasaManifest.xml` | The file inventory (§8). | S |
| `$Application Data\…` | Copies of Picasa's own data, e.g. `Google\Picasa2\contacts\backup.xml`. | S |
| `[P]\…` | The pictures, with the tree below the picture root. | S |

`files.txt` is **not** on a real disc – it belongs to folder copies (§7.2). `S`

### 7.2 A **folder / disk-to-disk** backup: `files.txt`

`files.txt` (opened with mode `"w"`, 8 KB buffer) is the inventory of a copy made
to a *folder*:

```text
# Created on <date> by <user>
#
# version: <app version>
# platform: Windows 6_2
<path of picture 1>
<caption of picture 1 – empty line if none>
ft,<createdLow>,<createdHigh>,<modifiedLow>,<modifiedHigh>
<path of picture 2>

<path of hidden item>
hf,1
```

* One 3-line record per visible item: path, caption, `ft,…`. The four numbers are
  the two FILETIMEs of the file in hex (`%x`), from `GetFileAttributesEx`. The
  **backup** path writes the caption and **no** `ft,` line – the record keeps
  three lines with a blank. `S`
* A *hidden* item is `path` + `hf,1`. `S`
* The restore reader recognises prefixes `ft,`, `ft_abs,` (a dead record) and
  `hf,1`; the `ft,` timestamp is ignored when running under Wine or when the
  `platform` header is not "Windows". `S`
* Copying into an existing `files.txt` appends by **byte concatenation**. `S`

### 7.3 Name trap

`CThumbUI::FileSave::message` ("The program makes a backup copy of these files…")
belongs to the **Save edits** confirmation that keeps originals in
`.picasaoriginals`. It has nothing to do with Backup Pictures and is suppressed by
`DoNotAskFileSave`. `S`

## 8. `PicasaManifest.xml`

Written to the root of a backup disc.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<PicasaManifest version="2.1">
 <hiddenFiles>
  <file isHidden="YES"><path>[P]\Anna\secret.jpg</path></file>
 </hiddenFiles>
 <createdBy app="Picasa" appVersion="141.26" platform="Windows"
            platformVersion="6_2" date="3 Sep 2026 ..."/>
 <files pathstyle="Windows" datestyle="RFC822">
  <file created="…" modified="…" shouldRestore="NO" caption="…">
   <path>[P]\Anna\IMG_0001.JPG</path>
  </file>
 </files>
</PicasaManifest>
```

(The element nesting is the reconstructed shape; names and attributes are from the
writer and a real 49 KB sample.) Details:

* `appVersion` is the build number `141.259` formatted with `%2.2f` → **141.26**.
  `date` is an RFC 822-style date. `S`
* `shouldRestore` appears only as `"NO"` (213 of 235 files in the sample); absence
  means *restore*. Boolean parsing: `NO` / `FALSE` → false, anything else → true. `S`
* Path aliases: `[P]` = the picture root, `$Application Data` = the Picasa data
  directory; no alias for the disc root. `S`
* Encoding: UTF-8, CRLF, no BOM, one-space indentation, trailing line end. `S`
* An `appID` string exists in the binary but is never written. `S`

## 9. Edge rules

| Situation | Behaviour | Conf |
|---|---|---|
| Hidden pictures | Listed under `hiddenFiles` / `hf,1`; kept hidden on restore. | S |
| Folder in set deleted from disk | Not documented. | ? |
| Picture unchanged since last backup | Skipped (stamps equal). | S |
| Two sets | Independent stamps (`BKTag <set>-…`), so a picture can be up to date in one and not the other. | S |
| Removable media full | "Not Enough Disk Space to Backup Files" (folder copy), next-disc prompts (disc). | S |

## 10. Restore

On a backup disc, **`PicasaRestore.exe`** (auto-started by `autorun.inf`, or run
by hand) reads `PicasaManifest.xml` (or, for folder copies, `files.txt`) and copies
the files back to their original locations, honouring `shouldRestore`, the
`ft,` timestamps (Windows) and hidden flags, and restores the Picasa data under
`$Application Data`. The restore program's interface and conflict handling are not
documented in the sources. `S` for inputs, `?` for UI

## Open questions

1. Whether any **scheduled/automatic** backup exists (none found). `?`
2. Exact XML layout and numeric codes of `backups.xml` (`filter`, `type`). `?`
3. Behaviour of `PicasaRestore.exe`: UI, conflict handling, restore location
   choices, handling of the stamps in the ini after restore. `?`
4. Which of the unnamed media codes (`0x204`, `0x206`, `0x207`, `0x209`, `0x210`)
   map to which disc types. `?`
5. Whether the folder tick state of the backup view is persisted. `?`
