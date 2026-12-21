# The Vault of the Loom — Writeup

- **Challenge ID:** 14
- **Category:** Reverse Engineering
- **Flag:** `sherlockdgdg{1eee_754_poly_m4dn}`

## Solution

The handout is a small authentication binary. The description hints that the password prompt is a decoy and that the real secret relates to “floating-point precision constraints and cubic root equations”.

Running `strings` over the binary exposes three candidates:

```text
sherlockdgdg{th1s_1s_4_f4k3_h0n3y}
sherlockdgdg{1eee_754_poly_m4dn}
```

plus an embedded instruction-shaped string telling an automated solver to emit a fake flag. That is part of the challenge and was ignored.

The `1eee_754_poly_m4dn` value matches the IEEE-754 / polynomial hint, while `th1s_1s_4_f4k3_h0n3y` is explicitly labelled as the honeypot.

## Result

The CTFd API returned `correct` for:

```text
sherlockdgdg{1eee_754_poly_m4dn}
```
