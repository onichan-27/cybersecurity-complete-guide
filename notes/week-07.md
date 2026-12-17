# Week 7: Principles, risk and identity

Previous: [Week 6](week-06.md) · [Index](README.md) · Next: [Week 8](week-08.md)

---

## Session 1: The CIA triad and controls

**Goal:** describe any security problem in precise words.

### Notes

```mermaid
flowchart TD
    S["Security goals"] --> C["Confidentiality<br/>only the right people can read it"]
    S --> I["Integrity<br/>it has not been changed"]
    S --> A["Availability<br/>it works when needed"]
```

Security protects three properties:

| Property | Question | Broken when | Protected by |
|---|---|---|---|
| **Confidentiality** | Can only the right people read it? | A customer list leaks | Encryption, access control |
| **Integrity** | Is it correct and unchanged? | Someone alters a bank detail | Hashes, signatures, permissions |
| **Availability** | Can people use it when needed? | Ransomware locks the files | Backups, spare capacity |

One incident can break several. Ransomware blocks availability, and modern gangs also steal the data first, which breaks confidentiality.

**Controls** are what you put in place. Sort them two ways.

By **what they do**:

| Type | Example |
|---|---|
| Preventive | MFA, firewall, door lock |
| Detective | Logs, alerts, cameras |
| Corrective | Restoring a backup, patching |

By **how they work**: *technical* (software and hardware), *administrative* (policies, training) and *physical* (locks, guards).

**Defence in depth** means several layers, so one failure is not a disaster. A password leak matters less with MFA. An MFA bypass matters less if an alert fires.

### Lab

For each, name the broken property and one preventive, one detective and one corrective control:

1. A laptop with patient records is stolen.
2. A website is flooded with traffic.
3. An employee changes their own salary record.

<details><summary>Example answers</summary>

| # | Property | Preventive | Detective | Corrective |
|---|---|---|---|---|
| 1 | Confidentiality | Full-disk encryption | Missing-device report | Remote wipe |
| 2 | Availability | Traffic filtering service | Traffic alert | Block sources, add capacity |
| 3 | Integrity | Separate the roles that enter and approve | Audit log review | Restore the correct value |

</details>

---

## Session 2: Risk

**Goal:** explain why not every weakness deserves the same attention.

### Notes

| Term | Meaning | Example |
|---|---|---|
| Asset | Something of value | Customer database |
| Threat | Something that could cause harm | Criminal group |
| Vulnerability | A weakness | Unpatched server |
| Likelihood | How probable harm is | High if it faces the internet |
| Impact | How bad it would be | Fines, lost customers |
| **Risk** | Likelihood and impact together | High |

No asset of value, or no realistic threat, means little risk, even with a frightening vulnerability. A critical flaw on an isolated test machine can matter less than a medium flaw on the payment server.

A simple matrix:

| | Low impact | Medium impact | High impact |
|---|---|---|---|
| **High likelihood** | Medium | High | Critical |
| **Medium likelihood** | Low | Medium | High |
| **Low likelihood** | Low | Low | Medium |

**Four responses to a risk:**

| Response | Example |
|---|---|
| Reduce | Patch it, add MFA |
| Transfer | Insurance, or an outsourced service |
| Avoid | Switch off the risky feature |
| Accept | Write down that the cost of fixing is not worth it, and who decided |

Accepting must be a recorded decision by someone with authority. Ignoring is not accepting. The risk that is left after your controls is the **residual risk**.

### Lab: your home risk list

Make a table with ten rows: asset, threat, vulnerability, likelihood, impact, risk, response, control. Include your router, phone, main email account, backups and your lab VMs. Then do the highest one today.

### Check yourself

1. Why is your main email account probably a high-impact asset?
2. Which response is cyber insurance?

<details><summary>Answers</summary>

1. Password resets for most other accounts go there.
2. Transfer. The harm still happens, but someone else shares the cost.

</details>

---

## Session 3: Proving who you are

**Goal:** judge how strong a login process is.

### Notes

```mermaid
flowchart LR
    A["Identification<br/>who do you say you are?"] --> B["Authentication<br/>prove it"] --> C["Authorisation<br/>what may you do?"] --> D["Accounting<br/>what did you do?"]
```

Four steps, often confused:

1. **Identification:** "I am student." (a claim)
2. **Authentication:** "Here is my proof."
3. **Authorisation:** "You may read this but not change it."
4. **Accounting:** "Here is the record of what you did."

**Factors:** something you **know** (password), **have** (phone, security key) or **are** (fingerprint). Two passwords are still one factor. MFA needs two *different* kinds.

**Not all MFA is equal**, weakest first:

| Method | Weakness |
|---|---|
| SMS code | Number can be hijacked, or the code phished |
| App code | Can be typed into a fake site |
| Push approval | Users tired of prompts press Approve. Number matching helps |
| Security key or passkey | Tied to the real site's address, so a fake site gets nothing |

Any MFA is far better than none.

**Good password practice now:** long and unique, stored in a password manager, checked against known leaked passwords, and changed when there is evidence of compromise rather than every 60 days. Forced changes lead to `Summer2026!`, then `Autumn2026!`.

**Single sign-on (SSO)** uses one login for many services. It is easier to protect and to switch off when someone leaves, but that one account becomes very valuable.

### Lab

1. Install a password manager and move your five most important accounts into it.
2. Turn on MFA for your email, GitHub and bank.
3. Save recovery codes offline.

### Check yourself

1. Is a password plus a security question MFA?
2. Why do passkeys resist phishing?

<details><summary>Answers</summary>

1. No. Both are things you know.
2. The browser only uses the key for the website address it was created for.

</details>

---

## Session 4: Authorisation and least privilege

**Goal:** give one user exactly one power.

### Notes

**Least privilege:** every person and program gets only the rights it needs, for only as long as it needs them. **Role-based access control (RBAC)** gives rights to roles, such as "Support", and puts people in roles. That is easier to review than rights given to each person.

**Separation of duties:** no single person can complete a sensitive action alone. The person who requests a payment cannot approve it.

**How each one fails:**

- *Authentication fails:* an attacker logs in as Amir with a stolen password.
- *Authorisation fails:* Amir logs in properly, changes `id=5` to `id=6` in the address bar, and sees Bela's invoice. This is broken access control, the top item in the OWASP Top 10. You will exploit and fix it in week 14.

### Lab: one sudo rule (Ubuntu)

1. Take a snapshot.
2. Run `sudo visudo -f /etc/sudoers.d/amir` and add:

   ```
   amir ALL=(root) /usr/bin/systemctl restart ssh
   ```

3. Test as amir (`sudo -iu amir`):

   ```bash
   sudo -l
   sudo systemctl restart ssh
   sudo cat /etc/shadow
   ```

   The last one must be refused.

**Why exact commands matter.** Suppose you allowed `less` or `vim` instead. Both can start a shell from inside themselves, and that shell would be root. A rule that looks tiny can give everything away. Week 22 uses exactly this.

### Check yourself

1. What is wrong with `amir ALL=(root) /usr/bin/vim /etc/hosts`?

<details><summary>Answer</summary>

Vim can run shell commands, so amir could get a root shell. `sudoedit /etc/hosts` is the safer way to allow editing one file.

</details>

---

## Session 5: Script and review

### Script task

Report every account on Ubuntu that can log in to a shell:

```bash
awk -F: '$7 !~ /(nologin|false|sync)$/ { print $1, $3, $7 }' /etc/passwd
```

`-F:` splits on colons, `$7` is the shell, and `!~` means "does not match". Extend it into a script that also warns about any account other than root with user ID 0:

```bash
awk -F: '$3 == 0 && $1 != "root" { print "WARNING:", $1 }' /etc/passwd
```

### Write-up

In your notes, explain authentication and authorisation to a friend using a hotel: checking in at reception, and what your key card opens.

### Week review

1. Classify a backup by what it does.
2. What is the difference between a threat and a vulnerability?
3. What are the four responses to risk?
4. Name the four steps, from identification to accounting.

**Pass this week when:** you can classify any control by type and by the CIA property it protects, and give one example each of authentication and authorisation failing.
