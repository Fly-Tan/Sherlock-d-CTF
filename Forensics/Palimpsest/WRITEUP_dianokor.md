# Sherlock'd 2026 Quals - [Forensics] Palimpsest

| Field | Score (final) | Solved |
|---|---|---|
| Forensics | 100 | 2026-12-20 14:29 KST |

### Description

> The night Substation 7 failed, four of Holmes's people shared one incident note in a web editor. By morning someone had tidied it. "Trust only the server's own checkpoint," says Holmes.
> All that's left are packet captures from the four laptops, and each one drops packets. Recover what the vault line said at the checkpoint.

<br>

### Analysis

Four pcaps from four laptops (alice, bob, carol, dave). Each received an obfuscated client JS then connected to WebSocket `/doc/incident-note` (permessage-deflate). The only thing the client sends is a join; everything else is an edit stream sent by the server.

The server-to-client byte streams in all four captures were completely identical after the hello frame. The overlapping regions had zero difference, so aligning the offsets and merging them filled in each other's dropped packets.

There are three message types. type1 is an edit op (insert, delete, toggle) with encrypted characters. type2 is a snap (32-byte sha256 and a label). type3 is presence. A text 'codec' message arrives mid-stream and changes the decryption function wholesale. The keystream is chained as SHA256(current render() || lam), so ops must be applied in order from the beginning to decrypt.

<br>

### Solve

Rather than reimplement the decryption, I ran the actual client JS in node vm and fed the merged stream to a fake WebSocket. The codec v2 switch was at render 2111, with 4000 ops.

The hash of the final snap 'checkpoint: saved by alice' matched exactly the sha256 of the render 3121 state. This was the only matching state. The final state had no vault section at all.

At the checkpoint, the vault contained this memo:

```text
[vault memo] sealed = aes-128-gcm(nonce = first 12 bytes); key = sha256(the passphrase erased last)[:16]
sealed: OqHr3m2k...
```

The passphrase line had already been erased. I gathered all passphrases and sealed values from the history and tried matching them against each other.

```python
for s, si in seals.items():
    blob = base64.b64decode(s)
    for p in passes:
        key = hashlib.sha256(p.encode()).digest()[:16]
        try:
            pt = AESGCM(key).decrypt(blob[:12], blob[12:], None)
            print('OK', si, p, pt, 'AT CHECKPOINT' if s in R[CP]['s'] else '')
        except Exception:
            pass
```

Three sealed values opened with three different passphrases and all three looked like flags. The one that was present at checkpoint (3121) opened with the passphrase erased just before the checkpoint (3117) (`<redacted>`), and that was the answer. The other two were decoys before and after the checkpoint.

<br>

### Flag

```
sherlockd{p4l1mps3st_7d64313d0c2ff3302f051967}gdg
```
