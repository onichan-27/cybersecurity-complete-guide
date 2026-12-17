# Chapter 8: Interview and placement guide

Previous: [Vulnerability management](07-vulnerability-management.md) · [Handbook index](README.md)

Knowing the material is half of it. The other half is showing it clearly, under pressure, to someone who has thirty minutes. This can be practised like any other skill.

**Contents:** [1 Roles](#1-which-role-are-you-applying-for) · [2 The process](#2-how-the-process-usually-works) · [3 CV](#3-your-cv) · [4 Projects](#4-talking-about-your-projects) · [5 Answering](#5-how-to-answer-technical-questions) · [6 Behavioural](#6-behavioural-questions) · [7 Practical tests](#7-practical-tests) · [8 Cross-topic scenarios](#8-cross-topic-scenarios) · [9 Rapid fire](#9-rapid-fire-60-questions) · [10 30-day plan](#10-the-30-day-plan) · [11 The day](#11-on-the-day)

---

## 1. Which role are you applying for?

| Role | Daily work | Chapters to master | Evidence to show |
|---|---|---|---|
| Security analyst (SOC) | Alerts, logs, investigation | 1, 2, 3 | Log analysis scripts, lab write-ups |
| Vulnerability analyst | Scanning, prioritising, following up | 1, 2, 7 | Your assessment report |
| Junior penetration tester | Testing, reporting | 1, 2, 3, 6 | Web report, lab machines |
| Application security | Code review, helping developers | 4, 6 | Code fixes, secure code examples |
| Cloud security | Identity, configuration, automation | 2, 4, 5 | A small secured cloud project |
| Governance and risk (GRC) | Policies, audits, suppliers | 5, 7 | Risk list, writing samples |
| IT support, system administration | Keeping things running | 1, 2, 3 | Home lab, hardening write-up |

**Know this about the handbook:** it doesn't cover incident response and alert investigation in depth. If you apply for SOC roles, study those separately. Good free sources are NIST SP 800-61, the MITRE ATT&CK site, and the free defensive labs named in your [study plan](../STUDY_PLAN.md).

IT support is a respected way in. People who have run systems make better security staff.

---

## 2. How the process usually works

```mermaid
flowchart TD
    A["Application"] --> B["Screening"] --> C["Online test"] --> D["Technical 1<br/>fundamentals"] --> E["Technical 2<br/>scenarios"] --> F["Final<br/>and HR"]
```

| Round | Who | What they are checking |
|---|---|---|
| Screening | HR | Communication, interest, salary, availability |
| Aptitude or online test | Automatic | Reasoning, networking, basic code |
| Technical 1 | Engineer | Fundamentals: chapters 1, 2, 4 |
| Technical 2 | Senior or manager | Scenarios, your projects, how you think |
| Final | Manager, HR | Attitude, learning, team fit |

For campus placement, expect aptitude, operating systems, databases, networks and simple programming **in addition to** security. Don't neglect them.

---

## 3. Your CV

**One page.** A recruiter may spend seconds on it.

**Order for a fresher:** name and contact with GitHub link → two-line summary → skills → **projects** → education → certifications and activities.

**Write each project line as: action + how + result.**

| Weak | Strong |
|---|---|
| "Knowledge of Nmap, Burp, Wireshark" | "Mapped a lab network with Nmap and wrote a Python tool that turns its XML output into a report" |
| "Did web security project" | "Assessed a deliberately vulnerable web application; documented 5 findings with evidence, impact and fixes" |
| "Hardened Linux" | "Hardened an Ubuntu server (SSH keys, firewall, fail2ban) and recorded Lynis results before and after" |

**Four rules:**

1. **Everything on it can be asked about.** If you can't speak for two minutes about a tool, take it off.
2. **Never invent** experience, numbers or certificates. Background checks are strict in security, and trust is the job. "Lab project" is an honest, respectable label.
3. Use words from the job advert, where they are true for you.
4. No "expert" and no skill bars. "Comfortable with" and "have used" are believed.

---

## 4. Talking about your projects

You *will* hear "tell me about a project". Prepare three, each in this form:

| Part | Time | Example: your hardening project |
|---|---|---|
| Goal | 10 s | "I wanted to see how exposed a default Ubuntu server is and improve it measurably." |
| What I did | 30 s | "I took a baseline with Lynis and Nmap, then SSH keys only, default-deny firewall, fail2ban and automatic updates, testing each change from a second machine." |
| A problem | 20 s | "Password login still worked after I turned it off. Another file in the config folder was read first, and for SSH the first value wins. `sshd -T` showed me what was really active." |
| Result | 10 s | "Only port 22 was reachable, only from one address, and the index rose from X to Y." |
| What I'd do next | 10 s | "Automate it with Ansible, so it can be repeated." |

Use **your own** real numbers and problems. If that SSH problem didn't happen to you, tell one that did.

**The problem part is what they remember.** It proves you really did it. That is why your notes have a "what went wrong" heading.

**Expect these follow-ups:** Why this tool? What would you change? How do you know it worked? What did you *not* cover? How would it work with 500 servers?

---

## 5. How to answer technical questions

```mermaid
flowchart TD
    Q["Question"] --> K{"Do you know it?"}
    K -->|Yes| A["Direct answer"] --> B["How it works"] --> C["Example"] --> D["Limit or trade-off"]
    K -->|Partly| E["Say what you know,<br/>reason about the rest"]
    K -->|No| F["Say so, then say<br/>how you would find out"]
```

**Pattern:** direct answer → how it works → example → limit or trade-off.

> **"What is a firewall?"**
>
> *Weak:* "It's a device that blocks hackers."
>
> *Strong:* "It controls traffic between networks according to rules. A stateful one tracks connections, so replies are allowed automatically. For example, I'd let the internet reach only 443 on a web server and deny the rest. It can't tell whether an allowed HTTPS request contains an attack, so you need application security behind it."

**When you don't know:**

> "I haven't worked with that. From the name, I'd guess it's related to X, because... I'd check it by..."

This is a *good* answer. Interviewers often ask until you reach your limit, deliberately. Bluffing is the one real failure, because a bluffing analyst is dangerous.

**When stuck on a scenario, ask first:** Is it production? Who is affected? What changed? What access do I have? Then think aloud: "I'd check A first, because it's quick and rules out half the causes."

**Common mistakes:** answering a different question, listing tools instead of reasoning, speaking for five minutes without pause, criticising former colleagues, and saying "hack" about things you had no permission to do.

---

## 6. Behavioural questions

**STAR:** Situation, Task, **Action** (most of the time), Result. Say "I", not only "we".

Prepare true stories, from studies, work, sport or family, for these:

| Question | What they want to see |
|---|---|
| Tell me about yourself | Present → past → why here. 60–90 seconds |
| Why security? | A specific moment, not "it's a growing field" |
| A mistake you made | Honesty, repair, and a *changed habit* |
| A conflict in a team | Listening, and focusing on facts |
| Learning something hard quickly | Your method |
| Doing the right thing when it was hard | Integrity |
| Why us? | One true, specific thing about them |
| Weakness | Real, not fatal, and what you do about it |
| Where in five years? | Direction, and realistic |

**"Tell me about yourself", a frame:**

> "I'm finishing / working in [...]. I got interested in security when [specific moment]. Over the last [...] months, I've followed a structured plan: I built a home lab, hardened a Linux server, and wrote a full assessment of a practice web application, which is on my GitHub. I most enjoyed [...]. I'm looking for a [role], and your team interests me because [specific]."

**Ethics questions are tests.** "You find a colleague's password on a note." "A friend asks you to check if their partner's phone can be accessed." The answer is always: no access without permission, don't use it, report or refuse, explain why.

---

## 7. Practical tests

| Task | Prepare by |
|---|---|
| Find something in a log | `grep`, `awk`, `sort`, `uniq -c` without looking things up |
| Short script | Read a file, use a regex, count with a dictionary |
| Read scan output | Say what stands out, and what's missing |
| Review code | Exercises in [Chapter 6](06-web-security.md#13-code-review-practice) |
| Draw a secure network | DMZ, segments, default deny, logging |
| Write a finding | Template in [Chapter 7](07-vulnerability-management.md#9-reporting) |
| Subnet on paper | One a day for two weeks |

**Coding tasks to be able to write in 15 minutes** (Python):

1. Count failed logins per IP and show the top 5
2. Check whether TCP ports on your own machine are open
3. Check whether an IP is inside a network (`ipaddress`)
4. Hash every file in a folder and report changes since last time
5. Find all IP addresses in a text and remove duplicates
6. Check password strength, and explain why length matters most

Finished versions of 1 and 2 are in [notes/scripts](../notes/scripts/). For 4, `hash_manifest.py` there makes the list of hashes, and adding the comparison with an earlier list is your task. Write yours first.

A solution for number 3, since it looks simple but is often done wrongly with text comparison:

```python
import ipaddress


def is_inside(address, network):
    return ipaddress.ip_address(address) in ipaddress.ip_network(network)


print(is_inside("192.168.5.77", "192.168.4.0/22"))   # True
print(is_inside("192.168.8.1", "192.168.4.0/22"))    # False
```

**In any practical test:** read the whole task, say what you assume, get a simple version working, *then* improve it. Mention errors you'd handle with more time.

---

## 8. Cross-topic scenarios

Real questions mix chapters. Try each aloud for two minutes before opening.

**1. "Secure this: one Linux web server, one database, 20 staff, internet-facing."**
<details><summary>Model answer</summary>

I'd start with what matters most: customer data, and the site being up. **Network:** web server in a DMZ with only 443 open, the database on a private segment accepting only the web server. Administration through a VPN with MFA. **Servers:** minimal install, automatic updates, SSH keys, separate service accounts, systemd hardening. **Application:** parameterised queries, output encoding, server-side permission checks, dependency scanning. A limited database account. **Data:** TLS, encrypted backups, one copy offline, restores tested. **People:** SSO with MFA, joiner and leaver process. **Detection:** logs sent to another system, alerts for new admins and unusual logins. If I could do only three this week: MFA, patching and a tested backup.
</details>

**2. "A user clicked a link and typed their password into a fake site. They have just called you."**
<details><summary>Model answer</summary>

Thank them, because I want people to call. Take the address, time and what they entered. Reset the password, **end all sessions**, and check MFA devices, since changing the password alone leaves stolen sessions active. Check sign-in logs for unknown places, and look at mailbox forwarding rules and app consents. Find out whether the password was used elsewhere. Find other recipients of the message, remove it and block the address. Record it and follow the organisation's incident plan. Afterwards, look at prevention: passkeys would have made the password useless.
</details>

**3. "Explain how HTTPS, hashing and certificates work together when I download software."**
<details><summary>Model answer</summary>

The certificate lets my browser check that I'm talking to the real domain. TLS agrees a fresh key and encrypts, so nobody on the path can read or change the download. But if the *server* was compromised, TLS happily delivers a bad file. A hash on the same page doesn't help then, because the attacker changes it too. A **signature** does: the vendor signs the hash with a private key kept elsewhere, and my system checks it with a public key it already trusts. Package managers do precisely this.
</details>

**4. "Our developers use `chmod 777`, root containers and one shared AWS key. Where do you begin?"**
<details><summary>Model answer</summary>

By risk and by effort. The shared AWS key first: it works from anywhere in the world, and nobody can tell who used it. Find where it is used, replace it with roles and SSO, rotate, then delete it, and check the audit log for strange use. Next, root containers: set a non-root user in the shared base image, so one change fixes many. Then 777: find out which permission was really missing and set the right group. I'd ask why each shortcut exists, give them a template that's *easier* than the bad way, and add a check in the pipeline so it doesn't come back.
</details>

**5. "Two servers can't talk to each other after a firewall change. The change was 'only a small one'."**
<details><summary>Model answer</summary>

What exactly changed, when, and can it be rolled back? If production is down, roll back first and investigate after. Then test: ping, `nc -vz HOST PORT`. Timeout points to a drop, and refused points to the service. Check rule order, because a new deny may be above the old allow. Check both directions if the firewall is stateless, then NAT, routes and the host's own firewall. Capture on both sides to see where packets stop. To prevent it: reviewed changes, a test plan and a rollback step.
</details>

**6. "How would you check that an ex-employee no longer has access?"**
<details><summary>Model answer</summary>

Start from the identity system: account disabled, sessions and refresh tokens ended. Then everything outside it: local accounts, SSH keys in `authorized_keys`, API keys and personal tokens they created, shared passwords they knew, cloud users, VPN certificates, code hosting, outside services, mail forwarding, physical badges. Search logs for any use after the leaving date. Transfer ownership of anything running under their name. If this took hours, the real finding is that offboarding needs automation and SSO.
</details>

**7. "Which log sources would you collect first with a small budget?"**
<details><summary>Model answer</summary>

Those that answer "who got in, and what did they do?" First identity: sign-ins and admin changes. Then domain controllers, endpoint protection, the VPN and firewall, cloud audit logs, email security. Then process creation on servers, and DNS. I'd avoid collecting everything, since volume costs money and hides signals. For each source I'd name one question it answers and one alert it supports. And I'd protect them: a separate system, limited deletion, correct time.
</details>

**8. "Convince a manager to pay for MFA in one minute."**
<details><summary>Model answer</summary>

"Today, one stolen password opens our email and files from anywhere in the world. People reuse passwords, and stolen ones are sold in bulk. MFA means a password alone isn't enough. Our current licence may already include it, so the cost is mainly two weeks of rollout and some helpdesk time. Compare that with a week of downtime and informing our customers. I suggest starting with administrators and finance this month, then everyone. Can I have your approval for the first step?"
</details>

---

## 9. Rapid fire: 60 questions

Cover the right side. Aim for five seconds each.

| # | Question | Answer |
|---|---|---|
| 1 | SSH port? | 22 |
| 2 | Kerberos port? | 88 |
| 3 | LDAPS port? | 636 |
| 4 | RDP port? | 3389 |
| 5 | SMB port? | 445 |
| 6 | DNS uses TCP when? | Large answers, zone transfers |
| 7 | Usable hosts in /27? | 30 |
| 8 | Mask for /20? | 255.255.240.0 |
| 9 | Protocol number of TCP? | 6 |
| 10 | ARP works at which layer? | Between 2 and 3, on the local network |
| 11 | Closed port reply? | RST |
| 12 | Address 169.254.x.x means? | DHCP failed (or link-local) |
| 13 | Record type for mail? | MX |
| 14 | Round trips in a new TLS 1.3 handshake? | One |
| 15 | Port of ping? | None |
| 16 | `chmod 640`? | `rw-r-----` |
| 17 | SUID octal? | 4000 |
| 18 | Where are Linux hashes? | `/etc/shadow` |
| 19 | Signal 9? | KILL |
| 20 | Show listening ports? | `ss -tulpn` |
| 21 | UID of root? | 0 |
| 22 | Find SUID files? | `find / -perm -4000` |
| 23 | Cron fields? | Minute, hour, day, month, weekday |
| 24 | PID 1 is usually? | systemd |
| 25 | Container isolation uses? | Namespaces and cgroups |
| 26 | Successful Windows logon? | 4624 |
| 27 | Failed Windows logon? | 4625 |
| 28 | Log cleared? | 1102 |
| 29 | Logon type for RDP? | 10 |
| 30 | New service event in the System log? | 7045 |
| 31 | AD database file? | `NTDS.dit` |
| 32 | Golden ticket needs which key? | krbtgt |
| 33 | Security boundary in AD? | Forest |
| 34 | LAPS does? | Unique local admin passwords |
| 35 | Kerberos clock tolerance? | 5 minutes |
| 36 | Is AES symmetric? | Yes |
| 37 | Mode you must never use? | ECB |
| 38 | Store passwords with? | Argon2id |
| 39 | Sign with which key? | Private |
| 40 | Is Base64 encryption? | No |
| 41 | Forward secrecy comes from? | Ephemeral keys |
| 42 | HMAC gives non-repudiation? | No |
| 43 | Is a JWT payload secret? | No |
| 44 | SQL injection fix? | Parameterised queries |
| 45 | XSS main fix? | Context-aware output encoding |
| 46 | CSRF fix? | Token and SameSite |
| 47 | IDOR fix? | Ownership check on the server |
| 48 | Cloud metadata address? | 169.254.169.254 |
| 49 | Origin is? | Scheme, host, port |
| 50 | OWASP 2025 number one? | Broken Access Control |
| 51 | 401 vs 403? | Not logged in, not allowed |
| 52 | RPO? | Maximum data loss |
| 53 | RTO? | Maximum downtime |
| 54 | ALE = ? | SLE × ARO |
| 55 | NIST CSF 2.0 new function? | Govern |
| 56 | STRIDE T? | Tampering |
| 57 | OIDC adds what to OAuth? | Identity |
| 58 | KEV means? | Known to be exploited |
| 59 | CWE-89? | SQL injection |
| 60 | Critical CVSS from? | 9.0 |

---

## 10. The 30-day plan

Use this in the month before interviews. About 1.5 to 2 hours a day.

| Days | Focus | Daily output |
|---|---|---|
| 1–4 | Chapter 1 | 8 questions aloud, 1 subnet, the "open a website" answer recorded |
| 5–8 | Chapter 2 | 8 questions, 1 Linux task at the terminal |
| 9–12 | Chapter 3 | Draw Kerberos from memory each day |
| 13–15 | Chapter 4 | 8 questions, 1 "which tool?" decision |
| 16–18 | Chapter 5 | 1 scenario, 1 threat model |
| 19–22 | Chapter 6 | 2 code reviews, 1 vulnerability in five steps |
| 23–24 | Chapter 7 | Prioritise 5 findings, explain why |
| 25–26 | CV, 3 project stories, STAR stories | Record and listen |
| 27–28 | Two full mock interviews | Write down every weak answer |
| 29 | Only the weak answers | |
| 30 | Revision sheets, rest | |

**How to practise so it stays:**

1. **Aloud**, not in your head. They are different skills.
2. **Record yourself.** It's uncomfortable and works better than anything else.
3. **Spaced repetition:** repeat a missed question after 1, 3 and 7 days.
4. **Explain to someone who isn't technical.** If they understand, you do too.

**Mark each answer:** 0 = couldn't, 1 = partly, 2 = clear and correct, 3 = also gave an example and a trade-off. Aim for an average of 2 before applying, and don't wait for perfection.

---

## 11. On the day

**Before:** read about the company and any recent news on it. Reread your own CV. Test camera and microphone. Have water, paper and a pen.

**During:** let them finish the question. Taking five seconds to think is fine. Draw if it helps. If you notice a mistake, correct it: "Actually, I said X. It's Y." That earns respect.

**Good questions to ask them:**

- What does a good first six months look like in this role?
- What kind of problems took most of the team's time last month?
- How do new people learn here?
- What would you improve in the team if you could?

**After:** write down every question while you remember it. Look up what you missed. Send a short thank-you. If rejected, ask politely for one piece of advice, and apply again later. Most people get several rejections before the first yes.

---

## Final check before applying

- [ ] I can explain what happens when a website opens, at three levels of detail
- [ ] I can draw Kerberos and say which key each attack uses
- [ ] I can subnet on paper
- [ ] I can write the log script in 15 minutes
- [ ] I can review 10 lines of code and find the main flaw
- [ ] I can explain one vulnerability in five steps, ending with the fix
- [ ] I can order five findings and defend my order
- [ ] I have three project stories with a real problem in each
- [ ] Everything on my CV is true and I can talk about it for two minutes
- [ ] I've done at least two mock interviews aloud
