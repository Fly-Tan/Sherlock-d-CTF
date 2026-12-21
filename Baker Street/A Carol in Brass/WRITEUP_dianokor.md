# Sherlock'd 2026 Quals - [Baker Street] A Carol in Brass

| Field | Score (final) | Solved |
|---|---|---|
| Baker Street | 100 | 2026-12-20 23:40 KST |

### Description

> In the belfry, twenty-four brass singers hold the halves of a Christmas message. The organ builder has a photograph of the choir after the carol. Holmes wants to know what the singers held before the first note.

<br>

### Analysis

This is a sequel to [The Silent Porter](../The%20Silent%20Porter/README.md), so I used the route `RWRGRRGGWGGRGW` found in the previous challenge as-is. The six windows pointed to `BELFRY` at the end, so this stage is the bell tower.

The handout is `READ_ME.txt` and `carol.jar`, which contains `Carol.class` and `score.bin` (1,792 bytes). The useful parts of the README are:

- `java -jar carol.jar ROUTE` takes the 14 Case I colours. The model replays the same score from the state where the last photograph was taken, and shows only the photograph and the final clock values.
- The sexton said "the treble finished before the bass began" and Holmes replied "Then he did not hear it."
- The 24 singers each hold two card halves. On the 6x6 Polybius table the upper half is the row and the lower half is the column. The answer is 24 characters, and the last 8 are the workshop number.

I ran the jar first.

```text
$ java -jar carol.jar RWRGRRGGWGGRGW
St Anne's / Christmas morning / last photograph
Upper and lower marks, in seat order:
[3, 0, 5, 1, 1, 2, 4, 5, 1, 5, 0, 3, ... , 1, 3, 1, 1, 0, 0]
Clock readings: 334 334
Hands: 1 1
```

The 48 numbers are the photograph. Reading them straight into the table gives `S5I3LDI6QYOQUBH6IBXY5JHA`, which is meaningless. The jar prints the seats before playing, so no matter what route you enter, all you see is this photograph. The original arrangement has to be reversed by hand.

I opened `Carol.class` with `javap -c -p`. The entire state is `head`, `hand`, `tick` per barrel, a 48-cell `wheel`, a 14-cell `stops`, `day`, and `rows`.

- The route is checked against `[RGW]{14}`, then `"WRG".indexOf()` turns each colour into a stop number. W=0, R=1, G=2.
- `score.bin` is a u16 step count (221), u16 head/hand/tick per barrel, a u16 row count (96), nine u16 per row, and a final 48-byte photo order. 2 + 12 + 2 + 96 × 18 + 48 = 1,792 exactly. Barrel 0 starts at (9098, 4, 0), barrel 1 at (48667, 17, 2).
- `turn(a, b)` simply swaps `wheel[a]` and `wheel[b]`.

`main` decides which barrel strikes. It compares the two `tick`s and passes 1 to `play()` if `tick[0] > tick[1]`, otherwise 0. The lagging clock strikes, and each strike adds 1–5 to that clock. So the two barrels alternate throughout. The sexton's claim that one finished before the other started is wrong, and Holmes's line points to this.

<br>

### Solve

#### 1. One note

I ported `play(b)` verbatim. The route colour is chosen as `stops[(day + hand[b] + 3b) % 14]`, and seat positions x, y give cell numbers `p = 2x + b`, `q = 2y + 1 - b`. Barrel 0 starts from the upper cell, barrel 1 from the lower; these seem to be the treble and bass.

The swap pattern is decided by the row's op (0–4). 0 swaps p and q; 1 swaps twice; 2 rotates several cells in the same row; 3 swaps four pairs; 4 flips the upper/lower of two cards (`p^1`, `q^1`). The next head is one of the row's three next keys, and all 96 rows' next keys actually occurred.

#### 2. Not reading the card values

`play()` never reads the values on `wheel`. Which cells to swap is determined only by the score, route, hand, tick, and day. So for the same route, the same swaps happen in the same order regardless of what's written on the cards, and the whole carol is a single permutation of 48 cells. I rolled cell numbers `0..47` instead of cards to get the permutation, then applied it in reverse to the photograph.

```python
# work_b/solve52.py (simplified)
w = list(range(48))  # which original cell is at each position
def turn(a, c): w[a], w[c] = w[c], w[a]
for day in range(N):
    b = 1 if tick[0] > tick[1] else 0
    row = rows[head[b]]
    s = stops[(day + hand[b] + 3 * b) % 14]
    x = (row[2] + hand[b] + s) % 24
    y = (row[3] + hand[1 - b] + day) % 24
    p, q = 2 * x + b, 2 * y + 1 - b
    op = row[1]
    if op == 0: turn(p, q)
    elif op == 1: turn(p, q); turn(q, (p + 2) % 48)
    elif op == 2:
        for j in range(1, 2 + row[4] % 9): turn(p, (p + 2 * j) % 48)
    elif op == 3:
        for j in range(4): turn((p + 2 * j) % 48, (q + 48 - 2 * j) % 48)
    elif op == 4: turn(p, p ^ 1); turn(q, q ^ 1)
    head[b] = row[5 + (hand[1 - b] + s + row[4] + tick[b]) % 3]
    hand[b] = (hand[b] + row[4] + s + 1) % 24
    tick[b] += 1 + row[8] % 5
for i in range(48): init[w[i]] = photo[i]   # photo -> original arrangement
```

```text
$ python solve52.py jar RWRGRRGGWGGRGW
N 221 rows 96 trailing 0
ticks [334, 334] hands [1, 1]
decoded init : THEANGELISHOLLOWR8NJ6W4C
decoded photo: S5I3LDI6QYOQUBH6IBXY5JHA
```

`THE ANGEL IS HOLLOW` is 16 characters, followed by the 8-character workshop number `R8NJ6W4C`, exactly 24 characters.

#### 3. Cross-check

At the end of the simulation the clocks were `[334, 334]` and hands `[1, 1]`, matching the jar output. These are values accumulated over 221 updates, so if I had mis-ported `play()` it would have diverged here.

A second solution written in parallel (`scripts/sim.py`, `solve.py`) collected 767 swaps into a list, reversed them from the photograph, then ran forward again and asserted the photograph came back. The result was the same 24 characters and it was accepted on the first try.

#### Dead ends

There were almost no blockers. Even using the jar as an oracle, the only things that changed with the route were the clocks and hands, so I used it only for cross-checking. Reading the photograph directly was also a meaningless string.

<br>

### Flag

```
sherlocked{THEANGELISHOLLOWR8NJ6W4C}gdg
```
