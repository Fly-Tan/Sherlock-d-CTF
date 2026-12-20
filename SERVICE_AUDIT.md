# Sherlock'd CTF — Source / Service Audit

Audit of all 42 challenges in this repository.

## Summary

| Item | Count |
|---|---:|
| Total challenges | 42 |
| Challenges with source files present | 27 |
| Challenges with **no** source files | 15 |
| Of those 15: require a live website/service | 11 |
| Of those 15: source is an external GitHub repo | 1 |
| Of those 15: pure OSINT (no service to recreate) | 3 |

All 27 challenges that declare files have those files present on disk. No mismatches.

## Challenges that need a live website / service

These have **no downloadable source** in the challenge folder — solving them requires interacting with a running web app. Reachability was checked from this environment on 2026-12-21.

| Challenge | Service URL | Reachable? | Local recreation |
|---|---|---|---|
| Computer Vision / The Visual Labyrinth | `https://sherlockd.gdgrvce.club/visual-labyrinth/` | Yes (200) | `local-instance/` (static snapshot) |
| Miscellaneous / The Resurfaced Case | `https://scotland-yard-ctf.vercel.app` | Yes (200) | `local-instance/` (static snapshot) |
| OSINT / The Reichenbach Heist | `https://sherlockd.gdgrvce.club/reichenbach/` | Yes (200) | `local-instance/` (static snapshot) |
| Web / The Ledger of Unsent Invoices | `https://claims.gdgrvce.club` | Yes (200) | `local-instance/` (static snapshot) |
| Web / The Napoleon of Crime | `https://dossier.gdgrvce.club/` | Yes (200) | `local-instance/` (static snapshot) |
| Web / Case of the Vanishing Client | `https://sherlock.tailca47fa.ts.net:8443/vanishing/` | No (502) | `local-instance/` (hint-based scaffold) |
| Web / The Adventure of the Crooked Clock-Marks | `https://sherlock.tailca47fa.ts.net:10000/` | No (502) | `local-instance/` (hint-based scaffold) |
| Web / The Adventure of the Three Desks | `https://sherlock.tailca47fa.ts.net:8443/` | No (502) | `local-instance/` (hint-based scaffold) |
| Web / The Case of the Silent Witness | `http://3.109.203.178:5000` | No (timeout) | `local-instance/` (functional Flask replica) |
| Web / The Game is A Foot ! | `https://sherlock.tailca47fa.ts.net:8443/game/` | No (502) | `local-instance/` (functional Flask replica) |
| Web / Tidewater | `https://sherlock.tailca47fa.ts.net/` | No (502) | `local-instance/` (hint-based scaffold) |

> The `*.tailca47fa.ts.net` services are on a Tailscale network and return 502 from outside it. They may still work from the original environment. No Wayback Machine snapshots exist for any of the down URLs.

## Challenges with no files but no service needed

| Challenge | Note |
|---|---|
| Reverse Engineering / Deleted But Not Gone | Source is a public GitHub repo: `https://github.com/jacklachan/baker-street-casebook` (cloned into the challenge folder as `baker-street-casebook/`). |
| OSINT / Insanity Check | Pure OSINT — no URL or file supplied. |
| OSINT / sanity check | No URL or file supplied. |
| OSINT / The Doctor's Confession | Pure OSINT — derive coordinates from the road description. |

## Challenges with source files (27)

All other challenges ship a handout, zip, image, pcap, executable, PDF, or document directly in the challenge folder. No external service is required to *obtain* the files, though a few (e.g. Forensics/Crossfire) describe a network service purely as part of the scenario and provide the pcaps to analyse offline.

## How to use the local recreations

Each website-dependent challenge folder now contains a `local-instance/` directory with a `README.md` explaining what it is and how to run it. Fidelity levels:

- **static snapshot** — real HTML/CSS/JS captured from the live site; run with a plain HTTP server.
- **functional replica** — a small Flask app rebuilt from all details in the challenge description and the solved `WRITEUP.md`, with the intended vulnerability and flag reproduced.
- **hint-based scaffold** — the live service is unreachable and no writeup exists; contains a documented endpoint/known-behaviour map and a minimal server stub. Not a faithful copy; useful only as a checklist for re-solving.
