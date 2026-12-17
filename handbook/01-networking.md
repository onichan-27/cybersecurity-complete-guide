# Chapter 1: Networking

[Handbook index](README.md) · Next: [Linux](02-linux.md)

Networking is the most heavily tested subject in entry-level security interviews. Interviewers rarely want definitions. They want to see whether you can follow a packet, and say what breaks at each step.

**Contents:** [1 Layers](#1-layers-and-encapsulation) · [2 Local delivery](#2-local-delivery-ethernet-and-arp) · [3 IP](#3-ip-the-header-and-routing) · [4 Subnetting](#4-subnetting-and-network-design) · [5 TCP](#5-tcp-in-depth) · [6 UDP and ICMP](#6-udp-and-icmp) · [7 DNS](#7-dns-in-depth) · [8 DHCP and NAT](#8-dhcp-and-nat) · [9 HTTP](#9-http) · [10 TLS](#10-tls-13) · [11 The big question](#11-the-big-question-what-happens-when-you-open-a-website) · [12 Network security](#12-network-security-architecture) · [13 Troubleshooting](#13-troubleshooting-method) · [Interview questions](#interview-questions) · [Revision sheet](#revision-sheet)

---

## 1. Layers and encapsulation

Networking is hard because it solves several problems at once: moving bits over a wire, finding a machine on the other side of the world, coping with loss, and agreeing what the bytes mean. Layers give each problem to a separate protocol that knows nothing about the others. That is why you can move from cable to Wi-Fi and your browser does not notice.

Each layer takes what it receives from above, treats it as opaque **payload**, and adds its own header. This is **encapsulation**:

```
Application                          [ HTTP request ]
Transport                [ TCP header | HTTP request ]             = segment
Network      [ IP header | TCP header | HTTP request ]             = packet
Link  [ Eth  | IP header | TCP header | HTTP request | checksum ]  = frame
```

The receiver unwraps in reverse. Each header carries a field saying **what is inside**, which is how the receiver knows who gets the payload next:

| Header | Field | Example values |
|---|---|---|
| Ethernet | EtherType | `0x0800` IPv4, `0x0806` ARP, `0x86DD` IPv6 |
| IPv4 | Protocol | 1 ICMP, 6 TCP, 17 UDP |
| TCP / UDP | Destination port | 443, 22, 53 |

**Which device reads which layer:**

| Device | Reads | Decides using |
|---|---|---|
| Switch | Layer 2 | MAC address table |
| Router | Layer 3 | Routing table |
| Stateful firewall | Layers 3–4 | Addresses, ports, connection state |
| Next-generation firewall, WAF, proxy | Layer 7 | Application content |

**OSI vs TCP/IP.** OSI has seven layers and is used as a *language* ("a layer 7 attack"). TCP/IP has four and describes what is really deployed. Do not waste effort arguing where TLS sits. It runs on top of TCP and below HTTP, and does not map neatly to OSI. Saying that is a better answer than insisting on layer 6.

---

## 2. Local delivery: Ethernet and ARP

```mermaid
sequenceDiagram
    participant A as You (.2)
    participant L as Everyone on the LAN
    participant B as Target (.5)
    A->>L: Broadcast: who has .5?
    L->>B: Every machine hears it
    B-->>A: .5 is at my MAC address
    Note over A: Saves the answer in the ARP cache
    A->>B: Frame sent to that MAC
```

IP addresses say *where in the world*. But on a local network, frames are delivered by **MAC address**. Something must translate, and that is ARP.

**Sending from 192.168.64.2 to 192.168.64.5 (same network):**

1. The sender compares its own network with the destination, using its subnet mask. Same network, so deliver directly.
2. It checks its ARP cache for 192.168.64.5. Empty.
3. It broadcasts to `ff:ff:ff:ff:ff:ff`: "Who has 192.168.64.5? Tell 192.168.64.2."
4. Every machine receives it. Only .5 replies, directly to the sender: "192.168.64.5 is at aa:bb:cc:..."
5. The sender caches the answer and sends the frame.

**Sending to 8.8.8.8 (different network):** the same steps, except the sender asks ARP for its **default gateway's** MAC. The frame is addressed to the router's MAC, while the packet inside is still addressed to 8.8.8.8.

```mermaid
flowchart TD
    PC["Your PC"] -->|"dst IP 8.8.8.8<br/>dst MAC: your router"| R1["Your router"]
    R1 -->|"dst IP 8.8.8.8<br/>dst MAC: next router"| R2["Next router"]
    R2 -->|"dst IP 8.8.8.8<br/>dst MAC: server"| S["8.8.8.8"]
```

> **The rule to remember:** IP addresses identify the two ends and normally stay the same along the path. MAC addresses identify the two ends of *this hop* and change at every router. (NAT is the exception that changes IPs.)

**How a switch learns.** When a frame arrives on port 3 from MAC X, the switch records "X is on port 3". If it does not know a destination, it **floods** the frame out of all other ports in that VLAN.

### Attacks at layer 2

| Attack | Why it works | Detection | Prevention |
|---|---|---|---|
| **ARP spoofing** | ARP has no authentication, and machines accept answers they did not ask for | One MAC claiming several IPs, the gateway's MAC changing | Dynamic ARP Inspection, with DHCP snooping |
| **MAC flooding** | The switch's table is finite. When it is full, unknown traffic is flooded to everyone | Huge numbers of new MACs on one port | Port security |
| **Rogue DHCP** | Clients accept the first offer | Offers from an unexpected server | DHCP snooping |
| **VLAN hopping** | A port negotiates a trunk, or the native VLAN is misused | Trunk appearing on an access port | Fix ports as access, disable negotiation, unused native VLAN |

All four need the attacker to be **on the local network**. ARP does not cross routers. Candidates often forget that.

---

## 3. IP: the header and routing

Here is a real 20-byte IPv4 header in hexadecimal:

```
4500 003c 1c46 4000 4006 1d1e c0a8 4002 c0a8 4005
```

| Bytes | Field | Decoded |
|---|---|---|
| `4` | Version | IPv4 |
| `5` | Header length | 5 × 4 bytes = 20 bytes |
| `00` | Traffic class (DSCP/ECN) | Normal |
| `003c` | Total length | 60 bytes |
| `1c46` | Identification | Groups fragments of one packet |
| `4000` | Flags and fragment offset | Don't Fragment is set |
| `40` | TTL | 64 |
| `06` | Protocol | 6 = TCP |
| `1d1e` | Header checksum | Covers the header only |
| `c0a8 4002` | Source | 192.168.64.2 |
| `c0a8 4005` | Destination | 192.168.64.5 |

**TTL** falls by one at each router. At zero, the packet is dropped and the router returns an ICMP "time exceeded". This stops packets circling for ever, and it is the trick behind `traceroute`: send TTL 1, then 2, then 3, and each router along the path reveals itself.

TTL also leaks information. Linux and macOS usually start at 64, Windows at 128, and much network equipment at 255. A reply arriving with TTL 118 probably came from Windows, 10 hops away. It is a hint only, since the value can be changed.

**Fragmentation.** A link has a maximum packet size (**MTU**), normally 1500 bytes on Ethernet. Larger packets are split, or, with Don't Fragment set, dropped with an ICMP message that says what size would fit. If a firewall blocks *all* ICMP, that message is lost and large transfers hang while small ones work. This is the **path MTU black hole**, and a good reason not to "just block ICMP".

**IP is best effort.** It promises nothing about delivery, order or duplicates. Nor does it verify the source address, so it can be **spoofed**. Spoofing works for one-way floods. It is of little use for a normal TCP connection, because the replies go to the spoofed address and the attacker cannot finish the handshake. Networks should drop outgoing packets whose source is not theirs (ingress filtering, known as BCP 38).

### Routing decisions

```mermaid
flowchart TD
    A["Packet to send"] --> B{"Destination in<br/>my own network?"}
    B -->|Yes| C["ARP for the target's MAC<br/>deliver directly"]
    B -->|No| D["Look in the routing table"]
    D --> E["Choose the longest<br/>matching prefix"]
    E --> F["ARP for that router's MAC<br/>and send it there"]
```

A routing table is a list of "for this network, go that way":

```
default via 192.168.64.1 dev enp0s1
10.20.0.0/16 via 192.168.64.254 dev enp0s1
192.168.64.0/24 dev enp0s1 scope link
```

**Longest prefix match wins.** For 10.20.5.9, both `default` (/0) and `10.20.0.0/16` match. /16 is more specific, so it is used, whatever the order of the lines.

Between organisations, **BGP** announces which networks each can reach. Because it traditionally trusts announcements, a wrong one can pull traffic elsewhere (**BGP hijacking**). RPKI lets networks check whether an origin is authorised.

### IPv6 in one minute

- 128 bits, written as eight groups. One run of zero groups can become `::`.
- No broadcast. It uses multicast, and **Neighbour Discovery** replaces ARP.
- `fe80::/10` link-local, `fc00::/7` private, `2000::/3` global.
- Routers do not fragment. Only the sender does.
- **Security point:** most systems have IPv6 on by default. If your firewall rules only cover IPv4, you may have an unfiltered path.

---

## 4. Subnetting and network design

[Week 4 notes](../notes/week-04.md) teach the block-size method with exercises. This section covers what interviewers add on top.

**Memorise:** /24 = 256 addresses, and each step halves: /25 128, /26 64, /27 32, /28 16, /29 8, /30 4. Subtract 2 for usable hosts.

### Worked design question

*"You have 10.1.0.0/24. Give me subnets for 100 staff, 50 guests, 20 servers and one router link."*

**Method (VLSM): largest first**, each rounded up to a power of two *after* adding 2.

| Need | Required | Size | Subnet | Broadcast | Usable |
|---|---|---|---|---|---|
| Staff 100 | 102 | 128 | 10.1.0.0/25 | 10.1.0.127 | 126 |
| Guests 50 | 52 | 64 | 10.1.0.128/26 | 10.1.0.191 | 62 |
| Servers 20 | 22 | 32 | 10.1.0.192/27 | 10.1.0.223 | 30 |
| Link 2 | 4 | 4 | 10.1.0.224/30 | 10.1.0.227 | 2 |

10.1.0.228 to 10.1.0.255 stays free. Then score extra marks: *"In practice I'd leave room for growth. And I'd put guests in a VLAN with no route to the servers, because subnetting alone doesn't stop traffic. The firewall between them does."*

**Summarising.** 192.168.4.0/24 to 192.168.7.0/24 combine into **192.168.4.0/22**, since 4 to 7 share the first 22 bits. One route replaces four.

**Trap:** can 192.168.5.0/24 and 192.168.6.0/24 become a /23? No. A /23 must begin on an even third number, so 4–5 and 6–7 are pairs, but 5–6 is not.

**VLAN vs subnet.** A VLAN splits a switch at layer 2 into separate broadcast domains. A subnet is a layer 3 address range. Normally one subnet is used per VLAN, and traffic between them must pass a router or firewall, where you can control it.

---

## 5. TCP in depth

TCP turns an unreliable packet service into a reliable, ordered stream of bytes between two programs.

### Opening

```mermaid
sequenceDiagram
    participant C as Client :51240
    participant S as Server :443
    C->>S: SYN, seq=1000
    Note over S: SYN_RECEIVED
    S->>C: SYN-ACK, seq=7000, ack=1001
    Note over C: ESTABLISHED
    C->>S: ACK, seq=1001, ack=7001
    Note over S: ESTABLISHED
```

Each side picks an **initial sequence number** and the other acknowledges it. SYN uses up one number, which is why the ack is 1001.

**Why three messages and not two?** Both sides must prove that they can send *and* receive. After two messages, the server does not know whether its reply arrived. Three is the minimum, because the server's SYN and ACK travel together.

**Why random initial numbers?** If they were predictable, an attacker who cannot see the traffic could forge packets into someone else's connection.

A connection is identified by **four values**: source IP, source port, destination IP, destination port. That is how one server handles 10,000 clients on port 443 at once.

### Transferring

- **Acknowledgements** say "I have everything up to here, send byte N next".
- **Retransmission** happens after a timeout, or sooner after three duplicate acknowledgements.
- **Flow control:** the receiver advertises a **window**, the amount it can accept. It protects the *receiver*.
- **Congestion control:** the sender starts slowly, speeds up, and backs off on loss. It protects the *network*.

Keeping flow control and congestion control apart is a favourite follow-up.

### Closing

```mermaid
sequenceDiagram
    participant A as Closes first
    participant B as Other side
    A->>B: FIN
    B->>A: ACK
    Note over B: CLOSE_WAIT until the program closes its socket
    B->>A: FIN
    A->>B: ACK
    Note over A: TIME_WAIT, then closed
```

`FIN → ACK`, then `FIN → ACK` in the other direction, because each direction closes separately. `RST` ends it at once.

| State | Where | Meaning |
|---|---|---|
| `SYN_RECEIVED` | Server | Waiting for the final ACK. Thousands suggest a SYN flood |
| `TIME_WAIT` | The side that closed first | Waits so that late packets do not confuse a new connection. Normal |
| `CLOSE_WAIT` | The side that was told to close | The local program has not closed its socket. Many of these mean an **application bug** |

### Flags

SYN (open), ACK (acknowledge), FIN (finish), RST (abort), PSH (deliver now), URG (urgent, rarely used).

### SYN flood

The attacker sends many SYNs, often from spoofed addresses, and never replies. The server keeps memory for each half-open connection until none is left.

**SYN cookies** solve it neatly. The server stores nothing. It encodes the connection details and a secret into its own sequence number. If a valid ACK returns, it can rebuild the state from that number.

---

## 6. UDP and ICMP

**UDP** adds only ports, a length and a checksum: 8 bytes, against at least 20 for TCP. No handshake, ordering or retransmission.

Use it when a late answer is worthless (voice, video, games), when the exchange is one question and one answer (DNS), or when the application brings its own reliability (QUIC).

**Amplification attacks** follow from its design. With no handshake, the source address is never proven. The attacker sends a small request with the *victim's* address as source, and a server sends a much larger reply to the victim. Open DNS, NTP and memcached servers have been used this way. **Defence:** do not run open services, rate-limit responses, filter spoofed sources, and use upstream scrubbing.

**ICMP** carries errors and diagnostics. It has types and codes, not ports. "Which port does ping use?" is a trick question: **none**.

| Type | Meaning |
|---|---|
| 0 / 8 | Echo reply / request (ping) |
| 3 | Destination unreachable. Code 3 = port unreachable, code 4 = fragmentation needed |
| 11 | Time exceeded (used by traceroute) |

---

## 7. DNS in depth

### Who does what

| Role | Job |
|---|---|
| Stub resolver | The small client in your operating system. Just asks |
| Recursive resolver | Does the work and caches. Your company's, or a public one |
| Root, TLD, authoritative servers | Each knows the next step. The authoritative server has the real answer |

```mermaid
sequenceDiagram
    participant Y as You
    participant R as Recursive resolver
    participant O as Root server
    participant T as .com server
    participant A as Authoritative server
    Y->>R: example.com?
    R->>O: example.com?
    O-->>R: Ask the .com servers
    R->>T: example.com?
    T-->>R: Ask example.com's name servers
    R->>A: example.com?
    A-->>R: 104.20.23.154
    R-->>Y: 104.20.23.154 (cached until the TTL ends)
```

Your query is **recursive** ("give me the final answer"). The resolver's queries are **iterative** ("give me the best you have").

### A real answer

```
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 7883
;; flags: qr rd ra ad; QUERY: 1, ANSWER: 2
example.com.   300   IN   A   172.66.147.243
example.com.   300   IN   A   104.20.23.154
```

| Part | Meaning |
|---|---|
| `NOERROR` | The name exists. `NXDOMAIN` = it does not. `SERVFAIL` = the resolver failed, often because of DNSSEC |
| `id: 7883` | Matches the answer to the question |
| `qr rd ra` | This is a response; recursion was wanted; recursion is available |
| `ad` | The resolver says it verified DNSSEC |
| No `aa` | It is not from the authoritative server, so it is a resolver's answer |
| `300` | Cache for 5 minutes |
| Two A records | Simple load sharing |

### DNS security

| Problem | Mechanism | Defence |
|---|---|---|
| **Cache poisoning** | A forged answer reaches the resolver before the real one. It must match the query ID and source port | Random source ports, DNSSEC |
| **Hijacking** | Records are changed at the registrar, or a device's DNS settings are changed | MFA and registrar lock, monitoring |
| **Tunnelling** | Data is hidden in query names, because DNS is nearly always allowed out | Force DNS through your own resolver, look for long random names and high volume |
| **Subdomain takeover** | A CNAME points to a cloud service you have given up, and someone else claims it | Remove the DNS record before the service |
| **Zone transfer** | A server gives all its records to anyone | Allow only your own secondaries |

**DNSSEC vs DoH/DoT.** This is asked often. **DNSSEC signs** records: you know the answer is genuine, but everyone can still see it. **DoH/DoT encrypt** the trip to the resolver: others cannot see it, but you still trust the resolver to be honest. They solve different problems and can be used together.

---

## 8. DHCP and NAT

```mermaid
sequenceDiagram
    participant C as Client (no address yet)
    participant S as DHCP server
    C->>S: Discover (broadcast)
    S-->>C: Offer 192.168.1.50
    C->>S: Request 192.168.1.50 (broadcast)
    S-->>C: Acknowledge, with gateway and DNS
```

**DHCP (DORA):**

| Step | From | Says |
|---|---|---|
| Discover | Client, broadcast from 0.0.0.0 | "Is there a DHCP server?" |
| Offer | Server | "You could have 192.168.1.50" |
| Request | Client, broadcast | "I accept that one" (other servers see it and withdraw) |
| Acknowledge | Server | "It's yours for this long, with this gateway and DNS" |

Server port 67, client port 68, UDP. A client that gets no answer may give itself a `169.254.x.x` address. Seeing that address means **DHCP failed**.

**NAT.** The common home type is PAT, or NAT overload: many private addresses share one public address, told apart by port.

| Inside | Outside as seen by the server |
|---|---|
| 192.168.1.10:51240 | 203.0.113.7:40001 |
| 192.168.1.11:51240 | 203.0.113.7:40002 |

```mermaid
flowchart LR
    A["192.168.1.10:51240"] --> R["Router<br/>NAT table"]
    B["192.168.1.11:51240"] --> R
    R -->|"203.0.113.7:40001"| S["Web server"]
    R -->|"203.0.113.7:40002"| S
```

**Is NAT a security feature?** It blocks unrequested incoming connections as a *side effect*, because there is no matching entry. But it does not inspect anything, does nothing about traffic that users start, and is not a policy. The stateful firewall is the control.

**NAT complicates investigations.** "203.0.113.7 attacked us" may mean hundreds of people. You need the exact **time and source port** to match it to an internal machine.

---

## 9. HTTP

Basics are in [week 4](../notes/week-04.md) and [week 13](../notes/week-13.md). Placement-level additions:

| Version | Transport | Key change |
|---|---|---|
| HTTP/1.1 | TCP | Persistent connections, one response at a time |
| HTTP/2 | TCP | Many streams in one connection, compressed headers. One lost packet still delays all streams |
| HTTP/3 | QUIC over UDP | Streams are independent, encryption built in, faster start |

**Safe and idempotent:**

| Method | Safe (no change) | Idempotent (repeating has the same effect) |
|---|---|---|
| GET, HEAD | Yes | Yes |
| PUT, DELETE | No | Yes |
| POST | No | No |

That is why a browser warns before repeating a POST.

**A real response** (shortened):

```
HTTP/2 200
content-type: text/html; charset=utf-8
server: cloudflare
age: 8075
cf-cache-status: HIT
alt-svc: h3=":443"; ma=86400
```

You can read a lot here: a CDN answered instead of the origin server (`server`, `HIT`), the copy is about 2 hours 15 minutes old (`age`), and HTTP/3 is available (`alt-svc`). For a tester, it means that the address you see belongs to the CDN, and not to the company's own server.

**Forward proxy vs reverse proxy.** A forward proxy acts for *clients* (a company filtering its staff's browsing). A reverse proxy acts for *servers* (TLS, load balancing, a WAF in front of a site).

---

## 10. TLS 1.3

TLS gives **confidentiality, integrity and server authentication**. (The client can be authenticated too, with mutual TLS.)

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    C->>S: ClientHello: versions, ciphers, key share, server name (SNI)
    S->>C: ServerHello: chosen cipher, key share
    Note over C,S: Both now have the same secret. All that follows is encrypted
    S->>C: Certificate, proof of private key, Finished
    C->>S: Finished and the first request
```

Everything from the certificate onwards is already encrypted.

1. Both sides send a **key share** (Diffie–Hellman) and each works out the same secret. An observer who sees both shares cannot.
2. The server sends its **certificate chain**, and **signs the handshake so far** with its private key. This proves that it really holds the key and that nobody altered the messages.
3. `Finished` is a check over the whole handshake.

**Compared with TLS 1.2:** one round trip instead of two, forward secrecy always, the certificate is encrypted, and old options are gone (RSA key transport, CBC-mode suites, RC4, SHA-1 signatures).

### A real connection

```
Protocol: TLSv1.3
Cipher is TLS_AES_256_GCM_SHA384
Negotiated TLS1.3 group: X25519MLKEM768
Verify return code: 0 (ok)
```

`X25519MLKEM768` is a **hybrid post-quantum** key exchange. It combines a classic elliptic-curve method (X25519) with ML-KEM, designed to resist quantum computers. The reason is "**harvest now, decrypt later**": traffic recorded today could be decrypted in future. Mentioning this shows that you have looked at real connections recently.

The chain from the same connection:

```
0  CN=example.com                         issued by  Cloudflare TLS Issuing ECC CA 3
1  Cloudflare TLS Issuing ECC CA 3        issued by  SSL.com TLS Transit ECC CA R2
2  SSL.com TLS Transit ECC CA R2          issued by  SSL.com TLS ECC Root CA 2022
notBefore=Nov 24 2026   notAfter=Feb 22 2027
Subject Alternative Name: example.com, *.example.com
```

- The name is checked against **Subject Alternative Name**, not CN.
- `*.example.com` covers `www.example.com`, but not `a.b.example.com`, and not `example.com` itself. That is why both are listed.
- It is valid for about 90 days. Short lives limit the harm from a stolen key, and force automation.

**What stays visible:** IP addresses, timing, sizes, and usually the site name in SNI (Encrypted Client Hello hides it where supported).

**Where the time goes**, measured on one real request:

| Step | Finished at |
|---|---|
| DNS | 20 ms |
| TCP | 24 ms |
| TLS | 174 ms |
| First byte | 191 ms |

Most of the delay was TLS setup. That is why connection reuse matters so much.

---

## 11. The big question: what happens when you open a website?

```mermaid
flowchart TD
    A["1. Browser reads the URL"] --> B["2. DNS: name to IP address"]
    B --> C["3. ARP: find the gateway's MAC"]
    C --> D["4. Routers forward the packet<br/>NAT changes the source"]
    D --> E["5. TCP handshake on port 443"]
    E --> F["6. TLS: agree keys,<br/>check certificate"]
    F --> G["7. HTTP request"]
    G --> H["8. CDN, WAF, load balancer"]
    H --> I["9. Application and database"]
    I --> J["10. Response: browser builds the page"]
```

Nearly every interviewer asks it. Give the 60-second version first, then offer depth: *"I can go further into DNS, TCP, TLS or the security side. Which would you like?"*

**60-second version**

> "The browser parses the URL and checks its cache and whether the site is HTTPS-only. It needs an IP, so it checks local caches and the hosts file, then asks a recursive resolver, which walks from root to TLD to authoritative. My machine sees the address is on another network, so it uses ARP to find the gateway's MAC and sends the packet there. The router applies NAT, and routers forward it hop by hop. The browser opens a TCP connection to 443 with a three-way handshake, or QUIC for HTTP/3. Then TLS agrees keys and verifies the certificate. It sends an HTTP request. That may pass a CDN, a WAF and a load balancer before reaching the application, which may query a database. The response returns, the browser builds the page and fetches the remaining resources under its security rules."

**The security version**, which sets you apart:

| Step | What can go wrong | Control |
|---|---|---|
| URL | Look-alike domain | Password manager and passkeys refuse the wrong domain |
| DNS | Poisoning, hijacking | DNSSEC, registrar security |
| ARP | Spoofing on the local network | Dynamic ARP Inspection, and TLS makes it less useful |
| First HTTP request | Downgrade to HTTP | HSTS |
| TLS | Forged certificate | CA checks, Certificate Transparency |
| Server | Injection, broken access control | Secure code, WAF as an extra layer |
| Browser | XSS | Output encoding, CSP |

---

## 12. Network security architecture

**Firewall generations:**

| Type | Decides on | Cannot see |
|---|---|---|
| Stateless filter | Each packet alone | Whether it belongs to a connection |
| Stateful | Connections | What the application is doing |
| Next-generation | Application, user, content, often with built-in IPS | Encrypted content, unless it decrypts |
| WAF | HTTP requests to a web app | Anything that is not web |

**Rules are read from top to bottom, and the first match wins.** Ending: deny all, and log it.

```
1  allow  Internet        → 10.1.0.200   tcp/443
2  allow  10.1.0.200      → 10.1.0.210   tcp/5432
3  allow  10.1.0.250      → 10.1.0.0/24  tcp/22
4  deny   any             → any          any        log
```

```mermaid
flowchart TD
    I(("Internet")) -->|"443 only"| F1{{"Firewall"}}
    F1 --> W
    subgraph DMZ["DMZ"]
        W["Web server"]
    end
    W -->|"5432 only"| F2{{"Firewall"}}
    F2 --> D
    subgraph INT["Internal network"]
        D[("Database")]
        M["Admin machine"]
    end
    M -->|"22 only"| F2
    F2 -->|"22 only"| W
```

A reviewer asks of every rule: who owns it, why does it exist, can it be narrower, and has it been used recently?

**DMZ.** Systems that the internet must reach sit in their own zone. If one is taken over, the firewall still stands between it and the internal network. Connections should go from internal to DMZ, and from DMZ to internal only for exact needs.

**Segmentation** limits how far an intruder can move. **Micro-segmentation** applies it per workload. **Zero trust** goes further: being on the internal network earns no trust, and each request is checked for identity, device and context. It is a design approach, not a product.

**VPN types:**

| Type | Connects | Note |
|---|---|---|
| Site-to-site | Two networks | Usually IPsec |
| Remote access | One person to a network | IPsec, TLS or WireGuard |
| Split tunnel | Only company traffic uses the VPN | Faster, less visibility |

**IPsec in brief:** AH gives integrity without encryption. ESP gives encryption and integrity, and is what is used in practice. *Transport mode* protects the payload. *Tunnel mode* wraps the whole packet. IKE agrees the keys.

**IDS vs IPS:** an IDS receives a copy and alerts. An IPS is in the path and can block. The cost of a false positive decides which one to use. Detection is by **signature** (precise, misses new attacks) or **anomaly** (can catch new ones, more false alarms).

**Wi-Fi:** WEP and WPA are broken. WPA2 with a shared password lets someone who records a handshake guess the password offline. WPA3 uses SAE, which prevents that offline guessing. Companies should use WPA2/3-**Enterprise** (802.1X with RADIUS), so that each user has their own login.

---

## 13. Troubleshooting method

Interviewers love "a user says the website is down". They are testing **order**, not cleverness. Go from bottom to top:

| Check | Command | If it fails |
|---|---|---|
| Do I have an address? | `ip a` | Cable, Wi-Fi, DHCP (`169.254...`) |
| Can I reach the gateway? | `ping GATEWAY` | Local network |
| Can I reach the internet by IP? | `ping 1.1.1.1` | Routing, ISP, firewall |
| Does the name resolve? | `dig SITE` | DNS |
| Is the port open? | `nc -vz SITE 443` | Firewall or service |
| Does the application answer? | `curl -v https://SITE` | Certificate, HTTP error, application |

Start by asking: *one user or everyone? One site or all? What changed?* "IP works but names do not" always means DNS.

**Timeout vs refused:** refused means something answered with RST, so the host is up and the port is closed. Timeout means silence: a firewall dropping packets, a wrong route, or a dead host.

---

## Interview questions

Answer aloud before opening. A good answer lasts 30 to 60 seconds.

### Level 1: Fundamentals

**1. Explain the TCP three-way handshake, and why it takes three steps.**
<details><summary>Answer</summary>

The client sends SYN with its starting sequence number. The server replies SYN-ACK, acknowledging that number and sending its own. The client acknowledges with ACK. Three are needed because both sides must confirm that they can send and receive. After two, the server would not know that its reply had arrived. The random starting numbers also make it hard to forge packets into the connection.
</details>

**2. TCP vs UDP, with examples.**
<details><summary>Answer</summary>

TCP is connection-oriented, reliable and ordered, with flow and congestion control. It is used by SSH, SMTP and most web traffic. UDP sends without connection or guarantee, with 8 bytes of header. It suits DNS lookups, voice, video and games, where a late packet is useless. HTTP/3 uses QUIC over UDP and builds reliability on top, so "UDP means unreliable application" is not always true.
</details>

**3. What is the difference between a switch and a router?**
<details><summary>Answer</summary>

A switch forwards frames inside a network using MAC addresses. A router forwards packets between networks using IP addresses and a routing table. A switch forwards broadcasts within a VLAN, and a router does not forward them.
</details>

**4. What does ARP do, and why is it insecure?**
<details><summary>Answer</summary>

It finds the MAC address for an IP on the local network. Replies are not authenticated, so a machine can claim another's IP, such as the gateway's, and place itself in the middle. Dynamic ARP Inspection checks replies against the DHCP snooping table. TLS limits the damage, because intercepted traffic is still encrypted.
</details>

**5. Which port does ping use?**
<details><summary>Answer</summary>

None. Ping uses ICMP echo request (type 8) and reply (type 0). ICMP sits directly on IP and has no ports. Ports belong to TCP and UDP.
</details>

**6. What are the private IPv4 ranges?**
<details><summary>Answer</summary>

10.0.0.0/8, 172.16.0.0/12 (to 172.31.255.255) and 192.168.0.0/16. They are not routed on the public internet. Related special ranges: 127.0.0.0/8 is loopback and 169.254.0.0/16 is link-local.
</details>

**7. Name the ports: SSH, DNS, DHCP, SMTP, HTTP, HTTPS, Kerberos, LDAP, LDAPS, SMB, RDP.**
<details><summary>Answer</summary>

22, 53, 67/68 (UDP), 25, 80, 443, 88, 389, 636, 445, 3389.
</details>

**8. Public IP vs private IP, and how does NAT join them?**
<details><summary>Answer</summary>

A public address is unique and reachable across the internet. A private one is reused inside many networks. NAT rewrites the private source address, and usually the port, to a public one on the way out, and records it so that replies go back to the right machine.
</details>

**9. What is the difference between HTTP and HTTPS?**
<details><summary>Answer</summary>

HTTPS is HTTP inside TLS. TLS encrypts the content, detects changes and authenticates the server with a certificate. It does not mean the site is trustworthy. A phishing site can have a valid certificate for its own domain.
</details>

**10. What is a subnet mask used for?**
<details><summary>Answer</summary>

It marks which part of the address is the network. A machine uses it to decide whether a destination is local (use ARP and send directly) or remote (send to the gateway).
</details>

### Level 2: Follow-ups

**11. My laptop's mask is wrong: /16 instead of /24. What breaks?**
<details><summary>Answer</summary>

With 192.168.1.10/16, the laptop believes all of 192.168.x.x is local. For 192.168.5.20, it sends an ARP request instead of using the gateway. Nobody answers, so it fails. The internet and its own /24 still work. That partial failure is the clue. (If the router does proxy ARP, it may work by accident.)
</details>

**12. Why is there a TIME_WAIT state? Is a large number a problem?**
<details><summary>Answer</summary>

The side that closes first waits, so that its final ACK can be resent if lost, and so that old packets do not enter a new connection with the same four values. Many are normal on a busy server or proxy. The risk is running out of client ports when opening many connections to one destination, and connection reuse fixes that. CLOSE_WAIT is different. A pile of those means that the application is not closing sockets.
</details>

**13. How does a SYN flood work, and how do SYN cookies help?**
<details><summary>Answer</summary>

Many SYNs arrive, often with spoofed sources, and the handshake is never finished, so the server's half-open queue fills up. With SYN cookies, the server keeps no state. It encodes the details and a secret in its sequence number, and only creates the connection if a valid ACK returns. Large floods also need upstream filtering, because the link itself may be full.
</details>

**14. Can I spoof my IP address to hide while browsing a site?**
<details><summary>Answer</summary>

No. The server's SYN-ACK would go to the spoofed address, so you could never finish the handshake. Spoofing helps in one-way attacks such as floods and UDP reflection. People hide their address with proxies or VPNs, which is relaying and not spoofing.
</details>

**15. DNSSEC, DoH: which gives privacy?**
<details><summary>Answer</summary>

DoH, because it encrypts the query to the resolver. DNSSEC signs the data, so it gives authenticity, not privacy. With DoH the resolver itself still sees your queries. Companies also care about DoH because it can bypass their DNS monitoring.
</details>

**16. Why shouldn't you block all ICMP?**
<details><summary>Answer</summary>

Path MTU discovery depends on "fragmentation needed" messages. Block them and large packets disappear, so connections open but then hang. Traceroute and error reporting also stop working, and IPv6 depends on ICMPv6 completely. Filter by type and rate-limit instead.
</details>

**17. How does traceroute work? Why might there be stars in the middle but a reply at the end?**
<details><summary>Answer</summary>

It sends probes with TTL 1, 2, 3 and so on. Each router that brings TTL to zero returns "time exceeded". Stars mean that router does not send the message or limits its rate. It still forwards traffic, so the later hops answer.
</details>

**18. What is forward secrecy?**
<details><summary>Answer</summary>

Each session's key comes from temporary Diffie–Hellman values that are then thrown away. If the server's long-term private key is stolen later, recorded sessions still cannot be decrypted. TLS 1.3 requires it for certificate-based handshakes. With the old RSA key transport, the stolen key would open every recording.
</details>

**19. Stateful vs stateless firewall: what rule must you add in the stateless one?**
<details><summary>Answer</summary>

Rules for the return traffic. A stateful firewall knows that a reply belongs to an existing connection. A stateless one sees each packet alone, so you must allow the replies, usually from port 443 to high client ports. That opens more than you want. In AWS, security groups are stateful and network ACLs are stateless.
</details>

**20. What's the difference between a TLS certificate error for a wrong name, an expired date and an untrusted issuer?**
<details><summary>Answer</summary>

Wrong name: the certificate is for another host, often a misconfiguration, but also what interception looks like. Expired: it was valid but was not renewed. Untrusted issuer: it is self-signed, the server forgot to send an intermediate, or someone is intercepting. In every case the encryption may still work, but you no longer know whom you are encrypting *to*.
</details>

**21. Does HTTPS hide which site I visit from my employer?**
<details><summary>Answer</summary>

Not fully. They can see the IP, your DNS queries if you use their resolver, and usually the SNI name. They cannot see the page path or content. The exception is a managed device with the company's own CA installed, where a proxy can decrypt everything.
</details>

**22. What is HSTS and what gap remains?**
<details><summary>Answer</summary>

A response header that tells the browser to use only HTTPS for this site for a set time, and not to let users click through certificate errors. The gap is the very first visit, before the header has been seen. Preload lists built into browsers close it.
</details>

### Level 3: Scenarios

**23. "I can ping 8.8.8.8 but can't open google.com." Diagnose.**
<details><summary>Answer</summary>

Layer 3 works, so I suspect DNS. I run `dig google.com`. If it fails, I try `dig @1.1.1.1 google.com`. If that works, my configured resolver is the problem. If it resolves correctly, I test the port with `nc -vz google.com 443`, then `curl -v` to see TLS and HTTP. I would also check proxy settings, and whether only this machine is affected.
</details>

**24. Design the network for a small company: public website, internal file server, 60 staff, guest Wi-Fi.**
<details><summary>Answer</summary>

Separate VLANs and subnets: DMZ for the web server, servers, staff, guests, and management. Default deny between them. Internet to DMZ on 443 only. The web server reaches the database on one port only. Staff reach the file server on 445 but not the management network. Guests reach only the internet. Administration only from the management network, through a VPN with MFA. Staff Wi-Fi uses 802.1X. All firewall logs go to a central place. Then I'd add outbound filtering, because most designs forget it, and it limits what malware can do.
</details>

**25. The firewall log shows an internal server making outgoing connections to an unknown IP on 443 every 60 seconds. What do you think?**
<details><summary>Answer</summary>

Regular timing may be command-and-control traffic, but monitoring agents, updates and licence checks look the same. I would find out which process makes the connection, who owns the address and domain, when it started, what changed then, whether other machines do it, and how much data goes out. If I can't explain it, I escalate and contain the server according to the procedure, keeping the evidence. I would not simply reboot it, because that destroys what is in memory.
</details>

**26. A website is slow for everyone. How do you tell an attack from success?**
<details><summary>Answer</summary>

I look at the traffic's shape. Sources: many ordinary users or a few networks? Requests: spread across pages, or the same expensive URL? Layer: full bandwidth, many half-open connections, or high application load? Business: is there a sale or news coverage? Real users load images, log in and buy. Bots often do not. Then I match the response: caching and scaling for popularity, rate limits, WAF rules or a DDoS provider for an attack.
</details>

**27. An auditor says "you have NAT, so you don't need a firewall." Respond.**
<details><summary>Answer</summary>

NAT exists to share addresses. It drops unrequested incoming traffic only because it has no matching entry. It applies no policy to outgoing traffic, so malware inside can call out freely. It does not inspect, it logs little, and it does nothing for IPv6, where NAT is normally not used. A stateful firewall with default deny, outgoing rules and logging is the actual control.
</details>

**28. You must allow a vendor to reach one internal server. How?**
<details><summary>Answer</summary>

First I ask exactly what they need, for how long, and who owns the request. Then a VPN or a brokered access tool with MFA and named accounts, not a shared one. It is limited to that server and port, with no route elsewhere, time-limited, logged and recorded if sensitive. It has an end date in the calendar. What I avoid is opening RDP or SSH to the internet, even restricted to the vendor's IP, if a better option exists.
</details>

**29. Two offices have merged and both use 192.168.1.0/24. What happens when you connect them?**
<details><summary>Answer</summary>

Overlapping addresses. Each machine thinks the other office's addresses are local and never sends them to the router. The long-term answer is to renumber one side. The short-term one is NAT between them, showing each office to the other as a different range. Before joining the networks at all, I'd put a firewall between them, because you also inherit the other company's security problems.
</details>

**30. `nmap` shows port 3306 open on a server from your laptop, but the application team says MySQL is "internal only". What now?**
<details><summary>Answer</summary>

I confirm where I scanned from, since my laptop may be on an internal network. Then I check from outside and from a guest network. On the server, `ss -tlnp` shows whether it is bound to 0.0.0.0. If it is reachable more widely than needed, I report it with evidence and recommend two layers: bind to the private interface, and allow only the application server in the firewall. Then I retest.
</details>

---

## Misconceptions that cost marks

| People say | Correct |
|---|---|
| "HTTPS means the site is safe" | It means the connection is, to whoever owns that domain |
| "Ping uses port 7" | ICMP has no ports |
| "NAT is a firewall" | It is address sharing |
| "Private IPs are secure" | They are only unreachable directly from the internet |
| "A VPN makes me anonymous" | It moves trust to the VPN provider |
| "VLANs and subnets are the same" | Layer 2 and layer 3 |
| "UDP is faster, so it's better" | It does less. Whether that is better depends on the need |
| "Switches stop sniffing" | Only until ARP spoofing or MAC flooding |
| "Zero trust is a product" | It is a design approach |

---

## Revision sheet

**Layers:** Physical bits · Data link frames, MAC · Network packets, IP · Transport segments, ports · Application data

**Handshake:** SYN → SYN-ACK → ACK. **Close:** FIN, ACK, FIN, ACK. **Refused** = RST. **Timeout** = silence.

**Ports:** 21 FTP · 22 SSH · 23 Telnet · 25 SMTP · 53 DNS · 67/68 DHCP · 80 HTTP · 88 Kerberos · 110 POP3 · 123 NTP · 143 IMAP · 161 SNMP · 389 LDAP · 443 HTTPS · 445 SMB · 514 Syslog · 636 LDAPS · 1433 MSSQL · 3306 MySQL · 3389 RDP · 5432 PostgreSQL

**Protocol numbers:** 1 ICMP · 6 TCP · 17 UDP

**Subnets:** /24 254 · /25 126 · /26 62 · /27 30 · /28 14 · /29 6 · /30 2

**DNS:** A, AAAA, CNAME, MX, TXT, NS, SOA, PTR · NXDOMAIN = no such name · SERVFAIL = resolver failed

**DHCP:** Discover, Offer, Request, Acknowledge · `169.254` = it failed

**TLS 1.3:** one round trip · always forward secrecy · certificate encrypted · SNI usually visible

**Troubleshoot:** address → gateway → internet IP → DNS → port → application

**Attack → defence:** ARP spoofing → DAI · Rogue DHCP → snooping · SYN flood → SYN cookies · DNS poisoning → DNSSEC · Amplification → anti-spoofing filters · Downgrade → HSTS
