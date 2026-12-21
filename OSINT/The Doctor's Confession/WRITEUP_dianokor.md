# Sherlock'd 2026 Quals - [OSINT] The Doctor's Confession

| Field | Score (final) | Solved |
|---|---|---|
| OSINT | 50 | 2026-12-20 16:19 KST |

### Description

> Watson came home late with his sleeve torn and his pride in pieces. All he would say was that he had taken a corner too fast where old walls squeeze the road, and found the barrier first.
>
> Holmes didn't look up. "Interesting, Watson. You aren't the first to say those words in that very spot."
>
> Flag Format : sherlockdgdg{xx.xxxx,yy.yyyy}

<br>

### Analysis

There is no attachment. Putting together "the corner where old walls squeeze the road", "going in too fast and hitting the barrier first", and "you aren't the first to say those words in that very spot" points to Q2 of the 2019 F1 Azerbaijan GP. At turn 8 of the Baku City Circuit (the old-city wall section) Leclerc hit the wall and said "I am stupid" over the radio, and in the same qualifying session Kubica had already crashed at that same spot.

I identified the location quickly, but the fourth decimal place of the coordinates was the problem.

<br>

### Solve

The apex of turn 8 (the GeoJSON track line, the bend at Aziz Aliyev Street in OSM) straddled latitude 40.3687 and 40.3688. I tried both and both were wrong. It seemed I needed to find the "that very spot" pin the author had placed, rather than the corner geometry.

I went through joke locations fans had added to Google Maps. Eventually I found a fan-added place called `I am stewpid` (now removed from Google Maps) on the business-listing site cybo.com; the coordinates left there were `40.36879, 49.83712`.

I rounded to four decimal places, submitted `40.3688,49.8371`, and it was correct.

#### Dead ends

I submitted more than 40 guesses — the turn 8 apex, the city gate (Qosa Qala), Wikipedia coordinates, other joke pins ('favourite wall' and such), turn 15, and film locations — and all were wrong. It seems the organizers used a specific pin on the map as their reference.

<br>

### Flag

```
sherlockdgdg{40.3688,49.8371}
```
