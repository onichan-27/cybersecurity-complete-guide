# Chapter 5: Security concepts, identity and governance

Previous: [Cryptography](04-cryptography.md) · [Handbook index](README.md) · Next: [Web application security](06-web-security.md)

This is where candidates sound either like a textbook or like a colleague. The difference is using the terms to make a *decision*. Each section here ends with how you would apply it.

**Contents:** [1 Thinking in risk](#1-thinking-in-risk) · [2 Design principles](#2-secure-design-principles) · [3 Threat modelling](#3-threat-modelling) · [4 Authentication](#4-authentication-in-depth) · [5 Authorisation](#5-authorisation-models) · [6 OAuth, OIDC, SAML](#6-oauth-openid-connect-and-saml) · [7 Attack models](#7-describing-attacks-kill-chain-and-attck) · [8 Cloud](#8-cloud-security-foundations) · [9 Resilience](#9-resilience-backup-and-recovery) · [10 Governance](#10-governance-standards-and-law) · [Interview questions](#interview-questions) · [Revision sheet](#revision-sheet)

---

## 1. Thinking in risk

```mermaid
flowchart LR
    T["Threat<br/>attacker with a leaked password"] -->|uses| V["Vulnerability<br/>VPN has no MFA"]
    V -->|"leads to"| E["Event<br/>reaches internal systems"]
    E -->|causes| I["Impact<br/>data loss and fine"]
    C["Control: MFA"] -.->|reduces| V
```

> **Risk = the likelihood that a threat uses a vulnerability, and the impact if it does.**

A complete risk statement has four parts. Practise saying it like this:

> "Because **the VPN has no MFA** (vulnerability), **an attacker with a leaked password** (threat) could **reach internal systems** (event), leading to **customer data loss and a regulatory fine** (impact)."

Compare that with "no MFA = high risk". The full version tells a manager what could actually happen.

### Putting a number on it

| Term | Formula | Example |
|---|---|---|
| Single loss expectancy (SLE) | Asset value × share lost | 500,000 × 40% = 200,000 |
| Annual rate of occurrence (ARO) | Times per year | Once in 5 years = 0.2 |
| Annual loss expectancy (ALE) | SLE × ARO | 200,000 × 0.2 = **40,000 a year** |

Suppose MFA costs 10,000 a year and reduces the rate to 0.02. The new ALE is 4,000. You save 36,000 for 10,000, so it is worth doing. A control costing 60,000 a year for the same result would not be.

Then say what every professional knows: *the inputs are estimates*. The value is in making assumptions visible, not in false precision.

**Inherent risk** is before controls, and **residual** is after. **Appetite** is how much risk the organisation is willing to take. Security *advises*, and the business **owner accepts**, in writing, with a review date.

---

## 2. Secure design principles

| Principle | In practice | When ignored |
|---|---|---|
| **Least privilege** | A reporting tool has read access only | One flaw gives full control |
| **Defence in depth** | WAF, safe code, limited database account | One failure is total |
| **Fail closed** | If the permission service is down, refuse | An outage becomes open access |
| **Separation of duties** | The person who writes code doesn't approve it | One insider can do everything |
| **Secure by default** | Storage is private until someone opens it | Forgetting means exposure |
| **Complete mediation** | Check every request, not just the first | Access continues after removal |
| **Economy of mechanism** | Simple systems | Nobody understands the rules |
| **Open design** | Security doesn't rely on secrecy of the method | Discovery breaks it |
| **Attack surface reduction** | Turn off unused features | Unknown doors |
| **Assume breach** | Segment, log, practise recovery | Panic when it happens |

**Fail open or closed?** There is no universal answer. A login system fails closed. A fire exit fails **open**, because life comes before property. A bank's fraud check might allow small payments and hold large ones. Explaining the trade-off is the point of the question.

**Security through obscurity** is bad as the *only* protection. As an additional layer, hiding version numbers does no harm.

---

## 3. Threat modelling

Find design problems before code exists. Four questions:

1. What are we building?
2. What can go wrong?
3. What will we do about it?
4. Did we do a good job?

**STRIDE** helps with the second:

| Letter | Threat | Breaks | Typical control |
|---|---|---|---|
| **S** | Spoofing | Authentication | MFA, certificates |
| **T** | Tampering | Integrity | Signatures, permissions |
| **R** | Repudiation | Accountability | Protected logs |
| **I** | Information disclosure | Confidentiality | Encryption, access control |
| **D** | Denial of service | Availability | Rate limits, scaling |
| **E** | Elevation of privilege | Authorisation | Server-side checks |

### Worked example: "forgot password"

```mermaid
flowchart TD
    U["User"] -->|email address| A
    subgraph TB["Trust boundary"]
        A["Web app"] --> D[("Token database")]
    end
    A -->|reset link| P["Email provider"]
    P --> M["User's inbox"]
```

| STRIDE | What can go wrong | Decision |
|---|---|---|
| S | Someone resets another person's password by guessing the token | 128+ random bits, single use, 15 minutes |
| T | The email field is changed between request and reset | Tie the token to the account on the server |
| R | User denies asking for it | Log time and address, notify by email |
| I | "No such email" reveals who has an account | Same reply for all |
| I | The database leaks valid tokens | Store only a **hash** of the token |
| D | Attacker sends a victim thousands of emails | Limit per account and per address |
| E | Old sessions stay valid after the reset | End all sessions |

Learn this example. *"How would you design a secure password reset?"* is a very common question, and this table is the answer.

Draw the **trust boundaries** first. Most threats lie where data crosses one.

---

## 4. Authentication in depth

**Strength of factors:** security key or passkey > app with number matching > app code > SMS > password only.

**How passkeys (FIDO2/WebAuthn) work:**

1. At registration, the device creates a key pair for *this website*. The site stores only the public key.
2. At login, the site sends a random challenge.
3. The device checks the website's real address, asks for your fingerprint or PIN, and signs the challenge.
4. The site verifies with the public key.

```mermaid
sequenceDiagram
    participant U as User
    participant D as Device (private key)
    participant W as Website (public key)
    W->>D: Random challenge
    D->>D: Check the real website address
    D->>U: Fingerprint or PIN?
    U-->>D: Confirmed
    D->>W: Signed challenge
    Note over W: Verifies with the public key
```

| Attack | Why it fails |
|---|---|
| Phishing | The key belongs to the real domain. A fake domain has no matching key |
| Database leak | Only public keys are stored |
| Replay | Each challenge is new |
| Credential stuffing | Nothing is reused |

**How MFA is beaten in practice**, with defences:

| Method | Defence |
|---|---|
| A fake site passes the password and code on in real time, then keeps the **session cookie** | Passkeys, device-bound sessions |
| Sending push prompts until the user gives in | Number matching, limits, training |
| Taking over the phone number | Don't use SMS |
| Persuading the helpdesk to reset MFA | Strict identity checks for resets |
| Old protocols that do not support MFA | Turn them off |

**Password policy today**, in line with NIST guidance: length over complexity, allow long phrases and pasting, check against leaked passwords, no forced periodic change without a reason, and limit attempts.

**FAR and FRR** in biometrics: false *acceptance* lets in the wrong person, and false *rejection* refuses the right one. Lowering one raises the other. Where they are equal is the **crossover error rate**, used to compare systems.

---

## 5. Authorisation models

| Model | Who decides | Example | Weakness |
|---|---|---|---|
| **DAC** | The owner | File sharing | Owners make mistakes |
| **MAC** | Central policy with labels | Military, SELinux | Rigid |
| **RBAC** | Role | "Support can view tickets" | Too many roles over time |
| **ABAC** | Attributes and context | "Doctors may see *their own ward's* patients, *on shift*, from *a managed device*" | Complex to test |
| **ReBAC** | Relationships | "Editors of a folder can edit its files" | Needs a graph |

Classic formal models, if asked: **Bell–LaPadula** protects confidentiality ("no read up, no write down"). **Biba** protects integrity ("no read down, no write up").

**Identity lifecycle: joiner, mover, leaver.** Movers are the weak point. People collect access as they change jobs, and nobody removes the old (**privilege creep**). Controls: access from HR data, regular reviews by managers, automatic expiry.

**Privileged access management (PAM):** passwords in a vault, **just-in-time** rights for an hour instead of for ever, approval, session recording, and a **break-glass** account for emergencies, sealed and with an alert on use.

---

## 6. OAuth, OpenID Connect and SAML

Many candidates confuse these three.

| | Purpose | Format | Typical use |
|---|---|---|---|
| **OAuth 2.0** | **Authorisation**: let an app act for you | Access token | "Let this app read my calendar" |
| **OpenID Connect** | **Authentication**, built on OAuth | ID token (JWT) | "Sign in with..." |
| **SAML 2.0** | Authentication and attributes | Signed XML | Company single sign-on |

**The hotel example:** OAuth gives you a key card that opens a room. The door doesn't know who you are, only that the card is valid. OpenID Connect adds an ID card.

**Authorisation code flow with PKCE:**

```mermaid
sequenceDiagram
    participant U as User's browser
    participant A as App
    participant L as Login server
    Note over A: Creates a verifier and its hash (challenge)
    A->>U: Redirect with challenge, state and redirect address
    U->>L: User logs in and agrees
    Note over L: The app never sees the password
    L-->>U: Redirect back with a short-lived code
    U->>A: Code and state
    A->>L: Code and verifier
    L-->>A: Tokens
```

| Part | Stops |
|---|---|
| `state` | CSRF on the return |
| PKCE | Use of a stolen code, since the thief lacks the verifier |
| Exact redirect address | Codes sent to an attacker's site |
| Code instead of token in the URL | Tokens in history and logs |
| `nonce` (OIDC) | Replay of an ID token |

**Consent phishing:** an attacker registers a harmless-looking app and asks users to approve access to their email. No password is stolen and MFA does not help, because the user really logged in. **Defence:** only approved apps, and reviews of existing consents.

---

## 7. Describing attacks: kill chain and ATT&CK

```mermaid
flowchart TD
    A["1. Recon-<br/>naissance"] --> B["2. Weapon-<br/>isation"] --> C["3. Delivery"] --> D["4. Exploit-<br/>ation"] --> E["5. Install-<br/>ation"] --> F["6. Command<br/>and control"] --> G["7. Actions on<br/>objectives"]
```

| | Cyber Kill Chain | MITRE ATT&CK |
|---|---|---|
| Shape | Seven steps in a line | Matrix of tactics and techniques |
| Good for | Explaining to management | Detailed detection work |
| Weakness | Assumes an order and an outside attacker | Large, not a checklist |

**Kill chain:** Reconnaissance → Weaponisation → Delivery → Exploitation → Installation → Command and control → Actions on objectives. The idea: break *any* link and the attack stops.

**Pyramid of Pain.** What does it cost the attacker when you block something?

| Blocked | Cost to the attacker |
|---|---|
| File hash | Nothing. Change one byte |
| IP address | Minutes |
| Domain name | Hours |
| Tool | Days |
| **Behaviour** | They must learn a new way to work |

```mermaid
flowchart BT
    H["File hashes: trivial to change"] --> I["IP addresses: minutes"]
    I --> D["Domain names: hours"]
    D --> T["Tools: days"]
    T --> B["Behaviour: hardest to change"]
```

That is why good defenders invest in behaviour rather than lists.

**Attacker types:** criminals (money), states (espionage, disruption), insiders (access already), activists (attention), opportunists (whatever is open). Most organisations are mainly hit by opportunistic crime through basic gaps. Saying so shows judgement.

**Terms for testing:**

| Type | Goal |
|---|---|
| Vulnerability assessment | Find as many weaknesses as possible |
| Penetration test | Prove what can be done within a scope |
| Red team | Test detection and response with a realistic goal, often unannounced |
| Purple team | Attackers and defenders improve detection together |
| Bug bounty | Continuous outside research, paid by result |
| Audit | Compare with a standard |

Black, grey and white box mean none, some, or full knowledge.

---

## 8. Cloud security foundations

**Shared responsibility:**

| | IaaS (virtual machine) | PaaS (managed app, database) | SaaS (email service) |
|---|---|---|---|
| Data and who may access it | **You** | **You** | **You** |
| Application | You | You | Provider |
| Operating system | You | Provider | Provider |
| Physical | Provider | Provider | Provider |

**The top row never changes.** Most cloud incidents come from the customer's side: public storage, leaked keys, and permissions that are too wide.

**Identity is the new perimeter.** In the cloud, one API key can delete a whole company. What to know:

- Use **roles with temporary credentials**, not long-lived keys
- **Deny by default.** An explicit deny always wins in AWS IAM
- Protect the root account: MFA, no keys, never for daily work
- Separate accounts or subscriptions for production and testing

**Reading a policy:**

```json
{
  "Effect": "Allow",
  "Action": "s3:*",
  "Resource": "*"
}
```

Every action on every bucket. A reviewer asks: which actions, which bucket, from where? Better:

```json
{
  "Effect": "Allow",
  "Action": ["s3:GetObject"],
  "Resource": "arn:aws:s3:::reports-prod/*"
}
```

**The first five things to check in a new cloud account:** root MFA, audit logging on and protected, public storage, security groups open to `0.0.0.0/0` on admin ports, old or unused access keys.

**Infrastructure as code** lets you review and scan settings *before* they exist, and find **drift** later.

**DevSecOps, along the pipeline:**

| Stage | Check |
|---|---|
| Write | Secret scanning, training |
| Build | **SAST** (reads code), **SCA** (dependencies) |
| Test | **DAST** (tests the running app) |
| Deploy | Image and configuration scan, signing |
| Run | Monitoring, patching |

```mermaid
flowchart LR
    W["Write<br/>secret scanning"] --> B["Build<br/>SAST, SCA"] --> T["Test<br/>DAST"] --> D["Deploy<br/>image scan, signing"] --> R["Run<br/>monitoring, patching"]
    R -.->|"findings go back"| W
```

SAST sees all the code but not the environment, with many false positives. DAST sees real behaviour but only the parts it reaches. They complement each other.

---

## 9. Resilience, backup and recovery

```mermaid
flowchart LR
    B["Last good backup"] ---|"RPO: data you can lose"| X["Disaster"]
    X ---|"RTO: time you can be down"| R["Service restored"]
```

| Term | Question | Example |
|---|---|---|
| **RPO** | How much data can we lose? | 1 hour → back up at least hourly |
| **RTO** | How long can we be down? | 4 hours → needs a ready second system |
| **MTD** | When does the business die? | 3 days. RTO must be shorter |
| MTBF / MTTR | Time between failures / to repair | Reliability |

| Backup | Copies | Restore |
|---|---|---|
| Full | Everything | One set. Simple |
| Differential | Changes since the last **full** | Full + latest differential |
| Incremental | Changes since the last backup of **any** kind | Full + every incremental in order |

```mermaid
flowchart LR
    subgraph DI["Differential: restore 2 sets"]
        F1["Sunday full"] --> W1["Wednesday<br/>all changes since Sunday"]
    end
    subgraph IN["Incremental: restore 4 sets"]
        F2["Sunday full"] --> M["Monday"] --> T["Tuesday"] --> W2["Wednesday"]
    end
```

Example: full on Sunday, failure on Thursday morning. Differential: restore 2 sets (Sunday, Wednesday). Incremental: restore 4 (Sunday, Monday, Tuesday, Wednesday).

**Ransomware-ready backups:** an extra copy that cannot be changed (**immutable**) or is offline, **separate credentials** from the main domain, and **tested restores**. Ask any company: *"When did you last restore, and how long did it take?"*

**High availability is not backup.** If someone deletes a table, replication copies the deletion to the second server at once.

**Sites:** hot (ready now), warm (hours), cold (an empty room, days).

**BCP vs DRP:** business continuity keeps the *business* going, even with paper. Disaster recovery restores the *technology*. It starts with a **business impact analysis**.

---

## 10. Governance, standards and law

| Document | Says | Example |
|---|---|---|
| Policy | What and why. Mandatory | "Customer data must be encrypted" |
| Standard | Exactly what | "AES-256-GCM, TLS 1.2 or higher" |
| Procedure | Step by step | "How to turn on encryption in our database" |
| Guideline | Advice | "Prefer TLS 1.3" |

| Framework | What it is |
|---|---|
| **NIST CSF 2.0** | Voluntary structure with six functions: **Govern, Identify, Protect, Detect, Respond, Recover** |
| **ISO/IEC 27001** | A certifiable **management system** for security. Risk-based, continually improved |
| **ISO/IEC 27002** | Guidance on the controls |
| **CIS Controls** | A prioritised practical list. Best starting point for a small company |
| **CIS Benchmarks** | Exact settings for products |
| **PCI DSS** | Required by contract when handling payment cards |
| **SOC 2** | An auditor's report on a service provider's controls. Type I: design at one date. Type II: working over a period |
| **GDPR** | EU law on personal data. Serious breaches are normally reported to the authority within **72 hours** of becoming aware |

Many countries have their own privacy laws. Look up the one where you are applying, including its breach reporting rules. Interviewers notice.

**Compliance is not security.** An audit shows that certain controls existed. Attackers don't read certificates. But compliance does get budgets approved, and a wise security person uses that.

**Privacy ideas:** collect only what you need, use it only for the stated purpose, delete it on time. Data you don't hold can't be stolen.

**Third-party risk:** a supplier's weakness becomes yours. Before signing: what data do they get, what evidence do they have, how quickly must they tell you about a breach, and how do you get your data back at the end?

---

## Interview questions

### Level 1: Fundamentals

**1. Explain the CIA triad with a bank example.**
<details><summary>Answer</summary>

Confidentiality: only you and authorised staff see your balance. Integrity: nobody can change it wrongly. Availability: you can pay when you need to. Controls: encryption and access control; transaction checks and audit trails; redundant systems. They can conflict. Locking an account after failures protects confidentiality and hurts availability.
</details>

**2. Threat, vulnerability, risk?**
<details><summary>Answer</summary>

A vulnerability is a weakness, such as an unpatched server. A threat is what could use it, such as a ransomware group. Risk combines the likelihood of that with the impact. An unpatched machine with no network and no data has a vulnerability but little risk.
</details>

**3. Authentication vs authorisation?**
<details><summary>Answer</summary>

Authentication proves who you are. Authorisation decides what you may do. Authentication comes first. In HTTP, a failed authentication is 401 and a failed authorisation is 403.
</details>

**4. What is defence in depth?**
<details><summary>Answer</summary>

Several independent layers, so one failure isn't fatal. For a web app: secure code, a WAF, a limited database account, network segmentation, monitoring. The key word is independent. Two layers that rely on the same password are one layer.
</details>

**5. What is least privilege, and how do you enforce it?**
<details><summary>Answer</summary>

Each identity gets only what it needs, only for as long as needed. Enforce it with roles, default deny, just-in-time elevation, regular reviews, and removing rights that logs show are unused. It applies to services and API keys too, not just people.
</details>

**6. What is zero trust?**
<details><summary>Answer</summary>

Not trusting a request because of where it comes from. Each is checked for identity, device health and context, gets minimal access, and is checked again. It assumes the network is already compromised. It's a strategy reached step by step: usually strong identity and MFA first, then device checks, then segmentation.
</details>

**7. What is the difference between a vulnerability assessment and a penetration test?**
<details><summary>Answer</summary>

An assessment looks for as many weaknesses as possible and ranks them, mostly with tools plus checking. A penetration test exploits some, within agreed scope, to show real impact, including by combining them. Assessment is broad and frequent. A test is deep and occasional.
</details>

**8. RPO and RTO?**
<details><summary>Answer</summary>

RPO is the maximum data loss, measured in time, and sets how often you back up. RTO is the maximum downtime, and sets how you recover. Both come from the business, since lower values cost more.
</details>

**9. What is the difference between a policy and a procedure?**
<details><summary>Answer</summary>

A policy states what is required and why, approved by management. A procedure gives the exact steps. Between them, a standard sets specific requirements. "Must use MFA" is a policy. "How to register your key" is a procedure.
</details>

**10. Name the functions of the NIST Cybersecurity Framework 2.0.**
<details><summary>Answer</summary>

Govern, Identify, Protect, Detect, Respond, Recover. Govern was added in version 2.0 to put strategy, roles and supply chain at the centre. Many older sources list only five.
</details>

### Level 2: Follow-ups

**11. OAuth is used for login everywhere. So why say it isn't authentication?**
<details><summary>Answer</summary>

An OAuth access token says what may be accessed. It isn't made to tell the app *who* logged in or that they logged in just now. Apps that treated it as proof could be tricked with a token issued to another app. OpenID Connect adds an ID token with issuer, audience, subject and time, made for that purpose.
</details>

**12. A user has MFA but was still compromised. How?**
<details><summary>Answer</summary>

A fake site passing the login through in real time and taking the session cookie. Push fatigue. Malware stealing cookies from the browser. SIM swap. A helpdesk reset. A malicious app consent. An old protocol without MFA. I'd check sign-in logs to see which. Response includes ending sessions and not just changing the password. Passkeys solve the first.
</details>

**13. Give an example where security principles conflict.**
<details><summary>Answer</summary>

Medical systems. Least privilege says limit access to patient records, but an emergency doctor needs them now. A solution is break-glass access: allowed at once, but with a reason, an alert and a review afterwards. It replaces prevention with detection where availability matters most.
</details>

**14. Why is accepting risk a valid choice? Who does it?**
<details><summary>Answer</summary>

Removing all risk is impossible, and some fixes cost more than the likely loss. The owner of the business process accepts it, not the security team, in writing, knowing the facts, with a review date. My job is to make sure the decision is informed.
</details>

**15. RBAC or ABAC?**
<details><summary>Answer</summary>

RBAC when jobs are stable and you need easy audits. ABAC when access depends on context, such as region, time, device or data class. RBAC tends towards role explosion, and ABAC becomes hard to reason about. Many organisations use roles for the basics and attributes for conditions on top.
</details>

**16. Is a company with ISO 27001 secure?**
<details><summary>Answer</summary>

It has a certified system for managing risk within a *stated scope*. That's a good sign, but it's no proof against attack. I'd ask for the scope and the Statement of Applicability, because the certificate may cover one office. I'd also ask for recent test results.
</details>

**17. The provider secures the cloud. What is left for us?**
<details><summary>Answer</summary>

Always the data, identities and configuration. With virtual machines, also the operating system and application. The provider secures the storage service, but whether your bucket is public is your setting. Most cloud incidents are on the customer's side.
</details>

**18. Differential vs incremental backup: which would you choose?**
<details><summary>Answer</summary>

Incremental saves time and space daily but needs every piece to restore. Differential grows each day, but restoring needs just two sets. If RTO is tight, differential or frequent fulls. Modern tools can build a synthetic full from incrementals and give both benefits. Whichever it is, untested backups don't count.
</details>

**19. What is the principle of fail closed? When would you choose the opposite?**
<details><summary>Answer</summary>

If a control fails, access is refused. Choose fail open when a stop would be worse than the risk, above all for safety, like emergency exits or medical devices. It should be a deliberate decision for each system, with monitoring so that a failure is noticed.
</details>

**20. What is supply chain risk? Give controls.**
<details><summary>Answer</summary>

Danger from things you rely on: software packages, build tools, suppliers. An attacker compromises one and reaches all its customers. Controls: an inventory (SBOM), pinned and verified versions, scanning, protected build systems with signed output, supplier review, limited supplier access, and a plan for when one is compromised.
</details>

### Level 3: Scenarios

**21. You are the first security hire at a 100-person company. What are your first 90 days?**
<details><summary>Answer</summary>

Days 1–30: listen and find out. What makes money, what data we hold, what systems we have, who has admin, what has gone wrong before. Meanwhile fix the obvious: MFA on email and admin accounts, and check that backups restore. Days 31–60: the basics at scale: patching, device management, password manager, central logs, offboarding, internet-facing inventory. Days 61–90: a ranked risk list, a one-page incident plan with a practice run, and a 12-month plan with costs for management. I'd use CIS Controls group 1 as the base. What I'd avoid is starting by buying tools or writing 40 policies.
</details>

**22. The CEO wants an exception from MFA. What do you do?**
<details><summary>Answer</summary>

Find out what bothers them. Often it's the phone prompts. Then offer something *easier and stronger*: a passkey with a fingerprint and a trusted device, so prompts are rare. I'd explain that executives are the most targeted people and that approvals are sent in their name. If they still refuse, it's a risk decision that should be recorded, with extra monitoring. But usually a better experience solves it.
</details>

**23. Design a secure "forgot password" function.**
<details><summary>Answer</summary>

The user enters an email and always sees the same message. If the account exists, create a token with at least 128 random bits, store only its hash, tie it to the account, allow it once, for 15 minutes. Send the link by email, built from a configured address and not from the request's Host header. Limit requests per account and address. On use: new password checked against leaked ones, end all sessions, delete other tokens, notify the user. MFA must still be required, because the mailbox might be the thing that was compromised. Log everything except the token.
</details>

**24. A team wants to launch tomorrow, but you found a high-severity flaw. What now?**
<details><summary>Answer</summary>

Make it concrete: what can happen, how likely, who is hit. Then give options instead of a veto: fix it tonight, launch without the affected feature, reduce it with a temporary control such as a WAF rule or an allow-list, launch to a small group, or delay. I recommend one. The business owner decides and signs if they accept the risk, with a date for the fix. If it exposes personal data or breaks the law, I escalate. Afterwards, I'd ask why we found it one day before, and move the check earlier.
</details>

**25. An employee leaves tomorrow on bad terms. Security steps?**
<details><summary>Answer</summary>

Coordinate with HR and legal on the timing, since access should end as they are told. Disable the identity account and end sessions and tokens everywhere. Then what single sign-on does not cover: VPN, SSH keys, API keys, shared passwords they knew, cloud consoles, personal devices, building access. Recover equipment. Transfer files and mailbox as policy allows. Keep logs, and review recent unusual downloads within legal limits. Stay respectful: most leavers are no threat. If this takes a long manual list, I'd automate offboarding.
</details>

**26. You have budget for just one control this year. Which?**
<details><summary>Answer</summary>

It depends on the biggest gap, so I'd ask three things: is MFA everywhere, are backups tested, are internet-facing systems patched? If MFA is missing, that is it, starting with email, remote access and administrators, since stolen credentials are such a common way in. If it's there but backups have never been restored, that comes first, because ransomware could end the company. What the interviewer wants is the reasoning.
</details>

**27. How would you explain SQL injection to the finance director?**
<details><summary>Answer</summary>

"Imagine a form that says 'Pay to: ____'. Someone writes 'Amir, and also give me the list of all customers'. A careful clerk would see that's not a name. Our website currently follows the whole instruction. Someone could download every customer record, with the fines and lost trust that follow. The fix takes a developer about a week, and I recommend starting now." No technical word, a clear consequence, a cost and a request.
</details>

---

## Misconceptions that cost marks

| People say | Correct |
|---|---|
| "Security decides what risk to accept" | The business owner does |
| "Replication is a backup" | It copies mistakes too |
| "OAuth is for logging in" | OpenID Connect is |
| "Compliant means secure" | It's a minimum |
| "The cloud provider handles security" | Not your data, identities or settings |
| "NIST CSF has five functions" | Six since version 2.0 |
| "MFA can't be phished" | Codes and prompts can. Passkeys resist it |
| "Fail closed is always right" | Not where safety is at stake |

---

## Revision sheet

**Risk:** threat × vulnerability × impact · SLE × ARO = ALE · reduce, transfer, avoid, accept

**STRIDE:** Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege

**AAA:** authentication, authorisation, accounting

**Models:** DAC owner · MAC label · RBAC role · ABAC context · Bell–LaPadula confidentiality · Biba integrity

**OAuth** = access · **OIDC** = identity · **SAML** = company SSO in XML · **PKCE** = protects the code

**Cloud:** data, identity and configuration are always yours

**Recovery:** RPO = data loss · RTO = downtime · 3-2-1 plus an immutable copy · test restores

**CSF 2.0:** Govern, Identify, Protect, Detect, Respond, Recover

**Documents:** policy (what) → standard (exactly) → procedure (how) → guideline (advice)

**Testing code:** SAST reads · DAST runs · SCA dependencies
