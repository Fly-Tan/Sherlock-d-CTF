# Sherlock'd 2026 Quals - [Miscellaneous] The Hollow Loom

| Field | Score (final) | Solved |
|---|---|---|
| Miscellaneous | 392 | 2026-12-21 00:14 KST (first blood) |

### Description

> Spitalfields, 1898. A silk weaver is dead, and four woven leaves lie on his loom. Only one is real.
> "Every weaver signs his cloth somewhere, Watson. We need only learn how this one counted his threads."

<br>

### Analysis

The handout is a "loom" verifier that expands a 41-bit seed into a 64-word state, four trace candidates, a receipt, and a sealed flag. I rebuilt the state function from the binary and read the calibration seed as a Unix ms timestamp. It wasn't in the 2026 range, so I ran the whole range on GPU and found seed `0x17DCB18DBE0`, after which everything fell into place. It was first blood.

`handout.zip` has the verifier (`loom-linux`, `loom-win64.exe`), four 56-byte traces, `receipt.bin`, `stimulus.bin`, `flag.seal`, and a calibration set (`calibration.*`) that includes the answer. The README wrote the spec as riddles. "The seed's written word is wider than its live teeth" means only 41 bits of the 16-hex field are valid; `1952` is CRC-32, `FIPS 180-4` is SHA-256, "split" and "shuffle" are SplitMix64, and `Durstenfeld` is the shuffle. The flag in `calibrated.flag` is a decoy.

The verification logic is almost entirely in one function, `sub_405940`, and the error strings give the checklist in order: seed range, trace binding, fabric, route, seal. The trace (`HLM2`) has a nonce and 8 digest words; the receipt (`HLR1`) has a salt, the trace, the stimulus hash, and a commitment. Of the four traces, only `weave.trace` is bound to the receipt.

```text
$ sha256sum weave.trace | cut -c1-16
c144eabfac76dcbd
$ od -A d -t x1 -j 16 -N 8 receipt.bin
0000016 c1 44 ea bf ac 76 dc bd
```

The route is recomputed from the seed and salt, so the only unknown is the seed. Reading the calibration seed `0x17C5A91D3E2` as Unix ms gives 2021-10-07 11:44:38.882 UTC, so the real seed was probably also an ms timestamp.

<br>

### Solve

#### 1. Reimplementing the fabric

The state is 64 lanes of u32. Over 52 epochs, hands A, B, C in turn rewrite lanes `i ≡ k (mod 3)` from three neighbours with the hand-specific key `v91`. The digest is lanes 0, 7, 23, 41 after epoch 26 (fold) and lanes 58, 63, 29, 11 after epoch 52 (hem). "A hand sees fresh work left by its predecessor. The old-state copy is a different cloth" means within a hand you read the state at its start, and the next hand reads the values the previous hand wrote.

```python
# simplified (scripts/loom.py)
OFFS = [(1, 7, 13), (3, 11, 23), (5, 17, 29)]
ROT = [5, 11, 17]

def hand(st, seed, nonce, r, k):
    slo, shi = seed & M, (seed >> 32) & M
    nlo = nonce & M
    v84 = r - 1; v81 = 3 * (r - 1); v85 = v81 + 7 * k
    old, new = st, list(st)
    v91 = lb(slo ^ ((0x9E3779B9 * r) & M) ^ ((0x85EBCA6B * (k + 1)) & M)
             ^ ror(shi, ((v84 + k) % 31) ^ 31))
    a, b, c = OFFS[k]
    for i in range(k, 64, 3):
        r1 = ror(v91 ^ old[(i + a) & 63], ((v85 + i) % 31) ^ 31)
        B = (old[(b + i) & 63] - 1028477387 * (i + 1)) & M
        r2 = ror(old[(i + c) & 63] ^ ((222755087 * v81) & M) ^ nlo,
                 ((v84 + 11 * k + 3 * i) % 31) ^ 31)
        inner = ((((old[i] + r1) & M) ^ (B & r2)) + v91 + 374761393 * i) & M
        new[i] = ((v91 >> (8 * (i & 3))) ^ rol(inner, ROT[k])) & M
    return new
```

The route is a Durstenfeld shuffle of 0..63 with SplitMix64 seeded from `salt ^ seed ^ 0x484C4D2D524F5554` ("HLM-ROUT"). Feeding the calibration seed made the fabric, route, and output commitment all match.

#### 2. The search

2^41 seeds would take weeks on CPU, so I wrote an OpenCL scanner. It runs only through epoch 26 and compares the 4-word (128-bit) fold, then rechecks all 8 words in Python for matching candidates. I verified it finds the calibration seed and all 10 seeds with planted digests, including both ends of the range. About 157 Mseed/s on the local card, roughly 3.9 hours for the whole thing.

I assumed the seed was chosen when the challenge was made and started with the 2026 range, but nothing. So I split the whole range between the local card and a borrowed GPU server around 2^40.

```text
done FC00000000..10000000000 in 109.1s (157.46 Mseed/s) hits=0
done F800000000..FC00000000 in 109.0s (157.64 Mseed/s) hits=0
```

The borrowed server found `0x17DCB18DBE0` (2021-12-18 01:12:23.776 UTC) within five minutes.

#### 3. Opening the seal

Build a SHA-256 key from the final 256-byte state, route, seed, and salt; the keystream is SHA-256 in counter mode. The trailing NUL of the domain strings must be included.

```python
# simplified (work_b/decrypt.py)
key = sha(b"HLM/flag-key/v1\0" + struct.pack('<QQ', seed, salt) + bytes(r) + stb)
pt = bytearray(); ctr = 0
while len(pt) < n:
    ks = sha(b"HLM/flag-stream/v1\0" + key + struct.pack('<I', ctr))
    for x in ks:
        if len(pt) < n: pt.append(x ^ ct[len(pt)])
    ctr += 1
print("tag ok:", sha(b"HLM/flag-tag/v1\0" + key + pt) == seal[8 + n:8 + n + 32])
```

```text
digest match: True
tag ok: True
commit ok: True
PT: b'sherlockd{ordered_phases_leave_no_shadow_7d9a5}gdg'
```

Putting the `real.circuit` made from this seed and route into `./loom-linux --check` returned `accepted:` and the flag.

#### Dead ends

Trying to derive the calibration seed from the hash of another calibration input, and treating `stimulus.bin` as SplitMix64 output to invert it, both came up empty. It wasn't near the zip dates or PE timestamp either. I should have started near the calibration seed rather than the competition date. The real seed is about 71.6 days after the calibration seed — 40 seconds away at the local speed.

<br>

### Flag

```
sherlockd{ordered_phases_leave_no_shadow_7d9a5}gdg
```
