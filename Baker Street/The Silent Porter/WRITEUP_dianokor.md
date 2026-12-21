# Sherlock'd 2026 Quals - [Baker Street] The Silent Porter

| Field | Score (final) | Solved |
|---|---|---|
| Baker Street | 100 | 2026-12-20 23:39 KST |

### Description

> The night porter swears that his machine remembers every delivery. For each stroke it has two tickets to show us. Only one went through. Holmes wants the fourteen colours in order, and Watson is the only man in the building with a watch that keeps time.

<br>

### Analysis

The handout is `READ_ME.txt`, the machine simulator `porter.py`, `tickets.csv`, `dials.txt`, and `night-return.png`.

- The machine has tiles `Y F R E B L` in positions 1–6, starting at pointer 3. For each stroke it rotates the pointer by the minute of that moment, then changes the tile according to the colour (R, W, G) and adds to the brass and ivory counters.
- `tickets.csv` holds 14 tickets. Each has a dial name, that dial's reading, and two offered colours (e.g. `GW`); they are not in time order.
- The final state in `dials.txt` is windows `B E L F R Y`, pointer 3, brass 3, ivory 4.
- At Watson's watch reading 23:30 the dials were HALL 23:33, YARD 23:26, DESK 23:31. The last stroke is after midnight.

Because the README says "Each stroke needs the true minute of the hour, not the local dial," I had to correct the dial offsets first.

<br>

### Solve

The offsets are HALL +3, YARD −4, DESK +1 minutes. After correcting, sorting, and pushing the tickets past midnight to the end, the sequence starts at 751 (23:38) and ends at 749 (00:02).

```python
off = {'HALL': 3, 'YARD': -4, 'DESK': 1}
for r in rows:
    h, m = map(int, r['reading'].split(':'))
    t = (h * 60 + m - off[r['dial']]) % 1440
    r['t'] = t + (1440 if t < 12 * 60 else 0)  # after midnight goes to the end
rows.sort(key=lambda r: r['t'])
mins = [r['t'] % 60 for r in rows]
```

The search space is 2^14 = 16,384. I ran them all and compared against the final state. I used both `porter.py`'s `stroke()` and a separate implementation written from the README; both passed the manufacturer test (`BEYRFL / 2 / 0 / 1`).

```python
target = ('BELFRY', 3, 3, 4)
for name, f in (('porter', porter.stroke), ('mine', mine)):
    hits = [''.join(ch) for ch in itertools.product(*[r['offered'] for r in rows])
            if run(f, ch, mins) == target]
    print(name, len(hits), hits)
```

```text
porter 1 ['RWRGRRGGWGGRGW']
mine 1 ['RWRGRRGGWGGRGW']
```

There is exactly one matching route. The windows spelling BELFRY is the setting of the next challenge [A Carol in Brass](../A%20Carol%20in%20Brass/README.md), and this route is used there as input.

<br>

### Flag

```
sherlocked{RWRGRRGGWGGRGW}gdg
```
