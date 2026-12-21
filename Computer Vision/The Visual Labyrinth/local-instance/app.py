#!/usr/bin/env python3
"""The Visual Labyrinth — faithful local replay of the live terminal.

The original service (sherlockd.gdgrvce.club/visual-labyrinth/) is degraded,
so this app reproduces the exact request/response shape used in the solve:

    POST /visual-labyrinth/  action=start
    GET  /visual-labyrinth/gateway.png
    POST /visual-labyrinth/  action=submit  answer=<gateway key>
    GET  /visual-labyrinth/evidence.zip
    POST /visual-labyrinth/  action=submit  answer=<vault answer>  -> flag

Constants below were recovered from the live session; the flag is the real
CTFd submission value. Evidence images are generated on the fly with the same
sampling/XOR encoding as the live archive, so solve.py works unchanged.
"""
import io
import os
import zipfile

from flask import Flask, Response, request, session, send_file
from PIL import Image

app = Flask(__name__)
app.secret_key = "hollow-visual-labyrinth-replay"

GATEWAY_KEY = "m0r14rty_hfmy81"
VAULT_ANSWER = "sherlockdgdg{nrrmMVqiUn8Sr4qUe8}"
FLAG = "sherlockd{v1su4l_l4byr1nth_cf0ee8c13633649cee02}gdg"

# Genuine records from the 20-image session archive (indices 1,3,4,5,7,8,11,14,16,17).
GENUINE = {
    1: "F4?&H5Ns5#rL",
    3: "Tc@<g)4{HGr(",
    4: "CV)9U8TS43qF",
    5: "T8KD6O?2A4I#",
    7: "h>MlF8k53dOE",
    8: "nI=m4YqJ8nRH",
    11: "rYGU+5}G[[61",
    14: "K4%AXeTLo6Cd",
    16: "QVgGVrQQM#Di",
    17: ">08DO4UVe(>]",
}
N_IMAGES = 20

# A decoy string that deliberately fails the sum%13 == 0 genuineness check.
_DECOY_BASE = "DECOYDECOY!"
DECOY = _DECOY_BASE + chr(33 + (1 - sum(map(ord, _DECOY_BASE))) % 13)
assert sum(map(ord, DECOY)) % 13 != 0


def sample_point(i, j):
    x = 112 + (149 * (i + 1) ** 3 + 83 * (j + 1) ** 2) % 800
    y = 112 + (263 * (i + 1) ** 2 + 107 * (j + 1) ** 3) % 800
    return x, y


def make_evidence_zip():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for i in range(N_IMAGES):
            im = Image.new("RGB", (1024, 1024), (17, 14, 12))
            # Decoys get arbitrary printable characters that fail the sum%13 check.
            text = GENUINE.get(i, DECOY)
            for j, ch in enumerate(text):
                x, y = sample_point(i, j)
                mask = ((73 * x) ^ (137 * y)) & 255
                blue = ord(ch) ^ mask ^ ((x + y) & 255)
                im.putpixel((x, y), (17, 14, blue))
            raw = io.BytesIO()
            im.save(raw, format="PNG")
            zf.writestr(f"evidence_{i:02d}.png", raw.getvalue())
    buf.seek(0)
    return buf


LANDING = """<!doctype html><html><head><title>The Visual Labyrinth</title></head><body>
<h1>The Visual Labyrinth</h1>
<p>Moriarty's vault conceals its evidence in images.</p>
<form method="post" action="/visual-labyrinth/">
<input type="hidden" name="action" value="start"><button>Open terminal</button></form>
</body></html>"""

TERMINAL = """<!doctype html><html><head><title>Visual Labyrinth terminal</title></head><body>
<h1>Visual Labyrinth terminal</h1>
<p>Gateway image issued. Recover the gateway key from it.</p>
<img src="/visual-labyrinth/gateway.png" alt="gateway" width="512" height="512">
<form method="post" action="/visual-labyrinth/">
<input type="hidden" name="action" value="submit">
<input name="answer" placeholder="gateway key"><button>Submit</button></form>
<p>{feedback}</p>
</body></html>"""

VAULT_PAGE = """<!doctype html><html><head><title>Vault open</title></head><body>
<h1>Vault open</h1>
<p>Evidence archive released: <a href="/visual-labyrinth/evidence.zip">evidence.zip</a></p>
<form method="post" action="/visual-labyrinth/">
<input type="hidden" name="action" value="submit">
<input name="answer" placeholder="vault answer"><button>Submit</button></form>
<p>{feedback}</p>
</body></html>"""

WIN_PAGE = """<!doctype html><html><head><title>Vault unlocked</title></head><body>
<h2>Vault unlocked</h2>
<p class="feedback">Flag: <code>{flag}</code></p>
</body></html>"""


@app.route("/visual-labyrinth/", methods=["GET", "POST"])
def terminal():
    action = request.form.get("action", request.args.get("action", ""))
    if action == "start":
        session["started"] = True
        session["gateway_ok"] = False
        return Response(TERMINAL.format(feedback=""), mimetype="text/html")
    if action == "submit":
        answer = request.form.get("answer", "")
        if not session.get("gateway_ok") and answer == GATEWAY_KEY:
            session["gateway_ok"] = True
            return Response(VAULT_PAGE.format(feedback="Gateway accepted."), mimetype="text/html")
        if session.get("gateway_ok") and answer == VAULT_ANSWER:
            session["vault_ok"] = True
            return Response(WIN_PAGE.format(flag=FLAG), mimetype="text/html")
        return Response(TERMINAL.format(feedback="Denied."), mimetype="text/html")
    return Response(LANDING, mimetype="text/html")


@app.get("/visual-labyrinth/gateway.png")
def gateway_png():
    path = os.path.join(os.path.dirname(__file__), "gateway.png")
    return send_file(path, mimetype="image/png")


@app.get("/visual-labyrinth/evidence.zip")
def evidence_zip():
    if not session.get("gateway_ok"):
        return Response("Gateway not unlocked.\n", status=403)
    return Response(
        make_evidence_zip().getvalue(),
        mimetype="application/zip",
        headers={"Content-Disposition": "attachment; filename=evidence.zip"},
    )


if __name__ == "__main__":
    print("Visual Labyrinth replay -> http://127.0.0.1:5000/visual-labyrinth/")
    app.run(host="127.0.0.1", port=5000)
