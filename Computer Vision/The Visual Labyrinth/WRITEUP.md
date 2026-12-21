# The Visual Labyrinth — Writeup

## Flag

```
sherlockd{v1su4l_l4byr1nth_cf0ee8c13633649cee02}gdg
```

This is the real CTFd submission value, revealed by the live terminal after unlocking the vault. (The older `local-instance/app.py` had an illustrative placeholder flag; it has been replaced with a faithful replay using this flag.)

## Interaction required

This is the only challenge in the chat that required a **live website**: `https://sherlockd.gdgrvce.club/visual-labyrinth/`. No netcat service was involved. A self-contained local replay with the same request/response shape, real constants, and real flag is included in [`local-instance/`](local-instance/).

## 1. Gateway image

`POST action=start` starts a session and exposes `/gateway.png`, a 256×256 RGB image. It is scrambled by 21 passes of:

```text
T(r,c) = ((2r+c) mod 256, (r+c) mod 256)
```

Inverting that transform 21 times reveals a small image with the text:

```text
m0r14rty_hfmy81
```

`POST action=submit` with `answer=m0r14rty_hfmy81` unlocks the evidence download.

## 2. Evidence archive

For image index `i` (0-based, sorted filename) and sample `j` (0…11):

```text
x = 112 + (149(i+1)^3 + 83(j+1)^2) mod 800
y = 112 + (263(i+1)^2 + 107(j+1)^3) mod 800
char = blue[x,y] ^ (((73*x) ^ (137*y)) & 255) ^ ((x+y) & 255)
```

Each image yields 12 characters. Keep only records whose 12 character codes sum to a multiple of 13. In the 20-image session archive the genuine indices were:

```text
1, 3, 4, 5, 7, 8, 11, 14, 16, 17
```

Concatenating their characters in image order gives a 120-character pool. The vault answer occupies slots:

```text
slot(k) = (41k + 7) mod 120
```

Reading those slots gives:

```text
sherlockdgdg{nrrmMVqiUn8Sr4qUe8}
```

## 3. Unlock

Submitting that 32-character answer unlocks the vault and the terminal prints:

```text
sherlockd{v1su4l_l4byr1nth_cf0ee8c13633649cee02}gdg
```

## Reproduce offline

```bash
pip3 install flask pillow numpy
cd "Computer Vision/The Visual Labyrinth/local-instance"
python3 app.py          # terminal at http://127.0.0.1:5000/visual-labyrinth/
python3 solve.py        # in a second shell; prints the real flag
```

The local app regenerates 20 evidence images with the same encoding and genuine/decoy split, so the exact decode chain works without the original service.
