# Local instance — The Reichenbach Heist

**Fidelity: static snapshot.** Static snapshot of the live case dossier at https://sherlockd.gdgrvce.club/reichenbach/, including the perimeter camera exhibit, the social-archive sub-page and its assets. The 'final dispatch' state is server-driven and cannot be reproduced from a static capture.

## Run

```bash
cd "$(dirname "$0")"
python3 serve.py 8000
```

Then open the captured page in a browser:

```
http://localhost:8000/reichenbach/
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

Open <http://127.0.0.1:5000/>. Solve: Submit hour 09 and surname marlowe at /reichenbach-checkpoint, then follow the dispatch to /marlowe/.
