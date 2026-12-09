# Findings and triage notes

## Disposition

No confirmed security incident based on the screenshot evidence. The following are observations requiring context, not validated vulnerabilities or indicators of compromise.

| Observation | Count | Possible explanation (unverified) | Suggested validation |
| --- | ---: | --- | --- |
| TLS ignored unknown record | 273 | Capture begins mid-session, reassembly or protocol dissection issue | Capture a complete controlled handshake; inspect stream boundaries |
| TCP connection reset | 6 | Socket or application closure, network issue | Review both conversations and correlate with application logs |
| DNS response missing | 3 | Incomplete capture, timeout or missing response | Match queries and replies by transaction ID and endpoints; repeat controlled queries |
| Suspected fast retransmission | 1 | Possible loss or capture-order artifact | Inspect sequence numbers and ACK timing |
| Suspected retransmission | 2 | Possible packet loss or timing artifact | Compare original segments and acknowledgements |
| Duplicate ACK | 5 | Possible loss or reordering | Examine sequence and ACK progression |
| Partial ACK | 2 | TCP acknowledgement behavior | Inspect adjacent segments and stream state |
| Packet length exceeds MSS | 32,924 | Possible TCP segmentation offload or incomplete capture context | Verify offload configuration and handshake MSS in a controlled capture |

The three warning categories sum to 282 occurrences; these are not necessarily unique incidents. Source: SS3 in the [evidence index](evidence/README.md).

## TCP reset correlation

All six displayed RST frames: 8310, 8311, 8312, 43643, 43644 and 43645. Two conversations each contain two outbound resets and one inbound RST/ACK. Frame 8312 indicates an incomplete conversation in Wireshark. A screenshot cannot establish why the sockets were reset.

## TLS classification caveat

The SSLv2 label on some packets is not sufficient to establish actual use of SSLv2. No obsolete-protocol vulnerability is reported without corroborating handshake evidence. Similarly, the amount of matching `tls` traffic is not a measure of all encrypted traffic: TCP segments without TLS dissection may still carry encrypted conversation data.

## Recommended next lab

Capture a controlled DNS request and TLS connection from the beginning, compare packet-level observations with application logs and investigate a single known connection from establishment to termination. Perform these tests only within authorized environments.
