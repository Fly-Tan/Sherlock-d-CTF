# The Withdrawn Enclosure — Writeup

## TL;DR

The PDF was saved incrementally four times. The *first* revision still carries an embedded file, `enclosure_417.zip`, that was removed from the visible record in later revisions. It is AES-encrypted with the lot's original title as the password. Decrypting it reveals Ellery's registrar note and the flag.

```
sherlockdgdg{struck_from_the_record_not_the_file}
```

## Artifacts

- `Hartwell_and_Crane.pdf` — the 4-page condition report (PDF 1.7, 1,378,340 bytes).
- `recovered_registrar_note.txt` — the decrypted enclosure contents (reproduced below).

## Reading the prompt as hints

Every line of the challenge description maps to a PDF-forensics action:

| Prompt phrase | Meaning |
|---|---|
| "sealed a private note" | a PDF embedded file / enclosure |
| "under the lot's title **as first entered**" | the password is the *original* title, and the object lives in the *first* revision |
| "he struck it through and wrote 'Pale Stone, Unidentified' above it" | the title was edited — look for the struck-through version |
| "the note was detached" | the attachment was removed from the visible document |
| "the archive kept the digital file — it just never got re-saved properly" | **incremental updates**: earlier revisions are still in the bytes |
| Page 4 of the report: "Enclosures … held by the Registrar with the original file. They are not listed on the public copy" | explicit confirmation that an enclosure exists |

## Step 1 — Find the hidden revisions

A normal `pdftotext` only shows the clean 4-page report. But the raw bytes reveal incremental saves:

```bash
grep -aoba '%%EOF' Hartwell_and_Crane.pdf   # 4 offsets
grep -a -o '/Prev' Hartwell_and_Crane.pdf | wc -l   # 3
```

4 `%%EOF` markers and 3 `/Prev` links → **4 revisions**. The final revision's catalog dropped the `/Names` tree, so `pdfdetach -list final.pdf` shows **0** attachments — the smoking gun is that `pdfdetach -list rev1.pdf` shows **1**.

## Step 2 — Reconstruct revision 1

Truncate the file at the first `%%EOF` (byte 1,369,264) to get the original generation:

```bash
head -c 1369264 Hartwell_and_Crane.pdf > rev1.pdf
pdftoppm -png -r 110 rev1.pdf page
```

The rendered page is a handwritten scan:

> Lot 417 – 14 March 1893 · Title: ~~A Stone of Uncertain Water~~
> "Pale Stone, Unidentified" written above ·
> "Enclosure: sealed under the lot's title as first entered." — T. Ellery

This gives the exact password string and confirms an enclosure is attached.

## Step 3 — Extract the embedded ZIP

In revision 1, object 8 is an `EmbeddedFile` (`/Filter /FlateDecode`, `/Size 440`, compressed length 394), named `enclosure_417.zip`, wired in through the `/Names` tree (obj 6) and a filespec (obj 7). Either use a tool or inflate the stream directly:

```bash
qpdf --show-object=8 --filtered-stream-data Hartwell_and_Crane.pdf > enclosure_417.zip
# or: pdfdetach -saveall rev1.pdf
```

The result is a 440-byte ZIP containing one AES-encrypted file, `enclosure.txt` (300 bytes), with the archive comment:

```
H&C / Lot 417 / sealed under the lot's first title
```

## Step 4 — Decrypt with the original title

The password is the struck-through title from revision 1:

```
A Stone of Uncertain Water
```

```bash
7z x -p'A Stone of Uncertain Water' enclosure_417.zip
```

## Step 5 — Read the note

`enclosure.txt` contains Ellery's private note and the flag:

```text
Hartwell & Crane — Registrar's note, Lot 417, 14 March 1893.
The stone would not be named by any hand in this house. Should they strike it,
let the one who reads this know that it was struck from the record,
but never from the file. — T. Ellery

sherlockdgdg{struck_from_the_record_not_the_file}
```

## Technique summary

1. `grep -aoba '%%EOF'` → 4 revisions; the final one hides the attachment.
2. `head -c <first EOF>` → revision 1; render the scan to read the struck-through title.
3. `pdfdetach -saveall rev1.pdf` (or inflate obj 8) → `enclosure_417.zip`.
4. Unzip with the first title as password → note + flag.

**Core lesson:** incremental-saved PDFs keep all previous generations in the file. Removing an attachment from the visible catalog does not delete the bytes — always inspect the `/Prev` chain.
