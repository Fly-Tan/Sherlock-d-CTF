# Sherlock'd 2026 Quals - [Reverse Engineering] The Engineer's Last Testament

| Field | Score (final) | Solved |
|---|---|---|
| Reverse Engineering | 50 | 2026-12-20 14:12 KST |

### Description

> Sherlock has recovered a damaged authentication program from an abandoned engineer's workshop. The engineer claimed that the truth was hidden inside the program itself, but the authentication mechanism appears to contain something else.

<br>

### Analysis

An authentication binary that takes a 16-character input and compares the hash to `0x486e007b`. That comparison was a decoy.

A loop inside main XOR-decrypts a hidden blob in `.rodata`, but only decrypts the last 15 bytes and never prints them. The blob is 31 bytes formed by overlapping `0x22a0` (16 bytes) and `0x22b0` (16 bytes) on the stack, and the keystream is of the form `k ^ (0x10 + 0x11*i)`.

<br>

### Solve

`k` is built from one byte `bl` and four other hidden-buffer bytes. I tried all 256 values of `bl` and found the one where the output was printable: `bl=102`, `k=216`.

```python
s10 = bytearray(b[0x22a0:0x22b0] + b'\0' * 15)
s10[0xf:0x1f] = b[0x22b0:0x22c0]          # the two pieces overlap by one byte
hid = bytes(ror3(x ^ bl) for x in b[0x2280:0x22a0])
stk = bytes(s10) + b'\0' + hid
k = bl
for idx in (7, 3, 19, 4):
    k ^= stk[0x1f + idx]
    k = ((k << 1) | (k >> 7)) & 0xff
# the program decrypts only i=0..14. Extending the keystream 16 slots back decrypts all 31 bytes
out = bytes((k ^ ((0x10 + 0x11 * i) & 0xff)) ^ s10[0x10 + i] for i in range(-16, 15))
```

Extending the keystream backwards to decrypt all 31 bytes gave the flag.

<br>

### Flag

```
sherlockdgdg{w@ts0ns_l@st_clu3}
```
