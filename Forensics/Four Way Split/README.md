# Four Way Split

- **Category:** Forensics
- **Initial Points:** 350
- **Current Points:** 344
- **Solves:** 4
- **Challenge ID:** 24

## Description

Lestrade's men have been listening at Hartwell House, a firm with two wireless networks. CorpNet-Ent uses 802.1X and has no password; CorpNet-Guest uses WPA2-PSK. They tapped the wired switch (wired.pcap: RADIUS logins and config backups over TFTP) and sniffed the air (air.pcap). The marker is in four pieces, split across both networks and several encryption keys. "The instructions for joining them," says Holmes, "are in the decrypted traffic itself, on both networks."

CorpNet-Guest.22000 is the guest handshake, already extracted for cracking.

Flag : sherlockd{...}gdg.

## Files

- [air.pcap](air.pcap) (551,757 bytes)
- [CorpNet-Guest.22000](CorpNet-Guest.22000) (361 bytes)
- [wired.pcap](wired.pcap) (1,152,468 bytes)
