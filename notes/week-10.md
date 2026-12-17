# Week 10: Reconnaissance and OSINT

Previous: [Week 9](week-09.md) · [Index](README.md) · Next: [Week 11](week-11.md)

**Scope this week:** your own accounts and domains, or targets that a lab provides. Do not build a profile of a private person.

---

## Session 1: Passive and active recon

**Goal:** know which actions the target can see.

### Notes

```mermaid
flowchart TD
    R["Reconnaissance"] --> P["Passive<br/>no contact with the target"]
    R --> A["Active<br/>contact: permission needed"]
    P --> P1["Public records, certificates,<br/>search engines"]
    A --> A1["Port scans, requests<br/>to its servers"]
```

**Reconnaissance** means learning about a target before testing it.

| | Passive | Active |
|---|---|---|
| Contact with the target | None, or only as a normal visitor | Direct |
| Examples | Public records, search engines, certificate logs | Port scans, DNS brute force |
| Can the target notice? | Very unlikely | Yes, in its logs |
| Needs permission? | Respect law, privacy and site terms | **Always** |

**OSINT** (open-source intelligence) is information from public sources. "Public" does not mean free to misuse. Collecting personal data can break privacy law.

What a tester looks for:

- Domains and subdomains
- IP ranges and hosting
- Technologies in use
- Email address format
- Documents, with the metadata inside them
- Leaked code or keys in public repositories

**Record the source, date and confidence for each finding.** "It is on a website" is not proof that it is true or current.

### Check yourself

Passive or active: reading a WHOIS record; `nmap` against their server; searching certificate logs; trying 5,000 subdomain names against their DNS server?

<details><summary>Answers</summary>

Passive, active, passive, active.

</details>

---

## Session 2: Domains and DNS

**Goal:** draw a map of a domain's public footprint.

### Notes

**WHOIS / RDAP** shows who registered a domain, when, and its name servers. Personal details are usually hidden now.

**Why subdomains matter:** the main site is well guarded, while `old-test.example.com` may be forgotten and unpatched.

**Certificate transparency:** public certificates are written to open logs. Searching those logs shows names a company has requested certificates for, without touching the company at all.

**TXT records** often reveal which outside services a company uses, such as its mail provider.

**Zone transfer:** name servers copy records between themselves. A misconfigured one gives the full list to anyone who asks:

```bash
dig AXFR example.com @ns1.example.com
```

Only try this where you have permission. The fix is to allow transfers only to your own secondary servers.

### Lab

On a domain you own, or one given by a lab:

1. `whois DOMAIN`
2. `dig` for A, MX, NS and TXT records
3. Search a certificate transparency site for the domain
4. Draw the result as a tree, marking each item passive or active

If you own no domain, use `example.com` for steps 1 to 3. It is reserved for documentation, and these are ordinary lookups.

### Check yourself

1. A company finds an unknown name in the certificate logs for its own domain. Why should it care?

<details><summary>Answer</summary>

It may be a forgotten system, or somebody may have obtained a certificate without approval.

</details>

---

## Session 3: Search operators and metadata

**Goal:** find your own exposed information.

### Notes

| Operator | Finds |
|---|---|
| `site:example.com` | Only that site |
| `filetype:pdf` | Only that file type |
| `"exact phrase"` | Those words together |
| `-word` | Leaves out a word |
| `intitle:login` | Word in the page title |

Combined: `site:yourdomain.com filetype:pdf`. If a search reveals somebody's private data, do not open or download it. Report it if there is a way to.

**Metadata** is data about a file. Photos can hold GPS position, device and time. Documents can hold the author's name, software and internal paths.

### Lab

1. Search your own name, usernames and email address in quotes. List what a stranger could learn.
2. Take a photo with location switched on and copy it to Kali, then:

   ```bash
   sudo apt install -y libimage-exiftool-perl
   exiftool photo.jpg
   exiftool -all= photo.jpg
   exiftool photo.jpg
   ```

   `exiftool` keeps the original as `photo.jpg_original`, so delete that too if you want the data gone.
3. Fix at least two things from step 1, such as old accounts or a public birthday.

### Check yourself

1. Why would an attacker value an internal path such as `C:\Users\jsmith\` in a PDF?

<details><summary>Answer</summary>

It reveals the username format, which helps with password spraying and phishing.

</details>

---

## Session 4: From information to attack surface

**Goal:** turn raw findings into something useful.

### Notes

A list of facts is not recon. The value is in the **so what**:

| Finding | Source | Confidence | So what? |
|---|---|---|---|
| `vpn.` subdomain exists | Certificate log | High | Remote access point. Is MFA required? |
| Job ad mentions a product version | Careers page | Medium | Possible software. Check for known flaws |
| Email format is first.last | Published contact | High | Usernames can be predicted |

**The defender's view:** do this to your own organisation regularly. What can be removed, hidden or protected?

### Lab

1. Finish a beginner reconnaissance room on a free platform.
2. Build the table above for a lab target or for yourself. Use at least eight rows.
3. Choose the three most important rows and write what the owner should do.

---

## Session 5: Script and review

### Script task

Write a Python script that reads hostnames from a file, and prints the addresses of each or `not found`:

```python
import socket
import sys

for line in open(sys.argv[1], encoding="utf-8"):
    host = line.strip()
    if not host:
        continue
    try:
        results = socket.getaddrinfo(host, None)
        addresses = sorted({item[4][0] for item in results})
        print(f"{host:<30} {', '.join(addresses)}")
    except socket.gaierror:
        print(f"{host:<30} not found")
```

Use only names you own or a lab gives you. Then improve it: close the file properly with `with`, and add a `--output` option.

### Week review

1. What makes recon active?
2. What do certificate transparency logs show?
3. Why record confidence?
4. What is the fix for open zone transfers?

**Pass this week when:** you can present a findings list where each row is marked passive or active, with its source and a "so what".
