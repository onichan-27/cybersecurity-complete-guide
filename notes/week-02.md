# Week 2: Self-test

Previous: [Week 1](week-01.md) · [Index](README.md) · Next: [Week 3](week-03.md)

**Purpose:** find out what you already know, so you can skip it. Do the test first, then open the marking guides. No tutorials during the test. `man` pages and `--help` are allowed.

Score each area: **2** = did it alone, **1** = needed help, **0** = could not do it.

---

## Session 1: Linux, part 1 (Bandit 0–10)

**Goal:** work through OverTheWire Bandit from Kali.

### How it works

Bandit is a series of small puzzles on a real server. Each level hides the password for the next one. You start with:

```bash
ssh bandit0@bandit.labs.overthewire.org -p 2220
```

The first password is `bandit0`. Each level's page lists commands that may help.

**Method when stuck:**

1. Read the goal again, slowly. It nearly always contains the hint.
2. Run `ls -la` and `file *`. What do you have?
3. Read the `man` page of one suggested command.
4. After 30 minutes, write down what you tried, skip ahead or take a break.

### Record as you go

Keep a private note: level, command that worked, and what it taught you. Do not publish passwords or full solutions.

| Levels | Skill being tested |
|---|---|
| 0–4 | Odd file names, hidden files |
| 5–6 | `find` with size, owner and type |
| 7–10 | `grep`, `sort`, `uniq`, `strings`, Base64 |

---

## Session 2: Linux, part 2 (Bandit 11–20)

| Levels | Skill being tested |
|---|---|
| 11–12 | Text translation, hex dumps, nested compression |
| 13–17 | SSH keys, sending data to ports, TLS connections, comparing files |
| 18–20 | Running commands over SSH, SUID programs |

**Mark it:** reached level 20 alone = 2. Reached level 10 = 1. Below that = 0.

---

## Session 3: Networking and the web

### Task A: subnetting

Split `192.168.10.0/24` into four equal networks. For each, give the network address, first and last usable host, and broadcast address. Then answer: how many usable hosts does each have?

<details><summary>Marking guide for task A</summary>

Four equal parts need 2 extra network bits (2² = 4), so /24 becomes /26. Each has 2⁶ = 64 addresses, minus network and broadcast = 62 hosts.

| Network | First host | Last host | Broadcast |
|---|---|---|---|
| 192.168.10.0/26 | 192.168.10.1 | 192.168.10.62 | 192.168.10.63 |
| 192.168.10.64/26 | 192.168.10.65 | 192.168.10.126 | 192.168.10.127 |
| 192.168.10.128/26 | 192.168.10.129 | 192.168.10.190 | 192.168.10.191 |
| 192.168.10.192/26 | 192.168.10.193 | 192.168.10.254 | 192.168.10.255 |

</details>

### Task B: explain a website visit

Record yourself explaining what happens between typing `https://example.com` and seeing the page. Then listen and mark it.

<details><summary>Marking guide for task B</summary>

One point each:

1. The browser checks its cache, then asks a **DNS** resolver for the site's IP address.
2. Your computer sends traffic for outside addresses to the **default gateway** (your router).
3. A **TCP** connection opens to port 443 with a three-way handshake: SYN, SYN-ACK, ACK. (Newer HTTP/3 uses QUIC over UDP instead.)
4. **TLS** checks the server's certificate and agrees encryption keys.
5. The browser sends an **HTTP request**, such as `GET /`.
6. The server sends a **response** with a status code, headers and content.
7. The browser requests the CSS, scripts and images, and draws the page.

6–7 points = 2. 3–5 points = 1.

</details>

---

## Session 4: Scripting and Git

### Task A: log summary

Using [samples/auth.log](samples/auth.log), write a script in any language that prints the number of failed logins **per user** and **per source IP**.

<details><summary>Marking guide for task A</summary>

Correct totals for the sample:

| User | Failures | | Source IP | Failures |
|---|---|---|---|---|
| student | 3 | | 192.168.64.2 | 5 |
| admin | 2 | | 192.168.64.9 | 1 |
| root | 1 | | | |

A frequent bug is counting a user called `invalid`. The log writes `for invalid user admin`, so the username is not always the next word. Compare with [scripts/failed_logins.py](scripts/failed_logins.py).

</details>

### Task B: Git

Create a repository, commit a README and your script, and push to GitHub. Use a fine-grained token or an SSH key, not a password in a file.

**Mark it:** visible on GitHub with a sensible commit message = 2.

---

## Session 5: Windows and your gap plan

### Task: explain with one real example each

Users, groups, permissions, services, registry, Event Viewer.

<details><summary>Marking guide</summary>

| Term | A good answer includes |
|---|---|
| User | An identity with its own profile and rights, such as a standard account |
| Group | A set of users that receive rights together, such as Administrators |
| Permissions | Rules on a file or folder saying who may read, change or fully control it |
| Service | A background program that can start without anyone logging in |
| Registry | The database of system and program settings, such as `HKLM\SOFTWARE` |
| Event Viewer | The tool for reading logs, such as failed logons in the Security log |

5–6 correct = 2. 3–4 correct = 1.

</details>

### Build your gap plan

| Area | Score (0–2) | If below 2, study |
|---|---|---|
| Linux | | [Week 3](week-03.md), sessions 1–4 |
| Scripting in Bash | | [Week 3](week-03.md), session 5 |
| Networking, web | | [Week 4](week-04.md) |
| Windows | | [Week 5](week-05.md) |
| Python, Git | | [Week 6](week-06.md) |

**Rules:** skip sessions for areas where you scored 2. Give areas where you scored 0 double time. If everything is 2, go straight to [week 7](week-07.md).

**Pass this week when:** every area has a score and you know which sessions you will do in weeks 3–6.
