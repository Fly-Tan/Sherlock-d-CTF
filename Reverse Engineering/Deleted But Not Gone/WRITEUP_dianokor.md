# Sherlock'd 2026 Quals - [Reverse Engineering] Deleted But Not Gone

| Field | Score (final) | Solved |
|---|---|---|
| Reverse Engineering | 50 | 2026-12-20 14:11 KST |

### Description

> Watson built a little casebook for the Baker Street Irregulars and swears there's nothing to hide. "I checked every file myself," he says.
> Every file, yes. He never was one for history.
> https://github.com/jacklachan/baker-street-casebook

<br>

### Analysis

The title and "history" made it clear this was a git-history challenge. The number of attempts was limited to two, so I had to filter out the decoys with certainty.

I cloned the repository as a mirror. There was only one ref, main, all 46 objects reachable, and no tags, PRs, or forks. This was not a hidden-ref or orphan-object challenge.

```bash
git clone --mirror https://github.com/jacklachan/baker-street-casebook
```

<br>

### Solve

There were several flag-shaped strings in both the current files and the history. All of them were decoys.

- flag.txt: `st0p_gr3pp1ng_st4rt_d1gg1ng` ("You really thought...")
- notes/clues.md: `h1dd3n_1n_pl41n_s1ght` ("Probably nonsense")
- test code: `4lw4ys_ch3ck_th3_t3sts` ("NOT the flag")
- routes comment: `th3_bu7l3r_d1d_1t`
- README comment: `w3lc0m3_t0_th3_c4s3b00k`

The real one was in a commit diff. Watson's commit efdbbd8 "debug: add temp token" added DEBUG_TOKEN to `config/debug.py`, and that value was the flag. It was removed in the next commit, 74c065b. This fits the title and the flag.txt decoy's hint about "committing things he later regrets".

<br>

### Flag

```
sherlockdgdg{d3l3t3d_bu7_n0t_g0n3}
```
