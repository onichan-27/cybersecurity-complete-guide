# Week 12: Vulnerability assessment

Previous: [Week 11](week-11.md) · [Index](README.md) · Next: [Week 13](week-13.md)

---

## Session 1: CVE, CWE and CVSS

**Goal:** read a vulnerability record and explain it.

### Notes

| Name | Identifies | Example |
|---|---|---|
| **CVE** | One specific flaw in one product | CVE-2021-44228 (Log4Shell) |
| **CWE** | A *type* of weakness | CWE-89, SQL injection |
| **CVSS** | A severity score, 0.0 to 10.0 | 9.8 critical |

| Score | Rating |
|---|---|
| 0.1–3.9 | Low |
| 4.0–6.9 | Medium |
| 7.0–8.9 | High |
| 9.0–10.0 | Critical |

**Reading a vector** (version 3.1): `AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H` scores 9.8.

| Part | Question | Here |
|---|---|---|
| AV | Attack from where? | Network |
| AC | How complex? | Low |
| PR | Privileges needed? | None |
| UI | Must a user do something? | No |
| S | Does it affect beyond the component? | Unchanged |
| C / I / A | Effect on each CIA property? | High for all |

In words: anyone on the network can fully take it over, with no login and no click. CVSS 4.0 exists too, with a slightly different vector, so check which version you are reading.

### Lab

Look up CVE-2021-44228 and one CVE from this month on the NVD website. For each, write the affected versions, the vector in plain words, the CWE and the fix.

### Check yourself

1. Which is worse, all else equal: `AV:N` or `AV:L`?

<details><summary>Answer</summary>

`AV:N`. It can be attacked across a network. `AV:L` needs local access.

</details>

---

## Session 2: Severity is not risk

**Goal:** put ten findings in the right order.

### Notes

CVSS describes the flaw in general. It knows nothing about **your** system. Ask:

1. **Is it being exploited?** CISA publishes a list of Known Exploited Vulnerabilities (KEV). Being on it is a strong reason to act now.
2. **How likely is exploitation?** EPSS estimates the probability in the next 30 days.
3. **Can attackers reach it?** Internet-facing or deep inside?
4. **What does it protect?** Payment data or a lunch menu?
5. **Is something already reducing it?** Such as a firewall or a disabled feature.

### Exercise: order these

| | Finding | CVSS | Context |
|---|---|---|---|
| A | Remote code execution | 9.8 | Isolated test machine, no data |
| B | Login bypass | 7.5 | Internet-facing customer portal, on the KEV list |
| C | Information leak | 5.3 | Internal wiki |
| D | Remote code execution | 8.8 | Internal payroll server, login needed |

<details><summary>Suggested order</summary>

B, D, A, C. B is reachable by everyone and is being exploited now. D guards sensitive data and many insiders could reach it. A is serious but isolated. You could defend a different order. What matters is the reasoning.

</details>

---

## Session 3: Running a scanner

**Goal:** a completed scan that you understand.

### Notes

A scanner finds services, compares them with a database, and reports matches.

| | Unauthenticated | Authenticated |
|---|---|---|
| View | Outsider | Logged in to the system |
| Finds | What is exposed | Missing patches, weak settings |
| False positives | More | Fewer |

### Lab (Kali)

**Option A, OpenVAS/Greenbone.** Check it installs on ARM64 and has enough memory. The first feed download can take hours, so start it the evening before.

```bash
sudo apt install -y gvm
sudo gvm-setup
sudo gvm-check-setup
```

Setup prints an admin password. Save it. Start with `sudo gvm-start`, open the local web page, and scan **only Ubuntu**.

**Option B, by hand.** If it will not install, you lose nothing important:

```bash
sudo nmap -sV -p- -oA versions UBUNTU_ADDRESS
searchsploit openssh
```

Look each version up on NVD and on Ubuntu's security pages.

Record at least five findings, including informational ones. Add an old service to Ubuntu if you need more to look at, and remove it later.

### Check yourself

1. Why could a scan damage a real system, and what would you agree beforehand?

<details><summary>Answer</summary>

Probes can crash fragile services or fill logs. Agree scope, time window, contact person and how to stop.

</details>

---

## Session 4: Validating findings

**Goal:** prove or disprove three findings.

### Notes

```mermaid
flowchart TD
    A["Scanner finding"] --> B{"Does the installed package<br/>include the fix?"}
    B -->|Yes| F["False positive:<br/>write down the evidence"]
    B -->|No| C{"Is the affected<br/>feature in use?"}
    C -->|No| L["Lower priority:<br/>note the reason"]
    C -->|Yes| R["Real finding:<br/>report it"]
```

| | Scanner says vulnerable | Scanner says fine |
|---|---|---|
| **Really vulnerable** | True positive | **False negative** (dangerous) |
| **Really fine** | False positive (wastes time) | True negative |

**Backporting is the classic false positive.** Ubuntu fixes a flaw but keeps the old version number. The scanner sees the old number and raises an alarm. Check the package instead:

```bash
dpkg -l openssh-server
apt changelog openssh-server | grep -i CVE | head
```

If the changelog lists the CVE, it is fixed.

**Ways to validate**, safest first: check version and changelog, check the setting, confirm the behaviour by hand, then use a safe test in a lab. You rarely need to run a full exploit.

### Lab

For three findings, fill in:

```
Title:
Affected system:
Evidence (command and output):
True or false positive, and why:
Severity, and real risk here:
Fix:
How to check that the fix worked:
```

**Common mistake:** pasting scanner output as a report. Anyone can run a scanner. Your value is the checking and the advice.

---

## Session 5: Script and review

### Script task

Save your findings as `findings.csv` with the columns `title,severity,host`. Sort by severity and not by alphabet, because "Critical" < "High" < "Low" < "Medium" in alphabetical order is wrong:

```python
import csv

ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}

with open("findings.csv", newline="", encoding="utf-8") as handle:
    rows = list(csv.DictReader(handle))

rows.sort(key=lambda row: ORDER.get(row["severity"].lower(), 99))
for row in rows:
    print(f"{row['severity']:<10}{row['host']:<18}{row['title']}")
```

Then add a count per severity with `Counter`.

### Week review

1. CVE or CWE: "SQL injection in general"?
2. Read `AV:L/AC:L/PR:L/UI:N` aloud in plain words.
3. Why can a 7.5 come before a 9.8?
4. What is backporting?

**Pass this week when:** you have three findings, each with evidence, risk and a fix, and can explain a CVSS vector.
