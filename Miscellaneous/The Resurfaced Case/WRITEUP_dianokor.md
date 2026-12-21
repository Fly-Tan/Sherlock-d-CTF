# Sherlock'd 2026 Quals - [Miscellaneous] The Resurfaced Case

| Field | Score (final) | Solved |
|---|---|---|
| Miscellaneous | 75 | 2026-12-20 14:23 KST |

### Description

> Dr John H Watson's trainee identity remains registered in the Scotland Yard personnel gateway, but his legacy access phrase was not included in the recovered briefing.
> Recover Watson's trainee credentials using publicly available information, enter the personnel system, obtain sufficient clearance to access the internal archive, and determine the contents of the intercepted transmission.

<br>

### Analysis

We are given only the portal (`scotland-yard-ctf.vercel.app`) and the username watson.trainee. The root HTML comment had riddles like "one who tends the world's code" and "creature with eight arms" — the Octocat, i.e. GitHub. There I found the repository `JHW-221B-public-casebook`.

The notice said "records migration removed obsolete access material, but revision histories may persist" — the password was left in the commit history, not in the current files.

<br>

### Solve

1. I found the deleted access note in the history. The password was a recipe: concatenate "street name + first posting year + the telegram's final punctuation mark". I gathered the pieces from the repo documents and logged in (`<redacted>`).
2. The profile screen only edits displayName and department, but the API also accepted clearance. Via mass assignment I obtained level VII.
3. The archive terminal locks for 60 seconds on a wrong command. Decoding the ROT13 spool in the maintenance tab revealed the command format, and I filled in the cabinet value and ran it.
4. The reel address `/media/reel-221b-1937.mp4` 302-redirects to a YouTube video. I gathered watch=2, route=21, locker=37 from the documents in the evidence bundle and jumped to 02:21:37. That frame had the INTERCEPTED TRANSMISSION card and a RADIX-64 envelope.
5. I base64-decoded the envelope and repeatedly XORed with IRENEADLER. "THE WOMAN" was only an alias, not the key.

```python
# simplified
# login omitted
s.patch(B + "/api/profile", json={"displayName": "Watson", "department": "Field", "clearance": 7})
s.post(B + "/api/archive/command", json={"command": "ARCHIVE RETRIEVE --CASE SY-221B --SEAL VII-R4"})

envelope = "OjogPCkuJychNS01PnktchsrcT96DXR7GnUoO3ErfA1xKHVxczE="
raw = base64.b64decode(envelope)
flag = bytes(b ^ b"IRENEADLER"[i % 10] for i, b in enumerate(raw)).decode("ascii")
```

<br>

### Flag

```
sherlockdgdg{7h3_g4m3_15_4lw4y5_4f007}
```
