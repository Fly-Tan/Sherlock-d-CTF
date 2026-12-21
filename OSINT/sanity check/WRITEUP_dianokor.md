# Sherlock'd 2026 Quals - [OSINT] sanity check

| Field | Score (final) | Solved |
|---|---|---|
| OSINT | 100 | 2026-12-20 17:52 KST |

### Description

> Flag format: sherlockd{...}gdg

<br>

### Analysis

A warm-up challenge with essentially no description. While hunting for the Insanity Check clue I opened the HTML of the competition's public pages one by one (`/`, `/rules`, `/login`, `/register`, `robots.txt`, etc.).

<br>

### Solve

In the source of the `/rules` page, seven nested divs sit inside a `hidden` div, and the flag is in an HTML comment at the innermost level. Nothing is visible on screen; it can only be seen with view-source.

At first I thought this value was the answer to [Insanity Check](../Insanity%20Check/README.md) and submitted it there, which was wrong. Submitting it to this challenge, which was newly posted at the same time, was correct.

<br>

### Flag

```
sherlockd{rules_source_sanity_check}gdg
```
