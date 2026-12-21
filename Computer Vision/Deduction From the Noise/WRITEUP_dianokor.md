# Sherlock'd 2026 Quals - [Computer Vision] Deduction From the Noise

| Field | Score (final) | Solved |
|---|---|---|
| Computer Vision | 50 | 2026-12-20 14:12 KST |

### Description

> The Yard's surveillance camera caught the culprit's calling card on the wall of 221B, but the sensor was failing, and every exposure came back drowned in static.
> One photograph tells you nothing. Holmes never trusted a single observation.

<br>

### Analysis

We received 100 grayscale noise frames of 1024x160. Looking at any one of them, it really is just noise.

The line "never trusted a single observation" was a direct hint. Since the same scene was shot many times, averaging should cancel the noise and leave only the lettering. I checked whether the frames were misaligned using phase correlation; the shift for every frame was 0. They were already aligned.

<br>

### Solve

I averaged them and stretched the 1st–99th percentile range before saving.

```python
# simplified
a = np.stack([np.asarray(Image.open(f), dtype=np.float64) for f in fs])

def save(img, name):
    lo, hi = np.percentile(img, [1, 99])
    out = np.clip((img - lo) / (hi - lo + 1e-9) * 255, 0, 255).astype(np.uint8)
    Image.fromarray(out).resize((img.shape[1], img.shape[0] * 2)).save(name)

save(a.mean(0), 'mean.png')
save(np.median(a, 0), 'median.png')
```

The flag lettering appeared plainly in mean.png. The only confusing characters were `l` vs `1` and `0` vs `O`. The `l` in h0lm3s had the same glyph as the `l` in sherlock (a flat-topped serif), and the `0` had a dot inside the font, so I confirmed it was a digit.

<br>

### Flag

```
sherlockdgdg{s33_wh4t_h0lm3s_s33s}
```
