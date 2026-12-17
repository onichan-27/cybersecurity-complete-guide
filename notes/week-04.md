# Week 4: Networking

Previous: [Week 3](week-03.md) · [Index](README.md) · Next: [Week 5](week-05.md)

**Skip any session whose topic you passed in the self-test.**

---

## Session 1: Layers, addresses and the local network

**Goal:** describe how a packet leaves your machine and finds its way.

### Notes

```mermaid
flowchart TD
    A["Application: HTTP, DNS"] --> T["Transport: TCP, UDP (ports)"]
    T --> N["Internet: IP (addresses)"]
    N --> L["Link: Ethernet, Wi-Fi (MAC)"]
```

Networking is split into **layers** so each part can change on its own. Each layer wraps the data from the one above, like an envelope inside an envelope (**encapsulation**).

| OSI layer | Job | Address or unit | Example | TCP/IP model |
|---|---|---|---|---|
| 7 Application | What programs say | | HTTP, DNS | Application |
| 6 Presentation | Format, encryption | | Encoding | Application |
| 5 Session | Keeping a conversation | | Sessions | Application |
| 4 Transport | Program to program | Port, segment | TCP, UDP | Transport |
| 3 Network | Network to network | IP address, packet | IP, ICMP | Internet |
| 2 Data link | Device to device nearby | MAC address, frame | Ethernet, Wi-Fi | Link |
| 1 Physical | Signals | Bits | Cable, radio | Link |

**MAC vs IP.** A MAC address identifies a network card and is only used on the local network. An IP address identifies a machine across networks. As a packet crosses the internet, its destination IP normally stays the same, while the MAC addresses change at every router.

**Private IPv4 ranges** are used inside networks and are not routed on the internet:

- `10.0.0.0/8`
- `172.16.0.0/12` (172.16.x.x to 172.31.x.x)
- `192.168.0.0/16`

**ARP** finds the MAC address for a local IP. A machine broadcasts "who has 192.168.64.5?" and the owner answers. ARP has no authentication, so a machine can lie. That is **ARP spoofing**, one way to get in the middle of local traffic.

**Default gateway:** if the destination is not in your own network, the packet goes to the router.

**IPv6** uses 128-bit addresses. `fe80::/10` is link-local (only valid on the local link), and `::1` is the machine itself.

### Lab

1. On Ubuntu run `ip a`, `ip r` and `ip neigh`. Write down your IP, MAC, gateway and known neighbours.
2. Ping Kali, then run `ip neigh` again. A new entry is ARP at work.
3. Run `traceroute example.com` and count the routers. Stars mean that router did not answer, which is common.

### Check yourself

1. You send a packet to a website. Whose MAC address is the frame's destination?
2. Is `172.32.5.1` private?

<details><summary>Answers</summary>

1. Your router's. The website's MAC address never appears on your network.
2. No. The range ends at 172.31.255.255.

</details>

---

## Session 2: Subnetting by hand

**Goal:** any subnet in under two minutes.

### Notes

```mermaid
flowchart TD
    A["192.168.1.0/24<br/>254 hosts"] --> B["192.168.1.0/25<br/>126 hosts"]
    A --> C["192.168.1.128/25<br/>126 hosts"]
    C --> D["192.168.1.128/26<br/>62 hosts"]
    C --> E["192.168.1.192/26<br/>62 hosts"]
```

An IPv4 address is 32 bits. `/26` means the first 26 bits name the **network** and the remaining 6 name the **host**. With n host bits there are 2ⁿ addresses. The first is the network address and the last is the broadcast address, so usable hosts are 2ⁿ − 2.

| Prefix | Mask | Addresses | Usable hosts |
|---|---|---|---|
| /24 | 255.255.255.0 | 256 | 254 |
| /25 | 255.255.255.128 | 128 | 126 |
| /26 | 255.255.255.192 | 64 | 62 |
| /27 | 255.255.255.224 | 32 | 30 |
| /28 | 255.255.255.240 | 16 | 14 |
| /29 | 255.255.255.248 | 8 | 6 |
| /30 | 255.255.255.252 | 4 | 2 |

**The block size method.** Example: `10.20.30.77/27`

1. Mask: 255.255.255.**224**. The interesting number is 224.
2. Block size: 256 − 224 = **32**. Networks start at 0, 32, 64, 96...
3. 77 falls between 64 and 96, so the network is **10.20.30.64**.
4. Broadcast is one less than the next network: **10.20.30.95**.
5. Hosts are everything between: **.65 to .94**, which is 30.

**When the interesting number is in the third part:** `172.16.45.200/20`. The mask is 255.255.**240**.0, so the block size is 16. 45 falls between 32 and 48, so the network is `172.16.32.0` and the broadcast is `172.16.47.255`.

### Exercises

Give the network, broadcast and number of usable hosts:

1. 192.168.5.130/25
2. 10.1.2.3/30
3. 192.168.1.100/28
4. 172.20.10.9/29
5. 10.0.5.17/23
6. 192.168.50.222/26
7. 10.10.200.1/18
8. 172.31.99.64/22

<details><summary>Answers</summary>

| # | Network | Broadcast | Usable |
|---|---|---|---|
| 1 | 192.168.5.128 | 192.168.5.255 | 126 |
| 2 | 10.1.2.0 | 10.1.2.3 | 2 |
| 3 | 192.168.1.96 | 192.168.1.111 | 14 |
| 4 | 172.20.10.8 | 172.20.10.15 | 6 |
| 5 | 10.0.4.0 | 10.0.5.255 | 510 |
| 6 | 192.168.50.192 | 192.168.50.255 | 62 |
| 7 | 10.10.192.0 | 10.10.255.255 | 16382 |
| 8 | 172.31.96.0 | 172.31.99.255 | 1022 |

In number 2, the address you were given is itself the broadcast address, so no host could use it.

</details>

Make up more and check them with Python:

```bash
python3 -c "import ipaddress; n=ipaddress.ip_interface('10.0.5.17/23').network; print(n, n.broadcast_address, n.num_addresses-2)"
```

**Why security cares:** scopes, firewall rules and scans are all written in this notation. Scanning a /16 instead of a /24 means 65,536 addresses instead of 256, and possibly someone else's machines.

---

## Session 3: TCP, UDP and core services

**Goal:** know what each common port does, and follow a DNS lookup.

### Notes

**TCP** opens a connection first, and checks that everything arrives in order:

```
Client  ── SYN ─────▶  Server     "Can we talk?"
Client  ◀─ SYN-ACK ──  Server     "Yes. Can you hear me?"
Client  ── ACK ─────▶  Server     "Yes."
```

`FIN` ends a connection politely and `RST` ends it at once. A closed port normally answers SYN with RST, which is how scanners tell closed from open.

**UDP** just sends, with no handshake and no guarantee. It suits DNS lookups, calls and games.

| Port | Service | Purpose | Security note |
|---|---|---|---|
| 21 | FTP | File transfer | Not encrypted |
| 22 | SSH | Remote shell | Prefer keys |
| 23 | Telnet | Remote shell | Not encrypted, avoid |
| 25 | SMTP | Sending mail between servers | Spoofing, see week 19 |
| 53 | DNS | Names to addresses | UDP and TCP |
| 80 / 443 | HTTP / HTTPS | Web | 443 is encrypted |
| 110 / 143 | POP3 / IMAP | Reading mail | Use the encrypted versions |
| 389 | LDAP | Directory lookups | Active Directory |
| 445 | SMB | Windows file sharing | Never expose to the internet |
| 3389 | RDP | Windows remote desktop | Never expose to the internet |

A port number is only a convention. An SSH server can run on 8080, so check the service and not just the number.

**DNS records:**

| Type | Gives |
|---|---|
| A / AAAA | IPv4 / IPv6 address |
| CNAME | Another name this is an alias for |
| MX | Mail servers |
| TXT | Text, including email security rules |
| NS | The servers responsible for the domain |

A lookup walks down a tree: **root** servers say who runs `.com`, the `.com` servers say who runs `example.com`, and that server gives the answer. Results are cached for the record's **TTL**.

**DHCP** hands out addresses in four steps: **D**iscover, **O**ffer, **R**equest, **A**cknowledge. **NAT** lets many private addresses share one public one. A **VPN** builds an encrypted tunnel to another network. **Switches** move frames inside a network and **routers** move packets between networks. A **firewall** allows or blocks traffic by rules, usually read top to bottom, ending in "deny everything else".

### Lab

1. `dig example.com` and find the answer and its TTL.
2. `dig MX example.com` and `dig NS example.com`.
3. `dig +trace example.com`. Point to the root, the `.com` and the final answers.
4. On Ubuntu run `nc -l 9000`. On Kali run `nc UBUNTU_ADDRESS 9000`, type a line, and watch it arrive. You have made a raw TCP connection.

### Check yourself

1. Why does a closed port look different from a firewalled one?
2. Which protocol and port does a DNS lookup normally use?

<details><summary>Answers</summary>

1. A closed port answers with RST. A firewall that drops packets answers nothing, so the client waits.
2. UDP 53. DNS uses TCP 53 for large answers and zone transfers. Encrypted DNS uses other ports.

</details>

---

## Session 4: HTTP and TLS

**Goal:** read a raw web conversation.

### Notes

**Request:**

```
GET /products?id=5 HTTP/1.1        method, path with a parameter, version
Host: shop.example                 which site on this server
User-Agent: curl/8.7.1             what the client claims to be
Cookie: session=abc123             proof of an earlier login
                                   an empty line ends the headers
```

**Response:**

```
HTTP/1.1 200 OK                    version, status code
Content-Type: text/html            what kind of content follows
Set-Cookie: session=abc123; HttpOnly; Secure
                                   an empty line, then the body
<html>...
```

Everything in the request is controlled by the client. **A server must never trust it**, including cookies, hidden fields and `User-Agent`. Most of web security follows from this sentence.

| Codes | Meaning | Examples |
|---|---|---|
| 2xx | Worked | 200 OK, 201 Created |
| 3xx | Go elsewhere | 301 moved, 302 found |
| 4xx | Client's mistake | 400 bad, 401 not logged in, 403 not allowed, 404 not found |
| 5xx | Server's mistake | 500 error, 503 unavailable |

Common methods: `GET` reads, `POST` sends, `PUT` replaces, `PATCH` changes part, `DELETE` removes.

**HTTP has no memory.** Each request stands alone, so a **cookie** carries a session ID to link them. Whoever has the cookie has the session.

**TLS** gives three things: **encryption** (others cannot read it), **integrity** (others cannot change it unnoticed) and **authentication** (you are talking to the holder of the certificate for that name).

TLS does **not** hide which IP address you contact, and usually not the site name either. It also does not mean the site is honest. Phishing sites have valid certificates too.

### Lab

1. `curl -v http://example.com` and label the lines starting `>` (sent) and `<` (received).
2. `curl -I https://example.com` to see only headers.
3. View a certificate:

   ```bash
   openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -dates
   ```

### Check yourself

1. What is the difference between 401 and 403?
2. A site has a padlock. What do you know, and what don't you?

<details><summary>Answers</summary>

1. 401: the server does not know who you are, so log in. 403: you are not allowed, whether or not it knows you.
2. You know the connection is encrypted to whoever holds the certificate for that name. You do not know that they are trustworthy.

</details>

---

## Session 5: Wireshark, script and review

**Goal:** see the week's theory in real packets.

### Notes

Wireshark has **two filter languages**. Capture filters choose what is recorded. **Display filters**, below, choose what is shown:

| Filter | Shows |
|---|---|
| `dns` | DNS |
| `http.request` | HTTP requests |
| `tcp.port == 22` | Anything on port 22 |
| `ip.addr == 192.168.64.5` | To or from that address |
| `tcp.flags.syn == 1 && tcp.flags.ack == 0` | First packet of each TCP connection |
| `tcp.flags.reset == 1` | Connections refused or aborted |

Right-click a packet and choose **Follow > TCP Stream** to read a whole conversation.

Capture **only on your own machines and networks**.

### Lab and script task

1. On Ubuntu: `python3 -m http.server 8000`
2. On Kali: start Wireshark on the card that reaches Ubuntu.
3. On Kali: `curl http://UBUNTU_ADDRESS:8000/`, then `dig example.com`.
4. Stop and save the capture. Find SYN, SYN-ACK, ACK, the request, the response and the DNS question and answer.
5. Follow the TCP stream. You can read everything, because HTTP is not encrypted.
6. **Script:** from the saved file, count packets per protocol:

   ```bash
   tshark -r capture.pcapng -T fields -e _ws.col.Protocol | sort | uniq -c | sort -rn
   ```

### Week review

1. Subnet 192.168.1.100/28 from memory.
2. Draw the TCP handshake.
3. Name the services on ports 22, 53, 443, 445 and 3389.
4. What does TLS not protect?

**Pass this week when:** you can split any /24 in a few minutes, and point to the handshake, request and response in your own capture.
