# The Resurfaced Case — Writeup

- **Category:** Miscellaneous
- **Initial Points:** 350
- **Current Points:** 75
- **Solves:** 157
- **Challenge ID:** 9
- **Challenge URL:** https://scotland-yard-ctf.vercel.app
- **Trainee username:** `watson.trainee`
- **Flag Format:** `sherlockdgdg{}`

## Flag

```
sherlockdgdg{7h3_g4m3_15_4lw4y5_4f007}
```

## Solution Overview

This is a multi-stage OSINT + web exploitation challenge that chains together:

1. Credential recovery from a public GitHub repository's commit history
2. Privilege escalation via a mass-assignment vulnerability in a profile update endpoint
3. Reconstructing a broken command parser from a ROT13-encoded maintenance spool
4. Deriving a chronometer timestamp from multiple documentary sources
5. Decoding aRADIX-64 (Base64) transmission envelope with a repeating-key XOR cipher

---

## Step 1 — Recover the trainee credentials (OSINT)

The application's homepage HTML contained a hidden comment with the key clues:

```
The keeper's name: kag79901
The collection: JHW-221B-public-casebook
```

And the public-exposure advisory on the login panel:

> Unofficial case notes attributed to this officer were observed in public GitHub repositories. Search the personnel reference in the public registry. The records migration removed obsolete access material, but revision histories may persist.

The GitHub user [`kag79901`](https://github.com/kag79901) has one public repository, `JHW-221B-public-casebook`. Cloning it and inspecting `git log` revealed a deleted file:

```
363cc50 document legacy trainee account format
ef9f629 remove obsolete access memorandum
```

Recovering `docs/legacy-trainee-access.md` from commit `363cc50`:

```text
The temporary credential is assembled in this order:
1. The residential road name recorded in public correspondence.
   Remove the building number, whitespace, and punctuation; preserve title case.
2. The four-digit year of the officer's first operational attachment to the Yard.
3. The punctuation mark habitually used to close the officer's signed casebook dispatches.

Example: Fleet Street / 1932 / ?  →  FleetStreet1932?
```

Cross-referencing the remaining repo files:

| Component | Source | Value |
|---|---|---|
| Road name | `notes/home-rounds.md` — "my residential road remains **Baker Street**" | `BakerStreet` |
| First operational attachment year | `records/assignment-register.csv` — `JHW-221B, Watson J. H., Field Training, 1937, 1939` | `1937` |
| Closing punctuation | `notes/dispatch-01.md`, `dispatch-02.md`, `dispatch-03.md` — all end with `— J. H. W.!` | `!` |

**Password:** `BakerStreet1937!`

Logging in with `watson.trainee` / `BakerStreet1937!` succeeded, granting clearance **I**.

---

## Step 2 — Privilege escalation to clearance VII

The archive required clearance **VII**, but the profile update form only exposed `displayName` and `department`. The personnel record schema, however, was documented as:

> username · displayName · department · clearance

The `PATCH /api/profile` endpoint accepted a `clearance` field that was not present in the form — a classic **mass assignment** vulnerability:

```http
PATCH /api/profile
Content-Type: application/json

{"displayName":"John H. Watson","department":"Field Training","clearance":7}
```

Response: `{"profile":{...,"clearance":7}}`

**Important:** the session is stored in a signed `HttpOnly` cookie (`sy_state`) containing the full profile, including clearance. The updated cookie from the PATCH response must be reused for subsequent requests — otherwise the session still reflects clearance I and the archive remains locked.

With the refreshed cookie, `GET /api/archive/status` returned `{"lockedUntil":0,"remainingMs":0,"retrieved":false}`, and `/archive` was accessible.

---

## Step 3 — Reconstruct the archive command

The archive page's "Maintenance" tab contained a damaged parser recovery spool:

```text
ROTOR SYMBOLS ........ 26
RECOVERY OFFSET ...... XIII
DIRECTION ............ RECIPROCAL
CALIBRATION .......... A↔N  B↔O  C↔P
NEPUVIR ERGEVRIR --PNFR <PNFR-ERSRERAPR> --FRNY <CEBGBPBY-ERIVFVBA>
```

- 26 symbols, offset XIII, reciprocal alphabet, A↔N calibration → **ROT13**
- Decoded: `ARCHIVE RETRIEVE --CASE <CASE-REFERENCE> --SEAL <PROTOCOL-REVISION>`

The page also supplied:
- Case reference: `SY-221B`
- Current seal: `VII-R4` (from "CURRENT SEAL" / "REVISION VII-R4")

Executing via `POST /api/archive/command`:

```json
{"command":"ARCHIVE RETRIEVE --CASE SY-221B --SEAL VII-R4"}
```

Response:

```json
{
  "lines": [
    "SEAL VERIFIED. Evidence cabinet released.",
    "Keep original records. Document presentation may conceal marginal annotations."
  ],
  "download": "/evidence/archive-SY-221B.zip"
}
```

The command response sets `retrieved: true` in the signed session cookie; the cookie must again be saved before downloading the evidence bundle.

---

## Step 4 — Derive the chronometer (watch : route : locker)

The downloaded `archive-SY-221B.zip` contained 12 files, including three DOCX records with pale (white-on-white) marginal annotations, plus several decoy text files.

### watch = 2

`SY-221B_Internal_Review.docx` — hidden margin annotation:

> Margin annotation: the paragraph initials T W O name the watch. WATCH = 2.

### route = 21

`archive_route_cache.py`:

```python
CASE = "221B"
def route_field(case):
    digits = "".join(c for c in case if c.isdecimal())   # "221"
    folded = sum(int(digit) for digit in digits)         # 5
    return folded * (folded - 1) + int(digits[-1])       # 5*4+1 = 21
```

### locker = 37

`locker_audit_1937.txt` — only the **ACTIVE** custody entry for the current case counts:

```
LOCKER 37 | SY-221B | ACTIVE | sealed reel transmission; signature G. Lestrade
```

Decoys explicitly warned against: `dispatch_1904.txt` (shelf 22, route 18, locker 12 — closed case), `shelf_inventory_1936.txt`, `maintenance_1937.log` (queue 37 — service counter, not custody), `personnel_extensions.csv` (telephone extensions), and `locker_audit_1937.txt` entries with SUPERSEDED / REJECTED status.

**Chronometer:** `02:21:37` (hours:minutes:seconds).

### Locate the reel

`reel_transport.log`:

```
ACTIVE_REEL_ENCODING=RADIX-64
ACTIVE_REEL_ID=cmVlbC0yMjFiLTE5MzcubXA0
mount=/media/<decoded reel filename>
locator=watch:route:locker (hours:minutes:seconds)
reel runtime=03:00:00; use the chronometer, not a manual sweep
```

Base64 decode `cmVlbC0yMjFiLTE5MzcubXA0` → `reel-221b-1937.mp4`.

Requesting `/media/reel-221b-1937.mp4` on the app redirects to a YouTube video: `https://youtu.be/xppog3uWMV4` — "Scotland Yard Archive Reel 221B-1937", runtime 3 hours.

At `02:21:37` the reel displays a full-screen "INTERCEPTED TRANSMISSION" card:

```text
0jogPCkuJychNSOlPnktchsrcT96DXR7GnUoO3ErfA1xKHVxczE=
TRANSMISSION FORMAT: RADIX-64
PROTOCOL: VII
```

---

## Step 5 — Decode the intercepted transmission

`Protocol_VII_Rev4.docx` (pale operator annotation):

> The comparison is XOR. Base64 decode the RADIX-64 envelope, then XOR each byte with the repeating canonical subject token.

`Subject_Archive_A17.docx` (pale indexing annotation):

> Canonical token IRENEADLER. THE WOMAN is an identifying epithet, not the key.

**Note on transcription:** in the video frame, `O`/`0` and `01`/`Ol` are visually ambiguous. The correct envelope is:

```
OjogPCkuJychNS01PnktchsrcT96DXR7GnUoO3ErfA1xKHVxczE=
```

Decoding:

```python
import base64

ct = "OjogPCkuJychNS01PnktchsrcT96DXR7GnUoO3ErfA1xKHVxczE="
raw = base64.b64decode(ct)
token = b"IRENEADLER"
flag = bytes(b ^ token[i % len(token)] for i, b in enumerate(raw))
print(flag.decode())
```

Output:

```
sherlockdgdg{7h3_g4m3_15_4lw4y5_4f007}
```

---

## Key Takeaways

- **Git history is public history** — deleted files remain recoverable from commits; "removed during migration" is not the same as "destroyed".
- **Mass assignment** — endpoints that accept fields not exposed in the UI can be abused by adding them to the JSON body. Signed cookies must be refreshed after server-side state changes.
- **Document presentation can hide data** — pale/white annotations in DOCX files are invisible in a normal viewer but present in `word/document.xml`.
- **Decoy richness** — the challenge deliberately supplies many plausible-but-wrong numbers; cross-referencing status labels (ACTIVE vs SUPERSEDED/REJECTED/CLOSED) and exact field semantics is essential.
- **Visual ambiguity** — when transcribing base64 from a screenshot, verify against the expected plaintext; `O`/`0` and `l`/`1` mistakes produce near-correct but invalid output.

## Tools Used

`git`, `curl`, `python3`, `unzip`, `yt-dlp` (attempted; YouTube bot-check required manual frame capture)
