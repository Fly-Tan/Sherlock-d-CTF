# Local instance — The Visual Labyrinth

**Fidelity: static snapshot.** Static snapshot of the live terminal captured from https://sherlockd.gdgrvce.club/visual-labyrinth/. The real terminal issues per-session evidence downloads and reveals the flag on unlock; this snapshot preserves the landing page, styling, and client-side assets only — the server-side session logic is not reproducible offline.

## Run

```bash
cd "$(dirname "$0")"
python3 serve.py 8000
```

Then open the captured page in a browser:

```
http://localhost:8000/visual-labyrinth/
```

## Contents

- `snapshot/` — HTML, CSS, JS and images captured from the live service on 2026-12-21.
- `serve.py` — minimal static file server (standard library only).

## Limitations

This is a capture of the public/static surface only. Any challenge logic that depends on server-side state (sessions, cookies, per-session downloads, authentication, timing behaviour) is **not** reproduced. Use the original URL if it is still online, and consult the challenge `README.md` / `WRITEUP.md` for the intended solution path.


## Functional replica (added)

A runnable Flask replica is included as `app.py` for the challenge logic described above.
It is a **reconstruction**, not a byte-faithful copy of the original service; the flags
are representative so the intended technique can be practised offline.

```bash
pip3 install flask
python3 app.py
```

Open <http://127.0.0.1:5000/>. Solve: Start a session, read the gateway key from gateway.png, unlock, then read the flag.
