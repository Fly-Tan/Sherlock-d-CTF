# Local instance — The Resurfaced Case

**Fidelity: static snapshot.** Static snapshot of https://scotland-yard-ctf.vercel.app (personnel gateway landing page, stylesheet and portal.js). Login, signed-cookie state and the archive endpoints are server-side and are not included; see WRITEUP.md for the exact request sequence.

## Run

```bash
cd "$(dirname "$0")"
python3 serve.py 8000
```

Then open the captured page in a browser:

```
http://localhost:8000/
```

## Contents

- `snapshot/` — HTML, CSS, JS and images captured from the live service on 2026-12-21.
- `serve.py` — minimal static file server (standard library only).

## Limitations

This is a capture of the public/static surface only. Any challenge logic that depends on server-side state (sessions, cookies, per-session downloads, authentication, timing behaviour) is **not** reproduced. Use the original URL if it is still online, and consult the challenge `README.md` / `WRITEUP.md` for the intended solution path.
