# Timeline

> **Read this first.** The original Picasa Timeline is **not** a year/month
> bucketed grid with zoom levels. It is a **full-screen animated card carousel**
> of your *collections* (folders and albums) laid out along a curved track and
> ordered by date, with a date slider underneath. A card is a small stack of
> pictures from one folder or album; there is no per-day or per-month bucketing of
> individual photos. This page documents that original behaviour only.

Entered with **View ▸ Timeline** or **Ctrl + 5**. It shares one engine with the
*Flipbook* and *Big slideshow* ("qshow") modes. Related: the normal slideshow
([`viewer-and-slideshow.md`](viewer-and-slideshow.md)); the date *group headers* in
the folder list ([`library-and-folders.md`](library-and-folders.md) §8.2); the
search age slider ([`search-and-filtering.md`](search-and-filtering.md) §4). Those
are **different features** that are easy to confuse with the Timeline.

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141.259 unless stated) / Windows
Sources: [PPY:picasa-idorend-viselkedes.md], [PPY:picasa-idorend-bemutato-kutatas.md]
         (§38.2.x), [PPY:picasa-menu-parancsok-viselkedes.md] (§41),
         [PPY:picasa-hasab-csoportfejlecek.md],
         [WEB] https://sites.google.com/site/picasaresources/picasa/keyboard-shortcuts
```

Confidence tags: [`../00-conventions-and-sources.md`](../00-conventions-and-sources.md).
`M` in the source column means *measured on the running program* (screen captures
and instrumented runs); `S` means read from the decompiled code. All numbers are
for 3.9.141.259. The two source files are very large (≈ 1 MB each) because they
record the investigation; only the settled behaviour is summarised.

## 1. Entry, exit and guards

| Item | Behaviour | Conf |
|---|---|---|
| Entry | `View ▸ Timeline` (menu command `0x9ccc`) or **Ctrl + 5** ("View your timeline"). | V[WEB] / S |
| Toolbar button | `thumbui/timelinebutton` exists but is **hidden** in the main window (`m_hidden`); the visible toolbar slideshow button is the normal slideshow. | S |
| Handler | Core handler `0x005e8a70` = `MakeTimeline`; progress text "Preparing timeline…". The same handler serves **Flipbook** (`MakeFlip`, "Preparing flipbook…") and **Big slideshow** (`BigSlideshow2`). | S |
| Guard | Refused with the message **"You must have images in the Picture Tray to do this."** (`IDS_MUST_SELECT`) when there are no images / the collection list is empty / the filtered record list is empty. | S |
| Exit | **Esc** or the **Exit** button (`oneup/exit`) closes the qshow host window (`WM_CLOSE`, `0x00983270`). | S / M |
| After exit | The library shows the focused card's folder selected (usually its first photo too). From an *album* card (e.g. Recently Updated) the folder view returns with the photo selected. After *Space* then *Esc* two measurements showed only the folder selected. | M |
| Registry | `Preferences\BigSlideshow2` (default 1) selects the new engine; colour depth 16/32. | S |

The `Ctrl+O` toggle in the qshow window, and hidden `Ctrl+F` / `Ctrl+B`, are gated
by a flag (`[0x00d67849]`) that is off in the normal program. `S`

## 2. The stage

The timeline draws on a **black full screen**. In the middle sits a **panel 480 px
high** and `round(480 × W / H)` wide (the screen aspect): measured **600 × 480**
on 1280 × 1024 and 852–853 × 480 on 1920 × 1080 (`0x007fa730`). The inner layers
fade in over about **1 s** after the entry; the panel frame stays fixed. On close
the panel darkens over ~1 s to black before the library repaints. No progress
indicator was seen with six cards. `S` / `M`

Layers, back to front: **background** (the focused picture, greyed and
auto-enhanced, with the `overlays/overlay` layer, cross-fading when focus changes)
→ **card strip** on the track → **captions and leader line** (top right /
bottom left) → **date slider** → four **buttons** (Exit, ◀, ▶, slideshow
`startbutton`).

## 3. What a card is

* One **card per collection row** of the left list whose state is *normal row*
  (code 2): folders, virtual albums (such as **Recently Updated**) and user albums
  – minus categories or super groups that are **collapsed** and minus
  tree-view-only folders. An **empty** user album gives no card. `S`
* A card is a **stack** of up to about **four** pictures, each sheet slightly
  rotated; the pictures come from the collection (which ones: see Open
  questions). The source size is **≥ 640 px** (requested size 2276 → 640 px
  threshold), i.e. **not** the 256 px grid thumbnails. `S`
* The thumbnail level of detail used while animating is
  `lod = clamp(floor(log2(scale × 1.2)), 0, max_lod − 1)`. `S`

### 3.1 Order and the date of a card

Cards are sorted by the collection's **stored date** (`albumdata_date`, an OLE
double in local time) **ascending** – oldest first, left/back; newest last,
right/front. The merge is stable; equal dates are broken by category priority,
category name, classification (virtual → user album → face album), then name. `S`

| Collection | Its date | Conf |
|---|---|---|
| Folder | The **earliest picture time** at the moment the folder first entered the database (metadata date, file time as fallback), then constant. | S / M |
| Virtual row (Recently Updated) | Its creation time. | S |
| User album | The album's own `date=` ([`albums-and-collections.md`](albums-and-collections.md) §2.2). | I |

Measured: in a sample library the stored date equalled the earliest picture time
in **86.0 %** of folders. A fixture whose EXIF date was **2021-08** and whose file
time was 2023 produced the caption "**August 2021**" – the EXIF date wins over the
file time. `M`

## 4. The track and the focus

All cards sit on one **cubic rational Bézier curve** whose four control points are
read from `runtime\bezier.txt`. Card *i* has the curve parameter

`t_i = i · S + O`  with  `S = 0.05` (stored as the float 0.05 = 0.04999999888…)

and `O` the current scroll offset (so consecutive cards are 0.05 of the curve
apart). At each parameter the curve gives a centre `(X, Y)` (fractions of the
stage rectangle) and a **scale factor `Z`** (1.0 = full size). `S`

* **Visible** when `Z > 0.1`; drawn size = card size × `Z`; centre =
  `(W · X, H · Y)` (`W`, `H` = stage size). `S`
* **Depth fade**: `u = max(0, (1/Z − 1) / 9)`, `fade = u^1.5`,
  `alpha = round((1 − fade) × 256)`; at `Z = 0.1` alpha is 0. `S`
* **Focus**: the *focus rest position* is `X ≈ 0.666` (`t* = 0.9358`). Older cards
  shrink toward the back-left, newer cards sit to the right. The first collection
  therefore has cards only on its right, the last only on its left. `S`
* The card nearest `X = 0.666` is the **focused** card; it supplies the title, the
  date and the background. `S`

## 5. Motion

| Rule | Value | Conf |
|---|---|---|
| Velocity damping | `V ← V × 0.95` per step | S |
| Stop condition | `abs(V) ≤ S × 0.01 = 0.0005` and no animation running | S |
| On stop | The strip **snaps** so the card nearest `X = 0.666` is focused; title/date swap and the background cross-fade start. | S |
| Step transition | Left/Right arrow: ≈ **1.4 – 1.5 s** on screen. | M |
| Panning | Dragging the background gives **inertial** panning (speed × 0.95 + dx × c). | S |
| Click on a card | Animates to that card. | M |

A random "scatter" routine exists in the code, gated by the hidden
`Ctrl+F` / `Ctrl+B` flag; the normal Timeline does **not** scatter. `S`

## 6. Captions and the leader line

| Element | Content and placement | Conf |
|---|---|---|
| Header, line 1 | **Collection name**, top right, at *y* = 130; right-aligned at `x = W − 90 − textWidth`. | S |
| Header, line 2 | **Month and year** of the card, at *y* = 158, format `%s %d` (e.g. "**May 2009**"). | S |
| Style | 1 px black shadow; fonts *HelveticaNeue MediumCond* / *Condensed*. | S |
| Bottom-left caption | The collection name and the **date-time of the focused picture**, e.g. `2009_majus` / `2009-05-14 10:00`. | S / M |
| Leader line | A 10-point Bézier from the caption to the top of the focused card: `P0 = (A − 16, B)`, `P1 = P0 + (0, 50)`, `P2 = P3 − (0, 50)`, `P3 = (card centre x, card top − 20)`. | S |

(`A`, `B` = the caption anchor point.)

## 7. The date slider

A bar at the bottom of the stage:

| Part | Resource | Size |
|---|---|---|
| Bar | `overlays/timeline` | 245 × 7 |
| Thumb | `sliderthumb` | 25 × 23 |
| Dots (one per card) | `timelinedot` | 7 × 8 / 7 × 11 |

* **End labels** = the month-year of the **first** and **last** card, e.g. "May
  2009" … "November 2026". `S`
* **Logarithmic scale.** The dot of card *i* is at `A[i] / A[n−1]` of the bar
  length, where `A` is the cumulative sum of `ln(1 + dayGap)` between the cards'
  dates **after rounding each date to the first of its month**. Cards of the same
  month share one position. `S`
* If `A[n−1] = 0` (a single card, all cards in the same month, or all undated)
  there is no guard: the division gives NaN and **no dots are drawn**. `S`
* **Dragging** the thumb, or pressing the bar (hit test `0x007fdd00`), selects the
  **nearest card by index** and updates the header caption immediately; the strip
  **animates to the card only when the mouse button is released**
  (`0x007fd770` → `0x007fd0c0`). `S` / `M`
* No hand cursor over the bar or thumb; only the four buttons show one. `M`

Example of the scale: three cards dated Jan 2010, Feb 2010, Jan 2020 give gaps of
31 and 3 621 days → `A = 0, 3.47, 11.66`; dots at 0 %, 30 %, 100 %. The first
two are close; the ten-year gap fills most of the bar. `I` (worked from the
formula)

## 8. Controls

| Input | Action | Conf |
|---|---|---|
| **←** / **→** | One card toward the older / newer side (≈ 1.4 s transition). | M |
| **↑** / **↓** | Handled in the binary; effect not measured. | ? |
| **Home** / **End** | No visible effect was measured. | M |
| Click a card | Focus it. | M |
| Drag the thumb / the bar | Choose a card by date; animates on release (§7). | S |
| Drag the background | Inertial panning. | S |
| **Exit** button / **Esc** | Close the Timeline (§1). | S |
| **Space** | 1st press: opens the **One-Up viewer** on the card's first picture, **paused** (counter e.g. "1/7" in the control strip); 2nd: **starts** the slideshow; 3rd: **pauses**. | M |
| `startbutton` | Same as starting a slideshow. | S |
| **Ctrl + Space** | No visible effect (sets an internal flag at `+0x3ba`). | M |

Slideshow timing: `Preferences\SlideshowEffectTime` (default **3 s**);
`SimpleSlideshow` = 1. See [`viewer-and-slideshow.md`](viewer-and-slideshow.md).
Mouse and keyboard conventions overall: [`../gui/keyboard-shortcuts.md`](../gui/keyboard-shortcuts.md).

## 9. Empty and edge cases

| Case | Result | Conf |
|---|---|---|
| No images | "You must have images in the Picture Tray to do this." | S |
| One card (or all cards in one month) | `A[n−1] = 0`: NaN position, no dots drawn (§7). | S |
| Undated collections | All sharing the same date key; the slider has no dots. | S |
| Collapsed category | Its cards are omitted. | I |

## 10. Not the Timeline

| Feature | Where | Why it is confusable |
|---|---|---|
| Group headers in the folder list: year `"%ld"` and "Updated <Month Year>" | [`library-and-folders.md`](library-and-folders.md) §8.2 | It *is* date bucketing – but of the folder list. |
| *Filter by date range* slider | [`search-and-filtering.md`](search-and-filtering.md) §4 | A date control, but a rolling age filter on pictures. |
| Slideshow / Flipbook / Big slideshow | [`viewer-and-slideshow.md`](viewer-and-slideshow.md) | Share the `MakeTimeline` handler. |

## Open questions

1. How a card chooses its 3–4 pictures (the chain from the qshow token to the
   `thumbindex` records is not decoded). `?`
2. First-slideshow transition after *Space*; why *Space then Esc* sometimes
   selects only the folder. `?`
3. The `[0x00d67849]` gate and the hidden `Ctrl+O/F/B` behaviours. `?`
4. Up/Down arrows, Home/End in the binary. `?`
5. Whether the original ever bucketed by *year/month/day* in another view (the
   sources show none; the seed notes' "zoom levels" are not supported). `?`
