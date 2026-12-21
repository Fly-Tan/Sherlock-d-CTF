# Sherlock'd 2026 Quals - [OSINT] Insanity Check

| Field | Score (final) | Solved |
|---|---|---|
| OSINT | 50 | 2026-12-20 18:49 KST |

### Description

> Before he vanished, The Cipher left one letter in the drop that wasn't encrypted. Scotland Yard missed it because they assumed everything he wrote was a puzzle.
>
> Flag Format : sherlockd{}

<br>

### Analysis

There is no attachment and no connection info. "The Cipher" and "drop" belong to the world of the Deadletter challenge. In Deadletter stage 3 an invite to the Discord server "Cipher's Laboratory" appears, and I figured that server was the drop.

Inside the server you see `#general`, which only has a join notice, and a single bot handing out cipher tasks. Since everyone would be busy solving the bot's ciphers, I guessed the "unencrypted letter" was just sitting somewhere in the server in plaintext.

<br>

### Solve

Scanning the server channels again, I found the voice channel `General`. Discord voice channels have an attached text chat, and there was exactly one message there — that was the flag. There was no need to join the voice channel.

I submitted the message as-is, without the gdg suffix, and it was accepted.

#### Dead ends

I dug through the numbers I got from the bot, the bit planes of the safehouse image, DNS TXT records, and even similarly named GitHub accounts — all dead ends. `{3347447927}`, `{p}`, and `{o}` were wrong. I also tried the hidden comment on the competition's `/rules` page here; that was wrong too, and that value was the answer to the [sanity check](../sanity%20check/README.md) posted at the same time.

<br>

### Flag

```
sherlockd{th3_c1ph3r_l3ft_4_d34dl3tt3r}
```
