# Local Recreations Index

Every website-dependent challenge has a runnable local instance. This lets you review or re-solve each challenge without relying on the (partly broken) live services.

All replicas are Flask apps. General setup:

```bash
pip3 install flask
```

Then run the app listed below and open the given URL. Each `local-instance/` folder also contains a `README.md` with more detail.

## Functional replicas (real behaviour / writeups)

| Challenge | Run | URL | Solve |
|---|---|---|---|
| [Miscellaneous/The Resurfaced Case](Miscellaneous/The%20Resurfaced%20Case/local-recreation/) | `python3 server.py` | `127.0.0.1:5000/` | Login `watson.trainee` / `BakerStreet1937!`, mass-assign clearance 7, ROT13 command, evidence XOR. See [WRITEUP.md](Miscellaneous/The%20Resurfaced%20Case/WRITEUP.md). |
| [Web/The Game is A Foot !](Web%20Exploitation/The%20Game%20is%20A%20Foot%20!/instance/) | `python3 app.py` | `127.0.0.1:8443/game/` | Cookie, robots.txt memo, SQLi, broken access control. See [WRITEUP.md](Web%20Exploitation/The%20Game%20is%20A%20Foot%20!/WRITEUP.md). |
| [Web/The Case of the Silent Witness](Web%20Exploitation/The%20Case%20of%20the%20Silent%20Witness/local-instance/) | `python3 app.py` | `127.0.0.1:5000/` | Timing oracle; run `python3 solve.py`. See [WRITEUP.md](Web%20Exploitation/The%20Case%20of%20the%20Silent%20Witness/WRITEUP.md). |
| [OSINT/The Reichenbach Heist](OSINT/The%20Reichenbach%20Heist/local-instance/) | `python3 app.py` | `127.0.0.1:5000/` | Shadow math → hour 09, alibis → surname `marlowe`, follow dispatch. Final phrase reconstructed (original site offline). |
| [Computer Vision/The Visual Labyrinth](Computer%20Vision/The%20Visual%20Labyrinth/local-instance/) | `python3 app.py` | `127.0.0.1:5000/visual-labyrinth/` | Real recovered flag; gateway unscramble, evidence XOR filter and slot permutation. Run `python3 solve.py`. See [WRITEUP.md](Computer%20Vision/The%20Visual%20Labyrinth/WRITEUP.md). |
| [Cryptography/The Peppercorn Permutation](Cryptography/The%20Peppercorn%20Permutation/local-instance/) | `python3 app.py` then `python3 solve.py` | `127.0.0.1:5000/` | Tally Lamp oracle: all-one-mark cards recover the 66-mark key, then decrypt the five strips. See [WRITEUP.md](Cryptography/The%20Peppercorn%20Permutation/WRITEUP.md). |

## Rebuilds from challenge description (illustrative flags)

These originals are down (Tailscale 502 or unrelated outage) or degraded; except where noted below, the replicas implement the attack surface described in the challenge and use representative flags so the technique can be practised offline. Visual Labyrinth now has a real recovered flag and a verified end-to-end solver.

| Challenge | Run | URL | Technique |
|---|---|---|---|
| [Web/The Ledger of Unsent Invoices](Web%20Exploitation/The%20Ledger%20of%20Unsent%20Invoices/local-instance/) | `python3 app.py` | `127.0.0.1:5000/` | Role/seal trust → night auditor → sealed margin note |
| [Web/The Napoleon of Crime](Web%20Exploitation/The%20Napoleon%20of%20Crime/local-instance/) | `python3 app.py` | `127.0.0.1:5000/` | Retired unauthenticated `/export.json` ledger |
| [Web/The Adventure of the Three Desks](Web%20Exploitation/The%20Adventure%20of%20the%20Three%20Desks/local-instance/) | `python3 app.py` | `127.0.0.1:8000/` | Request smuggling / parser differential → `/backroom` |
| [Web/Case of the Vanishing Client](Web%20Exploitation/Case%20of%20the%20Vanishing%20Client/local-instance/) | `python3 app.py` | `127.0.0.1:8000/` | Soft-deleted record via `/case/M-221`, `/audit`, `/export.json` |
| [Web/Tidewater](Web%20Exploitation/Tidewater/local-instance/) | `python3 app.py` | `127.0.0.1:8000/` | SSRF from public berth lookup to internal settlement |
| [Web/The Adventure of the Crooked Clock-Marks](Web%20Exploitation/The%20Adventure%20of%20the%20Crooked%20Clock-Marks/local-instance/) | `python3 app.py` | `127.0.0.1:10000/` | SSRF + two clock-stamp outliers among 41 dockets |

## Static snapshots

The reachable sites' original HTML/CSS/JS/images are preserved under each `local-instance/snapshot/` folder and can be served with the included `serve.py` for reference:

```bash
cd "<challenge>/local-instance" && python3 serve.py 8000
```

## Fidelity caveats

- Originals that are offline: the five `sherlock.tailca47fa.ts.net` apps and `3.109.203.178:5000`.
- Originals currently degraded: Visual Labyrinth (`POST` → HTTP 500), Ledger (`register` → "closed for the night"), Dossier (`/api/register` → database not accepting connections), Reichenbach final dispatch page (`v-marlowe-1889.github.io` → 404).
- Where the original flag could not be recovered, the local flag is illustrative. It exercises the same vulnerability but is not the CTF's real submission value. Visual Labyrinth is an exception: its real flag was recovered from the live terminal and is used in the local replay.
- For byte-accurate HTML/CSS/JS, use the static snapshots; functional replicas intentionally simplify styling and backend storage (in-memory dicts/SQLite).
