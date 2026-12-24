# `btd5.swf` is not a SWF: it is the encrypted payload AirLoader extracts

The owner: *"airloader is what's used to load btd5"*. That reframes three files that this renderer had been reporting as
separate failures.

## What the files are, measured

    Bloons TD 5 Deluxe/
      AirLoader.swf            8995 bytes    signature CWS   the AIR entry point
      assets/btd5.swf      31464698 bytes    signature "(61" the game payload
      META-INF/AIR/application.xml           <content>AirLoader.swf</content>

`application.xml` names `AirLoader.swf` as the AIR application's content. So the loader is the program and `btd5.swf` is what it opens.

## What `btd5.swf` measurably is

    first bytes          28 36 31 6e b0 12 44 71 19 a9 68 f7 ...
    entropy, first 4KB   7.95 bits per byte   (8.00 is fully random)
    distinct values      256 of 256
    FWS / CWS / ZWS      none of the three
    known container      no match against gzip, zip, 7z, bzip2, xz, rar or OLE
    FWS "found" at 1567798   a coincidence: version byte 0x42 and a 349 MB declared length, i.e. not a header

Entropy near 8 with every byte value present is encrypted or compressed data. It is **not** a truncated SWF, not a corrupted
SWF, and not an SWF with a wrong signature.

That also explains Ruffle: it runs 40 s on this file with no output and no window, because `read_compression_type` refuses anything outside `FWS`/`GFX`/`CWS`/`CFX`/`ZWS` (`ruffle/swf/src/read.rs:1050`), and no window ever appears.

**Ruffle cannot read this file either.**

My `swf-signature-refused` was therefore correct.

And it is not a gap in this renderer.

It is also the answer to the `AirLoader` pair reporting `peak 1`: both are single-frame 500x375 stubs that place nothing,
because a loader's content is not in the loader.

## The correction this record makes to earlier ones

Two earlier statements are withdrawn:

  * **"btd5 refuses;
  * refusing is correct behaviour."** Correct as far as it goes.
  * But it was said as though the file were a bad SWF.
  * It is not a SWF at all, and the difference matters: a bad file is a file to fix, an encrypted payload is a file that never opens standalone.
  * **"AIR encryption marker found in signatures.xml."** That was a false match on `Algorithm=` attributes, which are XML
    *signature* algorithms (`rsa-sha1`, `xmldsig`, `xmlenc#sha256`). There is no `EncryptedData` block in that file. The
    file is still opaque, but not for the reason I first gave.

## What this means for the corpus

The three BTD5 files are one unit, not three failures, and the unit is not a rendering target:

| file | what it is | verdict |
|---|---|---|
| `AirLoader.swf` ×2 | AIR splash stubs, 1 frame, 1 colour, 0 placements | draws nothing because it places nothing |
| `btd5.swf` | encrypted 30 MB payload | not a SWF; nothing reads it, including Ruffle |

So the honest corpus count excludes them from "files that should draw" rather than counting them as renderer failures. The correction reduces the open failures from five to **four** among the flat files. And none of the four is established as a renderer fault yet.