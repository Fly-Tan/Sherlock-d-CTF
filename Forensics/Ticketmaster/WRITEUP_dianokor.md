# Sherlock'd 2026 Quals - [Forensics] Ticketmaster

| Field | Score (final) | Solved |
|---|---|---|
| Forensics | 50 | 2026-12-20 15:08 KST |

### Description

> Mycroft's people have tapped the uplink of [...] a workstation running one of Moriarty's implants. It talks to vault.example over TLS 1.3, but it's built so its operators can still read its traffic. [...]
>
> Recover the file the vault actually accepted.

<br>

### Analysis

This is the uplink pcap of the infected host (.60). HTTP, NTP, ICMP, etc. were random filler; the .60 host did only two things.

- TLS 1.3 with the vault (.10:443). Port 50001 has no handshake because the capture starts mid-connection; the 11 flows on ports 50010–50050 are PSK resumptions with 0-RTT.
- 35 DNS queries (no responses), of the form `<62hex>.<seq>-<group>.t.cdn-metrics-edge.example`, 31 bytes each. One is missing from every group of five, and there are `p0..p6` parity chunks separately.

<br>

### Solve

1. DNS exfiltration recovery. XORing each group with parity to fill the missing chunk and concatenating gave a zlib stream starting `78da`.

```python
for g in sorted(parity):
    idx = range(g * 5, g * 5 + 5)
    miss = [i for i in idx if i not in data]
    if len(miss) == 1:
        data[miss[0]] = reduce(xor, [data[i] for i in idx if i in data], parity[g])
plain = zlib.decompress(b''.join(data[i] for i in range(n)))   # simplified
```

2. The content was "SEALED ESCROW". An RSW96 time-lock `y = 2^(2^t) mod n` with t=3221225472, and `sha256(y)[:16]` is the AES-128-GCM key. n did not factor via ECM, P-1, Fermat, or FactorDB, so I just ran sequential squaring. With GMP `mpz_powm` I checked in 2^24-step checkpoints, then resumed from a checkpoint using OpenSSL Montgomery squaring.

3. The opened escrow was a keylog for 50001 (`CLIENT/SERVER_TRAFFIC_SECRET_0`, `RESUMPTION_MASTER_SECRET`). Since the connection was captured mid-stream, I matched record sequence numbers to decrypt and followed KeyUpdates. The client did `GET /upload/vault.bin/session` and received `"mode":"0rtt-chunks"`; three NewSessionTickets became the PSKs for 50010, 50040, and 50050.

4. Every PUT sent as 0-RTT had an `X-Escrow-KS` header. That value was the client x25519 private key of the next DHE flow (the public key matched the next key_share). This decrypted all 11 flows, and every Finished MAC matched.

5. I selected only the chunks the vault actually accepted. By response code: 50030 got 409; the 0-RTT of 50012 got `425 Too Early` (the 1-RTT resend got 201); the second PUT of 50014 overwrote the tail of 50011; 50040–50042 were other uploads rejected at the TLS layer as 0-RTT (3,110 bytes total).

The accepted combination was 50010 (0–538), 50015 (539–916), 50013 (917–1512), 50014 first PUT (1513–1957), 50012 1-RTT resend (1958–2599), and 50014 second PUT (2600–3111). Only this combination had a valid gzip CRC, and `vault/flag.txt` inside the tar held the flag.

The trailing 24 hex characters of the flag are the four pieces of the [Four Way Split](../Four%20Way%20Split/README.md) answer joined (2f0c7d, 4a9e23, 6c5f2e, 02de77). Both challenges' values came from the same `random.Random(20261109)` generator, and Four Way Split used that fact to reproduce the guest PSK.

#### Dead ends

Rejected uploads also decompress as valid gzip and produce a different flag (`...e018fef1347e365ff9d62951`). Assembled from the 425-version chunks, the CRC is wrong. Both are decoys.

<br>

### Flag

```
sherlockd{t1ck3tm4st3r_2f0c7d4a9e236c5f2e02de77}gdg
```
