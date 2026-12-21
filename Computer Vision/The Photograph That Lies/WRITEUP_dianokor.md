# Sherlock'd 2026 Quals - [Computer Vision] The Photograph That Lies

| Field | Score (final) | Solved |
|---|---|---|
| Computer Vision | 50 | 2026-12-20 15:16 KST |

### Description

> Two photographs were recovered from Sherlock Holmes' study. Inspector Lestrade insists that both photographs were taken at the same scene and contain the same evidence.
> Determine what evidence was changed between the two photographs. The altered evidence is the key to solving the case.

<br>

### Analysis

`handout.zip` contained `case.txt.docx` with just the description, plus `evidence_A.png` and `evidence_B.png`. Both are 1536x1024 RGB. The docx had the phrase "3/3 attempts" attached.

There were 5 tEXt chunks (Case=221B, Camera, Lens=50mm, Exposure, Investigator=S. Holmes); only Exposure differed, A=1/47 vs B=1/48.

Pixel differencing was useless. Of 1,572,864 pixels, 1,572,470 differed. The two images are separate renders of the same room from different viewpoints, and SIFT matching found nothing in common except the book-spine lettering.

<br>

### Solve

The steganography angle was all negative. I checked zsteg, sequential LSB for every channel/bit combination, A^B, FFT, OpenStego and Stegosuite with candidate keys, and a blind-watermark check — no hidden string.

So I switched to object-level comparison. The differences I saw by eye were:

- Only in A: pocket watch (around 10:10), magnifying glass, map, bust
- Only in B: newspaper "The London Chronicle", a chair in front, a rug
- In both but with different content: the letter

With many candidates I needed an objective criterion. I compared the class sets of both images using three COCO detection models.

```python
# simplified
for mn in ['yolov8n.pt', 'yolov8x.pt', 'yolo11x.pt']:
    m = YOLO(mn)
    for conf in (0.25, 0.1):
        for name, p in (('A', pa), ('B', pb)):
            r = m.predict(p, conf=conf, imgsz=1536, verbose=False)[0]
            print(mn, conf, name, Counter(r.names[int(c)] for c in r.boxes.cls))
```

Across all three models, the only class consistently appearing in A alone was `clock`. The other differences were false detections that changed from model to model. I settled on the pocket watch as the changed evidence, and worked out the label by trying object names one at a time. `watch`, tried after pocketwatch, was correct.

#### Dead ends

Before `watch` I also tried pocket_watch, newspaper, letter, exposure, and Exposure — all wrong. The "3/3 attempts" in the docx seems to have been a copy of an on-screen message rather than a real limit.

<br>

### Flag

```
sherlockdgdg{watch}
```
