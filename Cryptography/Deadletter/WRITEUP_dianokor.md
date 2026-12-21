# Sherlock'd 2026 Quals - [Cryptography] Deadletter

| Field | Score (final) | Solved |
|---|---|---|
| Cryptography | 100 | 2026-12-20 19:57 KST |

### Description

> You've been brought in by Sherlock to run Operation DEADLETTER: reconstruct what the intruder, known only as The Cipher, did, undo their obfuscation, and expose the trail before it goes cold.
> Every lead is real. Every dead end is intentional.

<br>

### Analysis

When it first opened there was no attachment and no connection info; a little later `id_badge.png` (730x756) and `safehouse.png` (1024x509) appeared. The badge shows RIDGEWAY LABS, a name crossed out in pen "A. CIPHER", employee number RGL-04471, valid until 12/26, and RGL04471 under the barcode. The safehouse photo is a black concrete house with a doorplate 15A.

There was no data left in the PNG chunks or after IEND. Plotting bit plane 0, both images had something concentrated only in the top few rows. Collecting the RGB least-significant bits row-major, R then G then B per pixel, and packing MSB-first gives `[4-byte big-endian length][JSON]`.

```python
# extract.py (simplified)
a = np.array(Image.open(path).convert("RGB"))
by = np.packbits((a & 1).reshape(-1)).tobytes()
n = struct.unpack(">I", by[:4])[0]
payload = by[4:4 + n]
```

The badge yielded `{"n_a", "e": 65537, "c"}` and the safehouse `{"n_b", "alphabet"}`. The alphabet is a shuffle of upper/lowercase letters, digits, and `_` — 63 characters.

<br>

### Solve

#### 1. RSA and base-63

The gcd of n_a (1024-bit) and n_b (1023-bit) was a 512-bit prime. Factoring n_a and decrypting c gave a 39-character ASCII string (`qme8yh...`). A simple substitution against the standard-order alphabet and a Caesar over the alphabet produced nothing readable. Reading it as a base-63 number in the alphabet (most significant first) and converting to bytes gave a Discord invite link.

```python
n = 0
for ch in ct:
    n = n * 63 + alpha.index(ch)
n.to_bytes((n.bit_length() + 7) // 8, "big")   # b'https://discord.gg/<redacted>'
```

#### 2. The Handler

The server "Cipher's Laboratory" had one `#general` where you couldn't write, and a bot named The Handler. Sending hello, yes in DM gives a task.

```text
The Cipher shattered the composite key into three structural components (n = p * q * r):
1. The first prime is exposed in the clear: 3347447927
2. The second prime is sealed behind AES-ECB. The encryption seal reads: 9e8efa6f413a04872c550a16e9b16164ad6f03affd64b1975ff62d2913689f9a
3. The third component... you should already hold from a prior physical artifact.
The public modulo clue to verify your final composite is: 391052 (n mod 1000003)
```

"The prior physical artifact" was the badge. Sending 4471 from the employee number was confirmed as r; sending p as well returned "Two fragments verified. Nearly there." `help` only repeated "A second is sealed, requiring a derived key to unlock." Non-numeric input got "Unrecognized input", and a wrong number got only "Negative." with no higher/lower hint, so the bot acts purely as a verifier.

Knowing p and r gives q ≡ 824405 (mod 1000003) from n mod 1000003. I used this to decide offline whether the value from the seal was the real q.

#### 3. The seal key

The rule for deriving the key was nowhere to be found. I tried tens of millions of keys built from visible values, all failing (see Dead ends), and at that point zero teams had solved it. At 19:27 Hint 1 (50 points) appeared.

> The seal on the second prime was forged from two things: the prime he showed you, and a pinch of salt. The salt is only four bytes long, but each byte can be anything from 0 to 255, not just printable characters.

The reason they gave n mod 1000003 must be to judge all 2^32 salt candidates, which meant the KDF was probably a single hash. Since the seal is 32 bytes (two blocks), the plaintext would be 16–31 bytes — a decimal string of at least 16 digits, or a 128-bit binary.

I wrote OpenMP C testing sha256, sha1, and md5 with str(p) and the salt concatenated front and back, and ran 2^32. I decrypted the last block first and checked PKCS7 before decrypting the first block, then tested whether the body was digits and matched the mod 1000003 value. I first passed a self-test with 8 planted salts. It took about 18 seconds per pass on a borrowed 170-thread machine.

```c
/* dlc.c (simplified: the form that hit) */
memcpy(m, "3347447927", 10); memcpy(m + 10, s, 4);   /* str(p) || salt */
sha256(m, 14, key);                                   /* AES-256 key */
aes_dec(key, SEAL + 16, pt + 16);                     /* decrypt last block first */
pb = pt[31]; if (pb < 1 || pb > 16) return;          /* PKCS7 filter */
for (i = 32 - pb; i < 32; i++) if (pt[i] != pb) return;
aes_dec(key, SEAL, pt);
if (!isdig(pt, 32 - pb)) return;                      /* decimal digits only */
/* afterwards: if body mod 1000003 == 824405 -> HIT */
```

It hit on the very first form, `sha256(str(p) + salt)` used directly as the AES-256 key (salt `e39a....`). The plaintext was a 20-digit number followed by twelve `0x0c` bytes, and q was `1312249118...`. q was prime and p * q * r mod 1000003 was 391052, matching the bot. I decrypted separately with openssl to double-check.

#### 4. The second sequence and the pcap

When I sent this n, I got "verification window has closed" — there was a time limit. I got fresh values with hello, yes (p=3495144551, a new seal, n mod 1000003 = 81923) and solved it the same way. Splitting the range across two machines took about 16 seconds (salt `34b3....`), and submitting the new n returned ACCESS GRANTED along with `capture.pcap`.

The pcap contained a DH exchange, and since p−1 was smooth, Pohlig–Hellman solved the discrete log. Decrypting AES-256-CBC with a key of sha256(str(s)) from the shared value s gave the flag. I only kept the results in my notes for this stage, so I did not record the DH parameter values.

The flag had no gdg suffix but was accepted as-is.

#### Dead ends

- Before the hint I tried over 40 million keys built from the badge text, the safehouse, the bot's lines, and RSA intermediates through hashes, PBKDF2, HMAC, etc. Zero valid PKCS7 plaintexts. Seven candidates that happened to pass the congruence and primality checks were structureless bytes and I discarded them.
- The barcode's bar widths don't match the Code128 spec, and the logo is garbled as "RIDGEWAY LARS". It's decoration on the generated image.
- If q were 32-bit like p, only 199 primes satisfied the congruence. Even so I did not brute-force the bot.

<br>

### Flag

```
sherlockd{c1ph3rs_l4st_h4ndsh4k3_3xp0s3d}
```
