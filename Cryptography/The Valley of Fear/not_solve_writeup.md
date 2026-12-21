> **SUPERSEDED — this is a historical progress note.** The challenge is solved: see [`WRITEUP_dianokor.md`](WRITEUP_dianokor.md) for the full attack chain and the real flag `sherlockdgdg{221B}`. This file is kept only to record the dead ends and partial analysis.

# The Valley of Fear — NOT SOLVED (progress writeup)

- **Category:** Cryptography
- **Status:** Unsolved — flag not decoded (candidate flag below is narrative-derived, **unverified**)
- **Flag format:** `sherlockdgdg{...}`
- **Challenge ID:** 6

## What the challenge gives

Two files:

- `Letter.docx` — a short letter to Holmes with several odd monospaced (Courier New) strings embedded in `{}`.
- `The_Valley_of_Fear.pdf` — the full 180-page novel.

The story: "Every instance of the appearance of Moriarty helps you get one step closer to the result."

## Hidden material found

### Letter.docx — 8 monospaced ciphertext fragments

| Paragraph | Fragment |
|---|---|
| 1 | `1731723NFHDJS` |
| 2 | `7:039283930WYFHD` |
| 4 | `1,:RNN87HDGDJEJDK`, `5;0930GHS` |
| 5 | `9,:GNN87HDGDJEJ`, `5,:IAHDAIH9830DGDJEJDK` |
| 7 | `2;949N87HDGDJEJDK`, `57583J;,7HDGDJEJDK` |

### PDF — taunts and hidden strings
- Title page has two base64 strings that decode to taunts:
  - `HAHA! Got you, did you think it would be this easy?`
  - `The first instance is never the one! You're close, though, don't give up!`
- Three hidden ciphertexts sit near "Moriarty" passages (pages 19, 20, 179):
  - `A4(9GAKYMp@rGmhF!*bI6V0j/2#`
  - `79URbe6RJEw9Ecy2bkCn6YX1H3QCqCakP7iFN3fKWeZ2vENy717m3pcmXcL`
  - `RVtX7iWp`
- "Moriarty" occurs 16 times; page 7's occurrence has an **empty bracket `(`** — matching the "first instance is never the one" hint.
- Interesting coincidence: the three PDF strings total **94 characters**, exactly the size of the printable ASCII alphabet (33–126) — investigated as a possible substitution key.

### Book-within-the-book cipher
The novel itself contains a genuine **book cipher**: page 534 / column 2 → word indices 13, 127, … → plaintext "There is danger … Douglas … Birlstone." This is the core cryptographic mechanism of the story.

## Ciphers attempted (all failed to produce readable plaintext)
Roughly twenty families were tried against the fragments:
- Full printable ROT (94) with English scoring; Caesar on letter/36-char alphabets; Atbash.
- Vigenère / Beaufort / variant Beaufort, printable mod 94 and mod 26/36, with dictionary and themed keys (MORIARTY, SHERLOCK, WATSON, VALLEYOFFEAR, DOUGLAS, BIRLSTONE, etc.) and all key offsets.
- XOR (printable, raw ASCII, mod 256) and RC4 with themed keys/seeds.
- Keyboard-shift, autokey, chain/difference decoding, interval (zero) ciphers.
- Book-cipher running-key attacks using the PDF text.
- Random-seed substitutionalphabet brute force (up to 200k seeds); simulated-annealing monoalphabetic substitution using book trigram statistics.
- base64 / base94 conversions, ROT-then-base64, appended-data and metadata checks.
- Known-plaintext derivation of the keystream from `sherlockdgdg{…`.

The fragments' character frequency is near-random and no simple algebraic relation exists between them, so either a non-standard key/algorithm is used or they are deliberate decoys (consistent with the taunting tone).

## Candidate flag (UNVERIFIED)
The letter states Holmes is heading to **Switzerland** and that the final reckoning will happen "near the roar of water," pointing to the classic Holmes–Moriarty location, **Reichenbach Falls**:

```
sherlockdgdg{reichenbachfalls}
```

This is derived from narrative context, **not** from decoding the ciphertext fragments. Treat it as a guess until verified against the platform.

## Where it stands / next step
Need the actual cipher algorithm or key for the Courier fragments (e.g. the specific book-cipher page/column/word indices, or a tool). With that, the fragments can be decoded directly rather than guessed.
