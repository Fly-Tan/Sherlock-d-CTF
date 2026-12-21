#!/usr/bin/env python3
"""Offline solve for The Peppercorn Permutation using the local lamp recreation.

Start the oracle first:   python3 app.py
Then run:                 python3 solve.py

Reproduces both steps:
  1. recover the 66-mark key via the all-one-mark card probing trick;
  2. decrypt the five ledger strips (brute-forcing strip order / read direction
     / sign of the revolution term) to reveal the flag text.
"""
import itertools
import json
import re

import requests

BASE = "http://127.0.0.1:5000"
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789{}_-"
IDX = {c: i for i, c in enumerate(A)}


def mkcard(vals):
    """Build a 77-mark card from 66 wheel-position values (w = c*11 + r)."""
    card = [None] * 77
    for w, v in enumerate(vals):
        r, c = w % 11, w // 11
        card[r * 7 + c] = v
    for r in range(11):
        six = card[r * 7:r * 7 + 6]
        card[r * 7 + 6] = A[sum(IDX[x] for x in six) % 66]
    return "".join(card)


def recover_key():
    sid = requests.post(BASE + "/session", json={}, timeout=10).json()["sid"]
    key = [None] * 66
    for v in A:
        d = requests.post(BASE + "/press",
                          json={"sid": sid, "card": mkcard([v] * 66)},
                          timeout=10).json()
        for i, ch in enumerate(d["lamp"]):
            if ch == "|":
                key[i] = v
    return "".join(key)


def decrypt(cs, key, sign=1, divsign=1, init=0):
    out = []
    prev = init
    for j, ch in enumerate(cs):
        pos = (j % 66 + divsign * (j // 66) + sign * prev) % 66
        p = (IDX[ch] - IDX[key[pos]]) % 66
        out.append(A[p])
        prev = p
    return "".join(out)


def main():
    key = recover_key()
    print("Recovered key:", key)
    local_key = "".join(json.load(open("key.json")))
    assert key == local_key, "key recovery mismatch"

    txt = open("ledger_transcribed.txt").read()
    strips = re.findall(r"strip [IV]+\s+([A-Za-z0-9{}_-]+)", txt)
    assert len(strips) == 5

    # The journal says the shelves were read across (row-wise) and the wheel
    # turns backwards; brute-force strip order, read direction and the sign of
    # the revolution / feedback terms. The working combination is order
    # (3,0,4,1,2), row mode, sign=1, divsign=1.
    for order in itertools.permutations(range(5)):
        ss = [strips[i] for i in order]
        for mode in ("row", "col"):
            if mode == "row":
                msg = "".join("".join(s[i] for s in ss) for i in range(81))
            else:
                msg = "".join(ss)
            for sign in (1, -1):
                for divsign in (1, -1):
                    pt = decrypt(msg, key, sign, divsign)
                    if "qu1nc3" in pt or "5cumb1e" in pt:
                        print("order", order, "mode", mode,
                              "sign", sign, "divsign", divsign)
                        print(pt.replace("_", " "))
                        m = re.search(r"qu1nc3[_ ]4nd[_ ]5cumb1e[_ ]117", pt)
                        if m:
                            ward = m.group(0).replace(" ", "_")
                            print("FLAG: sherlockdgdg{" + ward + "}")


if __name__ == "__main__":
    main()
