# Sherlock'd 2026 Quals - [Cryptography] The Valley of Fear

| Field | Score (final) | Solved |
|---|---|---|
| Cryptography | 100 | 2026-12-20 17:52 KST |

### Description

> On opening the book, he found a note saying, "The clue to Moriarty's whereabouts is closer to home than you think, but are you capable of solving numerous mysteries and decoding messages to find it?
> Every instance of the appearance of Moriarty helps you get one step closer to the result."

<br>

### Analysis

We received `Letter.docx` and a 180-page `The_Valley_of_Fear.pdf`.

In the PDF text, Moriarty appears 16 times, and after a few of these there is a parenthesised encoded string. Most are decoys. The base64 after the first appearance begins "The first instance is never the one!", and the Base58 on page 20 says "So close! Almost there, but not this one ;)".

The docx is a letter beginning "My dear Watson", with brace-delimited fragments like `{1731723NFHDJS}` inserted between sentences.

<br>

### Solve

Decoding the `(RVtX7iWp)` after the last appearance (page 179) with Base58 gives `12 4 5`.

I read the 4 and 5 as the 4th `{` in the docx and the 5 characters after it. The 4th brace is `{1,:RNN87HDGDJEJDK }`, and decoding the first 5 characters `1,:RN` with ASCII85 gives `221B`. I could not confirm what the 12 pointed to.

<br>

### Flag

```
sherlockdgdg{221B}
```
