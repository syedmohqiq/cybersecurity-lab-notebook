# Command reference — LAB-002

Commands were demonstrated in Kali Linux. Offline reads use the existing lab002.pcap. Run from ~/labs/lab002 unless otherwise specified. sudo was used in the screenshots; offline reads only require file read permission.

## Environment and capture

```bash
tcpdump --version
sudo tcpdump -D
ip -br a
mkdir -p ~/labs/lab002
cd ~/labs/lab002
pwd
sudo tcpdump -i eth0 -c 20 -nn
sudo tcpdump -i eth0 -nn -w lab002.pcap
ls -lh lab002.pcap
file lab002.pcap
```

Traffic generation in a second terminal: `ping -c 5 8.8.8.8`, `nslookup example.com 8.8.8.8`, `curl -I https://example.com`. A separate live capture used ten pings.

## Offline reads and verbosity

```bash
sudo tcpdump -r lab002.pcap
sudo tcpdump -nn -r lab002.pcap
sudo tcpdump -nn -r lab002.pcap -c 10
sudo tcpdump -nn -r lab002.pcap -c 1
sudo tcpdump -nn -v -r lab002.pcap -c 1
sudo tcpdump -nn -vv -r lab002.pcap -c 1
sudo tcpdump -nn -vvv -r lab002.pcap -c 1
```

## BPF filters

Prefix each expression with `sudo tcpdump -nn -r lab002.pcap`.

| Expression | Purpose | Matches |
| --- | --- | ---: |
| host 8.8.8.8 | Either endpoint | 18 |
| port 53 | Either port | 8 |
| icmp | ICMP only | 10 |
| src host 8.8.8.8 | Source endpoint | 9 |
| dst host 8.8.8.8 | Destination endpoint | 9 |
| 'host 8.8.8.8 and icmp' | Intersection | 10 |
| 'icmp or port 53' | Union | 18 |
| 'host 8.8.8.8 and not icmp' | Exclusion | 8 |
| 'tcp[13] == 2' | Exact flag byte SYN | 1 |
| 'tcp[13] & 2 != 0' | SYN bit present | 2 |
| 'tcp[13] == 18' | Exact SYN-ACK flag byte | 1 |
| 'tcp[13] & 1 != 0' | FIN bit present | 2 |
| 'tcp[tcpflags] & tcp-syn != 0' | Named SYN mask | 2 |

## Packet display

```bash
sudo tcpdump -nn -r lab002.pcap -c 5
sudo tcpdump -nn -q -r lab002.pcap -c 5
sudo tcpdump -nn -r lab002.pcap -c 3 tcp
sudo tcpdump -nn -q -r lab002.pcap -c 3 tcp
sudo tcpdump -nn -e -r lab002.pcap -c 4
sudo tcpdump -nn -e -r lab002.pcap arp
sudo tcpdump -nn -e -v -r lab002.pcap -c 1
sudo tcpdump -nn -A -r lab002.pcap -c 1 'udp port 53'
sudo tcpdump -nn -x -r lab002.pcap -c 1 'udp port 53'
sudo tcpdump -nn -xx -r lab002.pcap -c 1 'udp port 53'
sudo tcpdump -nn -X -r lab002.pcap -c 1 'udp port 53'
sudo tcpdump -nn -XX -r lab002.pcap -c 1 'udp port 53'
sudo tcpdump -nn -X -r lab002.pcap -c 1 'tcp port 443 and tcp[13] & 8 != 0'
```

| Option | Effect |
| --- | --- |
| -i / -D | Select / list capture interfaces |
| -c | Limit matching packets processed |
| -nn | Numeric addresses and ports |
| -w / -r | Write / read capture file |
| -v / -vv / -vvv | Increasing protocol verbosity |
| -q | Brief protocol output |
| -e | Link-level header details |
| -A | ASCII, excluding link-level header |
| -x / -xx | Hex without / with link-level header |
| -X / -XX | Hex and ASCII without / with link-level header |

## Integrity verification

```bash
sha256sum lab002.pcap
sha256sum lab002.pcap > lab002.sha256
cat lab002.sha256
sha256sum -c lab002.sha256
```

Result observed: lab002.pcap: OK.

Reference: [tcpdump manual](https://www.tcpdump.org/manpages/tcpdump.1.html) and [pcap-filter manual](https://www.tcpdump.org/manpages/pcap-filter.7.html).
