# Crossfire

- **Category:** Forensics
- **Initial Points:** 350
- **Current Points:** 350
- **Solves:** 0
- **Challenge ID:** 27

## Description

One of Moriarty's agents smuggled a ledger out through a custom service on 198.51.100.10:8443. He didn't use one connection but a chain of short ones, each keyed by the one before. Three of Lestrade's taps caught the same night, but none of them caught all of it. The agent also salted the wire with look-alike connections and a decoy chain that leads nowhere.

"Find where the chain starts, follow it to the end, and recover the final file," says Holmes. "The obvious bytes are not the ones the host accepted, and the obvious ending is not the real one."

Flag Format: sherlockd{}gdg

## Files

- [edge-tap.pcap](edge-tap.pcap) (2,009,162 bytes)
- [host-tap.pcap](host-tap.pcap) (2,013,397 bytes)
- [mid-tap.pcap](mid-tap.pcap) (2,008,061 bytes)
