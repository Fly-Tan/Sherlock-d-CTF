# Sherlock'd 2026 Quals - [Miscellaneous] The Musgrave Ritual

| Field | Score (final) | Solved |
|---|---|---|
| Miscellaneous | 150 | 2026-12-20 18:37 KST |

### Description

> A colour ledger survives from the Musgrave estate. [...] He says to copy the little stamp from the finished picture, dashes and all, and lay its impression over the marks on the slip. Where the two impressions agreed, the ink vanished.
>
> `1b 3c 20 2e 26 61 24 20 49 55 17 58 4d 02 61 38 3c 75 66 33 21`
>
> Submit the ward as `sherlockd{...}gdg`.

<br>

### Analysis

The attachment `the-musgrave-ritual.xlsx` has a single sheet of 3000 columns x 4000 rows, each cell holding `base64("#RRGGBB")`. Plotting the cells directly as pixels produces a picture. The poster subtitle "A CASE IN THREE PARTS" suggested three stages.

<br>

### Solve

#### Part 1: the colour ledger and the stamp

The stamp in the lower-right of the reconstructed poster is `MUSGRAVE-1919-PALETTE` (21 characters). XORing with the slip gives a Reddit short URL.

```python
slip = bytes.fromhex("1b3c202e26612420495517584d0261383c75663321")
print(bytes(a ^ b for a, b in zip(slip, b"MUSGRAVE-1919-PALETTE")))   # b'Visit redd.it/1yp02gd'
```

#### Part 2: the comments and the dancing men

A comment by the post's author had 79 five-character A/B groups ("plain strokes and crossed ones, set down in fives"). Reading A=0, B=1 five bits at a time and decoding as base32 gives `https://sherlockd.gdgrvce.club/archive/rite/plate`.

This hidden page had a photo, a dancing-men strip, and the riddle "the dancing men's cipher is not the answer but the key". Reading the strip gives `sherlockd{d4nc3_0f_th3_musgr4v3_1919}gdg`, and this whole string was the steghide password for the photo. The extracted `beneath.txt` had the gatehouse address and a question ("I have a needle but no thread, a face but no voice. It tells the north."). The answer is compass.

#### Part 3: the gatehouse and the desk

After getting a card from the archive and presenting `compass` at the gatehouse, I received a Google Drive folder address and the gatekeeper seal (`MR-<redacted>`). The folder had 845 pieces of 1x5 (case), 845 pieces of 5x1 (scraps), and `shelves.txt` ("13 per shelf, 65 shelves to a wall").

Laying 13 scraps per row and stacking 65 rows made a 65x65 QR pointing to `/archive/present/desk`. Presenting the seal at the desk said only people named in the main ledger could receive it and demanded a CTFd login. Presenting it again from a browser logged into the competition site stamped the flag on the docket.

#### Dead ends

The QR made from the case pieces was a rickroll link. The folder's `000.exe` (.NET) had a plaintext flag `sherlockd{th3_c0l0ur_w4s_th3_w1tn3ss}gdg` embedded — wrong. Both are decoys.

<br>

### Flag

```
sherlockd{mvsgr4v3_r1tu4l_catechism_cd_b173eae288b984cbaff725f6}gdg
```
