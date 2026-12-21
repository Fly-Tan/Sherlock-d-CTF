# Sherlock'd CTF — Challenge Source & Interaction Audit

Audit of all 42 challenges in this archive: whether the challenge source files are present locally, and whether solving requires interaction with a live website or network service.

## Summary

| Category | Challenges | Files present | Need live site | Need nc/service |
|---|---:|---:|---:|---:|
| Baker Street | 2 | 2 | 0 | 0 |
| Computer Vision | 3 | 2 | 1 | 0 |
| Cryptography | 5 | 5 | 1 | 0 |
| Forensics | 6 | 6 | 0 | 0 |
| Miscellaneous | 3 | 2 | 1 | 0 |
| Morrow Street | 2 | 2 | 0 | 0 |
| OSINT | 6 | 2 | 1 | 0 |
| PWN | 1 | 1 | 0 | 0 |
| Reverse Engineering | 5 | 4 | 0 | 0 |
| Steganography | 1 | 1 | 0 | 0 |
| Web Exploitation | 8 | 0 | 8 | 0 |
| **Total** | **42** | **27** | **12** | **0** |

**Key finding:** 26 of 42 challenges are fully playable offline from the files in this repo. None of the challenges require a netcat-style interactive service — the PWN challenge explicitly states "Network: None. The archive is the complete player environment." and the IP addresses in the forensics challenges are packet-capture data, not live endpoints. The remaining 16 challenges are either pure OSINT (no source file by design) or require a live website.

Counting note: the "Files present" column sums to 27 handout-bearing challenges (the 26 fully offline ones plus The Peppercorn Permutation, which has a handout but also needs the live lamp oracle). The 42 total = 26 fully offline + 12 live-website + 4 no-source-file.

## Fully offline — source files present (26)

These have everything needed locally:

- **Baker Street:** A Carol in Brass, The Silent Porter
- **Computer Vision:** Deduction From the Noise, The Photograph That Lies
- **Cryptography:** A Choir of Glass, Deadletter, The Crooked Meridian, The Valley of Fear (The Peppercorn Permutation has handout files but also needs the live `lamp.gdgrvce.club` oracle — see "Require a live website")
- **Forensics:** Crossfire, Four Way Split, Palimpsest, The Photograph at 221 B, The Withdrawn Enclosure, Ticketmaster
- **Miscellaneous:** The Hollow Loom, The Musgrave Ritual (The Resurfaced Case has no handout and needs a live site — listed below)
- **Morrow Street:** After the Tone, Relief
- **OSINT:** The Quiet Correspondent (`osint.zip`), The Strip of Many Colours (`movie.png`)
- **PWN:** The Adventure of the Twice-Swept Ledger (offline binary + pinned loader/libc)
- **Reverse Engineering:** The Dancing Men, The Engineer's Last Testament, The Fourth Clock, The Vault of the Loom
- **Steganography:** The Seventh Bearing

## No source file — pure OSINT, no live target (4)

These are research puzzles with no downloadable file and no dedicated challenge server. Solving depends on open-web research (search engines, maps, public records). Nothing can be "recreated" locally:

- **OSINT/Insanity Check** — "one letter in the drop that wasn't encrypted"; flag `sherlockd{}`
- **OSINT/sanity check** — flag format only; `sherlockd{...}gdg`
- **OSINT/The Doctor's Confession** — road/coordinates puzzle; flag `sherlockdgdg{xx.xxxx,yy.yyyy}`
- **Reverse Engineering/Deleted But Not Gone** — although it has no handout, it points to a **public GitHub repo** (`jacklachan/baker-street-casebook`), which is still live; effectively an OSINT/git-history challenge (not a website to recreate)

## Require a live website (12)

These need a running web application. Reachability at audit time (2026-12-20):

| Challenge | URL | Status | Local copy in this repo |
|---|---|---|---|
| Computer Vision/The Visual Labyrinth | `sherlockd.gdgrvce.club/visual-labyrinth/` | ✅ 200 (POST degraded) | `local-instance/` — verified functional replay with real flag, captured `gateway.png`, `solve.py` + static snapshot |
| OSINT/The Reichenbach Heist | `sherlockd.gdgrvce.club/reichenbach/` | ✅ 200 | `local-instance/` — static snapshot incl. images + `serve.py` |
| Miscellaneous/The Resurfaced Case | `scotland-yard-ctf.vercel.app` | ✅ 200 | `local-recreation/` — full functional Flask app (verified end-to-end) |
| Web/The Ledger of Unsent Invoices | `claims.gdgrvce.club` | ✅ 200 | `local-instance/` — static snapshot + `serve.py` |
| Web/The Napoleon of Crime | `dossier.gdgrvce.club` | ✅ 200 | `local-instance/` — static snapshot incl. Next.js assets + `serve.py` |
| Web/The Game is A Foot ! | `sherlock.tailca47fa.ts.net:8443/game/` | ❌ 502 | `instance/` — full functional Flask recreation (templates, all 4 leaks) |
| Web/Case of the Vanishing Client | `sherlock.tailca47fa.ts.net:8443/vanishing/` | ❌ 502 | `local-instance/` — documented hint-based scaffold (`stub_app.py`) |
| Web/The Adventure of the Three Desks | `sherlock.tailca47fa.ts.net:8443/` | ❌ 502 | `local-instance/` — documented hint-based scaffold (`stub_app.py`) |
| Web/The Adventure of the Crooked Clock-Marks | `sherlock.tailca47fa.ts.net:10000/` | ❌ 502 | `local-instance/` — documented hint-based scaffold (`stub_app.py`) |
| Web/Tidewater | `sherlock.tailca47fa.ts.net/` | ❌ 502 | `local-instance/` — documented hint-based scaffold (`stub_app.py`) |
| Web/The Case of the Silent Witness | `3.109.203.178:5000` | ❌ unreachable | `server/` — functional Flask recreation (timing oracle + `solve.py` + Dockerfile) |
| Cryptography/The Peppercorn Permutation | `lamp.gdgrvce.club` | ✅ 200 | `local-instance/` — functional oracle replica (`app.py` + `solve.py`) |

The `tailca47fa.ts.net` endpoints are behind a Tailscale network and return 502 from outside; the raw-IP service is down. These cannot be recreated without the original source or a valid network path.

## Recreations included in this repo

All 12 website-dependent challenges now have a runnable local instance under their challenge folder's `local-instance/` (or `instance/` for The Game is A Foot, `server/` for The Case of the Silent Witness). See [`RECREATIONS.md`](RECREATIONS.md) for the full index with run commands and solve hints.

- [`Miscellaneous/The Resurfaced Case/local-recreation/`](Miscellaneous/The%20Resurfaced%20Case/local-recreation/) — a complete, self-contained Flask recreation of the Scotland Yard Personnel Gateway, including all captured static assets, the evidence bundle, the signed-cookie session logic, the mass-assignment flaw, the operator terminal, and the evidence-gating flow. Verified end-to-end.

Replica fidelity falls into three tiers, documented per folder:

| Tier | Meaning | Challenges |
|---|---|---|
| **Functional replica** | Server logic rebuilt from captured responses / writeups; intended solve works offline against a real flag | The Resurfaced Case, The Game is A Foot, The Case of the Silent Witness, The Reichenbach Heist, The Visual Labyrinth, The Peppercorn Permutation |
| **Rebuild from description** | Attack surface implemented from the challenge text / reference writeup; all but two now use the real recovered flag | Ledger of Unsent Invoices, Napoleon of Crime, Three Desks, Crooked Clock-Marks (real flags); Vanishing Client, Tidewater (illustrative) |
| **Static snapshot** | Original HTML/CSS/JS/images only (kept alongside replicas) | Reichenbach, Visual Labyrinth, Ledger, Napoleon |

`Miscellaneous/The Resurfaced Case/local-recreation/` is a complete, self-contained Flask recreation of the Scotland Yard Personnel Gateway (all captured static assets, evidence bundle, signed-cookie session logic, mass-assignment flaw, operator terminal and evidence-gating flow); verified end-to-end. The Visual Labyrinth and Peppercorn replicas are verified end-to-end with their `solve.py` scripts.

Four of the six "rebuild from description" challenges (Ledger, Napoleon, Three Desks, Crooked Clock-Marks) use **real flags** recovered from the [dianokor reference writeups](https://github.com/dianokor/write-up/tree/master/2026/sherlockd_quals). Only **Case of the Vanishing Client** and **Tidewater** remain illustrative — their originals are unsolved, so their local flags let you practise the technique but are not the CTF's real submission values.

Static snapshots (real HTML/CSS/JS/images from the still-live sites) live under `local-instance/snapshot/` in Visual Labyrinth, Reichenbach Heist, Ledger of Unsent Invoices and Napoleon of Crime; run them with the included `serve.py`. Server-side state (sessions, per-session downloads) is not reproduced.

`Reverse Engineering/Deleted But Not Gone` also includes a vendored checkout of its public GitHub source plus `baker-street-casebook.bundle`, which preserves the full git history needed for the solve. See `SOURCE_NOTE.md` there.

## Notes

- The IP addresses `198.51.100.10` (Crossfire) and `198.51.100.60` (Ticketmaster) are RFC 5737 documentation addresses embedded in the provided pcaps — they are forensic data, not live endpoints.
- For the still-live web challenges, only the public HTML front pages were snapshot during this audit; full recreation would require capturing each application's backend behaviour, which is out of scope unless the source is available.
- The PWN handout includes a pinned loader and glibc 2.39; no remote service is needed. Flag submission for that challenge is manual (replay with the organizer's flag).
