# Deleted But Not Gone — Writeup

- **Challenge ID:** 12
- **Category:** Reverse Engineering
- **Flags recovered:** `sherlockdgdg{d3l3t3d_bu7_n0t_g0n3}` and `sherlockdgdg{st0p_gr3pp1ng_st4rt_d1gg1ng}`
- **Submitted in this chat:** `sherlockdgdg{d3l3t3d_bu7_n0t_g0n3}`

## Solution

There is no handout. The challenge points to the public GitHub repository:

```text
https://github.com/jacklachan/baker-street-casebook
```

The current `flag.txt` and `notes/clues.md` are decoys. The hint is “He never was one for history” — inspect the Git history.

```bash
git clone https://github.com/jacklachan/baker-street-casebook.git
cd baker-street-casebook
git log --oneline --all
git log -p --all -- . | grep -nE '^\+.*sherlock|^-.*sherlock'
```

The history contains a commit adding a temporary debug token and a later commit removing it. Searching every revision for `sherlock` reveals the deleted flag in the removed lines:

```text
sherlockdgdg{d3l3t3d_bu7_n0t_g0n3}
```

A second valid flag, `sherlockdgdg{st0p_gr3pp1ng_st4rt_d1gg1ng}`, is present in the repository’s `flag.txt` and in the vendored copy included in this archive (`SOURCE_NOTE.md` / `baker-street-casebook.bundle`).

## Result

The CTFd API returned `correct` for the first flag; the second returned `already_solved`, confirming both are accepted values for this challenge.
