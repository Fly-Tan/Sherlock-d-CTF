# Sherlock'd 2026 Quals - [Reverse Engineering] The Vault of the Loom

| Field | Score (final) | Solved |
|---|---|---|
| Reverse Engineering | 50 | 2026-12-20 17:53 KST |

### Description

> We intercepted a strange authentication binary protecting a high-value vault.
> The true labyrinth is hidden deep within the binary's memory, mathematically locked behind floating-point precision constraints and cubic root equations.

<br>

### Analysis

A stripped ELF64 PIE. The imports show cbrt and getenv. The strings contained three flag-shaped values.

- `th1s_1s_4_f4k3_h0n3y`: the fake output by main's passcode path
- `gh1dr4_c4nt_s4v3_y0u_n0w`: a decoy in the `.rodata.trap` section with a message aimed at analysts
- `1eee_754_poly_m4dn`: a value sitting in plaintext in `.rodata`

<br>

### Solve

The real verification was not in main but in an `.init_array` constructor. It builds a 32-node linked list only when getenv("ROOT_D") is "1".

- node[i].val = rol(f(i, S[i]), i % 13) ^ 0xd6e8feb86659fd93, where S is a reference string in rodata
- the 32 input characters are checked by rol(f(i, in[i]), i % 13) ^ K == node[i].val
- f(i, c) rotates c into a 17-byte table, builds n×n matrices A, B (n = (i & 31) + 3), and solves a cubic whose coefficient is det mod 1e9+7 using Cardano's formula. If the discriminant is negative it returns 0xdeadbeef.

I ported f to Python and matched the binary's output byte for byte.

```python
# simplified
def coeffs(i, c):
    n, A, B = mats(i, c)
    a = float(det(A, n)) + 1.0
    b = float(det(B, n)) - 5e8
    d = float((c * i) % 999) - 400.0
    return a, b, d
...
disc = p * p * p / 27.0 + q * q * 0.25
if 0.0 > disc:
    return DEAD
```

Since the node values are made from S, plugging S itself passes verification. That S is `sherlockdgdg{1eee_754_poly_m4dn}` in rodata, and it was the answer. Where the discriminant is negative, other characters can produce the same f, so I did not check whether S was the only accepted input.

With ROOT_D=1 and S supplied, "Validation successful. Stitching memory fragments..." is followed by garbage, because for most i the discriminant is negative and 0xdeadbeef bytes get mixed in. That seems to be a defect in the binary itself.

<br>

### Flag

```
sherlockdgdg{1eee_754_poly_m4dn}
```
