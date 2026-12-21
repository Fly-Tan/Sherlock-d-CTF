# Sherlock'd 2026 Quals - [Forensics] The Withdrawn Enclosure

| Field | Score (final) | Solved |
|---|---|---|
| Forensics | 50 | 2026-12-20 14:12 KST |

### Description

> In 1893, registrar Thomas Ellery catalogued Lot 417 as "A Stone of Uncertain Water." He was made to change the title the same day. He struck it through and wrote "Pale Stone, Unidentified" above it. He sealed a private note "under the lot's title as first entered."
> In 1901 the lot resurfaced as Lot 52, marked withdrawn, and the note was detached. The archive kept the digital file; it just never got re-saved properly.

<br>

### Analysis

We received a single PDF. "Never got re-saved properly" suggested an incremental update. In an incrementally saved PDF, objects from older revisions remain in the file.

Sure enough there were 4 revisions, and only the first revision had the attachment `enclosure_417.zip` (obj 8). Later revisions had the attachment removed.

<br>

### Solve

I scanned objects with a regex and decompressed and saved every stream.

```python
# simplified
for m in re.finditer(rb'(\d+) 0 obj', d):
    end = d.find(b'endobj', m.end())
    body = d[m.end():end]
    si = body.find(b'stream')
    if si < 0: continue
    L = int(re.search(rb'/Length (\d+)', body[:si]).group(1))
    p = m.end() + si + 6
    p += 2 if d[p:p+2] == b'\r\n' else 1
    raw = d[p:p + L]
    try: data = zlib.decompress(raw)
    except Exception: data = raw
```

The extracted ZIP was locked with AES-256 and had the comment "sealed under the lot's first title". Entering the first title from the description verbatim opened `enclosure.txt` with pyzipper. The text in the other revisions had no flag-shaped string.

<br>

### Flag

```
sherlockdgdg{struck_from_the_record_not_the_file}
```
