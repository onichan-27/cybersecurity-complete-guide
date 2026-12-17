# My Cybersecurity Roadmap

**Starts:** December 2026
**Built for:** an IT/CS background, about 10 hours a week, goal not decided yet, free resources only.
Months are estimates. Move on when you meet the "Done when" checks, not when the calendar says so.

**Topic-by-topic detail:** [STUDY_PLAN.md](STUDY_PLAN.md)

## Overview

```mermaid
flowchart TD
    P0["Phase 0: lab setup<br/>week 1"] --> P1["Phase 1: fill the gaps<br/>weeks 2-6"]
    P1 --> P2["Phase 2: fundamentals<br/>weeks 7-9"]
    P2 --> P3["Phase 3: recon, web, vulnerabilities<br/>weeks 10-18"]
    P3 --> P4{"Phase 4: try both, choose<br/>weeks 19-22"}
    P4 -->|Defense| TA["Track A: SOC analyst<br/>weeks 23-46"]
    P4 -->|Offense| TB["Track B: junior penetration tester<br/>weeks 23-46"]
    TA --> P6["Phase 6: cloud and specialise<br/>week 47 onwards"]
    TB --> P6
```

| Phase | Weeks | Roughly | Focus |
|---|---|---|---|
| 0 | 1 | Early Dec 2026 | Lab setup |
| 1 | 2–6 | Dec 2026 to mid Jan 2027 | Test yourself, fill the gaps |
| 2 | 7–9 | Mid Jan to early Feb | Security fundamentals |
| 3 | 10–18 | Feb to early Apr | Recon, web, vulnerability assessment |
| 4 | 19–22 | Apr to early May | Try defense and offense, then choose |
| 5 | 23–46 | May to Oct 2027 | Your chosen track, capstone, job applications |
| 6 | 47 onwards | From late Oct 2027 | Cloud and specialisation |

## Weekly routine (10 hours)

- 2 hours: learn (docs, free courses, videos)
- 6 hours: practise in labs
- 1 hour: Bash or Python (automate something you did that week)
- 1 hour: write notes and review

## Free resources

| Resource | Use it for | Watch out for |
|---|---|---|
| OverTheWire Bandit | Linux and shell | |
| PortSwigger Web Security Academy | Web security | |
| Hack The Box Academy | Free modules, such as Linux Fundamentals and Introduction to Networking | Check a module is marked free |
| TryHackMe | Free rooms | Full paths such as SOC Level 1 need Premium. The free browser AttackBox is time-limited, so connect from your own Kali VM over VPN |
| Cisco Networking Academy (Skills for All) | Free courses, including the Junior Cybersecurity Analyst pathway | Exams may cost money |
| Blue Team Labs Online | Free defensive challenges | Some labs are paid |
| CyberDefenders | Defense and forensics labs | Pick the free ones |

---

## Phase 0: Set up (week 1)

This Mac has an Apple M5 chip and 16 GB of memory. Use **ARM64** versions of every guest system. Older x86 targets such as Metasploitable 2 need slow emulation, so skip them at the start.

- [ ] Install UTM (download it from its website) or VMware Fusion
- [ ] Create a Kali Linux VM and an Ubuntu VM (run only these two at once)
- [ ] Inside Kali, run OWASP Juice Shop (a deliberately vulnerable web app) in Docker, published to `127.0.0.1` only
- [ ] Create a notes system and a GitHub account
- [ ] Learn to take and restore VM snapshots

**Done when:** your two VMs can reach each other, and Juice Shop opens inside Kali but not from any other device.

## Phase 1: Test yourself, fill the gaps (weeks 2–6)

### Self-test first (week 2)
Try these without a tutorial. Study only what you fail.

- [ ] **Linux:** reach Bandit level 20
- [ ] **Networking:** subnet a /24 network by hand
- [ ] **Web and DNS:** explain what happens when you open a website
- [ ] **Scripting:** write a script that summarises failed logins from a log file
- [ ] **Windows:** explain users, groups, permissions, services, registry and Event Viewer
- [ ] **Git:** create a repository, commit and push

### Gap study (weeks 3–6)

| Area | Topics |
|---|---|
| Linux and Bash | Permissions, processes, services, logs, SSH, pipes, loops |
| Networking | TCP/IP, ports, DNS, DHCP, NAT, VPN, HTTP, TLS, firewalls, Wireshark |
| Windows | Users, services, registry, Event Viewer, PowerShell, Active Directory basics |
| Python | Files, functions, web requests, parsing text |

For Windows, use free Windows modules or rooms, or run a Windows 11 ARM VM in place of Ubuntu.

**Done when:** you pass every self-test item. If you pass them all early, start Phase 2 early.

## Phase 2: Security fundamentals (weeks 7–9)

- [ ] CIA triad, risk, threats, vulnerabilities
- [ ] Authentication, authorisation, MFA
- [ ] Hashing, encryption, certificates
- [ ] Password storage and password attacks
- [ ] Malware, phishing, social engineering
- [ ] Firewalls, IDS/IPS, hardening, least privilege
- [ ] MITRE ATT&CK overview

Tip: the public CompTIA Security+ exam objectives make a good free checklist, even if you never sit the exam.

**Done when:** you have hardened your Ubuntu VM and written up why each change helps.

## Phase 3: Hands-on core (weeks 10–18)

### Recon and vulnerability assessment (weeks 10–12)
- [ ] Passive and active reconnaissance, OSINT
- [ ] Nmap: host discovery, ports, services, versions
- [ ] CVEs and CVSS
- [ ] Vulnerability scanning with OpenVAS
- [ ] Validating findings and removing false positives

### Web security (weeks 13–18)
- [ ] Requests, cookies, sessions
- [ ] Burp Suite Community Edition
- [ ] OWASP Top 10:2025, including Broken Access Control and Software Supply Chain Failures
- [ ] SQL injection, XSS, CSRF, SSRF
- [ ] File upload and command injection
- [ ] API security basics

**Done when:**
- [ ] You have solved the Apprentice labs for at least five web topics on PortSwigger
- [ ] You have published one assessment report on your lab: finding, evidence, risk, fix

## Phase 4: Try both, then choose (weeks 19–22)

| Week | Try | Write up |
|---|---|---|
| 19 | Defense: log analysis and phishing | One investigation |
| 20 | Offense: enumeration and exploiting a practice machine | One machine |
| 21 | Defense: packet capture investigation | One investigation |
| 22 | Offense: Linux privilege escalation | One machine |

### Decision (end of week 22)
Answer honestly:
1. Which did you keep doing past your planned hours?
2. Which write-up did you enjoy more?
3. Which entry-level job ads near you match what you can already show?

- [ ] My track: ______________

Still torn? Choose **Defense**. Entry-level penetration testing jobs are generally harder to get, and you can switch later.

## Phase 5: Your track (weeks 23–46)

Follow **one** table.

### Track A: Defense (SOC analyst)

| Weeks | Topics |
|---|---|
| 23–26 | Windows and Linux logs, Sysmon |
| 27–30 | SIEM on your own VM (Wazuh or the Elastic stack; check ARM64 support and memory needs), writing searches |
| 31–34 | Alert triage, phishing analysis, packet investigation |
| 35–38 | Incident response, indicators of compromise |
| 39–42 | Threat hunting, detection rules, ATT&CK mapping |
| 43–46 | Capstone investigation, job applications |

Practise: Blue Team Labs Online, CyberDefenders, free TryHackMe rooms.

**Done when:** you can investigate an alert from start to finish and write a clear incident report.

### Track B: Offense (junior penetration tester)

| Weeks | Topics |
|---|---|
| 23–26 | Enumeration method, exploitation basics, Metasploit |
| 27–30 | Linux privilege escalation |
| 31–34 | Windows privilege escalation, password attacks |
| 35–38 | Active Directory: Kerberos, LDAP, SMB, BloodHound |
| 39–42 | Pivoting, common AD attack paths and their fixes |
| 43–46 | Capstone penetration test report, job applications |

Practise: PortSwigger, free Hack The Box and TryHackMe content.

**Known gap:** hands-on Active Directory is hard to get for free, especially on this Mac. Use the free modules and rooms you can find. If you ever spend money, a paid AD lab is a sensible first purchase.

**Done when:** you can compromise an unfamiliar practice machine without a walkthrough and report how to fix it.

## Phase 6: Cloud and specialise (week 47 onwards)

- [ ] One cloud provider first (AWS or Azure). Set a spending alert and check free-tier limits before creating anything
- [ ] Identity and access management, storage, networking, logging
- [ ] Containers and Docker security
- [ ] Then choose one: cloud security, application security, red team, detection engineering, digital forensics, or malware analysis

Advanced offensive topics such as command-and-control, defense evasion and persistence belong here, only in labs.

---

## Portfolio (your proof of skill)

Without paid certificates, this is what shows employers what you can do.

- [ ] Week 6: scripts on GitHub
- [ ] Week 9: hardening write-up
- [ ] Week 18: web and vulnerability assessment report
- [ ] Week 22: four short write-ups from the trial weeks
- [ ] Week 34: one larger project in your track
- [ ] Week 46: capstone, plus a one-page CV linking to your best three pieces

Follow each platform's rules on publishing solutions. Never publish passwords, keys or personal data.

## Jobs

- [ ] From week 35: read ten job ads a week and note repeated skills
- [ ] From week 43: apply for SOC, junior security and IT support or system administration roles
- [ ] Practise explaining each portfolio piece out loud

## If your budget changes later

Options to research: CompTIA Security+ and CySA+, BTL1 (defense), eJPT or PNPT (offense). Check current versions and prices first. The ISC2 Certified in Cybersecurity free programme has closed to new participants, so don't rely on older posts calling it free.

## Legal rules

- Test only your own systems, practice labs, CTFs, or targets where you have **written permission**.
- For bug bounties, stay inside the published scope and rules.
- Scanning or attacking anything else can be a crime, even if you cause no damage.

## Monthly check

1. Which "Done when" items can I do without help?
2. What did I build or write this month?
3. What is blocking me?
4. What is the one main goal for next month?
