# Chapter 3: Windows and Active Directory

Previous: [Linux](02-linux.md) · [Handbook index](README.md) · Next: [Cryptography](04-cryptography.md)

Most companies run on Windows and Active Directory, so most serious intrusions pass through them. Many candidates prepare only Linux and web. Being able to explain Kerberos calmly will set you apart.

**Contents:** [1 Windows internals](#1-windows-internals-you-need) · [2 Identity and tokens](#2-identity-sids-and-access-tokens) · [3 Access decisions](#3-how-windows-decides-access) · [4 Credentials](#4-where-credentials-live) · [5 Active Directory](#5-active-directory-structure) · [6 NTLM](#6-ntlm) · [7 Kerberos](#7-kerberos-step-by-step) · [8 Attacks and defences](#8-active-directory-attacks-understood-through-the-protocol) · [9 Defending AD](#9-defending-active-directory) · [10 Event logs](#10-event-logs) · [Interview questions](#interview-questions) · [Revision sheet](#revision-sheet)

Attack descriptions here explain the mechanism, the detection and the fix. Practise only in labs made for it.

---

## 1. Windows internals you need

| Component | Job | Why security cares |
|---|---|---|
| `System` (PID 4) | The kernel | Parent of `smss.exe` |
| `smss.exe` | Creates sessions | One main instance |
| `csrss.exe` | Core session support | Critical process |
| `wininit.exe` | Starts services and LSASS at boot | Parent of the next two |
| `services.exe` | Service Control Manager | Parent of all services |
| `lsass.exe` | Checks logins, holds credentials in memory | **The most valuable process for an attacker** |
| `svchost.exe` | Runs services stored in DLLs | Many copies are normal. Parent is `services.exe`, path is `C:\Windows\System32`, with a `-k` option |
| `explorer.exe` | The user's desktop | Parent of programs the user starts |

**Knowing normal finds abnormal.** Suppose you see `svchost.exe` running from `C:\Users\Public`, or with `winword.exe` as its parent. The name is right and everything else is wrong. Attackers pick familiar names because people only read names. Also check: spelling (`scvhost`), path, parent, user, start time, signature.

**Handles, DLLs and the API.** Programs ask the kernel for objects (files, processes, registry keys) and receive handles. Code often lives in DLLs, shared libraries loaded into a process. If a program looks for a DLL by name only, and an attacker can write to a folder that is searched early, their DLL is loaded instead. This is **DLL hijacking**. Fix: full paths, safe folder permissions, signed libraries.

**Registry:** `HKLM\SYSTEM` (services, drivers), `HKLM\SOFTWARE` (programs), `HKLM\SAM` (local accounts), `HKLM\SECURITY` (secrets), `HKCU` (this user).

---

## 2. Identity: SIDs and access tokens

Windows works with **SIDs**, not names.

| SID | Who |
|---|---|
| `S-1-5-18` | SYSTEM |
| `S-1-5-32-544` | Local Administrators group |
| `S-1-5-21-<domain>-500` | Built-in Administrator |
| `S-1-5-21-<domain>-512` | Domain Admins |
| `S-1-5-21-<domain>-502` | krbtgt |

At logon, LSASS creates an **access token**: your SID, all group SIDs, your privileges and an integrity level. Every process you start gets a copy. Three consequences follow:

1. **A new group membership needs a new logon**, because the old token does not change.
2. **Stealing a token is as good as stealing the identity.** An administrator who leaves a session on a server leaves a token there.
3. **UAC** gives administrators *two* tokens: a filtered one for daily use and a full one after approval.

**Integrity levels:** Low (browser sandbox), Medium (normal), High (elevated), System. A lower process cannot write to a higher one, even for the same user.

**Privileges** are powers not tied to a file:

| Privilege | Allows | Risk |
|---|---|---|
| `SeDebugPrivilege` | Opening any process | Reading LSASS memory |
| `SeBackupPrivilege` | Reading any file for backup | Copying the SAM or AD database |
| `SeImpersonatePrivilege` | Acting as a client who connects | Service accounts have it. Known paths lead to SYSTEM |
| `SeTakeOwnershipPrivilege` | Owning any object | Then changing its permissions |

"Not an administrator" therefore does not mean "harmless". Always look at the privileges too.

---

## 3. How Windows decides access

```mermaid
flowchart TD
    A["Token meets the DACL"] --> B{"Explicit deny?"}
    B -->|Yes| X["Refused"]
    B -->|No| C{"Explicit allow?"}
    C -->|Yes| Y["Allowed"]
    C -->|No| D{"Inherited deny?"}
    D -->|Yes| X
    D -->|No| E{"Inherited allow?"}
    E -->|Yes| Y
    E -->|"No match"| X
```

Every securable object has a **security descriptor**: its owner, a **DACL** (who may do what) and a **SACL** (what gets audited). Windows compares the token with the DACL in order:

1. Explicit deny
2. Explicit allow
3. Inherited deny
4. Inherited allow

**So an explicit allow beats an inherited deny.** "Deny always wins" is the usual wrong answer.

| DACL | Result |
|---|---|
| **Missing** (NULL) | Everyone has full access |
| **Empty** | Nobody has access |

**Share permission vs NTFS permission:** over the network, both apply and the **more restrictive** wins. Locally, only NTFS applies. Common practice is a wide share permission with exact NTFS permissions.

---

## 4. Where credentials live

| Place | Holds | Protection |
|---|---|---|
| SAM (registry) | Local account hashes | **LAPS**, so each computer has a different local admin password |
| LSASS memory | Hashes, tickets and, on old settings, passwords | **Credential Guard**, LSA protection |
| `NTDS.dit` on a DC | Every domain account's hashes | Protect the DC **and its backups** |
| LSA secrets | Service account passwords | Managed service accounts |
| Cached domain logons | Slow hashes for offline login | Reduce the number kept |
| Credential Manager, browsers | Saved passwords | Disk encryption, policy |
| Files and scripts | Passwords people wrote down | Regular searches, secret storage |

**The NT hash** is MD4 over the password in UTF-16. It is **unsalted and fast**. Two users with the same password have the same hash. In NTLM, the hash itself is what proves identity, so a stolen hash is as good as the password. That is the basis of *pass the hash*.

**Why one shared local admin password is a disaster:** take it from a single laptop, and it opens every other one. LAPS ends this by giving each machine a random, rotating password stored in the directory with controlled access.

---

## 5. Active Directory structure

```mermaid
flowchart TD
    subgraph F["Forest: corp.example (the security boundary)"]
        D1["Domain: corp.example"] <-->|"automatic two-way trust"| D2["Domain: emea.corp.example"]
        D1 --> DC["Domain controllers<br/>copies of the directory"]
        D1 --> S["OU: Staff"]
        D1 --> V["OU: Servers"]
        D1 --> T["OU: Tier 0"]
        G1["GPO: Staff settings"] -.-> S
        G2["GPO: Server hardening"] -.-> V
    end
```

| Term | Precisely |
|---|---|
| Domain | An administrative and replication unit. **Not** a full security boundary |
| Forest | The real security boundary. An admin of one domain in it can potentially reach all |
| OU | For organising, applying GPOs and delegating. Not a permission group |
| Group | For granting access |
| GPO | Settings applied in the order Local, Site, Domain, OU. The last wins, unless enforced |
| SYSVOL | A share on every DC, readable by all domain users, holding GPO files and scripts |
| Trust | Lets users of one domain be authenticated by another |
| Global Catalog | A partial copy of every object in the forest, for searching |

**Who depends on what:** AD needs **DNS**, because clients find domain controllers through SRV records. When a domain logon fails, check DNS and time before anything else.

**FSMO roles** (five jobs only one DC holds at a time): Schema Master, Domain Naming Master (one per forest), RID Master, PDC Emulator, Infrastructure Master (one per domain). The PDC Emulator is the most noticeable: it handles time and password changes.

**The permission graph.** AD objects have ACLs too. If Helpdesk can reset Amir's password, and Amir is in Server Admins, then Helpdesk can become Server Admins. These chains are invisible in a group list. Attackers and defenders both map them with graph tools such as **BloodHound**. Defenders should do it first.

```mermaid
flowchart TD
    H["Helpdesk group"] -->|"can reset password of"| A["Amir"]
    A -->|"is a member of"| S["Server Admins"]
    S -->|"are administrators on"| V["Servers"]
```

Dangerous rights on an object: `GenericAll`, `GenericWrite`, `WriteDacl`, `WriteOwner`, `ForceChangePassword`, `AddMember`.

---

## 6. NTLM

A challenge-and-response protocol, with three messages:

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    participant D as Domain controller
    C->>S: NEGOTIATE: I'd like to log in
    S->>C: CHALLENGE: a random number
    C->>S: AUTHENTICATE: answer made from the challenge and the NT hash
    S->>D: Is this answer right for this user?
    D-->>S: Yes or no
```

The password never crosses the network. But there are three weaknesses:

| Weakness | Result |
|---|---|
| The hash is enough to calculate the answer | **Pass the hash** |
| Nothing ties the answer to the intended server | **NTLM relay**: an attacker passes the messages on to another server and logs in there as the victim |
| The exchange can be tested offline | Captured answers can be cracked if the password is weak |

**Why relay gets its raw material so easily:** when DNS cannot find a name, Windows may ask the whole local network through LLMNR or NBT-NS. Anyone can answer "that's me".

**Fix:** turn off LLMNR and NBT-NS, require **SMB signing** and **LDAP signing with channel binding**, and reduce and then block NTLM.

**When is NTLM still used?** Connecting by IP address rather than name, machines outside the domain, local accounts and old applications.

---

## 7. Kerberos, step by step

**The idea:** prove yourself once to a trusted third party, then carry tickets. The third party is the **KDC**, which runs on every domain controller.

**Three long-term keys** matter, each derived from an account's password:

| Key | Known by |
|---|---|
| User's key | User and KDC |
| **krbtgt** key | Only the KDC |
| Service account's key | Service and KDC |

```mermaid
sequenceDiagram
    participant C as Client (Amir)
    participant K as KDC on the DC
    participant F as File server
    C->>K: 1. AS-REQ: I'm Amir, plus time encrypted with Amir's key
    K-->>C: 2. AS-REP: TGT (encrypted with krbtgt key) and a session key
    C->>K: 3. TGS-REQ: TGT, and I want cifs/fileserver
    K-->>C: 4. TGS-REP: service ticket (encrypted with the file server's key)
    C->>F: 5. AP-REQ: service ticket, plus proof that I hold the session key
    Note over F: Reads the groups in the PAC and decides on access
```

**Read each step as a question:**

1. *Is it really Amir?* If the KDC can decrypt the time with Amir's key, the sender knows the password. This is **pre-authentication**. The time stops an old message being replayed, so clocks may differ by **5 minutes** at most by default.
2. *How can the KDC recognise him later without storing anything?* It gives him a **TGT** encrypted with the krbtgt key. Amir carries it but cannot read or change it.
3. *He wants a service.* He shows the TGT and names the service by its **SPN**, such as `cifs/fileserver`.
4. *The KDC issues a service ticket* encrypted with the service's own key. **The KDC does not check whether Amir may use the service.** It only confirms who he is.
5. *The service* decrypts the ticket, reads his groups from the **PAC** inside, and makes its own decision about access.

The sentence in step 4 is the key to the next section.

| | NTLM | Kerberos |
|---|---|---|
| Third party | Server asks the DC at each login | Tickets |
| Proves the server's identity | No | Yes, mutual authentication is possible |
| Delegation | No | Yes |
| Needs | Nothing special | DNS, correct time, SPN |
| Port | Inside the application's protocol | 88 |

---

## 8. Active Directory attacks, understood through the protocol

Do not memorise names. For each, ask: **which key or step is abused?**

| Attack | Step or key abused | What the attacker needs | Detection | Fix |
|---|---|---|---|---|
| **Password spraying** | Step 1 | A user list | Many accounts failing from one source: 4771, 4625 | MFA, banned password list |
| **AS-REP roasting** | Step 1 skipped: pre-authentication is turned off for an account | A username | 4768 with pre-authentication type 0 | Turn pre-authentication on |
| **Kerberoasting** | Step 4: any user can request a ticket for any SPN, and part of it is encrypted with the service account's key | Any domain account | 4769: one user requesting many services, especially with RC4 | **gMSA**, long random passwords, AES only |
| **Pass the hash** | NTLM's use of the hash | A stolen NT hash | 4624 type 3 with NTLM, from an unusual computer | Credential Guard, LAPS, limit admin logons, reduce NTLM |
| **Pass the ticket** | Step 3 or 5 | A stolen ticket | A ticket used from a different computer | Credential Guard, Protected Users |
| **Silver ticket** | Step 5: a forged service ticket | The **service** account's key | Service logon with no matching 4769 on the DC | gMSA, rotate keys |
| **Golden ticket** | Step 3: a forged TGT | The **krbtgt** key | 4769 with no earlier 4768, odd lifetimes | Protect DCs, reset krbtgt **twice** |
| **DCSync** | Replication: pretending to be a DC and asking for password data | Replication rights | 4662 with replication rights, from something that is not a DC | Review who has those rights |
| **Unconstrained delegation** | The server keeps the TGTs of its visitors | Control of that server | Review of delegation settings | Remove it. Mark admins "sensitive and cannot be delegated" |

**Kerberoasting, explained well** (a favourite):

> "In Kerberos, any authenticated user can ask for a service ticket to any service with an SPN, whether or not they can use it, because the KDC leaves authorisation to the service. Part of the ticket is encrypted with the service account's password-derived key. So the attacker requests tickets, takes them away and guesses passwords offline, with no failed logins and no lockout. It works when the service account has a weak, human-chosen password. The real fix is group managed service accounts, whose long random passwords rotate automatically. Then the ticket is still obtainable but not practical to crack. For detection, I'd look at 4769 for one account requesting many different services, or RC4 tickets in an AES environment, and add a decoy account with an SPN that nobody should ever request."

**Why reset krbtgt twice?** AD remembers the current and the previous password, and accepts tickets made with either. One reset leaves the stolen key as "previous". The second removes it. Wait between them, at least as long as the ticket lifetime and until replication is complete, or you break valid tickets.

**Golden vs silver:** golden forges the *TGT* with krbtgt and gives anything in the domain. Silver forges one *service ticket* with that service's key. It is limited to that service, but quieter because the DC is not involved.

---

## 9. Defending Active Directory

```mermaid
flowchart TD
    A0["Tier 0 admins"] --> T0["Tier 0: domain controllers,<br/>identity, certificates, their backups"]
    A1["Tier 1 admins"] --> T1["Tier 1: servers<br/>and applications"]
    A2["Tier 2 admins"] --> T2["Tier 2: workstations<br/>and users"]
    A0 -.-x|"never log in here"| T1
    A0 -.-x|"never log in here"| T2
    A1 -.-x|"never log in here"| T2
```

**The tier model.** Administration is split so that a stolen credential cannot climb:

| Tier | Contains |
|---|---|
| **0** | Domain controllers, identity systems, certificate services, backup of those |
| **1** | Servers and applications |
| **2** | Workstations and users |

**The rule: credentials of a higher tier are never used on a lower one.** A Domain Admin who logs in to a user's laptop leaves credentials in its memory. One infected laptop then means the whole domain.

**Top ten measures, in order of value for effort:**

1. MFA for all remote and privileged access
2. LAPS for local administrator passwords
3. Very few Domain Admins, with separate admin accounts
4. Tiering, and **privileged access workstations**
5. gMSA for service accounts
6. Turn off LLMNR and NBT-NS, require SMB and LDAP signing
7. Credential Guard, and the **Protected Users** group for admins
8. Patch DCs first, and run nothing else on them
9. Review permissions and certificate templates regularly
10. Central logs, and **offline, tested backups of AD**

**AD Certificate Services** deserves a mention. A badly set template can let an ordinary user obtain a certificate in another person's name, including an administrator's. Certificates also survive password changes. Treat the CA as Tier 0.

**Microsoft Entra ID is not "AD in the cloud".** It uses OAuth 2.0, OpenID Connect and SAML rather than Kerberos and LDAP, has no OUs or GPOs, and relies on Conditional Access. Many companies are **hybrid**, so the sync server links both worlds and belongs in Tier 0.

---

## 10. Event logs

| ID | Meaning | Ask yourself |
|---|---|---|
| 4624 / 4625 | Logon succeeded / failed | Type? Source? |
| 4634 / 4647 | Logoff | How long was the session? |
| 4648 | Logon with explicit credentials | Who used whose account? |
| 4672 | Special privileges at logon | Is this an expected admin? |
| 4688 | Process created | Parent, command line |
| 4697 / 7045 | Service installed (Security / System log) | Path and name normal? |
| 4698 | Scheduled task created | What does it run? |
| 4719 | Audit policy changed | Is someone hiding? |
| 4720 / 4726 | User created / deleted | By whom? |
| 4728, 4732, 4756 | Added to a global / local / universal group | Privileged group? |
| 4740 | Account locked out | Which computer caused it? |
| 4768 | TGT requested | Recorded on the **DC** |
| 4769 | Service ticket requested | Which service, which encryption? |
| 4771 | Kerberos pre-authentication failed | Bad password? |
| 4776 | NTLM credentials checked | Why NTLM? |
| 1102 | **Security log cleared** | Almost always investigate |

**Logon types:** 2 keyboard · 3 network · 4 batch · 5 service · 7 unlock · 8 network, clear text · 9 new credentials · 10 remote desktop · 11 cached.

**Where is it recorded?** Kerberos events are on the **domain controller**. 4624 is on the **machine that was accessed**. You need both, which is the strongest argument for collecting logs centrally.

**4625 reason codes:**

| Code | Meaning |
|---|---|
| `0xC0000064` | No such user |
| `0xC000006A` | Wrong password |
| `0xC0000234` | Account locked |
| `0xC0000072` | Account disabled |

Many `C0000064` suggest guessing **names**. Many `C000006A` over many accounts suggest spraying.

**Not recorded by default:** command lines in 4688, and PowerShell script content (event 4104). Turn both on. **Sysmon** adds hashes, parent processes, network connections and DNS queries.

---

## Interview questions

### Level 1: Fundamentals

**1. What is Active Directory, and why do companies use it?**
<details><summary>Answer</summary>

A directory service that holds users, computers, groups and policies in one place, replicated between domain controllers. It gives central login, central policy through GPOs and central access management. Without it, each computer would have its own accounts. It also makes it the main target: control AD and you control the company.
</details>

**2. Domain, tree, forest: which is the security boundary?**
<details><summary>Answer</summary>

The forest. Domains in one forest trust each other automatically and share schema and configuration, so an administrator in one can potentially reach the rest. If two parts must be truly separate, use separate forests.
</details>

**3. What is the difference between an OU and a group?**
<details><summary>Answer</summary>

An OU organises objects for GPOs and delegation, and an object is in exactly one. A group grants access, and a user can be in many. You can't give an OU permission to a folder.
</details>

**4. Explain Kerberos simply.**
<details><summary>Answer</summary>

Like a theme park. You show your ID once at the gate and get a day pass: the TGT. At each ride you show the pass at a desk and get a ticket for that ride: the service ticket. The ride only checks its own ticket. So your password isn't sent to each service, and the services needn't know it.
</details>

**5. Why does Kerberos fail if clocks differ?**
<details><summary>Answer</summary>

Authentication messages contain a time to stop replay. The default tolerance is 5 minutes. If a machine drifts further, its messages are rejected, even with the right password. Fix the time source: members follow the domain hierarchy, up to the PDC Emulator.
</details>

**6. What is LSASS and why do attackers want it?**
<details><summary>Answer</summary>

The process that checks logins and holds credential material for logged-in users, such as NT hashes and Kerberos tickets. Someone with administrator rights could read its memory and reuse them elsewhere. Defences: LSA protection, Credential Guard, limiting who gets debug rights, alerts on access to LSASS, and above all not logging in with powerful accounts on ordinary machines.
</details>

**7. What is UAC? Is it a security boundary?**
<details><summary>Answer</summary>

It makes administrators work with a limited token until they approve elevation. Microsoft does not treat it as a security boundary for administrators. It is a useful barrier, but bypasses exist. Real separation comes from using a standard account for daily work.
</details>

**8. NTFS and share permissions differ. Which applies?**
<details><summary>Answer</summary>

Over the network, the more restrictive of the two. For someone logged in locally, only NTFS. So Share: Read with NTFS: Modify means read-only over the network.
</details>

**9. What is a service principal name?**
<details><summary>Answer</summary>

The name that ties a service to the account it runs under, such as `MSSQLSvc/db01.corp.example:1433`. The KDC uses it to choose which key to encrypt the ticket with. Duplicate or missing SPNs make Kerberos fail and fall back to NTLM. SPNs on user accounts with weak passwords are what Kerberoasting looks for.
</details>

**10. Which events show a successful logon, a failed logon and a cleared log?**
<details><summary>Answer</summary>

4624, 4625 and 1102. For 4624 and 4625, I'd always read the logon type and source. 1102 is rare in normal work, so it is a strong signal.
</details>

### Level 2: Follow-ups

**11. Why is a hash as good as a password in NTLM?**
<details><summary>Answer</summary>

The client never sends the password. It calculates the answer to the challenge from the NT hash. The server side also works only from the hash. So whoever has the hash can calculate valid answers. Even a 30-character password doesn't help once its hash is stolen. It only helps against cracking.
</details>

**12. Does changing a user's password stop pass the hash? And a golden ticket?**
<details><summary>Answer</summary>

For pass the hash, yes for new logins, because the hash changes. Existing sessions and tickets may live on. For a golden ticket, no. It is signed with the krbtgt key, not the user's. Only resetting krbtgt twice makes it invalid.
</details>

**13. Why does Kerberoasting cause no lockout?**
<details><summary>Answer</summary>

Guessing happens offline, on the attacker's own computer. The DC sees only valid ticket requests. That is why detection must look at request patterns rather than failures.
</details>

**14. What is LAPS and which attack does it break?**
<details><summary>Answer</summary>

It sets a unique, random, rotating local administrator password on every computer and stores it in the directory for authorised staff. It breaks lateral movement with a shared local admin password or hash. You must also control who can read those passwords, and audit it.
</details>

**15. A deny entry exists, but the user still gets in. How?**
<details><summary>Answer</summary>

Order: explicit deny, explicit allow, inherited deny, inherited allow. If the deny is inherited and an explicit allow exists on the file, the allow wins. Other reasons: the deny is for a group they aren't in, they have backup privilege, they own it and changed the DACL, or their token is older than the group change.
</details>

**16. What is delegation, and why is the unconstrained type dangerous?**
<details><summary>Answer</summary>

Delegation lets a service act as the user towards another service, for example a web app reading a database as you. With unconstrained delegation, the server receives a copy of the visitor's TGT and can use it anywhere. If it is taken over and an admin connects, the attacker has the admin's TGT. Constrained and resource-based delegation limit which services can be reached.
</details>

**17. How is Entra ID different from AD?**
<details><summary>Answer</summary>

AD: Kerberos, NTLM and LDAP, domain-joined machines, OUs and GPOs, designed for an internal network. Entra ID: OAuth 2.0, OpenID Connect and SAML over HTTPS, flat structure, Conditional Access, designed for cloud and mobile. Hybrid setups sync them, so a compromise can cross over in either direction.
</details>

**18. Why can any domain user read so much of AD, and is it a problem?**
<details><summary>Answer</summary>

By design, authenticated users can read most of the directory, because applications depend on it. So one phished ordinary account can map users, groups, computers and permissions. You cannot easily hide it, so assume it is known: fix the dangerous permissions, never put passwords in description fields, and alert on unusually large LDAP queries.
</details>

**19. What is the difference between 4768 and 4769?**
<details><summary>Answer</summary>

4768 is a TGT request, the start of a session. 4769 is a service ticket request with that TGT. 4769 without an earlier 4768 for that user may suggest a forged or stolen TGT, as long as you have logs from *all* DCs.
</details>

**20. What is the difference between local admin and SYSTEM?**
<details><summary>Answer</summary>

An administrator is a user in a powerful group and can become SYSTEM easily. SYSTEM is the operating system's own identity. On the network, SYSTEM acts as the **computer account** (`NAME$`), which is itself a valid domain account. So SYSTEM on a joined computer gives access to query AD.
</details>

### Level 3: Scenarios

**21. A domain admin account logs in to a receptionist's PC at 02:00 (type 10). What do you do?**
<details><summary>Answer</summary>

Treat it as serious. It breaks tiering even if it is genuine. I look at the source address, 4672, processes started afterwards, other logons by that account and any related tickets. I contact the account's owner by phone, not by email. If it is not confirmed, I follow the incident plan: disable the account and end its sessions, isolate the PC and the source, keep the evidence. Then scope: what did that account touch, especially DCs, new users, group changes, services? If a DC was reached, I plan for krbtgt and wide credential resets.
</details>

**22. 4625 shows 300 accounts with one failure each in ten minutes, from one address. Diagnose and respond.**
<details><summary>Answer</summary>

Password spraying: one or two guesses per account to avoid lockout. The critical question is whether any succeeded, so I look for 4624 from that source and time. Then I reset those accounts and end their sessions. If the source is external, I block it and ask why that login is exposed. If internal, that machine is probably compromised, so I isolate it. Longer term: MFA, a banned password list, and a rule that counts failures *per source across accounts*, because per-account rules miss this.
</details>

**23. How would you secure service accounts in a company that has 80 of them, many as Domain Admins?**
<details><summary>Answer</summary>

Inventory first: owner, purpose, where it runs, last use. Disable unused ones, after a monitored period. Remove Domain Admin, since almost nothing needs it, and give the exact rights instead, testing each change. Move to gMSA where supported. For others: long random passwords in a vault, rotation, AES only, deny interactive logon, and limit which machines they can log in to. Start with those with an SPN and high privilege. Monitor for use from unexpected places. I'd do it in waves with the application owners, because breaking production ends the project.
</details>

**24. You are asked to check an AD you've never seen. What do you look at first?**
<details><summary>Answer</summary>

Members of privileged groups, including nested ones. Accounts with replication rights. Accounts with SPNs and old passwords. Accounts without pre-authentication. Unconstrained delegation. Passwords that never expire. The age of the krbtgt password. LAPS coverage. SMB and LDAP signing. LLMNR. Old operating systems. Certificate templates. GPOs and SYSVOL scripts that contain passwords or can be edited by ordinary users. Then a graph of the shortest paths to Domain Admins, because that shows which fix breaks the most paths.
</details>

**25. After an intrusion, the attacker had Domain Admin for a week. The manager asks "Can we just reset the passwords?"**
<details><summary>Answer</summary>

No. With that access, they could have copied every hash, including krbtgt, created accounts, changed permissions, planted GPOs, tasks and services, and issued certificates. We need the scope first, then a coordinated recovery: rebuild or verify the DCs, reset krbtgt twice, reset privileged, service and then all user passwords, revoke certificates, and review ACLs, GPOs and trusts. In the worst case, a new forest. Do it all together, or the attacker uses what is left to return. I'd explain it as changing all the locks when someone had the machine that makes keys.
</details>

**26. A user was added to a group but still can't open the folder. Why?**
<details><summary>Answer</summary>

Their token was created at logon, before the change. They should log out and in, which also gets new Kerberos tickets. If it still fails: has it replicated to their DC, is it the right group, do both share and NTFS permissions allow it, is there a deny, and what does Effective Access show?
</details>

**27. Logins fail across one branch office. Head office is fine. Where do you start?**
<details><summary>Answer</summary>

Can branch machines reach a DC, and find it? `nslookup` for the domain and its SRV records, then port 88 and 389. Then the time difference with `w32tm /query /status`. Then the link to head office, a firewall change, and the health of a local DC if there is one. Some users may still log in with cached credentials, which hides the problem.
</details>

**28. An application team says it can't use Kerberos, so NTLM must stay. What do you do?**
<details><summary>Answer</summary>

Find out why. Often it connects by IP address or a missing SPN, both easy to fix. Turn on NTLM auditing to see exactly who uses it. If it truly can't change, make a narrow, recorded exception with an end date, require signing, isolate the server, and block NTLM elsewhere. One application's limit shouldn't set the policy for everyone.
</details>

---

## Misconceptions that cost marks

| People say | Correct |
|---|---|
| "Deny always wins" | An explicit allow beats an inherited deny |
| "The domain is the security boundary" | The forest is |
| "The KDC checks if you may use the service" | Only who you are. The service decides |
| "A strong password stops pass the hash" | The hash is used directly |
| "Reset krbtgt once" | Twice, with a wait between |
| "Entra ID is AD in the cloud" | Different protocols and model |
| "Kerberos events are on the workstation" | On the domain controller |
| "Not an admin, so harmless" | Check privileges and AD rights |

---

## Revision sheet

**Kerberos:** AS-REQ/REP → TGT (krbtgt key) · TGS-REQ/REP → service ticket (service key) · AP-REQ → service. Port 88. Clock ±5 min

**Which key is stolen?** User → log in as them · Service → silver ticket · krbtgt → golden ticket

**Roasting:** AS-REP = no pre-authentication · Kerberoast = SPN with weak password → gMSA

**NTLM:** negotiate, challenge, authenticate. Weak to hash reuse and relay → signing

**Access order:** explicit deny, explicit allow, inherited deny, inherited allow

**GPO order:** Local, Site, Domain, OU

**SIDs:** 500 admin · 501 guest · 502 krbtgt · 512 Domain Admins · S-1-5-18 SYSTEM

**Events:** 4624/4625 · 4672 admin · 4688 process · 4698 task · 4720 user · 4732 group · 4740 locked · 4768 TGT · 4769 service ticket · 4771 pre-auth failed · 7045 service · 1102 cleared

**Defend:** MFA, LAPS, tiers, gMSA, signing, no LLMNR, Credential Guard, Protected Users, backups
