# Sherlock'd 2026 Quals - [Morrow Street] After the Tone

| Field | Score (final) | Solved |
|---|---|---|
| Morrow Street | 75 | 2026-12-20 23:37 KST |

### Description

> Ruth had worked the night desk at Morrow Street for eleven years. [...] found a reel in a biscuit tin, along with a page torn from a book. "Without contraries is no progression." [...] They play the same announcement in both ears all day. Mine runs back towards the beginning.
>
> Management says she left before the last call. I want her night receipt.

<br>

### Analysis

`line.wav` is a 53-second 16-bit stereo WAV (24 kHz). The L-channel spectrogram showed lettering plainly.

```
PUBLIC DESK / LEFT CHANNEL / LOW BIT / FORWARD
FRAME 84 / EVERY FRAME / AES-128-GCM
KEY / ASCII / SERVICE-DESK-467 / OFFICE COPY
```

But this is a practice copy for the "public desk". Following the "contraries" of the fingerprint and "mine runs back towards the beginning", I inverted the L−R difference signal in time and redrew the spectrogram, which revealed the real instructions.

```
BACK OFFICE / RIGHT CHANNEL / LOW BIT / FORWARD
FRAME 8642 / EVERY FRAME / AES-128-GCM
KEY / ASCII / RIVER-GLASS-8642 / KEEP THIS REEL
```

<br>

### Solve

Collecting the R-channel LSB from frame 8642 onward, every frame, packing MSB-first gives the structure `[2-byte len][12 nonce][ct][16 tag]`. Opened with AES-128-GCM, no AAD.

```python
lsb = d[8642:, 1].astype(np.int32) & 1
raw = np.packbits(lsb[:len(lsb) // 8 * 8].astype(np.uint8)).tobytes()
n = int.from_bytes(raw[:2], 'big')
body = raw[2:2 + n]
nonce, ct, tag = body[:12], body[12:-16], body[-16:]
pt = AES.new(b'RIVER-GLASS-8642', AES.MODE_GCM, nonce=nonce).decrypt_and_verify(ct, tag)
```

This produced a "NIGHT / SIGNED R. VALE" receipt containing the Receipt value. Opening the L channel the same way (frame 84, SERVICE-DESK-467) gives a practice copy with no flag.

#### Dead ends

The Receipt value in the first public release (v1) was `CTF{STILL_HERE_6V4PK}` and was wrong. The organizers pulled the challenge and reposted v2 around 23:30. Comparing with v2, only the LSBs inside the two seal regions changed; the audio and spectrogram were unchanged. Opening v2 with the same key and frame gave the competition-format flag (the prefix is spelled `sherlocked`).

<br>

### Flag

```
sherlocked{STILL_HERE_6V4PK}gdg
```
