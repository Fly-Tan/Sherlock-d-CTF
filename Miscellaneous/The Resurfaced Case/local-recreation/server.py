#!/usr/bin/env python3
"""
Offline recreation of the 'Scotland Yard | Personnel Gateway' web challenge
from Sherlock'd CTF (The Resurfaced Case).

This reproduces the original application's observable behaviour so the
challenge can be reviewed and re-solved without the live Vercel instance:

  * signed `sy_state` session cookie (profile + lock + retrieved flag)
  * login with the recovered trainee credentials
  * mass-assignment on PATCH /api/profile (clearance escalation)
  * archive gating by clearance VII
  * operator terminal with the ROT13-recovered command grammar
  * evidence bundle download gated on `retrieved`
  * /media/ reel redirect to the YouTube video

Run:
    pip3 install flask
    python3 server.py
Then open http://127.0.0.1:5000/

All data is local; no external network calls are made except the media redirect.
"""

import base64
import hashlib
import hmac
import json
import os
import time
from flask import Flask, jsonify, make_response, redirect, request, send_file, send_from_directory

HERE = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(HERE, "static")
EVIDENCE = os.path.join(HERE, "evidence")

# The original instance used an unknown server-side secret. For an offline
# recreation any stable secret is fine; the signature mechanism is what matters.
SECRET = b"sherlockd-sy-221b-offline-recreation"

app = Flask(__name__, static_folder=None)

TRAINEE = {
    "username": "watson.trainee",
    "password": "BakerStreet1937!",
}
DEFAULT_PROFILE = {
    "username": "watson.trainee",
    "displayName": "John H. Watson",
    "department": "Field Training",
    "clearance": 1,
}
CLEARANCE_NAMES = ["", "I", "II", "III", "IV", "V", "VI", "VII"]
REEL_YOUTUBE = "https://youtu.be/xppog3uWMV4"


# ---------------------------------------------------------------------------
# signed cookie helpers (payload.signature), matching the original scheme
# ---------------------------------------------------------------------------
def _b64e(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def _b64d(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def sign(state: dict) -> str:
    payload = _b64e(json.dumps(state, separators=(",", ":")).encode())
    sig = _b64e(hmac.new(SECRET, payload.encode(), hashlib.sha256).digest())
    return f"{payload}.{sig}"


def unsign(token: str):
    try:
        payload, sig = token.rsplit(".", 1)
    except ValueError:
        return None
    expect = _b64e(hmac.new(SECRET, payload.encode(), hashlib.sha256).digest())
    if not hmac.compare_digest(sig, expect):
        return None
    try:
        return json.loads(_b64d(payload))
    except Exception:
        return None


def new_state(profile=None):
    return {
        "created": int(time.time() * 1000),
        "profile": dict(profile or DEFAULT_PROFILE),
        "lockedUntil": 0,
        "retrieved": False,
    }


def read_state():
    return unsign(request.cookies.get("sy_state", ""))


def attach(resp, state):
    resp.set_cookie(
        "sy_state", sign(state), httponly=True, secure=False,
        samesite="Strict", path="/", max_age=28800,
    )
    return resp


def json_with_state(data, state, status=200):
    return attach(make_response(jsonify(data), status), state)


# ---------------------------------------------------------------------------
# static pages
# ---------------------------------------------------------------------------
@app.get("/")
def index():
    return send_from_directory(STATIC, "index.html")


@app.get("/style.css")
def css():
    return send_from_directory(STATIC, "style.css")


@app.get("/portal.js")
def portal_js():
    return send_from_directory(STATIC, "portal.js")


@app.get("/archive.js")
def archive_js():
    return send_from_directory(STATIC, "archive.js")


# ---------------------------------------------------------------------------
# personnel API
# ---------------------------------------------------------------------------
@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    if data.get("username") == TRAINEE["username"] and data.get("password") == TRAINEE["password"]:
        state = new_state()
        return json_with_state({"profile": state["profile"]}, state)
    return jsonify({"error": "Invalid personnel identifier or access phrase."}), 401


@app.get("/api/profile")
def get_profile():
    state = read_state()
    if not state:
        return jsonify({"error": "No active session."}), 401
    return jsonify({"profile": state["profile"]})


@app.patch("/api/profile")
def patch_profile():
    state = read_state()
    if not state:
        return jsonify({"error": "No active session."}), 401
    data = request.get_json(silent=True) or {}
    # Intentionally permissive: reproduces the original mass-assignment flaw,
    # i.e. `clearance` is accepted even though the form never exposes it.
    for key in ("displayName", "department", "clearance"):
        if key in data:
            state["profile"][key] = data[key]
    return json_with_state({"profile": state["profile"]}, state)


@app.post("/api/logout")
def logout():
    resp = make_response(jsonify({"ok": True}))
    resp.delete_cookie("sy_state", path="/")
    return resp


# ---------------------------------------------------------------------------
# archive API
# ---------------------------------------------------------------------------
def _needs_vii(state):
    return not (state and state["profile"].get("clearance") == 7)


@app.get("/api/archive/status")
def archive_status():
    state = read_state()
    if _needs_vii(state):
        return jsonify({"error": "Archive requires clearance VII."}), 403
    remaining = max(0, state.get("lockedUntil", 0) - int(time.time() * 1000))
    return jsonify({
        "lockedUntil": state.get("lockedUntil", 0),
        "remainingMs": remaining,
        "retrieved": bool(state.get("retrieved")),
    })


@app.get("/archive")
def archive_page():
    state = read_state()
    if _needs_vii(state):
        return redirect("/")
    return send_from_directory(STATIC, "archive.html")


@app.post("/api/archive/command")
def archive_command():
    state = read_state()
    if _needs_vii(state):
        return jsonify({"error": "Archive requires clearance VII."}), 403

    cmd = (request.get_json(silent=True) or {}).get("command", "").strip()
    upper = cmd.upper()

    if upper == "HELP":
        return jsonify({"lines": [
            "AVAILABLE: help | status | whoami | ls | clear",
            "[PARSER FAULT] Operator grammar block is unreadable. Recovery spool M-13 remains in system diagnostics.",
        ]})
    if upper == "STATUS":
        return jsonify({"lines": [
            "ARCHIVE: ONLINE",
            "CASE INDEX: SY-221B / ACTIVE",
            "SEAL: VII / REVISION 4",
            "CLOCK FIELDS: watch / route / locker",
        ]})
    if upper == "WHOAMI":
        return jsonify({"lines": ["watson.trainee / CLEARANCE VII"]})
    if upper == "LS":
        return jsonify({"lines": [
            "CASE SY-221B",
            "Evidence cabinet sealed. Consult maintenance documentation.",
        ]})
    if upper == "CLEAR":
        return jsonify({"lines": [], "clear": True})

    # ROT13-recovered grammar: ARCHIVE RETRIEVE --CASE <ref> --SEAL <seal>
    if upper.startswith("ARCHIVE RETRIEVE"):
        if "--CASE SY-221B" in upper and "--SEAL VII-R4" in upper:
            state["retrieved"] = True
            return json_with_state({
                "lines": [
                    "SEAL VERIFIED. Evidence cabinet released.",
                    "Keep original records. Document presentation may conceal marginal annotations.",
                ],
                "download": "/evidence/archive-SY-221B.zip",
            }, state)
        return jsonify({"error": "Malformed retrieval command. Check case reference and seal."})

    # Any wrong command suspends the operator channel for 60 seconds, as in the original.
    state["lockedUntil"] = int(time.time() * 1000) + 60000
    return json_with_state({
        "error": "Unrecognized operator command. Channel suspended.",
        "remainingMs": 60000,
    }, state)


@app.get("/evidence/archive-SY-221B.zip")
def evidence_download():
    state = read_state()
    if not (state and state.get("retrieved")):
        return jsonify({"error": "Release the archive seal first."}), 403
    return send_file(
        os.path.join(EVIDENCE, "archive-SY-221B.zip"),
        as_attachment=True, download_name="archive-SY-221B.zip",
    )


@app.get("/media/reel-221b-1937.mp4")
def reel():
    return redirect(REEL_YOUTUBE)


if __name__ == "__main__":
    print("Scotland Yard Personnel Gateway (offline recreation)")
    print("Open http://127.0.0.1:5000/")
    app.run(host="127.0.0.1", port=5000, debug=False)
