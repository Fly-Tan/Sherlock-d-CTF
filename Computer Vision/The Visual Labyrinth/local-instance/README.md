# The Visual Labyrinth — local replay

Faithful, self-contained replay of the live terminal. All constants and the
final flag were recovered from the real session; the evidence images are
regenerated locally with the same encoding, so no large binary blobs are
needed in the repository.

```bash
pip3 install flask pillow numpy
cd "Computer Vision/The Visual Labyrinth/local-instance"
python3 app.py
# in a second shell
python3 solve.py
```

Endpoints (same shape as the original):

- `POST /visual-labyrinth/` with `action=start`
- `GET /visual-labyrinth/gateway.png`
- `POST /visual-labyrinth/` with `action=submit&answer=<gateway key>`
- `GET /visual-labyrinth/evidence.zip`
- `POST /visual-labyrinth/` with `action=submit&answer=<vault answer>` → real flag

`gateway.png` is the actual scrambled image captured from the live service.
`solve.py` inverts the 21-pass pixel transform, writes the readable image,
decodes the 20 generated evidence images, filters the genuine records with the
`sum(char codes) % 13 == 0` check, applies the `(41k+7) mod 120` permutation,
submits the 32-character vault answer and prints the flag.

See [`../WRITEUP.md`](../WRITEUP.md) for the full solve.
