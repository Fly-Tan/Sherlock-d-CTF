> **SUPERSEDED — this is a historical progress note.** The challenge is solved: see [`WRITEUP_dianokor.md`](WRITEUP_dianokor.md) for the full attack chain and the real flag `sherlockdgdg{tw0_pl4t3s_0n3_s1gn4l_7c91}`. This file is kept only to record the dead ends and partial analysis.

# The Seventh Bearing — NOT SOLVED (progress writeup)

- **Category:** Steganography
- **Status:** Unsolved — no confirmed flag recovered
- **Flag format:** `sherlockdgdg{...}`
- **Challenge ID:** 3

## What the challenge gives

`handout (3).zip` contains only two PNG images (plus macOS `.DS_Store` / resource-fork clutter):

- `plate-I.png` — title `PLATE I / FIXED GRAIN`
- `plate-II.png` — title `PLATE II / LIFTED GRAIN`
- Footer on both: `FIELD NOTE VII - THE GRAIN IS THE WITNESS`

Both are **1224×1224**, made of a **45×45 grid** of ~22×22 px cells filled with noise texture. The sleeve carries a single `VII` in the margin, and the story hints the answer is "in where they disagree."

## Analysis performed (systematic, all negative)

### Pixel-level / geometric
- Pixel difference, XOR, average, min/max images.
- Correlation between corresponding pixels: **≈ 0.001** (effectively uncorrelated).
- Rotation 0–360°, mirror, transpose, translation ±12 px, shear, cell permutation, intra-cell cyclic shift, bit rotation — no significant correlation after any transform.

### Bit-level
- Every bit plane (also after XOR) — no text or structure.
- Chi-square LSB steganalysis: Plate I LSB normal; Plate II's deviation is fully explained by its pixel-value distribution.

### File structure
- No extra PNG chunks, no trailing data, no zlib residue, no comments.
- ZIP metadata, `.DS_Store`, resource fork — nothing hidden.

### Statistical / per-cell
- Per-cell mean, variance, entropy, autocorrelation, structure tensor, FFT spectrum — all consistent with uniform white noise.
- Mean-map, difference-map, blurred, and thresholded images reveal no text or figure.
- OCR (tesseract) on all derived images — no valid flag.

### PRNG seed attempts
- Python `random`, NumPy RNG, SplitMix64, timestamp seeds — no match.

## The one real difference observed
- Plate I inner pixels: R uniformly distributed **77–200** (124 levels).
- Plate II inner pixels: R in **72–199**, consistent with "Plate I-style uniform noise + a random 0–4 jitter" (histogram shows linear ramps at both ends, flat middle).
- Palette mappings differ:
  - Plate I: `(R,G,B) = (u+77, u+67, u+55)`
  - Plate II: `(R,G,B) = (u+72, u+67, u+56)`
- After normalizing, the two `u` streams remain uncorrelated and the jitter has no visible spatial structure.

## Where it stands
Conventional steganography paths are effectively ruled out. The images are not a simple "same noise rotated/offset then subtracted" pair, and no bit-plane, metadata, or statistical channel carries the flag. The `VII` / "disagreement" hint suggests a specialized scheme (e.g. random-dot stereogram, visual cryptography, or a bearing/rotation of the grain that we did not identify).

## Suggested next step
Determine whether the challenge relies on a specific tool or algorithm:
- Is "bearing" a bit rotation, a channel offset, or a physical rotation of the grain?
- Is the intended method a random-dot stereogram / visual-cryptography share pair (two plates viewed together)?
- Is there an auxiliary file or hint not included in the handout?
