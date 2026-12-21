# The Crooked Meridian — Writeup

## TL;DR

The handout hides four layers: a rational-function fit over an unknown 384-bit prime, an AES-GCM cabinet, an approximate-common-divisor recovery of the 2048-bit RSA modulus, and a cubing oracle disguised as six dispatch trays. Every layer is reversible from the data that survived.

```
sherlockdgdg{9_b3nt_l1n3s_2_f4ls3_st4mps_e64dc2e180f08f81f9fddd2cc532bdab}
```

## Artifacts

- `handout.zip` → `evidence.json` (64 calibration points, two AES-GCM latches)
- `handout.zip` → `instrument-notes.txt` (the maker's conventions)

The notes must be read literally: the fraction is modular division, and the tray boxes are printed **left → right** as `u²`, `u`, `constant` (not the usual polynomial key order).

---

## 1. Recover the erased calibration prime

For each station `(x_i, y_i)` the instrument satisfies

```
y_i * (1 + h1*x_i + h2*x_i²) ≡ a0 + a1*x_i + a2*x_i² + a3*x_i³   (mod p)
```

Move everything to one side:

```
a0 + a1*x + a2*x² + a3*x³ - h1*x*y - h2*x²*y - y ≡ 0            (mod p)
```

So the vector

```
[1, x, x², x³, -x*y, -x²*y, -y]
```

is orthogonal to `[a0,a1,a2,a3,h1,h2,1]` modulo `p`. Any 7 good points therefore form a 7×7 matrix whose integer determinant is divisible by `p`.

Nine of the 64 readings are forged, so a random 7-subset is all-good with probability only about `(55/64)^7 ≈ 0.34`. Taking one global GCD is polluted by subsets that contain a bad point; instead compute pairwise GCDs of random determinants and keep the one that is ~384 bits. After stripping small factors:

```
p = 21548708187798978859156763585014060873176687564019398717623298388863791801068676877357782370911091727761540779396657
```

`p` is a 384-bit prime, and all recorded `x` and `y` are `< p`.

## 2. Fit the rational function and open the cabinet

With `p` known, solve a 6×6 linear system modulo `p` from six random points. The model that matches the most stations is unique:

- **55 / 64** readings match
- **9** forged stations: `0, 3, 10, 18, 19, 20, 35, 47, 55`
- coefficients `[a0,a1,a2,a3,h1,h2]` are all canonical and `< p`

The cabinet latch key is

```python
key = SHA256(b"meridian/calibration\x00" +
             b"".join(v.to_bytes(48, "big") for v in [a0,a1,a2,a3,h1,h2]))
```

AES-256-GCM expects the tag concatenated with the ciphertext:

```python
pt = AESGCM(key).decrypt(bytes.fromhex(nonce),
                         bytes.fromhex(ciphertext) + bytes.fromhex(tag),
                         b"MERIDIAN/4:cabinet")
```

The plaintext JSON contains the manifest, seven audit receipts, `stamp_depth = 3`, the origin stamp, six trays, and the drift width (128 bits).

---

## 3. Recover the erased modulus N

The cabinet gives integer equations, not modular ones:

```
M   = q0*N + v0      q0: 1024 bits, v0 < 2^1000
A_i = qi*N + vi      qi: 1024 bits, vi < 2^1792, gcd(qi,q0)=1
```

Six of the seven receipts are genuine; one was replaced.

Since `v0 < 2^1000 < q0`, once `q0` is known:

```
N = M // q0
```

But `q0` is hidden. Because the audit errors are large, a single ratio `A_i / M` is **not** enough for rational rounding. Use six receipts simultaneously instead. Build the 7-dimensional lattice

```
[A_1, A_2, ..., A_6, C]
[M,   0,   ..., 0,   0]
[0,   M,   ..., 0,   0]
...
[0,   0,   ..., M,   0]
```

with `C = 2^1792`. LLL finds the short vector

```
(q0*A_1 - q1*M, ..., q0*A_6 - q6*M, q0*C)
```

Testing all 7 choose 6 audit subsets, the valid subset is `(0,1,3,4,5,6)`:

- `q0`: 1024 bits
- `N`: 2048 bits
- `v0`: 1000 bits
- receipts `0,1,3,4,5,6` validate; receipt **2** is the forgery

---

## 4. Recover the four genuine drifts

The origin stamp is `s0 = u³ mod N`. For tray `i`, with printed boxes `[c2, c1, c0]` and a fresh 128-bit drift `d_i`:

```
s_i = (c2*u² + c1*u + c0 + d_i)³ mod N
```

Work in the quotient ring `Z_N[U] / (U³ - s0)`. For each tray compute the resultant

```
G_i(D) = Res_U( (c2*U² + c1*U + c0 + D)³ - s_i ,  U³ - s0 )
```

Because `U = u` is a common root when `D = d_i`, `G_i(D)` is a **monic degree-9** polynomial modulo `N` with the small root `d_i`.

`d_i < 2^128` and `N^(1/9) ≈ 2^227`, so Coppersmith applies comfortably (`m = 3`, dimension 27). The results:

| Tray | Drift | Status |
|---:|---|---|
| 0 | — | substituted |
| 1 | `286488591871178335694071167439421367748` | genuine |
| 2 | — | substituted |
| 3 | `284862449669490313441740937290202045621` | genuine |
| 4 | `262324332704861809148733891672759471157` | genuine |
| 5 | `246676360643743686622424431197938904291` | genuine |

---

## 5. Recover u and open the verdict

For each genuine tray, with `d_i` known, compute the polynomial GCD modulo `N`:

```
gcd( U³ - s0 , (c2*U² + c1*U + c0 + d_i)³ - s_i )
```

The result is linear, `U - u`, and all four trays give the same 2046-bit `u`:

```
6699867130968803798114035651811663107711112858084852412275858160933626639320699901038666627980071305673038206679619280257316200875469834870375159972622017484941398686032609020548952416812546388704127817230806915254865046364701128416564327401595755248387625592507775654931114052664841253835155088626231513258361906159037822943481776296227606605651572264983099727664452985694051030403297534702793855897865636645880913745316200639484648227349482734024526991358842663023208915164508105915868179937450928337351674158780394235915136245837763104143030551700423499123953036785778766001313831821446147282096400747972284964231
```

Check: `u³ ≡ s0 (mod N)` and `(P_i(u)+d_i)³ ≡ s_i (mod N)` for trays `1,3,4,5`.

The verdict latch is

```python
key = SHA256(b"meridian/dispatch\x00" + u.to_bytes(256, "big"))
pt = AESGCM(key).decrypt(bytes.fromhex(nonce),
                         bytes.fromhex(ciphertext) + bytes.fromhex(tag),
                         b"MERIDIAN/4:verdict")
```

The tag verifies, yielding the flag above.

## Technique summary

1. Determinant GCD over 7-point subsets → hidden 384-bit prime.
2. Modular linear algebra → rational-function coefficients → cabinet key.
3. LLL simultaneous approximation → hidden multiplier `q0` → RSA modulus `N`.
4. Resultant + Coppersmith → 128-bit per-tray drifts.
5. Polynomial GCD mod `N` → origin `u` → verdict key → flag.

**Core lesson:** every "erased" value in this challenge is recoverable from a redundancy that was left in plaintext — extra calibration points, extra audit receipts, and extra stamped trays.
