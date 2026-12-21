# Sherlock'd 2026 Quals - [OSINT] The Strip of Many Colours

| Field | Score (final) | Solved |
|---|---|---|
| OSINT | 50 | 2026-12-20 18:30 KST |

### Description

> A parcel arrives at Baker Street holding a single strip of coloured lines and no note. "Each stripe is one moment of a film, squeezed into one line of colour," says Holmes. [...]
>
> Identify the movie. Flag format: sherlockdgdg{full_movie_title}, all lowercase, with underscores instead of spaces

<br>

### Analysis

`movie.png` is a 6530x500 movie barcode. All 500 rows are identical, so the real data is a one-dimensional array of 6530 RGB values. Hidden text, trailing data, and bit planes were all empty.

The pHYs value and the way IDAT chunks break at exactly 4096 bytes bear the marks of the ffmpeg PNG encoder. Reverse image search didn't find the same picture; the author seems to have extracted it directly from the film.

Treating one column as one second gives a length of 6530 seconds, about 108.8 minutes. I also noted the features of each segment.

- Columns 0–25: logo and fade to black; columns 159–160: a flash of white
- Overall palette: low-saturation olive, tan, and blue-grey
- Columns 6000–6070: a red-striped section, followed by a bright final scene; the main feature ends around column 6112
- After that: black screen, a short grey segment, and ending credits about 250 columns long

<br>

### Solve

I narrowed the candidates to films around 109 minutes and compared the position of the white-screen transition and the red section near the end. *The Art of Racing in the Rain* matched to within one second of runtime, and even the white-screen transition and the red epilogue timing lined up with the barcode.

#### Dead ends

I compared Sherlock Holmes films, *Children of Men*, *The Name of the Rose*, and others against barcodes or still colours, but they didn't match. `civil_war` and `alien_resurrection` were wrong.

<br>

### Flag

```
sherlockdgdg{the_art_of_racing_in_the_rain}
```
