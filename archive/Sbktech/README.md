# The Picasa `.pmp` Format

Notes on Picasa's internal databases, based on Picasa for Mac OS, version **3.9.0.522**. These notes describe information that was not readily available elsewhere. If you have more information about this file format, please share it.

## Database Location

On macOS, the database files are located in:

```text
$HOME/Library/Application Support/Google/Picasa3/db3
```

Equivalent locations exist on other platforms. The directory contains database files with a `.pmp` suffix.

Files with a `.db` suffix hold thumbnails for groups of images. They use the standard Windows `thumbs.db` format.

## Tables and Fields

Each `.pmp` file represents a field in a table. Files belonging to the same table share a prefix. For example:

```text
$ ls -1 catdata_*
catdata_0
catdata_catpri.pmp
catdata_name.pmp
catdata_state.pmp
```

The file ending in `_0` is a marker identifying the table. Each `.pmp` file with the same prefix represents a field in that table. For example, `catdata_state.pmp` contains the `state` field for the `catdata` table.

All files start with the four magic bytes `0xcd 0xcc 0xcc 0x3f`. Marker files ending in `_0` contain only these bytes.

PMP files use little-endian byte order rather than the usual network byte order (big-endian). The values below are written as little-endian values, so their bytes appear reversed in a hex dump.

## Header

| Size | Field | Description |
| --- | --- | --- |
| 4 bytes | Magic | `0x3fcccccd` |
| 2 bytes | Field type | Unsigned short |
| 2 bytes | Constant | `0x1332` |
| 4 bytes | Constant | `0x00000002` |
| 2 bytes | Field type | Unsigned short; identical to the first field-type value |
| 2 bytes | Constant | `0x1332` |
| 4 bytes | Number of entries | Unsigned int |

The header is followed by `number-of-entries` records. Their format depends on the field type:

| Type | Record format |
| --- | --- |
| `0x0` | Null-terminated strings. It is unknown whether Unicode is supported. |
| `0x1` | Unsigned integer, 4 bytes |
| `0x2` | Date, 8-byte double in Microsoft's Variant Time format |
| `0x3` | Unsigned byte, 1 byte |
| `0x4` | Unsigned long, 8 bytes |
| `0x5` | Unsigned short, 2 bytes |
| `0x6` | Null-terminated string (possibly CSV strings) |
| `0x7` | Unsigned int, 4 bytes |

### Date Values

Variant Time stores the number of days since midnight on December 30, 1899. Fractional values represent fractions of a day; for example, `3.25` represents 6:00 a.m. on January 2, 1900. Negative values represent days before December 30, 1899, but the Picasa user interface prevents dates earlier than December 31, 1903.

## Record Indexing

Entities are indexed by their record number in each file. For example, reading record 7273 from all files named `imagedata_*pmp` gives the fields for entity `#7273` in the `imagedata` table.

Not every field file for a table necessarily contains the same number of records. The underlying library is expected to return the equivalent of `undefined` when reading a record beyond the end of a field file.

## Example Output

A small Java program for dumping `.pmp` file contents is included below. Compile it and run it against one or more `.pmp` files:

```sh
javac -g -d . Read.java
java Read "$HOME/Library/Application Support/Google/Picasa3/db3/catdata_name.pmp"
```

Example output:

```text
/Users/kbs/Library/Application Support/Google/Picasa3/db3/catdata_name.pmp:type=0
nentries: 10
[0] Labels
[1] Projects (internal)
[2] Folders on Disk
[3] iPhoto Library
[4] Web Albums
[5] Web Drive
[6] Exported Pictures
[7] Other Stuff
[8] Hidden Folders
[9] People
```

## Java Example

```java
import java.io.*;
import java.util.*;

public class Read
{
    public static void main(String args[])
        throws Exception
    {
        for (int i=0;i <args.length; i++) {
            doit(args[i]);
        }
    }

    private final static void doit(String p)
        throws Exception
    {
        DataInputStream din = new DataInputStream
            (new BufferedInputStream
             (new FileInputStream(p)));
        dump(din, p);
        din.close();
    }

    private final static void dump(DataInputStream din, String path)
        throws Exception
    {

        // header
        long magic = readUnsignedInt(din);
        if (magic != 0x3fcccccd) {
            throw new IOException("Failed magic1 "+Long.toString(magic,16));
        }

        int type = readUnsignedShort(din);
        System.out.println(path+":type="+Integer.toString(type, 16));
        if ((magic=readUnsignedShort(din)) != 0x1332) {
            throw new IOException("Failed magic2 "+Long.toString(magic,16));
        }
        if ((magic=readUnsignedInt(din)) != 0x2) {
            throw new IOException("Failed magic3 "+Long.toString(magic,16));
        }
        if ((magic=readUnsignedShort(din)) != type) {
            throw new IOException("Failed repeat type "+
                                  Long.toString(magic,16));
        }
        if ((magic=readUnsignedShort(din)) != 0x1332) {
            throw new IOException("Failed magic4 "+Long.toString(magic,16));
        }

        long v = readUnsignedInt(din);
        System.out.println("nentries: "+v);

        // records.
        if (type == 0) {
            dumpStringField(din,v);
        }
        else if (type == 0x1) {
            dump4byteField(din,v);
        }
        else if (type == 0x2) {
            dumpDateField(din,v);
        }
        else if (type == 0x3) {
            dumpByteField(din, v);
        }
        else if (type == 0x4) {
            dump8byteField(din, v);
        }
        else if (type == 0x5) {
            dump2byteField(din,v);
        }
        else if (type == 0x6) {
            dumpStringField(din,v);
        }
        else if (type == 0x7) {
            dump4byteField(din,v);
        }
        else {
            throw new IOException("Unknown type: "+Integer.toString(type,16));
        }
    }

    private final static void dumpStringField(DataInputStream din, long ne)
        throws IOException
    {
        for (long i=0; i<ne; i++) {
            String v = getString(din);
            System.out.println("["+i+"] "+v);
        }
    }

    private final static void dumpByteField(DataInputStream din, long ne)
        throws IOException
    {
        for (long i=0; i<ne; i++) {
            int v = din.readUnsignedByte();
            System.out.println("["+i+"] "+v);
        }
    }

    private final static void dump2byteField(DataInputStream din, long ne)
        throws IOException
    {
        for (long idx=0; idx<ne; idx++) {
            int v = readUnsignedShort(din);
            System.out.println("["+idx+"] "+v);
        }
    }

    private final static void dump4byteField(DataInputStream din, long ne)
        throws IOException
    {
        for (long idx=0; idx<ne; idx++) {
            long v = readUnsignedInt(din);
            System.out.println("["+idx+"] "+v);
        }
    }
 
    private final static void dump8byteField(DataInputStream din, long ne)
        throws IOException
    {
        int[] bytes = new int[8];
        for (long idx=0;idx<ne; idx++) {
            for (int i=0; i<8; i++) {
                bytes[i] = din.readUnsignedByte();
            }
            System.out.print("["+idx+"] ");
            for (int i=7; i>=0; i--) {
                String x = Integer.toString(bytes[i],16);
                if (x.length() == 1) {
                    System.out.print("0");
                }
                System.out.print(x);
            }
            System.out.println();
        }
    }

    private final static void dumpDateField(DataInputStream din, long ne)
        throws IOException
    {
        int[] bytes = new int[8];
        for (long idx=0;idx<ne; idx++) {
            long ld = 0;
            for (int i=0; i<8; i++) {
                bytes[i] = din.readUnsignedByte();
                long tmp = bytes[i];
                tmp <<= (8*i);
                ld += tmp;
            }
            System.out.print("["+idx+"] ");
            for (int i=7; i>=0; i--) {
                String x = Integer.toString(bytes[i],16);
                if (x.length() == 1) {
                    //System.out.print("0");
                }
                //System.out.print(x);
            }
            //System.out.print(" ");
            double d = Double.longBitsToDouble(ld);
            //System.out.print(d);
            //System.out.print(" ");

            // days past unix epoch.
            d -= 25569d;
            long ut = Math.round(d*86400l*1000l);
            System.out.println(new Date(ut));
        }
    }

    private final static String getString(DataInputStream din)
        throws IOException
    {
        StringBuffer sb = new StringBuffer();
        int c;
        while((c = din.read()) != 0) {
            sb.append((char)c);
        }
        return sb.toString();
    }

    private final static int readUnsignedShort(DataInputStream din)
        throws IOException
    {
        int ch1 = din.read();
        int ch2 = din.read();
        if ((ch1 | ch2) < 0)
            throw new EOFException();
        return ((ch2<<8) + ch1<<0);
    }

    private final static long readUnsignedInt(DataInputStream din)
        throws IOException
    {
        int ch1 = din.read();
        int ch2 = din.read();
        int ch3 = din.read();
        int ch4 = din.read();
        if ((ch1 | ch2 | ch3 | ch4) < 0)
            throw new EOFException();

        long ret = 
            (((long)ch4)<<24) +
            (((long)ch3)<<16) +
            (((long)ch2)<<8) +
            (((long)ch1)<<0);
        return ret;
    }
}
```
