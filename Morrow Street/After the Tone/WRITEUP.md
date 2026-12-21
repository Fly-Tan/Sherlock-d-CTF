# After the Tone — Writeup

## Flag

```
sherlocked{STILL_HERE_6V4PK}gdg
```

The receipt literally reads `Receipt: sherlocked{STILL_HERE_6V4PK}gdg`. The `gdg` suffix is part of the accepted submission value (the flag body is `sherlocked{STILL_HERE_6V4PK}`); the v2 receipt spelling with the suffix is the one that was accepted on the platform.

## What the file is

`line.wav` is 53 s of 24 kHz, 16-bit stereo PCM. The two channels sound identical, but a sample-by-sample comparison shows they differ only by ±1 — the classic signature of **LSB steganography**. The hidden stream is simply the parity of each sample:

```python
bits = (samples[:, channel] & 1).astype(np.uint8)
```

## Reading the spectrograms

A spectrogram of the left channel has text drawn into it:

```text
PUBLIC DESK
LEFT CHANNEL
LOW BIT / FORWARD

FRAME 84
EVERY FRAME
AES-128-GCM

KEY / ASCII
SERVICE-DESK-467
OFFICE COPY
```

The right channel looks the same, but subtracting the channels (`L - R`) cancels that shared layer and reveals a second spectrogram that is **mirrored in time**. Reversing it gives:

```text
BACK OFFICE
RIGHT CHANNEL
LOW BIT / FORWARD

FRAME 8642
EVERY FRAME
AES-128-GCM

KEY / ASCII
RIVER-GLASS-8642
KEEP THIS REEL
```

`FRAME 84` and `FRAME 8642` are **bit offsets**, not frame lengths.

## Decoding the two AES-GCM frames

Pack the LSBs MSB-first into bytes starting at the given bit offset. The first two bytes are a big-endian length; then comes a 12-byte nonce, ciphertext, and a 16-byte GCM tag.

| Channel | Bit offset | Length | Key | Plaintext |
|---|---:|---:|---|---|
| Left | 84 | 119 | `SERVICE-DESK-467` | `PUBLIC DESK / 06:00 … Rehearsal copy. No wages posted.` |
| Right | 8642 | 811 | `RIVER-GLASS-8642` | Night receipt containing the flag |

The left frame is a rehearsal/decoy. The right frame is the night receipt:

```text
NIGHT / SIGNED R. VALE
Receipt: sherlocked{STILL_HERE_6V4PK}gdg
Escrow / AES-128-GCM / {                }
Finger plate: HQDANJKLCPFBGMIEO
...
```

## Reproduce

```bash
pip3 install numpy cryptography
python3 solve.py
```

`solve.py` prints both decrypted frames and therefore the flag.
