# Sherlock'd 2026 Quals - [OSINT] The Quiet Correspondent

| Field | Score (final) | Solved |
|---|---|---|
| OSINT | 100 | 2026-12-20 15:32 KST |

### Description

> Recover the four statements. Each yields one word. Assemble them in the order they were filed and apply C.'s private typeface.
> First lead: he kept a public workbench where every change is signed and every draft is kept in branches.
> The last room is kept at the lodge. A cat named Mr Matchie keeps the counter, and he opens the last room for a treat.

<br>

### Analysis

`osint.zip` contained only `README.md` and `instructions.pdf` with the same content. The task is to gather traces of the fictional author persona "C." on the web, solve each of four statements into one word, then get two more words in the last room. The persona accounts were created on the same day (2026-09-19) on GitHub, X, and YouTube, which gave me a way to tell real clues from noise.

<br>

### Solve

1. Statement I. "public workbench" is GitHub. Reading the numbers 22-5-12-12-21-13 in the `quiet-correspondent/case-file-1919` README as A1Z26 gives VELLUM.
2. Statement II. The pinned tweet image of the X account `lensman_ii`, pointed to by the README, has the struck-through words Quiet Unsent Ink Letters Lies. Taking the first letters gives QUILL.
3. Statement III. Searching for the phrase "Mr Matchie" led me to a 14-second video on YouTube `@wire-room-1919`. It was 700 Hz single-tone Morse with a 120 ms unit. `.--. .... --- ... .--. .... --- .-.` is PHOSPHOR.
4. Statement IV. The same video description contains the ciphertext MIJRVM and the rule. The key is the name of the crossing where the first underground railway passed under the river, with A=0, walking backwards. The linked panorama at `rooms.gdgrvce.club/the-crossing/` was Tower Bridge. Subtracting the key TOWERB gives TUNNEL.

```python
def vig(c, k, sign=-1):
    """A=0 Vigenere. sign=-1 walks back (cipher - key)"""
    k, out, i = letters(k), [], 0
    for ch in c.upper():
        if ch.isalpha():
            out.append(A[(A.index(ch) + sign * A.index(k[i % len(k)])) % 26]); i += 1
        else:
            out.append(ch)
    return "".join(out)
# vig("MIJRVM", "TOWERB") -> TUNNEL
```

Using TOWERS, taken from the Tower Subway, gives the nonsense word TUNNEU. Because the panorama was Tower Bridge I switched to TOWERB and got TUNNEL; hint 1, which I bought later ("The plate on the wall outranks the number over the door"), also matched this reading. Hint 2 was the typeface rule: apply E→3, I→1, O→0, T→7 only to the four statement words, lowercase everything, and join them with underscores.

The lodge was the Mr Matchie bot added later to the competition's official Discord. Entering the key `treat time` from the video description into `/verify` directed me to the last-room page; filling in the four statements there produced the "THE LAST ROOM" sheet PDF. The fifth word was only described as "read it from the sheet's own edge" and wasn't inside the page. I figured the edge was to be read as the filename, so I used the sheet's filename `l3v3l` as-is. The sixth is that word Atbash'd and then shifted 22 places: l → o → k, v → e → a, with the digits unchanged, giving `k3a3k`.

#### Dead ends

I never found the public playlist (song-shelf) mentioned in the lensman thread. That was probably the intended path. Before getting the sheet I made 8 guesses for the fifth and sixth words and all were wrong.

<br>

### Flag

```
sherlockd{v3llum_qu1ll_ph0sph0r_7unn3l_l3v3l_k3a3k}gdg
```
