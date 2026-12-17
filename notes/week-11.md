# Week 11: Nmap

Previous: [Week 10](week-10.md) · [Index](README.md) · Next: [Week 12](week-12.md)

**Scan only your own VMs or lab targets.** Type the address carefully: one wrong digit is somebody else's machine.

---

## Session 1: Host discovery and port states

**Goal:** say what each port state proves.

### Notes

```mermaid
flowchart TD
    S["Nmap sends SYN"] --> Q{"What comes back?"}
    Q -->|"SYN-ACK"| O["open"]
    Q -->|"RST"| C["closed"]
    Q -->|"nothing, or an ICMP error"| F["filtered"]
```

Nmap normally asks three questions in order: is the host up, which ports are open, and what is running there?

```bash
nmap -sn 192.168.64.0/24
```

`-sn` finds hosts without scanning ports. On your own network it uses ARP when run with `sudo`, which is very reliable because machines must answer ARP to communicate. Across networks it sends several probes, and firewalls may hide a host. If you know a host is up but Nmap says it is down, use `-Pn` to skip the check.

| State | What Nmap saw | Meaning |
|---|---|---|
| **open** | SYN-ACK | A program is listening |
| **closed** | RST | Nothing listening, but the host is reachable |
| **filtered** | Nothing, or an ICMP error | A firewall is probably blocking |
| **open\|filtered** | No reply to UDP | Cannot tell which |

### Lab

1. Find your own subnet with `ip a`, then discover hosts in it.
2. Scan Ubuntu: `nmap UBUNTU_ADDRESS`. By default this checks the 1,000 most common TCP ports.
3. Match the result with `sudo ss -tuln` on Ubuntu. Explain every difference.

### Check yourself

1. `ss` shows MySQL on `127.0.0.1:3306`, but Nmap does not see it from Kali. Why?

<details><summary>Answer</summary>

It only listens on the loopback address, so it cannot be reached from another machine.

</details>

---

## Session 2: Scan types

**Goal:** choose a scan for a reason.

### Notes

| Option | Name | How | Notes |
|---|---|---|---|
| `-sS` | SYN scan | Sends SYN, never finishes the handshake | Needs root. Default with root |
| `-sT` | Connect scan | Full handshake | No root needed. Applications may log it |
| `-sU` | UDP scan | Sends UDP, waits | Very slow |

**What a SYN scan does on an open port:** SYN → SYN-ACK ← RST →. People call it "stealthy", but any modern firewall or IDS sees it.

**Choosing ports:** `-p 22,80`, `-p 1-1000`, `-p-` (all 65,535), `--top-ports 20`.

**A good habit is two passes:** find all open ports first, then look closely at only those.

```bash
sudo nmap -sS -p- -oA all-ports UBUNTU_ADDRESS
sudo nmap -sV -sC -p 22,80 -oA detail UBUNTU_ADDRESS
```

### Lab

Start Wireshark on Kali with the filter `ip.addr == UBUNTU_ADDRESS && tcp`. Run `-sS` on one open and one closed port, then `-sT`. For each, write the packets you see.

<details><summary>What you should see</summary>

| | Open | Closed |
|---|---|---|
| `-sS` | SYN, SYN-ACK, RST | SYN, RST-ACK |
| `-sT` | SYN, SYN-ACK, ACK, then closed | SYN, RST-ACK |

</details>

---

## Session 3: Versions, scripts and timing

**Goal:** move from "port 22 is open" to "this software, this version".

### Notes

| Option | Does | Caution |
|---|---|---|
| `-sV` | Asks services what they are | A guess. Can be wrong |
| `-O` | Guesses the operating system | Needs root. Often approximate |
| `-sC` | Runs the default scripts | Same as `--script default` |
| `--script NAME` | Runs a chosen script or category | Read it first. `vuln`, `brute` and `dos` can cause harm |
| `-T0` to `-T5` | Speed | `-T3` default, `-T4` fine on a local lab |

Find scripts with `ls /usr/share/nmap/scripts | grep ssh` and read about one with `nmap --script-help ssh-auth-methods`.

**Services can lie.** An administrator can change a banner, and Linux distributions fix old versions without changing the version number (**backporting**, week 12). Treat `-sV` as a lead and not as proof.

### Lab

1. Run `sudo nmap -sV -sC -O -p 22 UBUNTU_ADDRESS` and explain each line.
2. Run `python3 -m http.server 8000` on Ubuntu, allow it from Kali in `ufw`, and scan port 8000 with `-sV`.
3. Use `nmap --script ssh-auth-methods -p 22 UBUNTU_ADDRESS`. After your week 9 work, `password` should not be listed.

---

## Session 4: Firewalls and saved results

**Goal:** see your own defences from the attacker's side.

### Notes

A firewall can **drop** (stay silent) or **reject** (send a refusal). `ufw deny` drops, so scans show **filtered** and take longer. `ufw reject` answers, which is faster for honest users but confirms something is there.

**Saving output:**

| Option | Format |
|---|---|
| `-oN` | Text for people |
| `-oX` | XML for programs |
| `-oG` | One line per host, for `grep` |
| `-oA name` | All three |

Always save. Reports need evidence with a date.

### Lab

1. With the firewall on: `sudo nmap -p 22,80,8000 -oA before UBUNTU_ADDRESS`
2. Add `sudo ufw reject 80/tcp` on Ubuntu, then repeat with `-oA after`.
3. Compare them with `ndiff before.xml after.xml`.
4. Look at the scan from Ubuntu's side with `sudo tcpdump -n -i any host KALI_ADDRESS`. How would you recognise a scan?
5. Delete your test rules.

<details><summary>How to recognise a scan</summary>

One source sends SYN packets to many different ports, or the same port on many hosts, in a short time, with few completed connections.

</details>

---

## Session 5: Script and review

### Script task

Turn XML output into a table. Nmap XML is shaped like this:

```
nmaprun
└── host
    ├── address (addr="...")
    └── ports
        └── port (portid, protocol)
            ├── state (state="open")
            └── service (name, product, version)
```

1. Scan with `-sV -oX scan.xml`.
2. Use `xml.etree.ElementTree` to print host, port, state, service and version.
3. Remember that `service` can be missing.
4. Compare with [scripts/nmap_table.py](scripts/nmap_table.py).

Only parse XML that **you** produced. For untrusted XML, use a hardened parser such as `defusedxml`.

### Week review

1. What proves that a port is closed rather than filtered?
2. Why scan in two passes?
3. Why is `-sV` not proof?
4. Which script categories would you avoid on a live system?

**Pass this week when:** you can explain why a port shows as filtered, and list the packets a SYN scan sends.
