# Findings and triage notes

## Disposition

Controlled educational capture; no confirmed malicious activity based on the available screenshots. The following observations are not indicators of compromise by themselves.

| Observation | Evidence | Interpretation |
| --- | --- | --- |
| Live capture 20 packets | SS2 | Nine ICMP pairs plus two ARP packets reached the capture limit. Ping independently returned 10/10; the unmatched pair is not demonstrated network loss. |
| Saved capture 58 packets, zero kernel drops | SS3 | Capture completed with no reported kernel drops; not proof of complete visibility. |
| ICMP 10; DNS 8 | SS4, SS6 | Five echo request/reply pairs; four DNS queries and responses. |
| TCP handshake and FIN-ACK | SS4B, SS8, SS9 | Successful TCP establishment and observed orderly termination flags in both directions. |
| ARP exchange | SS2, SS10 | Virtual peer's IP/MAC association was observed; no evidence of spoofing in the displayed exchange. |
| TCP bit masks | SS8 | Exact flags and bit-presence matching produce different results. |
| DNS bytes | SS11, SS12A | Independently interpretable length-prefixed domain and header values in the screenshot. |
| TLS metadata | SS12B/C | Bytes consistent with Client Hello SNI and ALPN; no claim about negotiated TLS version or decrypted application content. |
| SHA-256 check | SS13 | File matched the stored local digest at verification time. No independent PCAP validation or chain of custody established. |

## Recommended next investigations

- Capture known benign traffic and compare tcpdump filters against Wireshark display filters.
- Correlate TCP events with host or application logs.
- In a controlled authorized environment, investigate anomalous traffic against a benign baseline.
- Preserve original captures, record collection details, and store reference hashes separately for future integrity checks.

The raw capture is intentionally not published. No MITRE ATT&CK mapping is assigned because adversary activity was not established.
