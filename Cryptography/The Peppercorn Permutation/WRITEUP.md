# The Peppercorn Permutation — Writeup

- **Challenge ID:** 35
- **Category:** Cryptography
- **Flag:** `sherlockdgdg{qu1nc3_4nd_5cumb1e_117}`
- **Live interaction used:** the Tally Lamp oracle at `https://lamp.gdgrvce.club`

## Solution

### 1. Recover the lamp setting from the oracle

The lamp has 66 marks:

```text
ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789{}_-
```

A card is 11 shelves × 7 marks. On each shelf, the 7th mark is the balance: the sum of the first six mark numbers mod 66. The lamp maps wheel position `w = c*11 + r` to card mark `r*7 + c`.

Start a session and press a card where all 66 setting marks are the same value `v`. The lamp returns 66 candles, `|` where the hidden key mark equals `v`, `.` otherwise. Repeating for all 66 values recovers the full key:

```python
import requests
b = "https://lamp.gdgrvce.club"
sid = requests.post(b + "/session", json={}).json()["sid"]
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789{}_-"

def mkcard(vals):
    card = [None] * 77
    for w, v in enumerate(vals):
        r, c = w % 11, w // 11
        card[r*7 + c] = v
    for r in range(11):
        six = card[r*7:r*7+6]
        card[r*7+6] = A[sum(A.index(x) for x in six) % 66]
    return "".join(card)

key = [None] * 66
for v in A:
    d = requests.post(b + "/press", json={"sid": sid, "card": mkcard([v]*66)}).json()
    for i, ch in enumerate(d["lamp"]):
        if ch == "|":
            key[i] = v
```

Recovered key:

```text
rJaIjW5Kg6RRjPh6P144Hj0s{Hvr}tvPCHkwNurTpD3WScKwMm_gImAXbWTjujzUS
```

### 2. Decrypt the ledger strips

The manual gives:

```text
p_j = (c_j - K[(j mod 66 + j div 66 + p_{j-1}) mod 66]) mod 66
```

The journal contradicts the manual: the wheel turns backwards each revolution, and the copy was read “as the crow flies” (across, never down). Brute-forcing the five strip orders, row/column reads, and the sign of `j div 66` gives readable plaintext for order `(3,0,4,1,2)` with the standard formula. `_` marks spaces.

The plaintext contains:

```text
qu1nc3_4nd_5cumb1e_117
```

## Result

The CTFd API returned `correct` for:

```text
sherlockdgdg{qu1nc3_4nd_5cumb1e_117}
```

A runnable offline recreation of the tally-lamp oracle is included in [`local-instance/`](local-instance/), so the key-recovery step can be repeated without the original website.
