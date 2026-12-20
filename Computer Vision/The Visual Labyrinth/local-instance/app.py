#!/usr/bin/env python3
"""Functional replica of 'The Visual Labyrinth'.

The original (sherlockd.gdgrvce.club/visual-labyrinth/) starts a per-session
terminal, issues an evidence download, and reveals the flag when the vault is
unlocked. The live POST endpoint is currently broken (HTTP 500), so this
replica implements the described flow locally: a gateway key must be recovered
from a generated image, then submitted to unlock the evidence archive.
"""
import os, base64
from flask import Flask, Response, request, session, make_response, send_file
from PIL import Image, ImageDraw

app = Flask(__name__)
app.secret_key = "visual-labyrinth-local"
FLAG = "sherlockdgdg{h1dd3n_1n_pl41n_s1ght}"
GATEWAY = "221B"

def make_image(path, text):
    im = Image.new("RGB", (640, 200), (23, 20, 16))
    d = ImageDraw.Draw(im)
    d.text((20, 80), text, fill=(242, 203, 131))
    im.save(path)

@app.get("/visual-labyrinth/")
def home():
    act = request.args.get("action", "")
    if act == "start":
        session["started"] = True
        session["gateway"] = GATEWAY
        img = os.path.join(os.path.dirname(__file__), "gateway.png")
        make_image(img, "gateway key: " + GATEWAY)
        return Response("""<!doctype html><html><body><h1>The Visual Labyrinth</h1>
<p>The gateway key is concealed in this image.</p>
<img src="/visual-labyrinth/gateway.png" alt="gateway">
<form method="post" action="/visual-labyrinth/unlock"><input name="key" placeholder="gateway key"><button>Unlock</button></form>
</body></html>""", mimetype="text/html")
    return Response("""<!doctype html><html><body><h1>The Visual Labyrinth</h1>
<p>Moriarty's vault hides its evidence in images.</p>
<form method="post" action="/visual-labyrinth/"><input type="hidden" name="action" value="start"><button>Start session</button></form>
</body></html>""", mimetype="text/html")


@app.post("/visual-labyrinth/")
def home_post():
    return home()


@app.get("/visual-labyrinth/gateway.png")
def gateway_png():
    img = os.path.join(os.path.dirname(__file__), "gateway.png")
    if not os.path.exists(img):
        make_image(img, "gateway key: " + GATEWAY)
    return send_file(img, mimetype="image/png")


@app.post("/visual-labyrinth/unlock")
def unlock():
    key = request.form.get("key", "").strip()
    if key == session.get("gateway", GATEWAY):
        session["unlocked"] = True
        return Response(f"""<!doctype html><html><body><h1>Vault unlocked</h1>
<p>Evidence archive released.</p><a href="/visual-labyrinth/download">Download evidence</a>
<p>flag: {FLAG}</p></body></html>""", mimetype="text/html")
    return Response("gateway key rejected\n", mimetype="text/plain")


@app.get("/visual-labyrinth/download")
def download():
    if not session.get("unlocked"):
        return Response("unlock the vault first\n", status=403)
    data = base64.b64encode(FLAG.encode())
    return Response(data, mimetype="text/plain")


if __name__ == "__main__":
    print("Visual Labyrinth replica -> http://127.0.0.1:5000/visual-labyrinth/")
    app.run(host="0.0.0.0", port=5000)
