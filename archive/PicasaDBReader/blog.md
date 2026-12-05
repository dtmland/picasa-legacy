# How to Read Picasa 3.9 Databases and Extract Face Data

**Originally posted:** May 13, 2013

Retrieving information from Picasa is not straightforward. The software is fairly limited and does not provide a useful data export function.

The goal of this project is to extract the raw face-recognition information stored in the Picasa database:

- Person names
- Image filenames
- Face rectangles

## Database location

On Windows 7, Picasa stores its database under:

```text
C:\Users\<USERNAME>\AppData\Local\Google\Picasa2
```

This directory contains both `.pmp` and `.db` files:

- `.pmp` files store tabular database data.
- `thumbindex.db` maps image indexes to folder paths and filenames.

Each `.pmp` file contains one column of a database table. The filename follows this format:

```text
<table>_<column>.pmp
```

The Picasa database contains three tables:

| Table | Description |
| --- | --- |
| `albumdata` | Album information, including folders and face albums |
| `catdata` | Category data; typically nearly empty |
| `imagedata` | Image data, including face rectangles and album references |

## Reading PMP files

PMP files are binary files stored in little-endian format.

### PMP header

| Size | Description |
| ---: | --- |
| 4 bytes | Magic constant: `0x3fcccccd` |
| 2 bytes | Field type, as an unsigned short |
| 2 bytes | Constant: `0x1332` |
| 4 bytes | Constant: `0x00000002` |
| 2 bytes | Field type, as an unsigned short |
| 2 bytes | Constant: `0x1332` |
| 4 bytes | Number of entries, as an unsigned integer |

### Field types

| Value | Description |
| ---: | --- |
| `0x0` | Null-terminated string |
| `0x1` | Unsigned integer, 4 bytes |
| `0x2` | Microsoft Variant Time date, 8 bytes |
| `0x3` | Byte field, 1 byte |
| `0x4` | Unsigned long, 8 bytes |
| `0x5` | Unsigned short, 2 bytes |
| `0x6` | Null-terminated string |
| `0x7` | Unsigned integer, 4 bytes |

For more information about the PMP format, see [Picasa PMP Format](http://sbktech.blogspot.fr/2011/12/picasa-pmp-format.html).

The fields relevant to face extraction are:

| Table | Field | Purpose |
| --- | --- | --- |
| `imagedata` | `facerect` | Face rectangle coordinates |
| `imagedata` | `personalbumid` | Reference to the person's face album |
| `albumdata` | `token` | Album reference |
| `albumdata` | `name` | Person name |

## Decoding face rectangles

A face rectangle is stored as a 64-bit `rectangle64` value:

```text
0x67873bec9e1e933d
```

The value can be divided into four unsigned 16-bit integers:

| Component | Hex | Decimal |
| --- | ---: | ---: |
| 1 | `0x6787` | 26503 |
| 2 | `0x5678` | 15340 |
| 3 | `0x3b51` | 40478 |
| 4 | `0x4a89` | 37693 |

Each value represents a relative coordinate from `0` to `65535`.

To convert the components to relative coordinates, divide each one by `65535`:

| Relative coordinate | Result |
| --- | ---: |
| Top-left X | `0.4044` |
| Top-left Y | `0.2341` |
| Bottom-right X | `0.6176` |
| Bottom-right Y | `0.5751` |

For a `3264 x 2448` image, convert these relative coordinates to pixels:

| Coordinate | Calculation | Result |
| --- | --- | ---: |
| X1 | `0.4044 x 3264` | `1319` |
| Y1 | `0.2341 x 2448` | `573` |
| X2 | `0.6176 x 3264` | `2016` |
| Y2 | `0.5751 x 2448` | `1407` |

The resulting rectangle is:

```text
(1319, 573) -> (2016, 1407)
```

This tells us which face rectangles belong to an image, but it does not provide the image filename.

## Reading `thumbindex.db`

The `thumbindex.db` file contains the complete list of folders and files indexed by Picasa.

### Header

| Size | Description |
| ---: | --- |
| 4 bytes | Magic constant: `0x40466666` |
| 4 bytes | Number of entries, as an unsigned integer |

### Entry format

| Size | Description |
| --- | --- |
| Until null character | Null-terminated string containing a folder path or filename |
| 26 bytes | Unused content |
| 4 bytes | Image or folder index |

An entry is either:

- A folder, containing its complete path and the index `4294967295`, or
- An image, containing its filename and an index pointing to its parent folder.

Each line in `thumbindex.db` corresponds to the same image row in the `imagedata` table.

## Combining the database records

Merging `imagedata` with `thumbindex.db` associates an image row with a filename and face rectangles. However, the records still do not contain enough information to associate a rectangle with a person.

Picasa stores virtual image records for this purpose. For example, virtual image `268` may be linked to real image `266` and contain the face information for one person:

- One virtual image represents one person.
- The `266` rectangle contains all face rectangles identified in the image.
- The `268` virtual image contains the album reference needed to identify the person.

By reading the album reference in virtual image `268`, the application can associate that reference with a person and link the person to real image `266`.

## Java programs

The PicasaDBReader project includes two programs:

| Program | Purpose |
| --- | --- |
| `PMPDB` | Exports Picasa's PMP tables and `thumbindex.db` data to CSV files |
| `PicasaFaces` | Produces a human-readable CSV containing face information and optional thumbnails |

If ImageMagick's `convert` executable is available, `PicasaFaces` can create thumbnail images for all detected faces.

## Usage

### Export PMP tables

```bash
java -classpath ".:bin/:commons-cli-1.2.jar" \
  PMPDB \
  -folder "/path/to/PicasaDB/Picasa2/db3/" \
  -output ./OutputFolder
```

### Extract face information

```bash
java -classpath ".:bin/:commons-cli-1.2.jar:commons-io-2.4.jar" \
  PicasaFaces \
  -folder "/path/to/PicasaDB/Picasa2/db3/" \
  -output ./OutputFolder \
  -replaceRegex C: \
  -replacement /media/HardDrive \
  -convert /path/to/convert(.exe)
```

When `-convert` is supplied, ImageMagick creates face thumbnails in the output folder, organized into a folder for each person.

The `-replaceRegex` and `-replacement` options replace the original image paths stored in the database. For example, `C:` can be replaced with `/media/HardDrive` when Picasa's image locations differ from the system running the parser.
