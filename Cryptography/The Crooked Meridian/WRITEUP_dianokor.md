# Sherlock'd 2026 Quals - [Cryptography] The Crooked Meridian

| Field | Score (final) | Solved |
|---|---|---|
| Cryptography | 100 | 2026-12-20 14:17 KST |

### Description

> Holmes found nine repaired readings, a cabinet that would open only after calibration, an erased dispatch modulus, and six dispatch trays. The dispatch clerk insists that only six audit receipts and four trays carry the original ink.
> Read the conventions literally; a fraction on this instrument is not a real-number measurement, and a printed coefficient is not necessarily in key order.

<br>

### Analysis

We received `evidence.json` and `instrument-notes.txt`. The numbers in the description were literally the structure: nine faulty observations, a cabinet that opens only after calibration, an erased modulus, four genuine trays out of six, six genuine receipts out of all the receipts. At each stage you filter out the fakes and obtain one key.

<br>

### Solve

#### 1. Calibration and the cabinet

The 64 calibration points are (x, reading) pairs, where reading is a cubic/quadratic rational function over mod p. "A fraction is not a real number" was the hint. Cross-multiplying makes the determinant linear in the coefficients, so a determinant built from 7 points is a multiple of p. Taking the GCD of several random 7-point determinants recovered the 384-bit prime p.

```python
def row(x, y):
    return [1, x, x*x, x**3, -y*x, -y*x*x, -y]
S = random.sample(range(len(pts)), 7)
d = int(fmpz_mat([row(*pts[i]) for i in S]).det())   # gcd(d_i, d_j) -> p
```

Once p is known, run RANSAC: solve the coefficients from 6 points and count how many other points fit. 55 matched; the faulty stations were 0, 3, 10, 18, 19, 20, 35, 47, 55 — nine in all. Hashing the coefficient bytes with sha256 and opening the cabinet with AES-GCM.

#### 2. The erased modulus

The cabinet JSON contains a manifest M and audit receipts. Each receipt is a multiple of N plus a small value, so I reduced a simultaneous Diophantine approximation (SDA) lattice with LLL to recover the 2048-bit N. I ran it removing receipts one at a time; number 2 was fake. stamp_depth gives e=3.

#### 3. The trays and the verdict

Each tray has a box (A, B, C) and a stamp s, with s = (A u² + B u + C + d)³ mod N and u³ = origin. d is a small drift. Taking the norm in Z_N[α]/(α³ − origin) gives a univariate polynomial in d, and Coppersmith found the small root d. After substituting d, a polynomial GCD with u³ − origin gives u.

Trays 1, 3, 4, 5 produced the same u, and u³ = origin held. Trays 0 and 2 had fake stamps. I built the key from u and decrypted the verdict with AES-GCM.

<br>

### Flag

```
sherlockdgdg{9_b3nt_l1n3s_2_f4ls3_st4mps_e64dc2e180f08f81f9fddd2cc532bdab}
```
