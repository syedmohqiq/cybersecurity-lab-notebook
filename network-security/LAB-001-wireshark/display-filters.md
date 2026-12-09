# Wireshark display filter reference

These filters were demonstrated in LAB-001. Display filters select packets already captured; they do not change the underlying capture file.

| Expression | Purpose | Matches | Evidence ID |
| --- | --- | ---: | --- |
| `dns` | DNS dissector matches | 23 | SS6A |
| `tls` | TLS dissector matches; does not establish negotiated TLS version | 4,322 | SS6B |
| `tcp.flags.reset == 1` | TCP segments with the RST bit set | 6 | SS6C |
| `tcp.stream eq 12` | Isolate conversation indexed 12 by Wireshark | 9 | SS5 |
| `ip.addr == 10.0.2.3` | Either IPv4 endpoint matches Kali VM | 49,452 | SS7A |
| `ip.addr == 10.0.2.3 && tcp.port == 443` | Host match AND either TCP port equals 443 | 47,551 | SS7B |

The TCP reset expression was also used in Find Packet to navigate to frame 43643 (SS4). Unlike applying a display filter, finding a packet selects a matching frame without necessarily hiding other packets.

See the [evidence index](evidence/README.md).
