# LAB-001 — Network Traffic Analysis with Wireshark

**Author:** Syed Mohqiq Hussain  
**Date:** 9 December 2026  
**Focus:** Network security · Packet analysis · SOC fundamentals  
**Environment:** Personal Kali Linux virtual machine (Oracle VirtualBox)  
**Training reference:** TryHackMe — Wireshark: The Basics

## Executive summary

Applied foundational Wireshark skills to a capture on a personal Kali Linux VM following guided training. The capture contained 49,452 packets, with zero drops reported by the capture interface. Analysis covered packet dissection, navigation, Expert Information, stream isolation and protocol, host and port filtering. Six TCP reset packets were correlated with Expert Information and grouped into two conversations. No malicious activity was confirmed from the available screenshots; several anomalies remain unverified.

## Objectives

- Identify the main Wireshark interface panes and inspect Ethernet, IPv4 and TCP fields.
- Use Expert Information to identify events for further investigation.
- Locate TCP resets using packet search and display filters.
- Reconstruct an individual TCP conversation and recognize encrypted-traffic visibility limitations.
- Apply protocol, IP and port filters and quantify matching packets.
- Distinguish observations, plausible explanations and confirmed security findings.

## Environment and scope

| Item | Value |
| --- | --- |
| Host under analysis | Kali Linux VM, `10.0.2.3` |
| Hypervisor | Oracle VirtualBox (user-reported environment) |
| Interface | `eth0` |
| Capture size | 49,452 packets |
| Capture-reported drops | 0 |
| Data source | Screenshots of the user's own VM capture; external internet traffic is present |
| Raw capture | Not supplied for this report |

Scope is passive observation of traffic captured on the user's VM. No external server was actively tested. The exercise is a home-lab application of training concepts, with guided evidence collection and documentation assistance. The network mode and traffic-generating applications were not independently verified.

## Methodology and evidence

The ten screenshots have been collected and reviewed for this report. They are embedded alongside the analysis below; see the [evidence index](evidence/README.md) for filenames and captions.

### 1. Interface overview

Reviewed the Packet List, Packet Details and Packet Bytes panes, the display filter bar and the capture status counters. Frame 17 shows TCP source port 443 and destination port 42952.

![Figure 1: Unfiltered capture and packet inspection interface (SS1)](evidence/01-interface-overview.png)

*Figure 1 — Unfiltered capture and packet inspection interface (SS1).*

### 2. Packet dissection

Examined frame 17: 1,494 bytes captured, Ethernet II encapsulation, IPv4 total length 1,480 bytes, 20-byte IP header, TTL 64 and a TCP ACK carrying 1,440 bytes of data. Source: `172.64.150.5`; destination: `10.0.2.3`. These fields demonstrate the distinction between link, network and transport-layer information.

![Figure 2: Expanded frame, Ethernet and IPv4 details (SS2)](evidence/02-packet-dissection.png)

*Figure 2 — Expanded frame, Ethernet and IPv4 details (SS2).*

### 3. Expert Information triage

Reviewed Wireshark's diagnostic events, including 282 warning occurrences (273 TLS unknown-record warnings, six TCP resets and three missing DNS responses). The interface also reported retransmission-related notes and 32,924 occurrences of packets exceeding MSS. These are diagnostic signals rather than confirmed threats.

![Figure 3: Expert Information grouped by event summary (SS3)](evidence/03-expert-information.png)

*Figure 3 — Expert Information grouped by event summary (SS3).*

### 4. Packet navigation and TCP reset investigation

Used Find Packet with `tcp.flags.reset == 1` to locate frame 43643. Nearby packets show the following termination sequence between `10.0.2.3:38800` and `151.101.1.91:443`:

| Frame | Direction | Flags |
| --- | --- | --- |
| 43642 | Remote → Kali | FIN, ACK |
| 43643 | Kali → remote | RST |
| 43644 | Kali → remote | RST |
| 43645 | Remote → Kali | RST, ACK |

The sequence establishes that reset packets occurred during connection termination. It does not establish the underlying cause or malicious intent.

![Figure 4: Display-filter-based packet search and selected reset frame (SS4)](evidence/04-packet-navigation.png)

*Figure 4 — Display-filter-based packet search and selected reset frame (SS4).*

### 5. TCP stream reconstruction

Used Follow TCP Stream to isolate stream 12. The display filter `tcp.stream eq 12` matched nine packets. Wireshark displayed 87 bytes of reassembled conversation data in ASCII; the content was largely unreadable binary data, consistent with the TLS application data visible in the conversation. The exact negotiated encryption protocol was not verified.

![Figure 5: Reconstructed conversation and stream-specific display filter (SS5)](evidence/05-tcp-stream-analysis.png)

*Figure 5 — Reconstructed conversation and stream-specific display filter (SS5).*

### 6. Protocol and event filtering

**DNS:** The `dns` filter matched 23 packets. Queries and responses involve `8.8.8.8`, UDP port 53, and A and AAAA records. DNS activity is useful for investigating name resolution and unexpected domain communication; it is not evidence of compromise by itself.

![Figure 6: DNS queries and responses (SS6A)](evidence/06a-dns-filtering.png)

*Figure 6 — DNS queries and responses (SS6A).*

**TLS:** The `tls` filter matched 4,322 packets. Frame 38075 shows 9,898 bytes of reassembled TCP data and an SSLv2 record label. This is a dissector observation, not confirmation of negotiated SSLv2 or a vulnerability. A complete handshake would be required to validate protocol negotiation.

![Figure 7: TLS dissector filter and reassembly information (SS6B)](evidence/06b-tls-filtering.png)

*Figure 7 — TLS dissector filter and reassembly information (SS6B).*

**TCP resets:** Filtering `tcp.flags.reset == 1` returned six packets, matching the Expert Information warning count. Four resets were outbound and two inbound, across two endpoint/port pairs (`151.101.193.91:443` and `151.101.1.91:443`). All six list zero TCP payload bytes.

![Figure 8: All six reset packets and expanded TCP flags (SS6C)](evidence/06c-tcp-reset-filtering.png)

*Figure 8 — All six reset packets and expanded TCP flags (SS6C).*

### 7. Host and port filtering

The filter `ip.addr == 10.0.2.3` matched all 49,452 packets, establishing that the captured packets matched the VM's IPv4 address. This does not imply visibility into all traffic on the physical network.

![Figure 9: Host-specific filtering (SS7A)](evidence/07a-ip-address-filtering.png)

*Figure 9 — Host-specific filtering (SS7A).*

Combining the host expression with `tcp.port == 443` returned 47,551 packets (96.2% of the capture). The selected frame, 8312, is an inbound RST/ACK with zero TCP payload. Port 443 is commonly used for HTTPS, but the port is not proof of the application protocol.

![Figure 10: Combined IP/port filtering with TCP header details (SS7B)](evidence/07b-ip-port-filtering.png)

*Figure 10 — Combined IP/port filtering with TCP header details (SS7B).*

## Results

| Display filter | Matching packets | Share of capture |
| --- | ---: | ---: |
| `ip.addr == 10.0.2.3` | 49,452 | 100.00% |
| `ip.addr == 10.0.2.3 && tcp.port == 443` | 47,551 | 96.16% |
| `tls` | 4,322 | 8.74% |
| `dns` | 23 | 0.05% |
| `tcp.flags.reset == 1` | 6 | 0.01% |
| `tcp.stream eq 12` | 9 | 0.02% |

Filters overlap and are not a mutually exclusive protocol breakdown. Zero capture-reported drops does not rule out network packet loss or traffic outside the capture window.

## Findings and follow-up

See [Findings and triage notes](findings.md) for observations, possible explanations and suggested validation steps. See [Display filter reference](display-filters.md) for the expressions demonstrated.

## SOC relevance and lessons learned

This exercise develops basic network alert triage: narrow a large capture, correlate a diagnostic event with packets, inspect conversation metadata and document the limits of the evidence. It illustrates why TCP resets, retransmissions and protocol labels should be interpreted in context rather than treated as indicators of compromise without corroboration.

The next step would be to capture a controlled transaction from its first packet, validate the TCP and TLS handshakes and compare network observations with host or application logs. Object extraction was not demonstrated and is not claimed. No MITRE ATT&CK technique is assigned because no adversary behavior was established.

## Evidence limitations and publication note

This write-up is based on ten screenshots, not independent analysis of the raw PCAP. The screenshots contain private VM addressing, remote public IP addresses, virtual adapter identifiers, timestamps and DNS service names. No obvious plaintext credentials were identified in the visible screenshots. The screenshots are published as supplied by the author; they contain visible DNS and remote endpoint metadata. No protected training flags or answers are included.
