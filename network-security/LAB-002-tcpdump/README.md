# LAB-002 — Network Traffic Capture, Filtering and Packet Analysis Using tcpdump

**Author:** Syed Mohqiq Hussain  
**Date:** 10 December 2026  
**Domain:** Network security · SOC fundamentals · Network forensics  
**Training reference:** TryHackMe — Tcpdump: The Basics  
**Environment:** Personal Kali Linux VM in Oracle VirtualBox

## Executive summary

Recreated tcpdump training concepts in a personal VM using guided practical exercises and controlled ping, DNS and HTTPS traffic. Captured live traffic, saved a 58-packet PCAP, investigated protocol and directional filters, decoded TCP flag masks and Ethernet/IPv4/UDP/DNS bytes, and examined visible TLS handshake metadata. Established a SHA-256 checksum baseline and successfully verified it locally. No malicious activity was confirmed from the available evidence.

## Objectives

1. Verify tcpdump, libpcap and the network interface.
2. Capture live traffic, limit packet counts, save and read PCAP files.
3. Compare name resolution, verbosity and brief output.
4. Apply host, port, protocol, directional and Boolean filters.
5. Inspect TCP header bytes with equality and bitwise masks.
6. Examine link-level headers, ARP and raw ASCII/hex packet representations.
7. Identify visible DNS and TLS handshake metadata.
8. Establish and check an evidence integrity baseline.

## Environment and scope

| Component | Observed value |
| --- | --- |
| OS | Kali Linux |
| tcpdump | 4.99.6 |
| libpcap | 1.10.6 |
| OpenSSL | 3.6.3 |
| Interface | eth0 (UP, Running, Connected) |
| VM IPv4 | 10.0.2.3/24 |
| Link type | EN10MB (Ethernet) |
| Snapshot length | 262,144 bytes |
| Workspace | ~/labs/lab002 |
| External services | 8.8.8.8 and example.com (ordinary connectivity and web requests) |

Scope is the user's own VM and its traffic. No external hosts were scanned or exploited. Analysis is based on the 18 supplied screenshots, not independent examination of the raw PCAP. The raw capture remains private. The exercises were performed by the author with guided evidence collection and documentation assistance.

## Methodology and evidence

See the [evidence index](evidence/README.md) for the 18 screenshot filenames. All 18 screenshots are embedded alongside the analysis below.

### 1. Environment verification

Ran `tcpdump --version`, `sudo tcpdump -D`, `ip -br a` and created the dedicated lab directory. The output listed eight capture interfaces and confirmed eth0 was available.

![Figure 1: SS1 — Tool versions, interfaces and lab workspace](evidence/01-environment-verification.png)

*Figure 1 — SS1 — Tool versions, interfaces and lab workspace.*

### 2. Basic live capture

Ran `sudo tcpdump -i eth0 -c 20 -nn` while generating ten pings to 8.8.8.8. The live capture stopped at 20 packets: nine ICMP requests, nine replies and two ARP packets. The ping process independently reported ten successful replies, zero loss and average RTT 47.773 ms. The packet limit, not demonstrated packet loss, explains the missing tenth pair from the capture. Zero kernel drops were reported.

![Figure 2: SS2 — Live capture and ping results](evidence/02-basic-packet-capture.png)

*Figure 2 — SS2 — Live capture and ping results.*

### 3. Saving captured packets

Used `sudo tcpdump -i eth0 -nn -w lab002.pcap` while generating five pings, a DNS lookup of example.com via 8.8.8.8, and an HTTPS HEAD request using curl. Stopped the capture with Ctrl+C. tcpdump reported 58 captured packets and zero kernel drops; the ping reported 5/5 replies and 26.438 ms average RTT. curl returned HTTP/2 200.

The file command identified a little-endian PCAP version 2.4 with microsecond timestamps and Ethernet link type. ls -lh reported approximately 13 KB.

![Figure 3: SS3 — Saving the capture and checking the file type](evidence/03-saving-pcap-file.png)

*Figure 3 — SS3 — Saving the capture and checking the file type.*

### 4. Offline analysis and numeric output

Compared `tcpdump -r lab002.pcap` with `tcpdump -nn -r lab002.pcap`. Name resolution displayed dns.google, domain and https; numeric output displayed 8.8.8.8, port 53 and port 443 instead. Limiting the offline read to ten packets displayed the first five ICMP request/reply pairs.

![Figure 4: SS4A — Offline decoding with name resolution](evidence/04a-reading-pcap.png)

*Figure 4 — SS4A — Offline decoding with name resolution.*

![Figure 5: SS4B — Numeric endpoints and TCP handshake](evidence/04b-numeric-output.png)

*Figure 5 — SS4B — Numeric endpoints and TCP handshake.*

![Figure 6: SS4C — First ten packets](evidence/04c-limited-packet-output.png)

*Figure 6 — SS4C — First ten packets.*

The numeric output also reveals the TCP three-way handshake between 10.0.2.3:56240 and 104.20.23.154:443.

| Capture timestamp | Direction | Flags |
| --- | --- | --- |
| 01:15:57.503530 | Client → server | SYN |
| 01:15:57.663861 | Server → client | SYN, ACK |
| 01:15:57.664070 | Client → server | ACK |

### 5. Verbosity comparison

Compared default, -v, -vv and -vvv on the same first ICMP request. The verbose output added ToS 0x0, TTL 64, IPv4 ID 39159, fragment offset 0, DF flag and protocol ICMP (1). Higher verbosity levels did not visibly add detail for this packet. SS10 further confirms the IPv4 length was 84 bytes and ICMP message length 64 bytes.

![Figure 7: SS5 — Comparing four verbosity levels](evidence/05-packet-verbosity.png)

*Figure 7 — SS5 — Comparing four verbosity levels.*

### 6. Host, port, protocol and directional filtering

| Filter | Observed matching packets |
| --- | ---: |
| host 8.8.8.8 | 18 |
| port 53 | 8 |
| icmp | 10 |
| src host 8.8.8.8 | 9 |
| dst host 8.8.8.8 | 9 |

Four DNS queries and four replies were visible for example.com, including A and AAAA records. Two returned IPv4 addresses were 172.66.147.243 and 104.20.23.154. The directional filters show five ICMP requests and four DNS queries outbound and the corresponding responses inbound. The counts were determined from the displayed output, and filters overlap.

![Figure 8: SS6A — Host, port and protocol filters](evidence/06a-host-port-protocol-filtering.png)

*Figure 8 — SS6A — Host, port and protocol filters.*

![Figure 9: SS6B — Source and destination filters](evidence/06b-directional-host-filtering.png)

*Figure 9 — SS6B — Source and destination filters.*

### 7. Boolean expressions

| Filter | Matches |
| --- | ---: |
| host 8.8.8.8 and icmp | 10 |
| icmp or port 53 | 18 |
| host 8.8.8.8 and not icmp | 8 |

The results match the expected intersection, union and exclusion for this capture. Quoting the complete expression prevents the shell from interpreting its syntax.

![Figure 10: SS7 — Boolean filter results](evidence/07-logical-operators.png)

*Figure 10 — SS7 — Boolean filter results.*

### 8. Advanced TCP header byte filtering

Byte offset 13 in the TCP header contains the eight conventional flag bits. Equality tests select exact values of this byte; masking tests for individual bits regardless of other flags.

| Expression | Matches | Flags |
| --- | ---: | --- |
| tcp[13] == 2 | 1 | SYN |
| tcp[13] & 2 != 0 | 2 | SYN, SYN-ACK |
| tcp[13] == 18 | 1 | SYN-ACK |
| tcp[13] & 1 != 0 | 2 | FIN-ACK |
| tcp[tcpflags] & tcp-syn != 0 | 2 | SYN, SYN-ACK |

For SYN-ACK, decimal 18 (binary 00010010) AND decimal 2 (00000010) returns 2. Both connection endpoints later sent FIN-ACK at 01:15:58.514323 and 01:15:58.673024. The offline capture also shows intervening traffic and acknowledgements. The byte-index expressions are demonstrated on IPv4 TCP packets and should not be assumed to handle every IPv6 or encapsulated case.

![Figure 11: SS8 — TCP header byte and flag masks](evidence/08-advanced-binary-filtering.png)

*Figure 11 — SS8 — TCP header byte and flag masks.*

### 9. Quick packet summaries

Compared standard output with -q. ICMP summaries were visually unchanged. For the first three TCP packets, quick mode retained timestamps and numeric endpoints but omitted flags, sequence and acknowledgement numbers, window sizes and TCP options. The displayed tcp 0 denotes zero payload bytes, not a zero-length frame.

![Figure 12: SS9 — Standard versus quick output](evidence/09-brief-packet-information.png)

*Figure 12 — SS9 — Standard versus quick output.*

### 10. Link-level headers and ARP

Used -e and -e -v to inspect Ethernet and IPv4 information. The VM MAC was 08:00:27:c3:fb:76 and the observed virtual peer MAC was 52:54:00:12:35:00. The ARP request asked for 10.0.2.1; its reply associated that address with the virtual peer MAC. The request used a unicast destination MAC. No obvious spoofing indicators are established by this exchange.

The captured ICMP Ethernet frame was 98 bytes: Ethernet header 14 + IPv4 header 20 + ICMP header 8 + ICMP payload 56. EtherTypes 0x0800 and 0x0806 correspond to IPv4 and ARP respectively. This captured length excludes the Ethernet FCS.

![Figure 13: SS10 — Ethernet headers and ARP](evidence/10-link-level-header-analysis.png)

*Figure 13 — SS10 — Ethernet headers and ARP.*

### 11. ASCII and hexadecimal analysis

Compared -A, -x and -xx against the first UDP port 53 packet. The decoded DNS query is for example.com (type A). The packet bytes identify IP total length 57, UDP length 37, DNS length 29, source port 38982, destination port 53 and transaction ID 43357 (0xa95d). The Ethernet-inclusive dump is 71 bytes.

| Bytes | Meaning |
| --- | --- |
| 45 | IPv4, IHL 5 (20-byte header) |
| 0039 | IPv4 total length 57 |
| 40 / 11 | TTL 64 / UDP protocol 17 |
| 0a00 0203 / 0808 0808 | Source / destination IPv4 |
| 9846 / 0035 | UDP ports 38982 / 53 |
| 0025 | UDP length 37 |
| a95d | DNS transaction ID 43357 |
| 07 65 78 61 6d 70 6c 65 03 63 6f 6d 00 | Length-prefixed DNS name example.com |

![Figure 14: SS11 — ASCII and hex representations](evidence/11-ascii-hexadecimal-analysis.png)

*Figure 14 — SS11 — ASCII and hex representations.*

### 12. Combined hexadecimal and ASCII inspection

Used -X and -XX against the same DNS query; -XX includes the additional Ethernet header. Then selected the first TCP port 443 packet with PSH set using `tcp port 443 and tcp[13] & 8 != 0`. The output shows a client-to-server PSH/ACK with 1,695 bytes of TCP payload. Visible bytes are consistent with a TLS Client Hello, including the server name example.com and offered ALPN protocols h2 and http/1.1. The actual negotiated TLS version is not verified, and visible handshake metadata is not decrypted HTTP content. Technologies such as ECH can reduce visibility of Client Hello metadata.

![Figure 15: SS12A — Combined DNS hex and ASCII](evidence/12a-combined-dns-analysis.png)

*Figure 15 — SS12A — Combined DNS hex and ASCII.*

![Figure 16: SS12B — TLS Client Hello metadata](evidence/12b-tls-handshake-inspection.png)

*Figure 16 — SS12B — TLS Client Hello metadata.*

![Figure 17: SS12C — Remaining TCP data dump](evidence/12c-tls-hexadecimal-continuation.png)

*Figure 17 — SS12C — Remaining TCP data dump.*

### 13. Bonus — evidence integrity

Generated a SHA-256 digest, stored it in lab002.sha256, displayed the checksum and ran `sha256sum -c lab002.sha256`. The local terminal reported `lab002.pcap: OK`.

Recorded digest:

```text
36538de9f7ad7cc90d53ec96c784c602f0623de2253346ab9e57c0260a8b2709  lab002.pcap
```

This establishes an integrity baseline at the time of hashing and verification, not proof of earlier evidence integrity or a complete chain of custody. The PCAP was not provided for independent verification of this digest.

![Figure 18: SS13 — SHA-256 baseline and verification](evidence/13-sha256-evidence-integrity.png)

*Figure 18 — SS13 — SHA-256 baseline and verification.*

## Findings and lessons learned

See [findings and triage notes](findings.md) and the [command reference](command-reference.md). No confirmed malicious traffic or vulnerability is claimed. Network security observations require context and, when appropriate, corroboration with host and application logs.

## SOC relevance

This project demonstrates command-line packet analysis on Linux, targeted BPF filtering, TCP session investigation, packet-level validation of DNS and TLS metadata, and reproducible evidence handling. It complements [LAB-001 Wireshark](../LAB-001-wireshark/README.md) with a terminal-first workflow useful when GUI tools are unavailable.

## Limitations

The report is screenshot-based and the PCAP is private. The lab uses known test traffic; it is not a full incident investigation. Zero capture-reported kernel drops does not establish that there was no packet loss elsewhere. The screenshots include virtual adapter addresses, timestamps, public remote endpoints and test DNS/TLS metadata. No protected training answers or flags are included.
