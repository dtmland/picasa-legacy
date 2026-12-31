# Picasa Web Albums integration and its shutdown

Picasa 3 was designed as the desktop half of a pair: the Picasa desktop
application and **Picasa Web Albums** (PWA), Google's online photo-sharing
service. This page documents what the integration did, which parts of it are
still visible in the desktop program and in local files, and what stopped
working when Google retired the service. The service no longer exists; every
online behaviour below is historical.

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY], [WEB], [OVW]
```

Evidence: [`PPY:picasa-fo-ablak-elrendezes.md`] (Options > Web Albums tab, section
8 and the `LastUserESState` analysis), [`PPY:picasa-ini-format.md`] (`_lh` keys),
[`PPY:picasa-menu-parancsok-viselkedes.md`], [`PPY:picasa-feltolteskezelo.md`].
Confidence tags: [`../00-conventions-and-sources.md`](../00-conventions-and-sources.md).
Related pages: [`export-and-sharing.md`](export-and-sharing.md) (upload manager,
other publishing paths), [`faces-and-people.md`](faces-and-people.md) (name tags),
[`../storage/picasa-ini.md`](../storage/picasa-ini.md).

## 1. Timeline (web-verified)

| Date | Event | Conf | Source |
|---|---|---|---|
| 2002 | Picasa created by Lifescape (an Idealab incubation) | S | WEB: <https://en.wikipedia.org/wiki/Picasa> |
| July 2004 | Google acquires Picasa and makes it freeware | S | same |
| 6 June 2006 | Picasa Web Albums first appears (leaked); 250 MB free space, raised to 1 GB on 7 March 2007 (the latter marked "citation needed" there) | S | WEB: <https://en.wikipedia.org/wiki/Picasa_Web_Albums> |
| 2 September 2008 | Face recognition (Neven Vision technology, acquired 15 Aug 2006) launched on Picasa Web Albums (the later *Name Tags* feature builds on it, I) | S | WEB: <https://en.wikipedia.org/wiki/Picasa> |
| 12 February 2016 | Google announces it will retire Picasa in favour of Google Photos: the desktop application is unsupported from **15 March 2016** (keeps working, no updates); photos on the web transition to Google Photos on **1 May 2016** | V | WEB: <https://googlephotos.blogspot.com/2016/02/moving-on-from-picasa.html>; <https://uk.pcmag.com/software/75215/say-farewell-to-googles-picasa> |
| 15 March 2016 | End of support for the Picasa desktop application; no longer offered for download | V | WEB: <https://support.google.com/picasa/answer/6383491> |
| after 1 May 2016 | Picasa Web Albums begins to be retired; albums can be viewed and edited in Google Photos (without photo tags, comments and +1s) | V | same help page |
| 26 March 2018 | Google adds an update: the Picasa desktop application "will no longer work online" - no upload or download of photos and videos, no creation of online albums, no deleting of online items | S | WEB: <https://googlephotos.blogspot.com/2016/02/moving-on-from-picasa.html> (update note, via search snippet) |
| January 2019 | The **Picasa Web Albums Data API** and the **Picasa Slideshow Widget** are deprecated; applications that use the API stop working | V | WEB: <https://support.google.com/picasa/answer/6383491> (the later wording of the page is in the past tense) |

Notes on the dates:

* A secondary article states the API went away on **15 March 2019** (it also
  quotes the Google Photos Library API launch at I/O 2018 as the replacement)
  [WEB: <https://www.volcengine.com/article/897506>]. Google's own help page
  says only "January 2019", so the day is `?`.
* The replacement for programmatic access is the **Google Photos Library API**
  (2018); the desktop program never used it.
* The full history of the Picasa product is on
  [`../overview/history-and-versions.md`](../overview/history-and-versions.md).

## 2. What the desktop integration did

This section describes the original feature set as far as it is recorded in the
analysed binary, its resources and local files. Behavioural details that need
the live service (exact wire protocol, error codes) are `unknown`.

### 2.1 Account and sign-in

* Sign-in was a Google (Gaia) account sign-in from the Picasa window; a 2010
  tutorial describes a "Sign in to Web Albums" link at the top right of the
  Picasa window, then the Gmail account details, after which the Gmail address,
  "Web Albums" and "Sign Out" appear [S, WEB:
  <https://gilsmethod.com/upload-pictures-picasa-web-albums>].
* The Options > Network tab holds proxy credentials, "Automatically detect
  network settings" and a network log level (`LogLevel`, default 2, log file
  `network.log`) used by all online features [S, PPY:picasa-fo-ablak-elrendezes.md].
* The tab and several menu labels switch between "Picasa Web Albums" and
  "Google Photos" at run time, depending on a Gaia client state bit cached in
  `Preferences\LastUserESState` (see 2.5).

### 2.2 Uploading and "Sync to Web"

| UI element | Meaning | Conf |
|---|---|---|
| `Tools > Upload to Google Photos` (`ID_TOOLS_UPLOAD`, `0x9df7`) | upload the selection; the same command reads "Upload to &Picasa Web Albums..." on installs where the state bit is 0 | S |
| Photo Tray upload button (`thumbui/webupload-label`) | "Upload to Google Photos" | S |
| `Tools > Batch Upload...` (`0x9d3a`) | upload several folders | S |
| `Tools > Upload to a Collaborative Web Album` (`ID_TOOLS_COLLAB`, `0x9df9`) | upload into a shared album | S |
| `Tools > Upload to YouTube` (`ID_TOOLS_YOUTUBE`, `0x9df8`) | video upload, see [`movie.md`](movie.md) | S |
| Folder header: "Sync to Web", "Online options", "View on Web", "Stop syncing changes to the web" | per-folder sync switch (`ebsync0/1`, `websync0/1`, `sync_options`, `view_online`, `pwa_button`, `share`) | S |
| `acquirepanel` | "Add people to share albums with", "Nobody", "Share with:", "Upload" | S |
| `thumbui/webview` | filter "Show uploads to web albums only" | S |
| `Tools > Delete empty online albums...` | cleanup of empty online albums | S |
| Upload Manager (`Tools > Upload Manager...`) | queue; see [`export-and-sharing.md`](export-and-sharing.md) | S |

When an upload is started, a dialog asked for the album title and its
**visibility**: *Public*, *Unlisted* or *Sign-in required to view* [S, WEB:
<https://gilsmethod.com/upload-pictures-picasa-web-albums>, a tutorial from May
2010]. The Picasa share dialog strings recorded from the binary include "Share
Photos" and "Ready to share an album" in the chooser that also offers Gmail
(`ChooseMail::GPhotoShare`, `CChooseEmailDialog::albumshare`) [S].

**Direction of sync.** The sources show only that picture lists and metadata
were pushed from the desktop (the `Sync to Web` switch, the `PWASyncOrder`
preference) and that web albums could be downloaded (section 2.4). Whether web-side
edits flowed back automatically (two-way sync) is **unknown**.

### 2.3 Options > Web Albums tab

Eight tabs exist in Options; this one is labelled "Google Photos" instead of
"Web Albums" when the Gaia state bit is set [S]. Controls and their preferences
(all under `HKCU\SOFTWARE\Google\Picasa\Picasa2\Preferences\`):

| Control (English string) | Key | Default | Conf |
|---|---|---|---|
| "Default upload size:" with 5 items: Original size (slowest upload) / Best for web sharing (2048px) / Recommended: 1600 pixels / Medium: 1024 pixels (for sharing) / Small: 800 pixels | `PWADefaultSize` (Google variant `PWADefaultSizeES`) | 1600 (ES: 2048) | S |
| "When syncing large files, upload previews first" | `PWAStriped` | 0 | S |
| "Preserve original image quality (uses more storage)" | `PWAUseHiQualityJPEG` | 0 | S |
| "Syncing:" - "Sync starred photos only" | `PWAStarred` | 0 | S |
| "Don't confirm every sync (use the above settings)" | `confirmsync::disable` | 0 | S |
| (no control) sync order | `PWASyncOrder` | 1 | S |
| (no control) share access | `PWAShareAccess` | 0 | S |
| Name Tags: "Include with photo uploads" | `FREnableUploads` | 1 | S |
| "Add a watermark for all photo uploads:" + text (hint: "Stamp photos with your name, a web domain, or a copyright notice.") | `haswatermark`, `PWAWatermark` | off | S |
| Name Tags tab: "Upload people album thumbnails to Google Contacts" (hidden) | `uploadcontactphotos` | - | S |

The watermark text uses the same drawing code as *Export to Folder* (see
[`export-and-sharing.md`](export-and-sharing.md)). Layout of the tab:
[`../gui/options-dialog.md`](../gui/options-dialog.md).

### 2.4 Downloading and importing

| Item | Behaviour | Conf |
|---|---|---|
| `File > Import from Picasa Web Albums...` (`ID_GETMYSTUFF`) | download the user's online albums into a local folder | S |
| `picasa://downloadfeed?url=` | the URL handler behind the album page's "Download album" link | S |
| Category | downloaded albums appear under the category `Downloaded Albums` (resource `IDS_WEBCAT`); the local folder's `.picasa.ini` has `P2category=Downloaded Albums~<otheruserid>` | S |
| `Tools > Download Name Tags from Picasa Web Albums` (`ID_TOOLS_DOWNLOAD_FACES`, `0x9e10`) | present in the binary but removed from the menu every time it opens (the binary calls `RemoveMenu` unconditionally) | V |
| People data | `[Contacts]` entries `<person_id>=<user>_lh,<hex_id>` link a local person to the account contact | S |

### 2.5 State bit `LastUserESState`

A run-time predicate asks the Gaia client for an account state bit ("ES"; the
abbreviation is not explained in the sources) and caches the answer in
`Preferences\LastUserESState`; true gives the Google Photos wording ("Google
Photos" tab and menu text, `Upload album to Google Photos` tooltip), false the
Picasa Web Albums wording. With the key absent and no usable Gaia client the
value is 0 [S, PPY:picasa-fo-ablak-elrendezes.md]. The behaviour in a fresh
profile was not measured (`?`).

## 3. Local data written by the integration

### 3.1 `.picasa.ini`

| Key | Scope | Meaning | Conf |
|---|---|---|---|
| `<user>_lh=<decimal 64-bit>` | `[Picasa]` section (folder) | web id of the uploaded album; the key name carries the account name, e.g. `joedoe_lh=5620038667642797505` (synthetic example) | S |
| `IIDLIST_<user>_lh=<16 hex digits>` | per photo section | 64-bit web image id; second most frequent key in the reference corpus (6,045 occurrences in 859 files) | S |
| `[.album:<token>]` with `name`, `token`, `date`, `description`, `location`, `<name>_lh` | virtual albums | user albums; `<name>_lh` links them to the web album | S |
| `P2category=Downloaded Albums~<otheruserid>` | `[Picasa]` | album downloaded from another user's web albums | S |
| `[Contacts]` `<person_id>=<user>_lh,<hex_id>` | contacts | local person linked to an account contact; local-only people live in `[Contacts2]` as `<person_id>=Name;;` | S |

Picasa writes the keys with the generic ini writer (`[%s]`, `star=yes`,
`caption=%s`, `keywords=%s`, `crop=rect64(%s)`, `IIDLIST_%s=%s`). The `_lh`
suffix meaning is `unknown`. Readers must preserve unknown keys byte for byte;
see [`../storage/picasa-ini.md`](../storage/picasa-ini.md) for the format.

### 3.2 Category table

The database holds the built-in categories (`db3\catdata_name.pmp`, 20 rows in
the sample, built-ins first): `Labels`, `Projects (internal)`, `Folders on Disk`,
`Web Albums`, `Web Drive`, `Exported Pictures`, `Other Stuff`, `Hidden Folders`
(index 7), `People`, then user collections [S, PPY:picasa-menu-parancsok-viselkedes.md].
A resource-string view of the same list (My Albums, Folders on Disk, Exported
Pictures, Labels, From Hello, Downloaded Albums, Other Stuff, Edited Pictures,
Hidden Folders, Projects (internal)) also exists [S]; the exact relation of the
two lists is `?`. A folder belongs to exactly one category. See
[`albums-and-collections.md`](albums-and-collections.md).

## 4. The web APIs (history)

| API | Notes | Conf | Source |
|---|---|---|---|
| Picasa Web Albums Data API (Google Data protocol / AtomPub) | REST feeds at `https://picasaweb.google.com/data/feed/api/user/default` (album list) and `.../albumid/<id>` (photo list); `GData-Version: 2`; media posted as Atom entries; protocol guide at `https://developers.google.com/picasa-web/docs/2.0/developers_guide_protocol` | S | WEB: <https://gist.github.com/thewheat/11448eefffe701aab5d6ace8c7f98836>, <https://www.w3tutorials.net/blog/picasa-api-nodejs/> |
| Picasa Slideshow Widget | embeddable slideshow, deprecated together with the API | S | WEB: <https://support.google.com/picasa/answer/6383491> |
| Desktop client protocol | the client used its own Gaia sign-in and uploader endpoints; they are not documented in the sources | ? | - |
| Google Photos Library API | the supported successor for third-party access (2018) | S | WEB (secondary) |

Whether the desktop client itself used the public Data API is `unknown`; the
binary references its own hosts (for example `uploader.picasa.com`, used for
the Froogle link) and a hidden *replication* panel (the `publish` panel's
`replication_group`: "Upload All" options for access and size).

## 5. What stopped working

All items are `I` (inferred from the shutdown announcements and the removed
service) unless marked.

| Feature | State today | Conf |
|---|---|---|
| Sign in, Upload, Batch Upload, collaborative albums | Fail: "Picasa no longer works online" - cannot add or sync albums or photos | S (Google help 6383491) |
| Sync to Web, View on Web, Online options | Dead | I |
| Import from Picasa Web Albums, album downloads, `picasa://downloadfeed` | Dead; the service has been shut down | I |
| Name Tags sync with Web Albums; people thumbnails in Contacts | Dead (the menu item for downloading is already hidden in 3.9.141) | S/I |
| Upload Manager queue for web items | Starts but cannot complete | I |
| Email via the built-in Gmail composer | Dead (cookie-based Gmail login) | S/I |
| YouTube upload, Blogger/BlogThis!, Froogle printer-supplies link, Order Prints | Dead or discontinued (see [`export-and-sharing.md`](export-and-sharing.md), [`print.md`](print.md)) | I |
| Everything local (folders, `.picasa.ini` keys, `_lh`/`IIDLIST_*` values, categories) | Unaffected; web ids remain as inert data | S |

Google's guidance after the shutdown was to use Google Photos; photos already
synced to Picasa Web Albums were already available there, but not tags,
comments and +1s [S, WEB: <https://support.google.com/picasa/answer/6383491>].

## Open questions

1. Was Picasa's "Sync to Web" strictly one-way (desktop to web) or did it pull
   caption/tag changes back? No available source shows the protocol.
2. Exact day the Picasa Web Albums Data API stopped answering (Google: "January
   2019"; one secondary source: 15 March 2019).
3. Meaning of the `_lh` suffix and how the 64-bit ids are formed.
4. Behaviour of `LastUserESState` in a fresh profile.
5. Whether the desktop uploader used the public GData endpoints or private ones.

## Screenshots (planned)

* `gui/screenshots/options-web-albums-tab.png` - Options > Web Albums
  (and the "Google Photos" variant).
* `gui/screenshots/folder-header-sync-to-web.png` - header with "Sync to Web".
* `gui/screenshots/upload-dialog.png` - upload dialog with visibility choices
  (needs a profile from the service era).
