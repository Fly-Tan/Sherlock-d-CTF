# The Photograph at 221 B — Writeup

- **Challenge ID:** 23
- **Category:** Forensics
- **Flag:** `sherlockdgdg{STPANCRAS_10}`

## Solution

`challenge.jpeg` has EXIF metadata and the comment “For those who look closer.” It points to a London railway station. The image also carries a trailing, password-protected ZIP archive.

A clue-based candidate list (station names, Baker Street/Watson/Holmes terms, and the EXIF-derived location) opens the archive with:

```text
STPANCRAS
```

The extracted `watson_note.txt` says:

- find the terminal where journeys cross the Channel → the Eurostar terminal at **St Pancras**;
- the meeting platform is “the number of fingers on both hands” → **10**;
- submit as `sherlockdgdg{STATION_PLATFORM}`.

Combining the station and platform gives:

```text
sherlockdgdg{STPANCRAS_10}
```

## Result

The CTFd API returned `correct` for this exact string (lowercase and mixed-case variants were subsequently reported as `already_solved`).
