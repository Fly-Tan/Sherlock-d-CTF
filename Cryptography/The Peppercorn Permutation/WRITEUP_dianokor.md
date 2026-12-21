# Sherlock'd 2026 Quals - [Cryptography] The Peppercorn Permutation

| Field | Score (final) | Solved |
|---|---|---|
| Cryptography | 50 | 2026-12-20 17:53 KST |

### Description

> [...] Her stock-book was written in a private mark-alphabet and run through the tally lamp, a counting machine her father built from a church clock's wheel-train. [...] All that survives is a clerk's fair copy of the ledger, the maker's directions for the lamp, a journal leaf that contradicts them, and a newspaper clipping of the auction.
>
> The lamp still stands in the counting-house [...] and it answers anyone who sets a card before it. Recover the ward.

<br>

### Analysis

Inside `crypto.zip` are a copy of the ledger (5 strips x 81 characters), the lamp manual, a journal leaf that disagrees with the manual, and an auction clipping. The alphabet is the 66 characters `A-Z a-z 0-9 { } _ -`.

The lamp is an oracle at `https://lamp.gdgrvce.club`. You get a sid with `POST /session`, then present a card to `POST /press` and get back a 66-character `lamp` string. A card is 11 shelves x (6 marks + a check cell of the sum mod 66). The default Python User-Agent gets a 403, so I switched to `curl/8.5.0`.

<br>

### Solve

1. Presenting a card with all 11 shelves' marks set to the same character s (check cell `6s mod 66`) lights up only the cells where `K[i] == s`. Iterating s and pressing 66 times including the first, I read the whole wheel key K (66 characters, not a permutation).
2. Ledger strips I–V are column transpositions with column keys A7 B2 C9 D4 E6. In ascending key order the columns are B, D, E, A, C; I put them back in those positions and read A–E across.
3. I applied the manual's formula exactly as written.

```python
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789{}_-"
def decrypt(ct, K):
    out, prev = [], 0
    for j, ch in enumerate(ct):
        idx = (j % 66 + j // 66 + prev) % 66
        p = (A.index(ch) - A.index(K[idx])) % 66
        out.append(p)
        prev = p                      # the previous plaintext char is added to the next wheel position
    return "".join(A[x] for x in out)
```

The plaintext begins `page_9_waste_book_of_lusk_and_daughters_...` and ends `..._read_across_ward_sherlockdgdg{...}--`. I also submitted the ward once to `/attest` and confirmed `{"proof":"sealed"}`.

#### Dead ends

The journal says the wheel turns backwards once per revolution. Reading that as subtracting `j // 66` breaks the text once the first revolution (66 characters) passes. The plaintext itself says "he turned the wheel backwards and the ward went into smoke". The journal is a decoy.

<br>

### Flag

```
sherlockdgdg{qu1nc3_4nd_5cumb1e_117}
```
