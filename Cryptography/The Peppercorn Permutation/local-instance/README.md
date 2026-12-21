# Tally Lamp — local recreation

A faithful offline recreation of the Tally Lamp oracle from **The Peppercorn
Permutation** (challenge #35, Cryptography). The original service at
`https://lamp.gdgrvce.club` is part of the live CTF; this lets you replay the
key-recovery and decryption steps without it.

## Files

- `app.py` — Flask oracle with the same four doors as the original:
  - `GET  /health` — warmth / limits
  - `POST /session` — mints a `sid` (90 presses/minute, 1500/day)
  - `POST /press` — body `{"sid": ..., "card": "<77 marks>"}` → `{"lamp": "||..|."}`
  - `POST /attest` — body `{"sid": ..., "ward": "..."}` → verdict + flag
- `key.json` — the recovered 66-mark setting (the lamp's hidden state).
- `ledger_transcribed.txt` — the five cipher strips from the handout.
- `solve.py` — end-to-end solver.

## Run

```bash
python3 -m pip install flask requests
python3 app.py          # terminal 1: oracle on 127.0.0.1:5000
python3 solve.py        # terminal 2: recovers key, decrypts strips
```

## How it works

1. **Key recovery.** Build a 77-mark card whose 66 setting marks (wheel
   position `w = c*11 + r` → card index `r*7 + c`) are all the same mark `v`,
   with each shelf's 7th mark set to the balance (sum of the six mod 66) so the
   card is not rejected as `warped`. The lamp lights a candle where your mark
   matches its hidden setting. Repeat for all 66 marks to read the whole key.

2. **Decryption.** Recover plaintext with
   `p_j = (c_j - K[(j mod 66 + j div 66 + p_{j-1}) mod 66]) mod 66`.
   Honoria's journal says the wheel turns backwards and the shelves were read
   across; brute-forcing the five strip orders, read direction and sign of the
   revolution term yields readable plaintext for order `(3,0,4,1,2)` with
   `sign=-1`, giving the flag text `qu1nc3_4nd_5cumb1e_117`.

## Result

```text
sherlockdgdg{qu1nc3_4nd_5cumb1e_117}
```

See the [full writeup](../WRITEUP.md).
