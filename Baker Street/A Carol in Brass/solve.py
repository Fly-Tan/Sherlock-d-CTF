#!/usr/bin/env python3
"""A Carol in Brass — rewind the reversible loom from the photograph."""
import os, struct, zipfile, sys

JAR = "carol.jar"
if not os.path.exists(JAR):
    with zipfile.ZipFile("02-a-carol-in-brass.zip") as zf:
        open(JAR, "wb").write(zf.read(JAR))
ROUTE = "RWRGRRGGWGGRGW"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"

data = zipfile.ZipFile(JAR).read("score.bin")
pos = 0

def u16():
    global pos
    value = struct.unpack(">H", data[pos:pos + 2])[0]
    pos += 2
    return value

def u8():
    global pos
    value = data[pos]
    pos += 1
    return value

n_days = u16()
head, hand, tick = [], [], []
for _ in range(2):
    head.append(u16()); hand.append(u16()); tick.append(u16())
row_count = u16()
rows = [[u16() for _ in range(9)] for _ in range(row_count)]
final_wheel = [u8() for _ in range(48)]

stops = ["WRG".index(c) for c in ROUTE]
swaps_by_day = []

for day in range(n_days):
    b = 1 if tick[0] > tick[1] else 0
    row = next(r for r in rows if r[0] == head[b])
    w2 = stops[(day + hand[b] + 3 * b) % 14]
    v3 = (row[2] + hand[b] + w2) % 24
    v4 = (row[3] + hand[1 - b] + day) % 24
    p5 = 2 * v3 + b
    p6 = 2 * v4 + (1 - b)
    kind = row[1]
    if kind == 0:
        swaps = [(p5, p6)]
    elif kind == 1:
        swaps = [(p5, p6), (p6, (p5 + 2) % 48)]
    elif kind == 2:
        count = 2 + (row[4] % 9)
        swaps = [(p5, (p5 + 2 * i) % 48) for i in range(1, count)]
    elif kind == 3:
        swaps = [((p5 + 2 * i) % 48, (p6 + 48 - 2 * i) % 48) for i in range(4)]
    elif kind == 4:
        swaps = [(p5, p5 ^ 1), (p6, p6 ^ 1)]
    else:
        sys.exit(f"unknown swap kind {kind}")
    swaps_by_day.append(swaps)

    v7 = (hand[1 - b] + w2 + row[4] + tick[b]) % 3
    head[b] = row[5 + v7]
    hand[b] = (hand[b] + row[4] + w2 + 1) % 24
    tick[b] += 1 + (row[8] % 5)

# Every operation is a swap, so undo them in reverse order.
wheel = final_wheel[:]
for day in range(n_days - 1, -1, -1):
    for a, b in reversed(swaps_by_day[day]):
        wheel[a], wheel[b] = wheel[b], wheel[a]

message = "".join(ALPHABET[wheel[2 * i] * 6 + wheel[2 * i + 1]] for i in range(24))
print("strokes:", n_days, "rows:", row_count)
print("recovered:", message)
print("flag: sherlocked{%s}gdg" % message)
