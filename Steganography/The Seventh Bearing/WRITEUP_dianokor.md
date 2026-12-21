# Sherlock'd 2026 Quals - [Steganography] The Seventh Bearing

| Field | Score (final) | Solved |
|---|---|---|
| Steganography | 100 | 2026-12-20 18:04 KST |

### Description

> Plate I is the reference. The second conservator swears his glass was never moved, but the Yard's catalog records that its bearing changed before Plate II was taken. The sleeve has a single VII written in the margin.
> "Neither plate holds the truth on its own, Watson," Holmes says. "It's in where they disagree."

<br>

### Analysis

Two 1224x1224 PNGs (Plate I, Plate II). The chunks were only IHDR, IDAT, IEND; no metadata or trailing data.

Both are 45x45 grids with 22x22px cell interiors, and cell (r,c) has origin (73+24r, 73+24c). The grid lines and labels are identical in both plates; only the grain inside the cells differs, and all of it differs. 45x45 is the size of a QR version 7, matching the VII.

I tried all 8 rotation/flip alignments cell by cell, but the correlation never exceeded 0.17. It wasn't a simple copy.

<br>

### Solve

I widened the search and matched every ±6px window for each cell. The grain of Plate II cell (r,c) was the anti-transpose of Plate I's mirror cell (44-c, 44-r). The source window was shifted exactly +2px or −2px in the column direction (dy was always 0). Of the 2025 cells, 993 had +2 and 1032 had −2, giving one bit per cell.

Reading this bit grid directly as a QR gives only 57% function-pattern match. But one column matched a timing pattern rolled by a few cells. Estimating the circular rotation per column gave an arithmetic progression accumulating 7 cells at a time. The VII was both the QR version and the per-column rotation amount.

```python
# simplified
M = np.zeros((45, 45), np.uint8)
for (r, c), (s, dy, dx) in res.items():
    M[r, c] = 1 if dx == 2 else 0
X = 1 - M
Q = np.zeros((45, 45), np.uint8)
for j in range(45):
    s = (-7 * (44 - j)) % 45
    Q[44 - j] = np.roll(X[:, j], -s)
```

Inverting the bits, placing column j at QR row 44-j, and undoing the rotations, I fed the image to three decoders — zxing-cpp, pyzbar, and OpenCV. All three returned the same string.

#### Dead ends

Cell-grain autocorrelation, whole-image anti-transpose, 8-direction QR decoding of the bit grid, and ASCII interpretation all failed. Until I found the per-column rotation, only half the structure was visible.

<br>

### Flag

```
sherlockdgdg{tw0_pl4t3s_0n3_s1gn4l_7c91}
```
