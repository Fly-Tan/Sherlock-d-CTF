# Sherlock'd 2026 Quals - [Forensics] The Photograph at 221 B

| Field | Score (final) | Solved |
|---|---|---|
| Forensics | 50 | 2026-12-20 14:15 KST |

### Description

> A stranger arrives at 221B Baker Street [...] they set a single photograph on the table, ask that a meeting place be found from it, and vanish into the London fog [...]
>
> Watson, ever the note-taker, insists there is more to the photograph than meets the eye [...]

<br>

### Analysis

A single JPEG photograph. I started with the EXIF.

```
ImageDescription : For those who look closer.
GPS              : 51°31'57.79"N 0°7'37.21"W
```

The GPS points to London St Pancras station. Taking "look closer" literally, I checked the end of the file and found a ZIP appended after the JPEG (offset 986302, `watson_note.txt`, ZipCrypto).

<br>

### Solve

I carved out the ZIP and ran john with rockyou. The password was `STPANCRAS`, the station name written together.

`watson_note.txt` said the meeting place was the Eurostar terminal and the platform number was "the number of fingers on two hands". The flag format was also given as `sherlockdgdg{STATION_PLATFORM}`. The station is `STPANCRAS`, matching the ZIP password spelling, and the platform is 10.

<br>

### Flag

```
sherlockdgdg{STPANCRAS_10}
```
