# `contacts.xml` – the people list

`contacts.xml` is the master list of **named people** (contacts). A face
rectangle in a photo refers to a person only by a 64-bit **contact id**; this
file – together with the redundant copies in the `.picasa.ini` files and the
`albumdata` table – is where the id becomes a name.

```text
Status:     Draft (one observed real shape; one inferred alternative)
Applies to: Picasa 3.x
Sources:    [P3M] [FBU] [PPY:pmp-database.md, picasa-arcfelismeres.md] [OBS]
```

## 1. Location and optionality

| Item | Location |
|---|---|
| Live file | `<profile>\contacts\contacts.xml`, e.g. `%LocalAppData%\Google\Picasa2\contacts\contacts.xml` (see [`profile-directory.md`](profile-directory.md)) `V[P3M,PPY]` |
| Backup copy | Picasa's backup feature writes it as `backup.xml`; the loader accepts either file name `S[PPY]` |
| Optional | Many installations never create it, for example when no Google account was ever linked. **A missing file is not an error** – the same names are present in `[Contacts2]` of every `.picasa.ini` that has tagged faces `V[FBU,P3M]` |

Do not treat the file as the only source of truth. FBU's discussion notes that
face import works from the ini files alone; the file is the *most accurate*
source because the ini copies can be partial or inconsistent `S[PPY]`.

## 2. Observed shape

```xml
<contacts>
  <contact id="99b4c1ce30280815"
           name="Ada Example"
           display="Ada"
           modified_time="2011-12-12T15:09:12+01:00"
           local_contact="1">
    <subject user="" sync_enabled="0"/>
  </contact>
</contacts>
```

(The values above are synthetic.)

| Part | Meaning | Conf |
|---|---|---|
| root `<contacts>` | container, no attributes | V |
| `<contact>` | one person | V |
| `id` | **16 hex digits** – the 64-bit contact id used in `faces=` (`rect64(…),<id>`), as the key in `[Contacts2]`, and as the value of `albumdata_albumcontactids` (9 of 9 matched in a real catalogue) | V[P3M,PPY] |
| `name` | full name, as shown in the People view | V |
| `display` | nickname / short name; may be absent | S[P3M] |
| `modified_time` | ISO 8601 with a numeric UTC offset | V |
| `local_contact` | `1` = exists only on this machine (no Google account link); `0` for synced contacts | V[PPY], S for `0` |
| `<subject user="" … sync_enabled="0\|1"/>` | account link block, present in P3M's description; other attributes exist but were elided in the sources | S[P3M] |

Names and display names are XML-escaped as usual (`&lt;Name&gt;`). Attribute
values are UTF-8.

The special person id **`ffffffffffffffff`** is *not* a contact: in `faces=` it
marks a face the user **ignored**, and it never appears in `contacts.xml` (see
[`picasa-ini.md`](picasa-ini.md#74-faces) and
[`../features/faces-and-people.md`](../features/faces-and-people.md)). Older
community notes (the FBU thread) call it an unconfirmed suggestion; a live
measurement on Picasa 3.9.141 contradicts that.

## 3. A second, inferred shape

The executable's string table contains Atom/`gphoto` names that suggest an
alternative, feed-like representation used for synced Google contacts:

```xml
<feed xmlns="http://www.w3.org/2005/Atom"
      xmlns:gphoto="http://schemas.google.com/photos/2007">
  <entry>
    <gphoto:personid2>b8e4117cf1d6615b</gphoto:personid2>
    <gphoto:fullname>Ada Example</gphoto:fullname>
    <gaia_id>1234567890</gaia_id>
  </entry>
</feed>
```

`personid2` plays the role of `id`, `fullname` the role of `name`, and `gaia_id`
is a Google-account identifier. This form was **never seen in a real file**
`?` – it is inferred from strings only. A tolerant reader may accept it; a writer
should not produce it.

## 4. Relationship to other copies of the same data

| Where | Form | Notes |
|---|---|---|
| `contacts.xml` | `id`, `name`, `display` attributes | master list; ids are **install-local** |
| `.picasa.ini` `[Contacts2]` | `<id>=<Name>;;` | one copy per folder with tagged faces; written *before* the `faces=` line that uses it `S[PPY]` |
| `.picasa.ini` `[Contacts]` | `<id>=<user>_lh,<remote id>` | Google/web-album link; see [`picasa-ini.md`](picasa-ini.md) |
| `albumdata` rows | token `]facealbum:<n>`; `albumcontactids` column holds the contact id | the database's own person albums |
| image `faces`, `deferredface` | `rect64(…),<id>` | refers to the id only |
| `deferredregion` | `rect64(…),<Name>` | snapshot with the **display name at tagging time**; not rewritten on rename |

**Merging between machines:** contact ids are generated per installation, so a
fresh Picasa that reads foreign ini files creates its own contacts. Match people by
**name**, not by id, when merging libraries (P3M does this) `S[P3M,PPY]`.

## 5. Reading and writing rules

* Parse with any XML parser; accept unknown attributes and child elements and
  keep them when you write the file back.
* Missing `name` → treat the id as unknown (P3M prints `unknown`).
* Duplicate ids: the last `<contact>` wins in P3M's dictionary; no
  source says what Picasa itself does `?`.
* When writing, keep the attribute order and the `<subject>` children of
  contacts you did not change. Do not invent a new id for an existing person; for
  a new local person generate 16 random hex digits and set `local_contact="1"`
  (Picasa's own generation algorithm is not documented `?`).
* **Do not modify the file while Picasa is running**; it holds the list in memory
  and rewrites it.

## 6. Implementation

* Python: [`picasa_legacy.contacts`](../../implementations/python/src/picasa_legacy/contacts.py)
  – `Contacts.load/parse/save`, `name_of(id)`, preservation of unknown
  attributes and child elements. The People view in
  [`PicasaDb`](../../implementations/python/src/picasa_legacy/db.py) offers the
  `albumdata` side of the mapping.
* Prior art: `archive/picasa3meta/picasa3meta/contacts.py` (read-only id → name
  dictionary).

## Open questions

* `?` The complete attribute set of `<subject>` for synced contacts and the
  semantics of any further child elements.
* `?` Whether Picasa ever writes the Atom form.
* `?` The id generation algorithm.
