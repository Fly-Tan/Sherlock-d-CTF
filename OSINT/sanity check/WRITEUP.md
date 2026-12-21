# sanity check — Writeup

- **Category:** OSINT
- **Challenge ID:** 36
- **Points:** 100
- **Solves:** 90
- **Flag:** `sherlockd{rules_source_sanity_check}gdg`

## TL;DR

The challenge gives only a flag format. The flag is planted in plaintext in the source
of the platform's own `/rules` page, buried inside seven nested `<div>`s under a `hidden`
container. "Scotland Yard missed it because they assumed everything was a puzzle" — it
was never encrypted, just hidden in markup.

```
sherlockd{rules_source_sanity_check}gdg
```

## Method

Open `/rules` and use **View Source** (Ctrl+U) — not the rendered page. After the five
rules, the markup contains:

```html
<div hidden aria-hidden="true">
  <div><div><div><div><div><div><div>
    <!-- sherlockd{rules_source_sanity_check}gdg -->
  </div></div></div></div></div></div></div>
</div>
```

The `hidden` + `aria-hidden="true"` attributes and the deep nesting keep it invisible
on screen and easy to skim past. The comment is the flag: `sherlockd{...}` followed by
the literal `gdg` suffix, matching the stated format `sherlockd{...}gdg`.

This is a classic "sanity check" placement: the flag is not in any challenge file or
API endpoint — it sits in the platform's own static page source, which everyone skips
because the challenge appears to have no content at all.

## Flag

```
sherlockd{rules_source_sanity_check}gdg
```
