# Sherlock'd 2026 Quals - [Reverse Engineering] The Dancing Men

| Field | Score (final) | Solved |
|---|---|---|
| Reverse Engineering | 50 | 2026-12-20 14:15 KST |

### Description

> Dr. Watson tried running the file. It demands a passkey, and when the wrong one is entered, the dancing men remain silent.
> "The key was never the point, Watson. Somewhere in that file is a locked room with our answer inside it. Find the room. Find the lock. The passkey is only the door handle."

<br>

### Analysis

A Windows PE64 that asks for a passkey. Inside is a custom VM.

- A 256-byte table is built by XORing `.rdata` bytes with `(0x37 - 0x63*i)`.
- The VM bytecode (0x388 bytes) and strings are XORed with the output of an ARX sponge hash seeded with this table; only the domain values differ (strings 0x1001, code 0x2002).
- Instructions are 8 bytes, XORed again with the table, then a dispatch table selects the handler.

I ported the hash and VM to Python and ran it as-is.

<br>

### Solve

The passkey check was an expression invertible byte by byte, so the 27-character passkey (`<redacted>`) came out quickly. But as the description said, the passkey was only the handle.

On success the VM writes `mem[0x100]=1` and produces a key16, which is independent of the input. The final blob is XORed with the result of hashing the key twice with the table and key16, over seven candidates.

```python
def final(m):
    vm = m[A(VM):A(VM) + 0x200]
    key = bytes(m[A(TBL):A(TBL) + 256]) + bytes(vm[0x101:0x111])
    k1 = hsh(key, 0x3003, 0x20)
    k2 = hsh(k1, 0x3004, 0x40)
    return [bytes(x ^ y for x, y in zip(rd(0x20a70 + i * 0x40, 0x40), k2)) for i in range(7)]
```

If key16 is zero or wrong, the decoy `CTF{th3_g4m3_15_4f00t_m0r14rty}` comes out. Supplying the VM-produced key16 gives `CTF{d4nc1ng_m3n_0f_b4k3r_5tr33t}`. The plaintext was in `CTF{...}` form, so I converted it to the competition format and submitted; it was correct.

<br>

### Flag

```
sherlockdgdg{d4nc1ng_m3n_0f_b4k3r_5tr33t}
```
