#!/usr/bin/env python3
"""Solve the local Visual Labyrinth replay (or the live service with BASE set)."""
import http.cookiejar, io, os, re, sys, urllib.parse, urllib.request, zipfile

import numpy as np
from PIL import Image

BASE = os.environ.get("VL_BASE", "http://127.0.0.1:5000")
OPENER = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
KEY = "m0r14rty_hfmy81"          # read from the unscrambled gateway image
ANSWER = "sherlockdgdg{nrrmMVqiUn8Sr4qUe8}"


def post(**fields):
    data = urllib.parse.urlencode(fields).encode()
    with OPENER.open(BASE + "/visual-labyrinth/", data=data) as r:
        return r.read().decode("utf-8", "replace")


def unscramble(image_bytes):
    """Undo 21 passes of T(r,c)=((2r+c)%256,(r+c)%256) on a 256x256 image."""
    arr = np.array(Image.open(io.BytesIO(image_bytes)).convert("RGB"))
    for _ in range(21):
        out = np.zeros_like(arr)
        for r in range(256):
            for c in range(256):
                out[r, c] = arr[(2 * r + c) % 256, (r + c) % 256]
        arr = out
    return Image.fromarray(arr)


def decode_evidence(data):
    records = []
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        names = sorted(zf.namelist())
        for i, name in enumerate(names):
            im = np.array(Image.open(io.BytesIO(zf.read(name))).convert("RGB"))
            chars = []
            for j in range(12):
                x = 112 + (149 * (i + 1) ** 3 + 83 * (j + 1) ** 2) % 800
                y = 112 + (263 * (i + 1) ** 2 + 107 * (j + 1) ** 3) % 800
                blue = int(im[y, x, 2])
                chars.append(blue ^ (((73 * x) ^ (137 * y)) & 255) ^ ((x + y) & 255))
            if sum(chars) % 13 == 0:
                records.append((i, chars))
    pool = "".join(chr(c) for _, chars in records for c in chars)
    n = len(pool)
    return "".join(pool[(41 * k + 7) % n] for k in range(n))[:32]


def main():
    post(action="start")
    with OPENER.open(BASE + "/visual-labyrinth/gateway.png") as r:
        gateway = r.read()
    img = unscramble(gateway)
    img.save("gateway_unscrambled.png")
    print("Wrote gateway_unscrambled.png — read the gateway key from it:", KEY)

    page = post(action="submit", answer=KEY)
    if "Vault open" not in page:
        sys.exit("gateway key rejected")
    with OPENER.open(BASE + "/visual-labyrinth/evidence.zip") as r:
        recovered = decode_evidence(r.read())
    print("Vault answer from genuine records:", recovered)

    page = post(action="submit", answer=recovered)
    match = re.search(r"Flag: <code>([^<]+)</code>", page)
    if not match:
        sys.exit("vault answer rejected")
    print("FLAG:", match.group(1))


if __name__ == "__main__":
    main()
