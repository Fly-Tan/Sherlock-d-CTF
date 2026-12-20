# The Fourth Clock — Writeup

## TL;DR

The spool stores the **final** state of the machine, not the initial one. Every turn of the machine is invertible, so we can rewind all 1024 turns from the final page and recover the 64-byte initial verdict — which is the flag.

```
sherlockdgdg{4_cl0cks_1_sp00l__1cc7fb5f5684f3ffff7dd76efa178044}
```

## Artifacts

- `clock-linux` — the verifier/emulator
- `spool.bin` — the recorded spool containing the initial keys, the final page, and all 4×256 sealed turns
- `bench-cards.json` — sample input/output pairs used to validate the emulator model

## Spool format

`spool.bin` starts with magic `CLK5SPL\0`:

| Offset | Size | Meaning |
|---:|---:|---|
| `0x00` | 8 | magic |
| `0x08` | 4 | `n`, number of turns per clock (256) |
| `0x0c` | 32 | 4 initial clock keys |
| `0x2c` | 8 | initial chooser |
| `0x34` | 0x8c | final page: 8 wheels, 4 final keys, final chooser, 4 alphabets (9 bytes each) |
| `0xc0` | `4*n*24` | sealed 24-byte records, laid out by clock then position |
| end-8 | 8 | FNV-1a 64 checksum of everything before it |

Each 24-byte record decrypts to:

```text
[ w0:8 ][ w1:8 ][ seal:8 ][ b0 b1 b2 b3 b4 b5 b6 b7 ... ]
```

The stream cipher is `plain[j] = rec[j] ^ byte(mix((key + G + j*G) & MASK), (j&7)*8)`, where `G = 0x9e3779b97f4a7c15` and `mix` is the splitmix64 finalizer.

## Forward machine

For turn `i` (0…1023):

1. Pick clock `c` from
   `((chooser & 0xffffffff) ^ (hashw(W, 4, i) & 0xffffffff)) & 3`,
   skipping clocks that have already consumed all `n` records.
2. Decrypt record `(c, p)`, verify
   `seal == mix((c<<48) ^ (p ^ key) ^ w0 ^ rol(w1,23))`.
3. Select movement `m = alpha[c][b0 % 9]`, where `alpha[c]` is that clock's current 9-byte alphabet.
4. Compute `rot = ((key >> 5) + c) & 7` and the three wheel indices
   `r1 = (b1+rot)&7`, `r2 = (b2+rot)&7`, `r3 = (b3+rot)&7`.
5. Load `[W[r1], W[r2], W[r3], w1, (b4%63)+1, 1]` into a 16-word register file using the movement's `input_map`, execute its obfuscated card program, and write the two results back to `W[r1]` and `W[r2]`.
6. Swap `alpha[c][b5%9]` with `alpha[c][(plain[6] | plain[7]<<8) >> 3 % 9]`.
7. Wind the acting clock:
   `nk = (rol(key ^ hashw(W,c,p), 11) + G) & MASK`.
8. Wind the chooser:
   `chooser = rol((chooser + nk) ^ hashw(W,c+1,i) ^ i, 17)`.

The nine movements are small register machines; their bytecode is XOR-obfuscated with a state that depends on `mix(rdi + k)` and `mix(ins ^ rdi ^ k)`. I recovered `input_map`, `outpair`, opcode counts, and the opaque constants directly from the ELF and validated the whole model against `bench-cards.json`.

## Rewinding

Starting from the final page:

- `W`, `keys`, `chooser`, and `alpha` are known.
- For each candidate clock with remaining records, invert the key winding:
  `key_before = ror(keys[c] - G, 11) ^ hashw(W, c, p)`.
- Decrypt and verify the seal; undo the alphabet swap; invert the movement to recover `W_before`.
- Invert the chooser winding and verify that the reconstructed chooser would indeed have selected clock `c`.

Exactly one candidate survived at every step of the 1024-turn rewind. After the last step, `W` is the original 64-byte verdict:

```text
sherlockdgdg{4_cl0cks_1_sp00l__1cc7fb5f5684f3ffff7dd76efa178044}
```

## Verification

Running the supplied verifier with the recovered string prints `accepted`:

```bash
printf '%s\n' 'sherlockdgdg{4_cl0cks_1_sp00l__1cc7fb5f5684f3ffff7dd76efa178044}' | ./clock-linux spool.bin
```
