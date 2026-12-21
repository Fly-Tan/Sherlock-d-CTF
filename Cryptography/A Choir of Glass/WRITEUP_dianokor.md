# Sherlock'd 2026 Quals - [Cryptography] A Choir of Glass

| Field | Score (final) | Solved |
|---|---|---|
| Cryptography | 100 | 2026-12-20 14:16 KST |

### Description

> Ninety-six plates survived the fire. Each carries four voices. [...] Holmes found that every scratch had copied the same false note into all four voices.
> Inside the rack, two winders exchange four secret registers. Its paired mirrors refuse to reflect in the ordinary field.

<br>

### Analysis

`evidence.json` contains 96 plates over a prime field. Each plate has a contact x_i and four registers y_ij. Read literally, y_ij = F(x_i) + G_j(x_i) + e_i, where the error e_i is copied identically into all four lanes. Stage one opens the rack, and the matrix inside it opens the stage-two verdict.

<br>

### Solve

#### 1. The rack

Since the same error is present in every lane, subtracting lanes cancels it. Interpolating the differences gave the G_j exactly, each of degree at most 5.

The remaining lane 0 is F + e. With length 96, dimension 29, and 40 errors, this is beyond the unique-decoding radius of 33. Using Guruswami–Sudan list decoding yielded a single candidate.

```python
# simplified (Sage)
G = [R(0)] + [R.lagrange_polynomial([(xs[i], ys[i][j] - ys[i][0]) for i in range(n)]) for j in range(1, 4)]
C = codes.GeneralizedReedSolomonCode(xs, 29)
D = codes.decoders.GRSGuruswamiSudanDecoder(C, tau=40)
cands = D.decode_to_message(vector(K, [ys[i][0] for i in range(n)]))
vals = [Integer((Fp + G[j])(0)) for j in range(4)]
key = hashlib.sha256(b'CHOIR/12:rack' + b'\x00' + b''.join(int(v).to_bytes(16, 'big') for v in vals)).digest()
```

Decrypting with this key via AES-GCM produced `rack.bin`. It contains 12x12 matrices G, H, left, right over p = 2^31 − 1.

#### 2. The verdict

The characteristic polynomial of G splits entirely into quadratic factors. "Mirrors that refuse to reflect in the ordinary field" means the eigenvalues lie in F_{p^2}, not F_p. I restricted each matrix to the generalized eigenspaces of G (each 3-dimensional) and handled two things separately.

- From the logarithm of the unipotent part I obtained the secrets a, b mod p.
- The eigenvalues I solved by discrete log in F_{p^2}; p² − 1 is smooth, so this was fast.

Combining both with a lattice uniquely determined the 64-bit a, b, c, d, and verification passed. I used these values to decrypt the verdict.

<br>

### Flag

```
sherlockdgdg{40_br0k3n_v01c3s_4_h1dd3n_cl0cks_8f4123ee97b1f9c989001abee4d4aa2b}
```
