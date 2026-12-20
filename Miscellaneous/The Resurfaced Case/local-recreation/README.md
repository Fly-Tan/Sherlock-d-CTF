# Local Recreation — Scotland Yard Personnel Gateway

An offline, self-contained recreation of the web application from **The Resurfaced Case**, captured from the original live instance (`https://scotland-yard-ctf.vercel.app`). Use it to review or re-solve the challenge without depending on the live site.

## What is included

| Path | Description |
|---|---|
| `server.py` | Flask app reproducing the full server behaviour (session, login, mass-assignment, archive gating, terminal, evidence download) |
| `static/index.html` | Original personnel gateway / login page, including the hidden HTML comment with the GitHub clues |
| `static/archive.html` | Original restricted archive page, including the ROT13 parser spool and decoy files |
| `static/portal.js` | Original client-side login/profile/archive logic |
| `static/archive.js` | Original terminal UI logic |
| `static/style.css` | Original stylesheet |
| `evidence/archive-SY-221B.zip` | The original evidence bundle (12 files: DOCX records, logs, caches) |

## Run

```sh
pip3 install flask
python3 server.py
```

Open <http://127.0.0.1:5000/>.

## Solve path (for review)

1. **Credentials:** view source of `/` — the hidden comment names GitHub user `kag79901` and repo `JHW-221B-public-casebook`. The deleted file in commit history gives the formula: road + first-attachment year + closing mark → `BakerStreet1937!`. Log in as `watson.trainee`.
2. **Clearance:** `PATCH /api/profile` accepts a `clearance` field not exposed in the form (mass assignment). Set it to `7`. Reuse the refreshed `sy_state` cookie — the session is a signed cookie, so the old cookie still says clearance I.
3. **Archive command:** read the damaged parser spool in the Maintenance tab; ROT13 (offset XIII, A↔N) decodes it to `ARCHIVE RETRIEVE --CASE <CASE-REFERENCE> --SEAL <PROTOCOL-REVISION>`. Submit `ARCHIVE RETRIEVE --CASE SY-221B --SEAL VII-R4`.
4. **Evidence:** download `archive-SY-221B.zip`. Derive watch:route:locker = `2:21:37` from the DOCX margin annotations, `archive_route_cache.py`, and `locker_audit_1937.txt`. The reel filename `cmVlbC0yMjFiLTE5MzcubXA0` decodes to `reel-221b-1937.mp4`; `/media/` redirects to the [YouTube reel](https://youtu.be/xppog3uWMV4).
5. **Transmission:** at 02:21:37 a RADIX-64 envelope is shown. Base64 decode and XOR with the repeating token `IRENEADLER` → `sherlockdgdg{7h3_g4m3_15_4lw4y5_4f007}`.

See [`../WRITEUP.md`](../WRITEUP.md) for the full detailed writeup.

## Notes on fidelity

- The original used an unknown server-side secret to sign the `sy_state` cookie. This recreation uses a fixed local secret; the signing scheme (`base64url(payload).base64url(HMAC-SHA256)`) and all cookie-backed behaviour are reproduced.
- The original `Secure` cookie flag is disabled here so the app works over plain HTTP on localhost.
- The reel is not hosted locally; `/media/reel-221b-1937.mp4` redirects to the same YouTube video as the original. The frame at 02:21:37 is required.
- Everything else (endpoints, response shapes, error messages, decoys, evidence files) matches the captured original.

## Verification

The full flow was tested end-to-end: login → clearance escalation → archive status → terminal → evidence download (HTTP 200, 107,460-byte ZIP).
