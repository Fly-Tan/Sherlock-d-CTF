# Deduction From the Noise — Writeup

- **Challenge ID:** 2
- **Category:** Computer Vision
- **Flag:** `sherlockdgdg{s33_wh4t_h0lm3s_s33s}`

## Solution

The handout contains 100 PNG frames of the same scene, each buried in independent random static. A single frame is unreadable, but the noise is zero-mean, so temporal averaging cancels it and reinforces the static text.

```python
from PIL import Image
import numpy as np, glob

files = sorted(glob.glob("deduction_from_noise 2/frame_*.png"))
a = np.array([Image.open(f).convert("RGB") for f in files], dtype=np.float32)
mean = a.mean(axis=0).clip(0, 255).astype("uint8")
Image.fromarray(mean).save("avg.png")
```

After autocontrast and a 4× contrast boost the flag is legible:

```python
from PIL import Image, ImageEnhance, ImageOps
im = Image.open("avg.png").convert("L")
im = ImageEnhance.Contrast(ImageOps.autocontrast(im, cutoff=1)).enhance(4)
im.resize((2048, 320)).save("avg_enhanced.png")
```

The text reads `s33_wh4t_h0lm3s_s33s` (“see what Holmes sees”). The first attempt used `h01m3s` with a digit one and was rejected; the correct character is lowercase `l` in `h0lm3s`.

## Result

The API accepted:

```text
sherlockdgdg{s33_wh4t_h0lm3s_s33s}
```
