# A Carol in Brass — Writeup

## Flag

```
sherlocked{THEANGELISHOLLOWR8NJ6W4C}gdg
```

## Artifacts

`carol.jar` contains `Carol.class` and `score.bin`. `score.bin` holds:

| Field | Value |
|---|---|
| Number of strokes | 221 |
| Two barrels | `head`, `hand`, `tick` for each |
| Score rows | 96 rows × 9 unsigned 16-bit fields |
| Final photograph | 48 card marks |

Each card mark is a 0–5 half-symbol; two marks (upper, lower) form one Polybius character.

## Key observation

Every stroke only **swaps** card halves. The barrel chosen for a stroke is derived from the clock ticks (`tick[0] > tick[1]`), not from the card contents, so the entire swap schedule can be computed from the score metadata alone — independently of the photograph.

For stroke `day`:

1. `b = 1 if tick[0] > tick[1] else 0`
2. Find the score row whose id equals `head[b]`.
3. Derive the two positions from `hand`, `tick`, and the Case II route `RWRGRRGGWGGRGW`:
   - `w2 = stops[(day + hand[b] + 3*b) % 14]`
   - `p5 = 2*((row[2] + hand[b] + w2) % 24) + b`
   - `p6 = 2*((row[3] + hand[1-b] + day) % 24) + (1-b)`
4. Apply the row's swap pattern (`row[1]` selects one of five patterns).
5. Advance `head`, `hand`, and `tick` exactly as the class does.

## Rewinding

Because swaps are self-inverse, undo them in reverse order over the 48 final marks from the photograph. The recovered initial halves, paired as `(upper, lower)` and mapped through `ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789` with index `6*upper + lower`, give:

```text
THEANGELISHOLLOWR8NJ6W4C
```

That splits as `THE ANGEL IS HOLLOW` + the eight-symbol workshop number `R8NJ6W4C`.

Forward-simulating the recovered initial cards reproduces the photographed final arrangement and the final clock readings `334 334`, which confirms the result.

## Reproduce

```bash
python3 solve.py
```

The script extracts `carol.jar` from the zip if needed, simulates the 221 strokes to record the swaps, reverses them, and prints the flag.
