# Sherlock'd 2026 Quals - [Computer Vision] The Visual Labyrinth

| Field | Score (final) | Solved |
|---|---|---|
| Computer Vision | 100 | 2026-12-20 22:09 KST |

### Description

> Moriarty's vault conceals its evidence in images. Recover the gateway key, then pick the genuine records out of a shifting archive of decoys.
>
> Open the Visual Labyrinth terminal (https://sherlockd.gdgrvce.club/visual-labyrinth/). Download the evidence from your session and work on it locally. The terminal reveals the flag to submit on CTFd when you unlock the vault.

<br>

### Analysis

This is a challenge where you download evidence images from a web terminal and analyse them locally. It has two stages: recovering the gateway key from the images, and picking the genuine records out of the constantly changing decoy archive.

Very few solve notes survive for this challenge, so I've written only what I know.

<br>

### Solve

1. I recovered the gateway key from the evidence image downloaded from the terminal and entered it into the terminal.
2. As described, I picked the genuine records out of the shifting decoy archive and opened the vault.
3. Opening the vault made the terminal show an internal answer of the form `sherlockdgdg{...}`. That was not the CTFd flag. On the same screen there was a separate element with a `sherlockd{...}gdg` value for CTFd submission, and that was the correct answer.

<br>

### Flag

```
sherlockd{v1su4l_l4byr1nth_cf0ee8c13633649cee02}gdg
```
