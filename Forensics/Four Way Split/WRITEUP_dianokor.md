# Sherlock'd 2026 Quals - [Forensics] Four Way Split

| Field | Score (final) | Solved |
|---|---|---|
| Forensics | 344 | 2026-12-20 20:35 KST |

### Description

> Lestrade's men have been listening at Hartwell House, a firm with two wireless networks. The marker is in four pieces, split across both networks and several encryption keys.
> CorpNet-Guest.22000 is the guest handshake, already extracted for cracking.

<br>

### Analysis

The wired capture leaks the RADIUS shared secret, and using it to unwrap the MS-MPPE keys gives the PMK of the CorpNet-Ent stations. From the enterprise frames we get two pieces and the guest key mask `corp-[a-z]{8}-26`. The mask would take about 100 hours on our GPU, so I reproduced the author's Python generator to obtain the guest passphrase and extract the remaining two pieces.

The files received are `wired.pcap`, `air.pcap`, and `CorpNet-Guest.22000`. `wired.pcap` has three TFTP transfers (`edge-01-config.txt`, `aaa-secret.part1`, `aaa-secret.part2`) and three RADIUS authentication pairs; the config backup says `secret = base64d(part1) XOR base64d(part2)`.

In `air.pcap`, the first 49 frames are the scenario and the remaining 6,000 are decoy SSID noise. BSSID `:01` is CorpNet-Ent (802.1X, three stations); `:02` and `:03` are both CorpNet-Guest (WPA2-PSK). All EAPOL Key Info use descriptor version 0 (e.g. `0x0108`), so I distinguished messages by direction and nonce. The provided `.22000` is the `:02` handshake; the `:03` handshake and the guest group key are only in `air.pcap`.

<br>

### Solve

#### 1. CorpNet-Ent

Using the RADIUS secret (`<redacted>`) from XORing the two parts and the Request Authenticator from the Access-Request, I decrypted the MS-MPPE-Recv-Key of the Access-Accept per RFC 2548. The first 32 bytes are the station PMK, and all three verified against M2 MICs.

Data frames are CCMP with an 8-byte tag. At first the tag never matched; the AAD was wrong. There is no LLC header in the plaintext.

```python
# simplified
h = f[24:32]; pn = bytes([h[7], h[6], h[5], h[4], h[1], h[0]])
nonce = b"\x00" + f[10:16] + pn                   # 00 | A2 | PN
aad = b"\x08\x02" + f[4:22] + b"\x00\x00"        # FC (Protected bit cleared) | A1 A2 A3 | SC=0
pt = AESCCM(k, tag_length=8).decrypt(nonce, f[32:], aad)
```

```text
preliminary marker: sherlockd{2f0c7d_4a9e23_tr0ll}gdg
ENT_U token = 2f0c7d
the last two blanks live on SSID CorpNet-Guest (WPA2-PSK). key mask: corp-[a-z]{8}-26 . crack the guest handshake (hashcat -m 22000).
guest group epoch to trust = 2
#21 :01 broadcast PN=9 key=GTK#19 [epoch 1] MIC OK
ENT_G token = 4a9e23
```

I submitted the preliminary marker and it was wrong. So far: `sherlockd{2f0c7d_4a9e23_<?>_<?>}gdg`.

#### 2. The guest handshake

`hashcat -m 22000` stops with a `Salt-value exception`. `module_22000.c` rejects `key_information & 3` unless it is 1–3, but the file value is `0x0108`. I left the EAPOL bytes untouched and wrote only keyver 2 into a mode 2500 hccapx and ran the GPU, but the 26^8 mask came to 101–109 hours at 530–570 kH/s.

#### 3. Reproducing the generator

The breakthrough was the [Ticketmaster](../Ticketmaster/README.md) flag. Splitting its 24 hex characters `2f0c7d4a9e236c5f2e02de77` into sixes, the first two match ENT_U and ENT_G. Twelve hex digits matching by chance is impossible, so both challenges came from the same generator.

The generator was Python `random.Random(20261109)`. In the `getrandbits(8)` stream, indices 0–11 are this challenge's four pieces, 60–155 are the three Ent PMKs, and around 300 and 535 are nonces. From index 526, calling `rng.choice(string.ascii_lowercase)` eight times gives `corp-<redacted>-26`, and the PBKDF2'd PMK matched both the `:02` (#25) and `:03` (#30) M2 MICs. Cracking was unnecessary. But I didn't know the order of the last two pieces, so I decrypted the guest traffic too.

#### 4. The guest epoch

The `:03` AP sends six group messages after the handshake. I counted a new epoch only when the MIC was valid, the key unwrapped, and the replay counter was greater than the last received value.

```python
# simplified
fresh = rc > last_rc
if kdl:
    try: gtk = aes_key_unwrap(kek, bytes(e[99:99 + kdl]))
    except Exception: gtk = None
    if fresh and good and gtk: ep += 1
if fresh and good: last_rc = rc
```

```text
   group msg #36 replay=12 mic=ok  -> epoch 2
   group msg #39 replay=12 mic=ok  -> REPLAY/STALE (replay counter 12 <= 12) - not a new epoch
GST_U token = 6c5f2e
append the last two tokens as GST_U then GST_G.
#38 :03 broadcast PN=32 key=GTK#36 [epoch 2] MIC OK
GST_G token = 02de77
```

#39 is a byte-for-byte retransmission of #36, so it isn't a new epoch. The broadcast plaintext carries the epoch number, so there was no confusion. Joining ENT_U, ENT_G, GST_U, and GST_G from epoch 2 gives the same hex as stage three.

#### Dead ends

I tried 8-letter dictionary words, rockyou's `^[a-z]{8}$`, words from the Holmes stories, and two-word combinations — nothing. I also swept Python `random` seeds from 0 to 8,000,000; the real seed 20,261,109 was out of range. Getting the guest plaintext without the key, and hidden data in the filler traffic, were also dead ends.

<br>

### Flag

```
sherlockd{2f0c7d_4a9e23_6c5f2e_02de77}gdg
```
