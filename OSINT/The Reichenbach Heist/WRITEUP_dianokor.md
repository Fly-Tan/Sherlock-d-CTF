# Sherlock'd 2026 Quals - [OSINT] The Reichenbach Heist

| Field | Score (final) | Solved |
|---|---|---|
| OSINT | 75 | 2026-12-20 22:13 KST |

### Description

> A Stradivarius vanished from the Lalbagh Glass House before it could go to auction. Lestrade has a perimeter camera frame and three suspects who say they were elsewhere.
>
> Start with the case dossier (https://sherlockd.gdgrvce.club/reichenbach/). Follow the evidence to the final dispatch and submit one flag in the format **sherlockd{...}gdg**.

<br>

### Analysis

The dossier laid out what to do.

- Exhibit A: On 2026-09-22 at Lalbagh (12.9502N 77.5846E), an 8.5 m mast cast a 6.3 m shadow at azimuth 72°. Find the nearest whole UTC hour.
- The three suspects' alibi posts: Marlowe (Barangaroo, Sydney, 2:47 PM), Julian Vance (Bengaluru, 2:32 PM), Maya Thorne (Bangalore Palace, 2:28 PM).
- Submitting the hour and surname to `/reichenbach-checkpoint` yields a dispatch; the flag is `sherlockd{plaintext_surname_UTC_hour}gdg` written in leet (a→4, e→3, i→1, o→0).

<br>

### Solve

Calculating the sun's position, 09:00 UTC (14:30 IST) gave an altitude of 53.6°, a shadow azimuth of 72.3°, and a shadow length of 6.26 m — an exact match. The hour is `09`.

Among the alibis, Marlowe's Sydney photo shows "clear skies", but the posting time of 2:47 PM IST is 19:17 AEST in Sydney — after sunset. It's a false alibi.

I dug further into Marlowe. The EXIF of the avatar image had Artist `v.marlowe_1889` and Copyright `https://sherlockd.gdgrvce.club/marlowe/`. There, `robots.txt` disallowed `/marlowe/drops/`, which contained a glyph cipher "The Reichenbach Dispatch". A redaction mark on the page pointed to the editions repository, and the key sheet was left in that repository's first commit (`dc77902`) — it was redacted in the next commit. The plaintext `THE STRADIVARIUS IS MINE` was sitting right in a page comment.

Submitting `09` and `Marlowe` to the checkpoint returned "The evidence agrees". I joined the plaintext, surname, and hour in leet.

<br>

### Flag

```
sherlockd{th3_str4d1v4r1us_1s_m1n3_m4rl0w3_09}gdg
```
