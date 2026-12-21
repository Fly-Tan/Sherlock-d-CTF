#!/usr/bin/env python3
"""The Silent Porter — dial correction + 2^14 route search."""
import csv, itertools, os, sys, zipfile

# The challenge ships these inside 01-the-silent-porter.zip.
for name in ("tickets.csv", "dials.txt", "porter.py"):
    if not os.path.exists(name):
        with zipfile.ZipFile("01-the-silent-porter.zip") as zf:
            open(name, "wb").write(zf.read(name))


def stroke(state, minute, colour):
    tiles, pointer, brass, ivory = state
    ring = list(tiles)
    here = (pointer - 1 + minute) % 6
    if colour == "G":
        other, far = (here - 1) % 6, (here - 2) % 6
        ring[here], ring[other], ring[far] = ring[far], ring[here], ring[other]
        pointer = other + 1
    else:
        other = (here + {"R": 1, "W": 3}[colour]) % 6
        ring[here], ring[other] = ring[other], ring[here]
        pointer = (here + (1 if colour == "R" else 2)) % 6 + 1
    ivory += "YFREBL".index(ring[pointer - 1]) + 1
    return "".join(ring), pointer, (brass + pointer) % 7, ivory % 7


def replay(colours, minutes):
    state = ("YFREBL", 3, 0, 0)
    for colour, minute in zip(colours, minutes, strict=True):
        state = stroke(state, minute, colour)
    return state

# From dials.txt, at true 23:30: HALL 23:33 (+3 fast), YARD 23:26 (-4 slow), DESK 23:31 (+1 fast)
OFFSET = {"HALL": 3, "YARD": -4, "DESK": 1}

with open("tickets.csv") as fh:
    tickets = list(csv.DictReader(fh))

events = []
for t in tickets:
    hh, mm = map(int, t["reading"].split(":"))
    true_total = hh * 60 + mm - OFFSET[t["dial"]]
    true_min = true_total % 60
    # minutes elapsed since 23:00, so a stroke after midnight sorts last
    since_23 = (true_total - 23 * 60) % (24 * 60)
    events.append((since_23, t["file"], t["offered"], true_min))

events.sort()
print("true-time order:", [(f, f"{23 + (s // 60):02d}:{s % 60:02d}", c) for s, f, c, _ in events])

minutes = [m % 60 for _, _, _, m in events]
target = ("BELFRY", 3, 3, 4)

for bits in itertools.product((0, 1), repeat=14):
    route = "".join(offered[b] for (_, _, offered, _), b in zip(events, bits))
    if replay(route, minutes) == target:
        print("ROUTE =", route)
        print("flag  = sherlocked{%s}gdg" % route)
        break
else:
    sys.exit("no route matched")
