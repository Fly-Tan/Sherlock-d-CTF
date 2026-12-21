# Sherlock'd 2026 Quals - [Reverse Engineering] The Fourth Clock

| Field | Score (final) | Solved |
|---|---|---|
| Reverse Engineering | 100 | 2026-12-20 14:15 KST |

### Description

> In the clockmaker's workshop, four clocks turn a single spool. [...] Before he fled, the clerk kept the final wheels and the last register readings, then erased the verdict.
>
> "The machine remembers how it ended, Watson," Holmes says. "Run it backwards and it will tell us how it began."

<br>

### Analysis

We received the `clock` binary, a spool file, and three bench cards. The spool structure is:

- magic `CLK5SPL`, at `0x08` the number of records per clock N (records are 24 bytes, the four ribbons start at `0xc0`)
- `0x0c` initial key, `0x2c` initial chooser
- `0x34..0xc0` final wheel, key, chooser, alphabet (the binary compares against these values)
- an FNV-1a64 trailer at the end

The nine commands (movements) were a small register program sealed in cards at `.rodata 0x3100`. Unsealing them one by one showed they are all invertible. Commands 4 and 7 swap or borrow two registers.

<br>

### Solve

I first built a forward emulator and confirmed the three bench cards produced final pages matching the binary. Then I ran DFS backwards from the final state. At each step I assumed which of the four clocks had moved last, and pruned branches with the record seal check and the "is this clock actually chosen in this state" (chooser) check.

```python
def unmove(o, A2, B2, D, imm, sh):   # values after movement o -> before
    if o == 0: return (A2 - (rol(B2, sh) ^ imm)) & M, B2
    if o == 1: return A2 ^ ((rol(B2, sh) * (imm | 1)) & M), B2
    if o == 6: return (((A2 - B2) & M) * pow(imm | 1, -1, 1 << 64)) & M, B2
    if o == 8: return sbox_inv(A2 ^ rol(B2, sh) ^ imm), B2
    # simplified (remaining movements omitted)

# one DFS step (simplified, skipping used-clock handling)
if not seal_ok(buf, c, p, key):
    continue
cc = (ch_old ^ fw(W2, 4, t)) & 3      # clock chosen in the restored state
if cc != c:
    continue
```

The history was uniquely determined. Concatenating the eight restored initial wheels (64 bytes) gives the flag string directly. Feeding it to the real binary returned `accepted`, and changing a single character was rejected.

<br>

### Flag

```
sherlockdgdg{4_cl0cks_1_sp00l__1cc7fb5f5684f3ffff7dd76efa178044}
```
