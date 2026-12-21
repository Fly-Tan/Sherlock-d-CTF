# The Silent Porter — Writeup

## Flag

```
sherlocked{RWRGRRGGWGGRGW}gdg
```

## 1. Correct the three dials

At Watson's true 23:30:

| Dial | Reading | Error | True time = |
|---|---|---|---|
| HALL | 23:33 | 3 min fast | reading − 3 |
| YARD | 23:26 | 4 min slow | reading + 4 |
| DESK | 23:31 | 1 min fast | reading − 1 |

The errors hold all night, including across midnight. Convert each ticket reading to true minutes since 23:00 and sort; the last stroke falls at 00:02.

## 2. Search the two-ticket choices

Each of the 14 tickets offers two colours. There are only `2^14 = 16,384` routes, so replay every one through the supplied `porter.py` machine, starting from:

```text
tiles = YFREBL, pointer = 3, brass = 0, ivory = 0
```

and compare against the recorded final state from `dials.txt`:

```text
BELFRY / 3 / 3 / 4
```

Exactly one route matches.

## 3. Result

| File | True time | Offered | Chosen |
|---:|---|---|---|
| 751 | 23:38 | RW | R |
| 747 | 23:40 | GW | W |
| 754 | 23:41 | RG | R |
| 748 | 23:44 | WG | G |
| 744 | 23:46 | WR | R |
| 752 | 23:47 | GR | R |
| 756 | 23:50 | RG | G |
| 743 | 23:51 | GW | G |
| 750 | 23:52 | RW | W |
| 745 | 23:54 | GW | G |
| 755 | 23:56 | GR | G |
| 746 | 23:57 | RW | R |
| 753 | 23:59 | GR | G |
| 749 | 00:02 | WG | W |

Route: `RWRGRRGGWGGRGW`

Replaying it with minutes `38 40 41 44 46 47 50 51 52 54 56 57 59 2` produces `BELFRY / 3 / 3 / 4`, matching the night return. The windows spell a place, but the flag is the route itself.

## Reproduce

```bash
python3 solve.py
```

The script extracts `tickets.csv`, `dials.txt` and `porter.py` from the shipped zip if needed, applies the dial corrections, brute-forces all `2^14` routes and prints the flag.
