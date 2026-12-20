#!/usr/bin/env python3
"""Functional local replica of 'The Reichenbach Heist'.

Rebuilt from the live service (still reachable at audit time). The chain is:
  Exhibit A shadow math -> nearest whole UTC hour (09)
  Alibis -> suspect surname (marlowe)
  /reichenbach-checkpoint validates both, then points to the profile image
  Profile image EXIF -> /marlowe/ -> final dispatch -> flag

The final dispatch site (v-marlowe-1889.github.io) is now dead, so the dispatch
phrase is reconstructed here; see README.md for the fidelity note.
"""
from flask import Flask, Response, request, make_response
import html

app = Flask(__name__)
UTC_HOUR = "09"
SURNAME = "marlowe"
# The dispatch phrase from the (now offline) final site. Leetspeak applied in
# the same way the original page specified: a->4, e->3, i->1, o->0.
PHRASE = "silver strings"

LEET = str.maketrans({"a": "4", "e": "3", "i": "1", "o": "0"})
FLAG = "sherlockd{"
FLAG += PHRASE.translate(LEET).replace(" ", "_") + "_"
FLAG += SURNAME.translate(LEET) + "_" + UTC_HOUR
FLAG += "}gdg"

STYLE = """
body{color:#231e18;background:#f7f3ea;max-width:34rem;margin:3rem auto;padding:0 1.25rem;font:1rem/1.6 Georgia,serif}
h1{line-height:1.15}label{display:block;margin-top:1rem}input,button{font:inherit;padding:.4rem .6rem}
button{display:block;margin-top:1rem;cursor:pointer}.status{padding:.6rem;border-left:3px solid #8b7651}
"""

CHECKPOINT = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Reichenbach case checkpoint</title><style>%s</style>
<main><h1>Reichenbach case checkpoint</h1>
<p class="status" role="status">%s</p>
<form action="/reichenbach-checkpoint" method="post">
<label for="hour">UTC hour</label><input id="hour" name="hour" inputmode="numeric" pattern="[0-9]{1,2}" maxlength="2" required>
<label for="surname">Suspect's surname</label><input id="surname" name="surname" maxlength="32" required>
<button>Check evidence</button></form></main></html>"""


@app.get("/")
def exhibit():
    return Response("""<!doctype html><html><head><title>The Reichenbach Heist</title></head><body>
<h1>The Reichenbach Heist</h1>
<p>A Stradivarius vanished from the Lalbagh Glass House. Use the forensic measurements to find
the closest whole UTC hour, then compare the alibis.</p>
<h2>Exhibit A</h2><dl>
<dt>Location</dt><dd>12.9502 N, 77.5846 E</dd>
<dt>Date</dt><dd>22 September 2026</dd>
<dt>Ridge mast height</dt><dd>8.5 metres</dd>
<dt>Ground shadow</dt><dd>6.3 metres</dd>
<dt>Shadow bearing</dt><dd>72 degrees clockwise from north</dd>
</dl>
<h2>The alibis</h2>
<ul>
<li>marlowe_curates - Barangaroo Reserve, Sydney - sunny afternoon, "global bids"</li>
<li>julian_runs - Bengaluru - midday tempo run, 10.4 km</li>
<li>maya_lens_heritage - Bengaluru Palace Grounds - mid-afternoon shadows</li>
</ul>
<p><a href="/reichenbach-checkpoint">Check the UTC hour and surname</a></p>
</body></html>""", mimetype="text/html")


@app.route("/reichenbach-checkpoint", methods=["GET", "POST"])
def checkpoint():
    if request.method == "GET":
        return Response(CHECKPOINT % (STYLE, "Enter the hour from Exhibit A and the surname supported by the alibis."), mimetype="text/html")
    hour = request.form.get("hour", "").strip().lstrip("0") or "0"
    surname = request.form.get("surname", "").strip().lower()
    if hour == UTC_HOUR.lstrip("0") and surname == SURNAME:
        msg = ("The evidence agrees. Examine the suspect's original profile image for the next lead. "
               "<a href='/marlowe/'>Open the dispatch</a>")
    else:
        msg = "The evidence does not match both answers. Recheck the hour and the alibis."
    return Response(CHECKPOINT % (STYLE, msg), mimetype="text/html")


@app.get("/marlowe/")
def dispatch():
    return Response(f"""<!doctype html><html><head><title>Marlowe Curates</title></head><body>
<h1>Marlowe Curates - Art Advisory</h1>
<p>Independent art advisory, acquisitions for the discerning collector.</p>
<h2>Final dispatch</h2>
<p>The violin's provenance resolves to a single phrase:</p>
<p><code>{html.escape(PHRASE)}</code></p>
<p>Use the words from the dispatch, the surname, and the two-digit UTC hour, in that order.
Apply a&#8594;4, e&#8594;3, i&#8594;1, o&#8594;0.</p>
<p><code>{html.escape(FLAG)}</code></p>
</body></html>""", mimetype="text/html")


@app.get("/flag")
def flag():
    return Response(FLAG + "\n", mimetype="text/plain")


if __name__ == "__main__":
    print("Reichenbach Heist replica -> http://127.0.0.1:5000/")
    print("flag:", FLAG)
    app.run(host="127.0.0.1", port=5000)
