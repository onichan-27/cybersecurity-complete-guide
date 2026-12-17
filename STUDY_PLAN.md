# Detailed Study Plan

Companion to [ROADMAP.md](ROADMAP.md). Phase and week numbers match.

**Session notes for weeks 1–18:** [notes/README.md](notes/README.md)

**Placement handbook (deep theory and interview questions):** [handbook/README.md](handbook/README.md)

**Legal rule:** practise only on your own systems, practice labs, CTFs, or targets where you have written permission. Every command here is for those places.

## How to use this plan

Each topic has the same layout:

- **Learn:** what to understand
- **Tools:** what to type or open
- **Resource:** where to study it for free
- **Lab:** one task to do yourself
- **Check:** you know it when you can do this without a tutorial
- **Avoid:** common mistakes

Not every topic needs all six. Track B weeks 27–46, the Track A capstone and Phase 6 use compact tables with fewer tool and resource notes.

The usual week is **10 hours: 2 learning, 6 practice, 1 scripting, 1 notes**. If something does not fit, move it to the next week. Do not skip the Check.

"Official docs" means the documentation published by the tool's own project. Free-tier limits change, so confirm a lab is free before starting.

---

# Phase 0: Set up (week 1)

**Time:** Learn 1 h · Set up 7 h · Notes 2 h

### Virtual machines
- **Learn:** host vs guest; ARM64 vs x86; network modes (NAT/shared, host-only, bridged); snapshots
- **Tools:** UTM or VMware Fusion; ARM64 images of Kali and Ubuntu
- **Resource:** official docs for the VM app, Kali and Ubuntu
- **Lab:** build both VMs, update them (`sudo apt update && sudo apt full-upgrade`), put them on a shared private network, `ping` each way, take a snapshot of each
- **Check:** you can break a VM on purpose and restore it
- **Avoid:** downloading x86 images; using bridged mode for lab targets

### Safe practice target
- **Learn:** what "listening on 127.0.0.1" means compared with `0.0.0.0`; what a container is
- **Tools:** `sudo apt install docker.io`, `sudo systemctl start docker`, `sudo docker run --rm -p 127.0.0.1:3000:3000 bkimminich/juice-shop`, `ss -tlnp`
- **Resource:** OWASP Juice Shop official docs
- **Lab:** open `http://127.0.0.1:3000` inside Kali; confirm with `ss -tlnp` that it listens only on 127.0.0.1
- **Check:** the app opens in Kali and cannot be reached from the Ubuntu VM
- **Avoid:** publishing the port as `-p 3000:3000`, which exposes it to the network

### Notes and GitHub
- **Learn:** one note per topic: idea, commands, mistake made, how you fixed it
- **Lab:** create your notes folder and a GitHub account with MFA turned on
- **Check:** you can find any command you used this week in under a minute

---

# Phase 1: Test yourself, fill the gaps (weeks 2–6)

## Week 2: Self-test

**Time:** Test 8 h · Plan 2 h. No tutorials during the test. Searching `man` pages is allowed.

| Area | Task | Pass when |
|---|---|---|
| Linux | OverTheWire Bandit | You reach level 20 |
| Networking | Subnet a /24 into four equal networks | Correct network, broadcast and host range for each |
| Web and DNS | Explain, out loud, what happens when you open a website | Covers DNS, TCP, TLS, HTTP request and response |
| Scripting | Summarise failed logins from a log file | Counts per user and per source IP |
| Windows | Explain users, groups, permissions, services, registry, Event Viewer | One correct example of each |
| Git | Create a repository, commit, push | Visible on GitHub |

Write down every failure. In weeks 3–6, **skip any topic you passed** and spend that time on your failures, or start Phase 2 early.

## Week 3: Linux and Bash

*Skip topics you passed in the self-test.* Time: 2 / 6 / 1 / 1.

### Files, users and permissions
- **Learn:** filesystem layout (`/etc`, `/var/log`, `/home`, `/tmp`, `/usr/bin`); read, write, execute on files vs directories; octal modes; owner and group; `umask`; SUID, SGID, sticky bit; `/etc/passwd` and `/etc/shadow`; `sudo`
- **Tools:** `ls -la`, `chmod`, `chown`, `umask`, `id`, `useradd`, `usermod -aG`, `sudo -l`, `find / -perm -4000 -type f 2>/dev/null`
- **Resource:** Bandit; HTB Academy free Linux Fundamentals module
- **Lab:** on Ubuntu, create two users and a shared directory where both can add files but neither can delete the other's
- **Check:** explain what `-rwsr-xr-x` and `drwxrwxrwt` mean
- **Avoid:** fixing problems with `chmod 777`

### Processes, services, logs and SSH
- **Learn:** process IDs, parent and child, signals; systemd units; the journal and `/var/log`; SSH keys, `authorized_keys`, host key checking
- **Tools:** `ps aux`, `top`, `kill`, `systemctl`, `journalctl -u ssh`, `ss -tulpn`, `ssh-keygen`, `ssh-copy-id`
- **Resource:** `man` pages; Linux Fundamentals module
- **Lab:** set up key-based SSH from Kali to Ubuntu, fail a few logins on purpose, then find them in the logs
- **Check:** find which process owns a listening port and stop its service
- **Avoid:** sharing or committing a private key

### Pipes, text tools and Bash scripts
- **Learn:** stdin, stdout, stderr; redirection; variables, quoting, `if`, `for`, `while read`, exit codes
- **Tools:** `grep`, `cut`, `awk`, `sed`, `sort`, `uniq -c`, `head`, `tail -f`, `chmod +x`
- **Resource:** `man bash`; Bandit
- **Lab (script hour):** list the top five source IPs for failed SSH logins
- **Check:** write that pipeline from memory
- **Avoid:** unquoted variables such as `rm $file`

## Week 4: Networking

*Skip topics you passed.* Time: 2 / 6 / 1 / 1.

### Models, addressing and subnetting
- **Learn:** OSI and TCP/IP layers; MAC vs IP; private IPv4 ranges (10/8, 172.16/12, 192.168/16); CIDR; subnet masks; default gateway; ARP; basic IPv6 address types
- **Tools:** `ip a`, `ip r`, `ip neigh`, `ping`, `traceroute`
- **Resource:** HTB Academy free Introduction to Networking module; Cisco Skills for All
- **Lab:** do ten subnetting problems by hand, then verify them
- **Check:** split any /24 into smaller networks in a few minutes
- **Avoid:** counting network and broadcast addresses as usable hosts

### TCP, UDP and core services
- **Learn:** three-way handshake; flags; ports to know (21, 22, 23, 25, 53, 80, 110, 143, 389, 443, 445, 3389); DNS record types (A, AAAA, CNAME, MX, TXT, NS); DHCP's four steps; NAT; VPN; routing vs switching; firewall allow and deny rules
- **Tools:** `dig`, `dig +trace`, `nc`, `curl -v`
- **Resource:** Introduction to Networking module
- **Lab:** trace a DNS lookup with `dig +trace` and explain each step; send text between your VMs with `nc`
- **Check:** say which protocol and port each common service uses
- **Avoid:** memorising ports without knowing what the service does

### HTTP, TLS and Wireshark
- **Learn:** methods, status codes, headers, cookies; what TLS protects and what it does not; certificates
- **Tools:** Wireshark; filters `dns`, `http`, `tcp.port == 22`, `ip.addr == x.x.x.x`, `tcp.flags.syn == 1 && tcp.flags.ack == 0`; Follow TCP Stream
- **Resource:** Wireshark official docs
- **Lab (script hour too):** capture a DNS lookup and an HTTP request between your VMs (`python3 -m http.server` on Ubuntu); save the capture
- **Check:** point to the handshake, request and response in a capture
- **Avoid:** capturing on networks you do not own

## Week 5: Windows

*Skip topics you passed.* Time: 2 / 6 / 1 / 1. Use free Windows modules or rooms, or run a Windows 11 ARM VM in place of Ubuntu.

### Users, permissions, services and registry
- **Learn:** local users and groups; administrator vs standard user; UAC; NTFS permissions and inheritance; services and their accounts; registry hives (HKLM, HKCU); startup locations; scheduled tasks
- **Tools:** `whoami /all`, `net user`, `net localgroup`, `icacls`, `sc query`, `services.msc`, `regedit`, Task Scheduler
- **Resource:** Microsoft Learn; free Windows rooms or modules
- **Lab:** create a standard user, deny it access to one folder, and prove the denial
- **Check:** explain why a service running as SYSTEM matters
- **Avoid:** doing everything as administrator

### Event Viewer and PowerShell
- **Learn:** Security, System and Application logs; event IDs 4624 (logon), 4625 (failed logon), 4688 (process created, when auditing is on), 4720 (user created); logon types 2, 3, 10; PowerShell objects and the pipeline
- **Tools:** `Get-Process`, `Get-Service`, `Get-WinEvent`, `Where-Object`, `Select-Object`, `Get-Help`
- **Resource:** Microsoft Learn
- **Lab (script hour):** fail a login, then list 4625 events with PowerShell
- **Check:** filter events by ID and time without searching for syntax
- **Avoid:** reading event IDs without checking the account and logon type

### Active Directory basics
- **Learn:** domain, domain controller, forest, organisational unit, group policy; domain vs local account; what Kerberos, NTLM and LDAP are for
- **Resource:** Microsoft Learn; free introductory AD module or room
- **Lab:** draw a small company's domain with users, groups and computers
- **Check:** explain what happens, at a high level, when a user logs on to a domain computer

## Week 6: Python and Git

*Skip topics you passed.* Time: 2 / 6 / 1 / 1.

### Python for security work
- **Learn:** types, lists, dictionaries, functions, errors, files, modules, virtual environments; `re`, `collections.Counter`, `socket`, `argparse`, `requests`
- **Tools:** `python3 -m venv .venv`, `pip install requests`
- **Resource:** official Python tutorial
- **Lab:** write (1) a log parser that counts failed logins by user and IP, (2) a TCP port checker for your Ubuntu VM, (3) a script that prints a web page's response headers from Juice Shop
- **Check:** change any of them to take input from the command line
- **Avoid:** copying code you cannot explain; hard-coding passwords

### Git
- **Learn:** repository, commit, branch, remote, `.gitignore`, README
- **Tools:** `git init`, `status`, `add`, `commit`, `log`, `branch`, `push`
- **Resource:** Pro Git book (free)
- **Lab:** publish your three scripts with a README
- **Check:** **Portfolio: scripts on GitHub**
- **Avoid:** committing keys, passwords or real log data

**Phase 1 done when:** you pass every self-test item.

---

# Phase 2: Security fundamentals (weeks 7–9)

## Week 7: Principles, risk and identity

Time: 3 / 5 / 1 / 1.

### CIA triad and risk
- **Learn:** confidentiality, integrity, availability; asset, threat, vulnerability, likelihood, impact, risk; accept, reduce, transfer, avoid; preventive, detective and corrective controls
- **Resource:** Cisco Skills for All; public Security+ exam objectives as a checklist
- **Lab:** write a one-page risk list for your own home network, with a control for each risk
- **Check:** classify any control by type and by which CIA part it protects
- **Avoid:** calling every vulnerability a high risk

### Authentication and authorisation
- **Learn:** identification, authentication, authorisation, accounting; factors; why app or hardware MFA beats SMS; password managers; single sign-on; role-based access; least privilege
- **Resource:** OWASP Cheat Sheet Series (Authentication, Authorization)
- **Lab:** turn on MFA for your own main accounts; give one Ubuntu user permission to run exactly one command with `sudo` (edit with `visudo`)
- **Check:** explain authentication vs authorisation with an example of each failing
- **Script hour:** report every account on Ubuntu that has a login shell

## Week 8: Cryptography and passwords

Time: 3 / 5 / 1 / 1.

### Hashing, encryption and certificates
- **Learn:** encoding vs hashing vs encryption; symmetric (AES) vs asymmetric (RSA, elliptic curve); signatures; certificate chains and certificate authorities; TLS at a high level
- **Tools:** `sha256sum`, `base64`, `gpg`, `openssl x509 -text -noout`, `openssl s_client`
- **Resource:** OWASP Cheat Sheet Series (Cryptographic Storage, Transport Layer Security)
- **Lab:** encrypt and decrypt a file with `gpg`; create a self-signed certificate and read its fields
- **Check:** say why Base64 is not encryption
- **Avoid:** inventing your own cryptography

### Password storage and attacks
- **Learn:** salt, pepper, slow hashes (bcrypt, scrypt, Argon2); dictionary, brute force, spraying, credential stuffing; rate limits and lockout
- **Tools:** `john`, wordlists shipped with Kali
- **Resource:** OWASP Password Storage Cheat Sheet; free TryHackMe rooms on password cracking
- **Lab:** create throwaway test users with weak passwords on your Ubuntu VM, copy their hashes to Kali, crack them, then delete the users. Check that your John build supports the hash format Ubuntu uses
- **Check:** explain why a salted slow hash resists cracking better
- **Script hour:** hash the same password with and without different salts and compare

## Week 9: Threats, defences and hardening

Time: 2 / 6 / 1 / 1.

### Threats
- **Learn:** virus, worm, trojan, ransomware, spyware, rootkit; phishing, pretexting; denial of service; man-in-the-middle; MITRE ATT&CK tactics vs techniques
- **Resource:** MITRE ATT&CK website; Cisco Skills for All
- **Lab:** pick one public incident report and map five actions to ATT&CK techniques
- **Check:** tell a tactic from a technique
- **Script hour:** list new listening ports on Ubuntu since your last saved list

### Defences and hardening
- **Learn:** host and network firewalls; IDS vs IPS; patching; removing unused services; logging; backups
- **Tools:** `ufw`, `/etc/ssh/sshd_config` (`PermitRootLogin no`, `PasswordAuthentication no`), `fail2ban`, `unattended-upgrades`, `lynis audit system`
- **Resource:** Ubuntu official security docs
- **Lab:** snapshot, run `lynis`, harden SSH and firewall, run it again, compare. Keep one SSH session open while testing changes
- **Check:** **Portfolio: hardening write-up** explaining why each change helps
- **Avoid:** disabling password login before key login works

**Phase 2 done when:** your Ubuntu VM is hardened and written up.

---

# Phase 3: Hands-on core (weeks 10–18)

## Week 10: Reconnaissance and OSINT

Time: 2 / 6 / 1 / 1. Practise on your own domain or accounts, or on targets that a lab provides. Do not collect information about private people.

### Passive and active recon
- **Learn:** passive vs active; WHOIS; DNS enumeration; certificate transparency logs; search operators; subdomains; metadata in files
- **Tools:** `whois`, `dig`, search engine operators `site:` and `filetype:`, `exiftool`
- **Resource:** OWASP Web Security Testing Guide (information gathering); free TryHackMe rooms on recon
- **Lab:** find what is public about your own accounts; strip metadata from a photo you took
- **Check:** list your findings as passive or active, with the source of each
- **Avoid:** treating an unverified result as fact
- **Script hour:** resolve a list of hostnames you own or a lab provides

## Week 11: Nmap

Time: 2 / 6 / 1 / 1.

- **Learn:** host discovery; open, closed, filtered; SYN vs connect scan; UDP scanning; service and OS detection; scripts; timing; output files
- **Tools:** `nmap -sn`, `sudo nmap -sS`, `-sT`, `-sU --top-ports 20`, `-p-`, `-sV`, `-O`, `--script default`, `-oA`
- **Resource:** Nmap official reference guide; free TryHackMe rooms on Nmap
- **Lab:** scan your Ubuntu VM before and after changing its firewall; watch one scan in Wireshark
- **Check:** explain why a port shows as filtered, and what packets a SYN scan sends
- **Avoid:** scanning any address you are not allowed to scan
- **Script hour:** turn Nmap's XML output into a table with Python

## Week 12: Vulnerability assessment

Time: 2 / 6 / 1 / 1.

### CVEs, scoring and scanning
- **Learn:** CVE, CWE, CVSS metrics; severity vs real risk; known-exploited lists; authenticated vs unauthenticated scans
- **Tools:** OpenVAS (`gvm` package on Kali; check ARM64 support and allow time for setup and feed updates), `searchsploit`
- **Resource:** NVD website; official Greenbone docs
- **Lab:** scan your Ubuntu VM. If OpenVAS will not run, use `nmap -sV` and look up each version by hand
- **Check:** explain a CVSS vector string
- **Avoid:** copying scanner output as your report

### Validating findings
- **Learn:** false positives and negatives; evidence; backported fixes; prioritising
- **Lab:** choose three findings and prove whether each is real
- **Check:** each finding has evidence, risk and a fix
- **Script hour:** sort exported findings by severity

## Week 13: How web applications work, and Burp

Time: 2 / 6 / 1 / 1.

- **Learn:** request and response; GET vs POST; cookie flags (`HttpOnly`, `Secure`, `SameSite`); sessions and tokens; same-origin policy; client-side vs server-side checks
- **Tools:** browser developer tools; Burp Suite Community (Proxy, Repeater, Decoder; Intruder is rate-limited)
- **Resource:** PortSwigger Web Security Academy getting-started material; HTB Academy free Web Requests module
- **Lab:** proxy Juice Shop through Burp, map its pages and API calls, replay a request in Repeater
- **Check:** change a request by hand and predict the result
- **Avoid:** leaving the proxy on for personal browsing
- **Script hour:** log in to Juice Shop with a test account using `requests`

## Week 14: Access control and authentication

Time: 2 / 6 / 1 / 1.

- **Learn:** vertical and horizontal privilege escalation; insecure direct object references; path traversal; username enumeration; weak reset flows; MFA mistakes
- **Tools:** Burp Repeater with two test accounts
- **Resource:** PortSwigger: Access control, Authentication, Path traversal (Apprentice labs)
- **Lab:** in Juice Shop, check whether one test user can reach another's data
- **Check:** explain the server-side fix for each lab you solved
- **Avoid:** thinking hidden buttons or hard-to-guess URLs are access control
- **Script hour:** compare responses for two accounts on the same URL

## Week 15: SQL injection

Time: 2 / 6 / 1 / 1.

- **Learn:** `SELECT`, `WHERE`, `UNION`, comments; why joining input into queries is unsafe; error-based, union and blind injection; parameterised queries
- **Tools:** Burp; `sqlite3` for learning SQL
- **Resource:** PortSwigger: SQL injection
- **Lab:** write a tiny vulnerable query in Python with SQLite, break it locally, then fix it with parameters
- **Check:** solve an Apprentice lab by hand and explain the fix
- **Avoid:** reaching for automated tools before you understand the query
- **Script hour:** finish the vulnerable and fixed versions side by side

## Week 16: XSS and CSRF

Time: 2 / 6 / 1 / 1.

- **Learn:** reflected, stored and DOM-based XSS; HTML, attribute and JavaScript contexts; output encoding; Content Security Policy; how CSRF uses the victim's session; CSRF tokens and `SameSite`
- **Resource:** PortSwigger: Cross-site scripting, CSRF; OWASP cheat sheets on both
- **Lab:** trigger an XSS challenge in Juice Shop and describe the impact
- **Check:** say which defence stops which attack
- **Avoid:** relying on blocking a few words as a fix
- **Script hour:** escape untrusted text in a small Python page

## Week 17: SSRF, file upload and command injection

Time: 2 / 6 / 1 / 1. Skip labs that need Burp Suite Professional features.

- **Learn:** server-side request forgery and internal addresses; file type, name, size and storage checks; web shells as a concept; shell metacharacters; allow-lists
- **Resource:** PortSwigger: SSRF, File upload vulnerabilities, OS command injection
- **Lab:** in Python, compare `subprocess.run` with `shell=True` and with an argument list, using harmless input
- **Check:** give one strong defence for each of the three
- **Avoid:** trusting the file extension or `Content-Type`

## Week 18: APIs, OWASP Top 10 and your report

Time: 2 learning · 3 practice · 5 report.

### API security and OWASP Top 10:2025
- **Learn:** REST, JSON, tokens and JWT parts; object-level authorisation; excessive data exposure; rate limits; read the OWASP Top 10:2025, including Broken Access Control and Software Supply Chain Failures; dependency risk
- **Resource:** PortSwigger: API testing; OWASP Top 10:2025
- **Lab:** list Juice Shop's API endpoints and note which need a login
- **Check:** match each lab you solved to a Top 10 category

### Assessment report
- **Learn:** structure: summary, scope, method, findings (evidence, risk, fix), conclusion
- **Lab:** write up Juice Shop (a deliberately vulnerable app). Follow its rules on sharing solutions and avoid turning the report into a walkthrough
- **Check:** **Portfolio: web and vulnerability assessment report**

**Phase 3 done when:** Apprentice labs solved for at least five web topics, and one assessment report published.

---

# Phase 4: Try both, then choose (weeks 19–22)

## Week 19: Defense, log analysis and phishing

Time: 2 / 6 / 1 / 1.

- **Learn:** what a SOC does; alert, event, incident; email headers (`From`, `Return-Path`, `Received`); SPF, DKIM, DMARC; suspicious links and attachments
- **Resource:** Blue Team Labs Online free challenges; free TryHackMe rooms on phishing
- **Lab:** analyse headers of an email in your own inbox. Do not open unknown links or attachments
- **Check:** **write up one investigation:** timeline, evidence, verdict
- **Script hour:** extract sender, links and IPs from a saved email

## Week 20: Offense, enumeration and a practice machine

Time: 2 / 6 / 1 / 1.

- **Learn:** enumerate, find a weakness, gain access, record; reverse vs bind shell
- **Tools:** `nmap`, `gobuster` or `ffuf`, `nc`
- **Resource:** a free beginner machine on Hack The Box or TryHackMe
- **Lab:** solve one machine, using hints only after an hour stuck
- **Check:** **write up one machine,** including the fix
- **Avoid:** running exploits you have not read
- **Script hour:** save scan results for a target into a dated folder

## Week 21: Defense, packet captures

Time: 2 / 6 / 1 / 1.

- **Learn:** baseline vs unusual traffic; scans, repeated beacons, large uploads, odd DNS
- **Tools:** Wireshark Statistics (Conversations, Protocol Hierarchy), Export Objects
- **Resource:** free packet challenges on Blue Team Labs Online or CyberDefenders
- **Lab:** investigate one capture; treat extracted files as dangerous and do not run them
- **Check:** **write up one investigation**
- **Script hour:** count DNS queries per domain in the capture

## Week 22: Offense, Linux privilege escalation

Time: 2 / 5 / 1 / 2.

- **Learn:** `sudo` rules, SUID files, scheduled jobs, writable paths, stored credentials
- **Tools:** `sudo -l`, `find -perm -4000`, `crontab -l`, `getcap -r / 2>/dev/null`
- **Resource:** free TryHackMe rooms on Linux privilege escalation; GTFOBins
- **Lab:** create one unsafe `sudo` rule on your Ubuntu VM, use it, then remove it
- **Check:** **write up one machine**
- **Avoid:** starting with kernel exploits
- **Script hour:** list SUID files and compare them with a clean system

### Decide
1. Which did you keep doing past your planned hours?
2. Which write-up did you enjoy more?
3. Which entry-level job ads near you match what you can show?

**My track:** ______________ (still torn: choose Defense)

**Portfolio:** four short write-ups published.

---

# Phase 5: Your track (weeks 23–46)

Follow **one** track. Usual week: 2 learning, 6 practice, 1 scripting, 1 notes.

# Track A: Defense (SOC analyst)

## Weeks 23–26: Logs and Sysmon

### Week 23: Linux logs
- **Learn:** authentication, system and web server logs; timestamps and time zones; log rotation
- **Tools:** `journalctl --since`, `/var/log/auth.log`, `last`, `lastb`, `grep`, `awk`
- **Resource:** `man` pages; Blue Team Labs Online free challenges
- **Lab:** generate failed and successful SSH logins, then build a timeline
- **Check:** answer who, from where, when, and did it succeed
- **Script:** flag many failures followed by a success

### Week 24: Windows security events
- **Learn:** 4624, 4625, 4672, 4688, 4698 (scheduled task created), 4720, 4732, 7045 (service installed, System log), 1102 (audit log cleared); audit policy
- **Tools:** Event Viewer, `Get-WinEvent -FilterHashtable`
- **Resource:** Microsoft Learn; free Windows logging rooms
- **Lab:** on your Windows VM or a free room, create a user and add it to a group, then find both events
- **Check:** explain why each listed event can matter
- **Script:** count failed logons by account

### Week 25: Sysmon
- **Learn:** why default logs miss detail; event IDs 1 (process), 3 (network), 11 (file), 13 (registry value), 22 (DNS); configuration files
- **Tools:** Sysmon (check the ARM64 build for your VM), PowerShell
- **Resource:** Microsoft Learn Sysinternals pages
- **Lab:** install with a configuration, open a browser, follow its process and network events. If you have no Windows VM, use a free room
- **Check:** trace a parent and child process chain
- **Avoid:** collecting everything and reading nothing
- **Script:** list process creation events with their command lines

### Week 26: Normal vs suspicious
- **Learn:** common Windows processes and their expected parents and paths; startup persistence from a defender's view
- **Resource:** CyberDefenders free labs
- **Lab:** record a baseline of your VM, make a harmless scheduled task, and spot the change
- **Check:** give three reasons a process may look suspicious
- **Script:** compare two process or task lists

## Weeks 27–30: SIEM

### Week 27: Build it
- **Learn:** agent, collector, parser, index, dashboard
- **Tools:** Wazuh or the Elastic stack. Check ARM64 support and memory needs first, and run only the SIEM and one endpoint
- **Resource:** official docs of the one you pick
- **Lab:** install it and connect your Ubuntu endpoint (if it is too heavy, use free SIEM challenges and rooms instead)
- **Check:** a failed login appears in the SIEM
- **Avoid:** exposing the dashboard to the internet or keeping default passwords

### Week 28: Searching
- **Learn:** fields, filters, boolean logic, time ranges, grouping and counting
- **Tools:** your SIEM's query language
- **Lab:** write ten searches, such as failed logins by IP and new users
- **Check:** write a new search without copying one
- **Script:** export results and summarise them in Python

### Week 29: Parsing and dashboards
- **Learn:** raw vs parsed data; normalisation; useful panels
- **Lab:** add Juice Shop or web server logs and build a four-panel dashboard
- **Check:** explain what question each panel answers
- **Script:** convert one custom log line into JSON

### Week 30: First detections
- **Learn:** rule conditions, thresholds, severity, false positives
- **Lab:** create a brute-force alert, trigger it from Kali, then tune it
- **Check:** it fires on the attack and stays quiet on normal logins

## Weeks 31–34: Triage, phishing and packets

### Week 31: Alert triage
- **Learn:** true and false positives; priority; escalation; case notes
- **Resource:** free SOC rooms; Blue Team Labs Online
- **Lab:** triage five alerts, each with evidence and a verdict
- **Check:** another person could follow your notes
- **Script:** generate a case note template

### Week 32: Phishing
- **Learn:** header analysis, look-alike domains, link and attachment checks, hashes, reputation services
- **Lab:** analyse free phishing challenges inside an isolated VM. Never upload private files to public scanners
- **Check:** state verdict, indicators and response actions
- **Script:** hash attachments and defang URLs

### Week 33: Packet investigation
- **Learn:** DNS, HTTP and TLS metadata; scanning; beaconing; data leaving the network
- **Tools:** Wireshark, `tshark`
- **Resource:** CyberDefenders; Blue Team Labs Online
- **Lab:** answer who, what, when and how for one capture
- **Check:** support every claim with a packet number
- **Script:** list top talkers using `tshark`

### Week 34: Portfolio project
- **Lab:** investigate one scenario using logs and packets together
- **Check:** **Portfolio: one larger project** with timeline, evidence and recommendations

## Weeks 35–38: Incident response

### Week 35: The process
- **Learn:** preparation; detection and analysis; containment, eradication and recovery; lessons learned (the classic NIST lifecycle; the newer revision of SP 800-61 maps it to CSF 2.0)
- **Resource:** NIST SP 800-61
- **Lab:** write a playbook for a stolen password
- **Jobs:** start reading ten job ads a week
- **Check:** say what you do first, and who you tell

### Week 36: Indicators of compromise
- **Learn:** hashes, IPs, domains, file paths; indicators vs behaviours; threat intelligence reliability
- **Lab:** extract indicators from a public report and search your SIEM
- **Check:** explain why behaviour detection lasts longer than a hash
- **Script:** match an indicator list against logs

### Week 37: Evidence and forensics basics
- **Learn:** order of volatility, disk and memory images, hashing evidence, chain of custody
- **Resource:** free forensics labs on CyberDefenders
- **Lab:** complete one memory or disk challenge
- **Check:** prove your evidence copy was not altered
- **Avoid:** working on the only original
- **Script:** hash all files in a folder into a manifest

### Week 38: Full incident
- **Lab:** handle one scenario from alert to report
- **Check:** report includes impact, root cause, actions and prevention
- **Script:** build a timeline from two log sources

## Weeks 39–42: Threat hunting and detection

### Week 39: Hunting
- **Learn:** hypothesis, data needed, search, result, follow-up
- **Resource:** MITRE ATT&CK
- **Lab:** hunt for unusual scheduled tasks or logins
- **Check:** record a result even when you find nothing

### Week 40: Detection rules
- **Learn:** Sigma rule structure; turning a rule into your SIEM's format
- **Resource:** Sigma official repository and docs
- **Lab:** write three rules and test them with harmless events
- **Check:** each rule lists false positives
- **Script:** check that your rules have required fields

### Week 41: ATT&CK mapping
- **Learn:** coverage, data sources, gaps
- **Lab:** map your rules and list the top five gaps
- **Check:** justify which gap to fix first
- **Script:** count rules per tactic

### Week 42: Test and tune
- **Learn:** detection testing and version control
- **Lab:** run benign simulations in your own VM, tune rules, store them in Git
- **Check:** show before and after results

## Weeks 43–46: Capstone and applications

| Week | Do | Check |
|---|---|---|
| 43 | Design a small monitored network and scenario; start applying | Scope written, first applications sent |
| 44 | Generate activity in your lab, collect and detect it | Evidence saved |
| 45 | Investigate and write the report | Another person can follow it |
| 46 | Publish capstone and one-page CV with your best three pieces | You can present each in two minutes |

**Track A done when:** you can investigate an alert from start to finish and write a clear incident report.

---

# Track B: Offense (junior penetration tester)

Only in labs or with written permission.

## Weeks 23–26: Method and exploitation basics

### Week 23: Method
- **Learn:** scope, rules of engagement, phases, note taking, evidence
- **Resource:** OWASP Web Security Testing Guide; PTES (Penetration Testing Execution Standard)
- **Lab:** write a scope document and note template for your lab
- **Check:** say what you would do if you found something out of scope
- **Script:** create a folder layout for each target

### Week 24: Service enumeration
- **Learn:** FTP, SSH, SMB, HTTP, SMTP, SNMP, databases: what each can reveal
- **Tools:** `nmap -sV --script`, `smbclient`, `ffuf`, `gobuster`
- **Resource:** free beginner machines and rooms
- **Lab:** enumerate two machines fully before attempting access
- **Check:** keep a checklist per service
- **Script:** wrap your scan and save results

### Week 25: Exploits and shells
- **Learn:** matching versions to public exploits; reading exploit code; reverse, bind and web shells; file transfer
- **Tools:** `searchsploit`, `nc`, `python3 -m http.server`
- **Lab:** exploit one practice machine without Metasploit
- **Check:** explain what the exploit does line by line at a high level
- **Avoid:** running unread code from the internet
- **Script:** adapt a small harmless client script to a lab service

### Week 26: Metasploit
- **Learn:** modules, options, payloads, staged vs stageless, sessions
- **Tools:** `msfconsole`: `search`, `use`, `show options`, `set`, `check`, `run`, `sessions`
- **Resource:** Metasploit official docs; free rooms
- **Lab:** solve one practice machine and compare with a manual method
- **Check:** know what each option does before running
- **Script:** record your steps as a resource file

## Weeks 27–30: Linux privilege escalation

| Week | Learn | Lab | Check |
|---|---|---|---|
| 27 | Enumeration: users, kernel, processes, files, credentials. Manual first, then `linpeas` | Build your own enumeration checklist | Explain each finding |
| 28 | `sudo` rules, SUID, capabilities (GTFOBins) | Create and then fix three weaknesses on Ubuntu | State the fix for each |
| 29 | Cron jobs, PATH, writable services, wildcards | Solve two practice machines | Find the cause without a walkthrough |
| 30 | Containers, groups such as `docker`, kernel exploits as a last resort | Solve two machines and write one up | Explain the risk of the `docker` group |

- **Tools:** `id`, `sudo -l`, `getcap`, `systemctl list-timers`, `pspy` (check ARM64 build)
- **Resource:** free rooms and machines
- **Script:** each week, automate one check from your list

## Weeks 31–34: Windows privilege escalation and passwords

| Week | Learn | Lab | Check |
|---|---|---|---|
| 31 | Enumeration: `whoami /priv`, services, tasks, installed software; `winPEAS` | Complete a free Windows room | List likely paths and why |
| 32 | Unquoted service paths, weak service permissions, AlwaysInstallElevated, stored credentials | Practise two, noting each fix | Explain root cause |
| 33 | Token privileges such as `SeImpersonatePrivilege`; patching | Complete one Windows machine | Explain when the privilege matters |
| 34 | Password attacks: hash types, wordlists, rules, spraying and lockout risk (`john`, `hashcat`, `hydra`) | Test only your own lab accounts | **Portfolio: one larger project** |

- **Resource:** free rooms and modules; Microsoft Learn for how each feature should work
- **Script:** each week, turn one manual check into PowerShell

## Weeks 35–38: Active Directory

**Known gap:** free hands-on AD is limited, especially on this Mac. Study the concepts well and use whatever free labs you find.

| Week | Learn | Practise | Check |
|---|---|---|---|
| 35 | Domains, trusts, groups, group policy; Kerberos tickets (TGT, service ticket); NTLM | Draw the authentication flow; start reading ten job ads a week | Explain it without notes |
| 36 | Enumeration over LDAP and SMB; SPNs | Free AD room | List users, groups and shares in the lab |
| 37 | BloodHound: nodes, edges, paths | Analyse lab or sample data | Explain one path and how to break it |
| 38 | Kerberoasting, AS-REP roasting, password reuse, excessive rights, and their detections and fixes | One free lab | For each: cause, evidence, fix |

- **Tools:** `ldapsearch`, `smbclient`, NetExec, Impacket, BloodHound (check ARM64 support)
- **Script:** each week, summarise one tool's output

## Weeks 39–42: Pivoting and attack paths

| Week | Learn | Lab | Check |
|---|---|---|---|
| 39 | Routing through a compromised host; SSH `-L`, `-R`, `-D` | Forward ports between your VMs | Draw the traffic path |
| 40 | SOCKS and `proxychains`; tunnelling tools such as Chisel or Ligolo-ng | Use a free pivoting room | Reach an internal lab service |
| 41 | Chaining: foothold, escalation, lateral movement; credential protection and segmentation as defences | Solve a multi-step machine | Name the defence for each step |
| 42 | Reporting: severity, business impact, reproduction, remediation | Write up week 41 | A non-technical reader understands the summary |

- **Script:** keep your tools and notes tidy in Git, with no secrets

## Weeks 43–46: Capstone and applications

| Week | Do | Check |
|---|---|---|
| 43 | Choose an unfamiliar practice target, write scope; start applying | First applications sent |
| 44 | Test it without a walkthrough | Notes and evidence complete |
| 45 | Write the report with fixes | Every finding is reproducible |
| 46 | Publish a permitted, sanitised report and one-page CV | You can present three pieces of work |

If a platform forbids publishing solutions for the target, use your own lab for the public report.

**Track B done when:** you can compromise an unfamiliar practice machine without a walkthrough and report how to fix it.

---

# Phase 6: Cloud and specialise (week 47 onwards)

Spend about two weeks on each cloud topic. Set a spending alert, check free-tier limits and delete resources after each lab.

| Topic | Learn | Practise | Check |
|---|---|---|---|
| Cloud basics (AWS or Azure) | Shared responsibility, regions, compute, storage | Provider's free training | Say what you must secure |
| Identity and access | Users, roles, policies, least privilege, MFA | Create a limited role | Explain why it is limited |
| Storage and networking | Public access, encryption, security groups | Lock down a test bucket and server | Prove outside access is blocked |
| Logging | Audit logs and alerts | Find your own actions in the logs | Say who changed what |
| Containers | Images, non-root users, secrets, image scanning | Harden a Dockerfile | Explain each change |

Then choose one specialisation:

| Specialisation | First topics |
|---|---|
| Cloud security | Posture review, identity paths, automation |
| Application security | Code review, threat modelling, dependency scanning |
| Red team | Concepts of command and control, persistence and evasion, with how each is detected; lab only |
| Detection engineering | Detections as code, testing, data quality |
| Digital forensics | Disk, memory and timeline analysis |
| Malware analysis | Static and behavioural analysis in isolated VMs |

---

# Review system

- **Every week:** redo one Check from two weeks earlier without notes.
- **Every month:** answer the four monthly questions in [ROADMAP.md](ROADMAP.md).
- **Stuck for over an hour:** write down what you tried, read a hint, then redo the task the next day without it.

## Weekly note template

```
Week:
Topics:
Commands I used:
What I built:
What went wrong and the fix:
Check passed? (yes / no)
Carry over to next week:
```
