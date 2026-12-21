# The Adventure of the Twice-Swept Ledger — Writeup

- **Category:** PWN (offline binary exploitation)
- **Challenge ID:** 43
- **Points:** 250 → 50
- **Solves:** 33
- **Shipped test flag:** `sherlockdgdg{bell_cal1brat10n_only}` (`calibrated.flag` — a *fixture*, not the submission flag)

> "A man who reuses his pages had better be sure the old ink is gone."

## Important: flag submission model

This challenge has **no network service**. The handout README states plainly:

> "The included `calibrated.flag` is public test data. A local success only proves that
> your capsule reaches that fixture. Send the capsule and a concise explanation to the
> organizer for replay with the event flag."

So the value in `calibrated.flag` (`sherlockdgdg{bell_cal1brat10n_only}`) is deliberately
a decoy. The scored flag is produced by replaying your `.bell` capsule against the
organizer's copy of the flag file. A writeup therefore documents the *exploit*, not a
single recoverable string — the real flag never exists in the player archive.

## Artifacts

- `handout.zip` → `bell` (the VM), `capsule.py` (assembler), `example.asm`,
  `calibrated.flag` (fixture), `runtime/ld-linux-x86-64.so.2` + `runtime/libc.so.6`
  (pinned loader / glibc 2.39)

## The VM

`capsule.py` assembles a `.asm` file into a `NBL1` capsule: a 4-byte magic, a u32
instruction count, then 16-byte instructions (`opcode,a,b,c,imm:u64,arg:u32`). The
`bell` binary is a custom interpreter over an arena of 512 × 1024-byte cells:

- **pool 0** = records (labels 0–255), **pool 1** = tapes (labels 256–511)
- handles are integer labels, *not* native pointers; the arena base, cookie, and
  per-pool cell order are randomized per process
- `view`/`observe` give a cached read lens; `new`/`drop` manage ownership;
  `sweep` advances a GC epoch; `job`/`fire` resume a paused native continuation

After reading the capsule on fd 0, the program installs a seccomp filter that allows
only `read` from fd 3 (the flag), `write` to fd 1/2, and exit. The goal is to make it
print the contents of fd 3.

## The bug — use-after-free across two GC sweeps

The theme gives the exploit away: "reuses old ledger pages after **two sweeps**, and he
hides his unfinished deductions in them."

1. **Allocate a record cell** (`new`) holding a 128-word vector, then drop it. The cell
   enters quarantine.
2. **Two `sweep` calls** move the cell from quarantine back onto the free list. The
   free-list link is encoded with the per-process cookie, so a stale handle still
   refers to the recycled cell.
3. **Allocate a tape in that recycled cell** (`new` into pool 1) and shape its contents
   with `put`/`scatter`. A tape's scatter path is JIT-compiled after eight calls; the
   arena boundary is the final guard, so signed indices can be steered across cells.
4. **The stale lens / handle** still points at the recycled cell. Because a live lens
   represents its owner until dropped, `observe` through the stale lens reads the
   *tape's* words as if they were the old record's — giving a read/write primitive
   across cell boundaries with only integer labels.
5. Use that primitive to **forge a task cell** (`job`/`fire`): a task begins with the
   little-endian magic `CXTBELL1`, then two copies of its own address, a resume thunk,
   the bundled libc `read` entry, a saved stack, and a seal — all obfuscated with the
   per-process cookie and reversible rotations. `fire` validates magic, length, address
   tags, seal, and stack extent; a resumed stack must be qword-aligned and live in a
   task or tape cell.
6. Redirect the bundled `read` thunk to read fd 3 into a live tape cell, then write it
   to stdout. The `resume_context` symbol left in the binary is the anchor for the
   thunk.

## Running locally

```bash
python3 capsule.py exploit.asm exploit.bell
runtime/ld-linux-x86-64.so.2 --library-path runtime ./bell ./calibrated.flag < exploit.bell
```

Success locally prints the contents of `calibrated.flag` and ends with `CAPSULE COMPLETE`.
Submit the `.bell` capsule plus a short explanation to the organizers, who replay it
with the real event flag.

## Note

The pinned loader and glibc are provided precisely so offsets and allocation behaviour
are reproducible. Do not use the host libc. The arena base/cookie/order are randomized
per process, so the exploit must **derive** cell addresses from labels via `cell` and
the leaked task-cell self-tags rather than hardcoding any address.

## Flag

There is no single offline flag. The scored value is whatever your replayed capsule
prints from the organizer's fd 3; the shipped `calibrated.flag` fixture is:

```
sherlockdgdg{bell_cal1brat10n_only}
```
