#!/usr/bin/env python3
"""Local recreation of the Tally Lamp oracle (challenge #35).

The original service (https://lamp.gdgrvce.club) is a black-box oracle: it
holds a hidden 66-mark setting and answers a "setting card" with 66 candles.
This is a faithful reimplementation of the documented contract, so the
key-recovery step of the writeup can be replayed offline.

Endpoints (all POST except /health):
  GET  /health   -> {"warm": true, ...}
  POST /session  -> {"sid": "<hex>", "limits": {"per_minute": 90, "per_day": 1500}}
  POST /press    -> {"lamp": "||||...."}  body: {"sid": ..., "card": "<77 marks>"}
  POST /attest   -> verdict of a submitted ward body: {"sid": ..., "ward": "..."}

Run:  python3 app.py        (listens on 127.0.0.1:5000)
Then run: python3 solve.py
"""
import json
import os
import secrets
import time
from collections import defaultdict

from flask import Flask, jsonify, request

app = Flask(__name__)

ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789{}_-"
assert len(ALPHA) == 66

# The hidden setting recovered from the original oracle during the solve.
# Keeping it here makes the recreation deterministic and the flag replayable.
KEY = json.load(open(os.path.join(os.path.dirname(__file__), "key.json")))
assert len(KEY) == 66

PER_MINUTE = 90
PER_DAY = 1500

_sessions = {}          # sid -> {"presses": [...], "created": ts}
_global_presses = []    # timestamps for the daily cap


def _card_is_warped(card):
    """A card is 11 shelves x 7 marks; the 7th of each shelf is the balance.

    Returns True if the card is malformed or any balance mark disagrees with
    the sum of the shelf's first six marks (mod 66).
    """
    if not isinstance(card, str) or len(card) != 77:
        return True
    if any(ch not in ALPHA for ch in card):
        return True
    for r in range(11):
        shelf = card[r * 7:r * 7 + 7]
        six = shelf[:6]
        if ALPHA[sum(ALPHA.index(x) for x in six) % 66] != shelf[6]:
            return True
    return False


def _rate_limited(sid):
    now = time.time()
    s = _sessions.get(sid)
    if s is None:
        return "cold"
    # prune this session's last-minute presses
    s["presses"] = [t for t in s["presses"] if now - t < 60]
    if len(s["presses"]) >= PER_MINUTE:
        return "cooldown"
    _global_presses[:] = [t for t in _global_presses if now - t < 86400]
    if len(_global_presses) >= PER_DAY:
        return "spent"
    s["presses"].append(now)
    _global_presses.append(now)
    return None


@app.get("/health")
def health():
    return jsonify({"warm": True, "marks": 66, "per_minute": PER_MINUTE,
                    "per_day": PER_DAY})


@app.post("/session")
def session():
    sid = secrets.token_hex(16)
    _sessions[sid] = {"presses": [], "created": time.time()}
    return jsonify({"sid": sid,
                    "limits": {"per_minute": PER_MINUTE, "per_day": PER_DAY}})


@app.post("/press")
def press():
    body = request.get_json(silent=True) or {}
    sid = body.get("sid")
    err = _rate_limited(sid)
    if err:
        return jsonify({"error": err}), (401 if err == "cold" else 429)
    card = body.get("card")
    if _card_is_warped(card):
        return jsonify({"error": "warped"}), 400
    # The lamp reads the 66 setting marks (6 per shelf x 11 shelves).
    # Wheel position w = c*11 + r maps to card index r*7 + c.
    lamp = []
    for w in range(66):
        r, c = w % 11, w // 11
        lamp.append("|" if card[r * 7 + c] == KEY[w] else ".")
    return jsonify({"lamp": "".join(lamp)})


@app.post("/attest")
def attest():
    """The seal-clerk checks a submitted ward (plain flag inner text)."""
    body = request.get_json(silent=True) or {}
    sid = body.get("sid")
    if sid not in _sessions:
        return jsonify({"error": "cold"}), 401
    ward = body.get("ward", "")
    expected = "qu1nc3_4nd_5cumb1e_117"
    if ward == expected:
        return jsonify({"verdict": "true",
                        "flag": "sherlockdgdg{" + expected + "}"})
    return jsonify({"verdict": "false"})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
