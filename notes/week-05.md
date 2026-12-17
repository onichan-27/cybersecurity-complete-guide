# Week 5: Windows

Previous: [Week 4](week-04.md) · [Index](README.md) · Next: [Week 6](week-06.md)

**Skip any session whose topic you passed in the self-test.** Use a Windows 11 ARM VM (shut Ubuntu down first to save memory) or free online Windows rooms or modules. Some tools, such as `lusrmgr.msc`, are missing from Windows Home. The commands below still work.

---

## Session 1: Users, groups and file permissions

**Goal:** know who can do what on a Windows machine.

### Notes

Every account and group has a **SID** (security identifier), such as `S-1-5-21-...-1001`. Windows makes decisions using the SID, not the name. The last number is the RID: **500** is the built-in Administrator, and **501** is Guest. Renaming the Administrator account does not change its 500.

**Built-in accounts you will meet constantly:**

| Account | Power |
|---|---|
| SYSTEM | The operating system itself. More local power than an administrator |
| Administrator | Built-in admin user, normally disabled on Windows 11 |
| LOCAL SERVICE / NETWORK SERVICE | Limited accounts for services |
| Standard user | Normal daily use |

**UAC (User Account Control):** when an administrator logs in, programs start with ordinary rights. Doing something powerful brings up a prompt. That is why a terminal can say "Access is denied" even though you are an admin. You need to choose **Run as administrator**.

**NTFS permissions** apply to files and folders. `icacls` shows them:

```
C:\Data BUILTIN\Administrators:(OI)(CI)(F)
        NT AUTHORITY\SYSTEM:(OI)(CI)(F)
        BUILTIN\Users:(OI)(CI)(RX)
```

`F` full control, `M` modify, `RX` read and run, `R` read, `W` write. `(OI)(CI)` means files and folders inside inherit the rule, and `(I)` marks a rule that was itself inherited. An explicit **deny** normally beats an allow.

### Lab (administrator terminal)

```powershell
whoami /all
net user
net localgroup Administrators
net user testuser * /add
mkdir C:\Private
echo secret > C:\Private\note.txt
icacls C:\Private /deny testuser:(OI)(CI)R
icacls C:\Private
```

If PowerShell complains about the brackets, put that argument in quotes: `"testuser:(OI)(CI)R"`.

Now prove it. Run `runas /user:testuser cmd`, then in the new window `type C:\Private\note.txt`. It must be refused. Clean up with `net user testuser /delete`.

### Check yourself

1. Your account is an administrator, but a command says access denied. Why?
2. What does a SID ending in `-500` tell you?

<details><summary>Answers</summary>

1. UAC gave your terminal ordinary rights. Start it with Run as administrator.
2. It is the built-in Administrator account, whatever it is called now.

</details>

---

## Session 2: Services, registry and things that start themselves

**Goal:** list every common place a program can start from.

### Notes

A **service** runs in the background under some account. If a service runs as **SYSTEM** and an ordinary user can replace its program file, that user can become SYSTEM. This one idea is behind a whole family of attacks in the offense track.

The **registry** is a tree of settings:

| Hive | Holds |
|---|---|
| `HKLM` (local machine) | Settings for the whole computer. Changing most of it needs admin |
| `HKCU` (current user) | Settings for the logged-in user, who can change them |

**Common automatic start locations:**

| Location | Runs |
|---|---|
| `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run` | At logon, every user |
| `HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Run` | At logon, this user |
| Startup folder (`shell:startup`) | At logon, this user |
| Services | At boot |
| Scheduled tasks | At set times or events |

Malware uses these to survive a restart, which is called **persistence**. Normal software uses them too, so an entry is a reason to look and not proof.

### Lab

1. List running services: `sc query`. See one in detail: `sc qc Spooler`. Note the program path and the account (`SERVICE_START_NAME`).
2. Open `services.msc` and find the same service.
3. Read your own start-up list:

   ```powershell
   reg query HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Run
   ```

4. Open Task Scheduler. Choose one task and find its trigger, action and account.

### Check yourself

1. Why does the account a service runs under matter?
2. Why might malware without admin rights prefer `HKCU` to `HKLM`?

<details><summary>Answers</summary>

1. If the service is taken over, the attacker gets that account's rights.
2. An ordinary user can write to their own `HKCU`, but not to most of `HKLM`.

</details>

---

## Session 3: Event Viewer

**Goal:** read a logon event properly.

### Notes

| Log | Holds |
|---|---|
| Security | Logons, account changes, audit events. Needs admin to read |
| System | Windows, drivers and services |
| Application | Programs |

**Event IDs to learn first:**

| ID | Meaning |
|---|---|
| 4624 | Successful logon |
| 4625 | Failed logon |
| 4688 | Process created (only if auditing is turned on) |
| 4720 | User account created |

**Logon types** tell you *how*:

| Type | Meaning | Example |
|---|---|---|
| 2 | Interactive | At the keyboard |
| 3 | Network | Opening a shared folder |
| 10 | Remote interactive | Remote desktop |

An ID alone means little. Always read the **account**, **logon type**, **source address** and **time** together. One 4625 is a typing mistake. Two hundred in a minute from one address across many accounts is an attack.

### Lab

1. Lock the screen, type a wrong password twice, then log in.
2. Open Event Viewer > Windows Logs > Security. Filter for `4625`, then for `4624`.
3. For one failure, write down the account, logon type, time and failure reason.
4. Create a user with `net user logtest * /add` and find its 4720. Who created it? Then delete the user.

### Check yourself

1. Why might you find no 4688 events?
2. You see 4624 type 10 from an unknown address at 03:00. What does that suggest?

<details><summary>Answers</summary>

1. Process creation auditing is off by default. It must be turned on in the audit policy.
2. Somebody logged in by remote desktop. Check whether that user, address and time are expected.

</details>

---

## Session 4: PowerShell

**Goal:** query Windows without clicking.

### Notes

PowerShell commands are named **Verb-Noun**, such as `Get-Service`. Bash pipes text. PowerShell pipes **objects** with named properties, so you pick a property instead of cutting columns.

| Command | Does |
|---|---|
| `Get-Help Get-Process -Examples` | Shows examples |
| `Get-Process \| Get-Member` | Lists available properties |
| `Where-Object` | Keeps the objects that match |
| `Select-Object` | Picks properties |
| `Sort-Object`, `Group-Object` | Sorts, groups and counts |

`$_` means "the current object". Comparisons are words: `-eq`, `-ne`, `-gt`, `-lt`, `-like`, `-match`.

```powershell
Get-Service | Where-Object { $_.Status -eq 'Running' } | Select-Object Name, DisplayName
Get-Process | Sort-Object CPU -Descending | Select-Object -First 5 Name, Id, CPU
```

### Lab and script task (administrator PowerShell)

List failed logons from the last day:

```powershell
Get-WinEvent -FilterHashtable @{ LogName='Security'; Id=4625; StartTime=(Get-Date).AddDays(-1) } |
  Select-Object TimeCreated, @{ n='User'; e={ $_.Properties[5].Value } }, @{ n='LogonType'; e={ $_.Properties[10].Value } }
```

Build it up in stages. First only `Get-WinEvent`, then add one property at a time. `-FilterHashtable` filters while reading, which is far faster than reading everything and then using `Where-Object`.

Change it to show only the last hour, then to count failures per user with `Group-Object User`.

### Check yourself

1. How do you find which properties an object has?
2. Why use `-FilterHashtable`?

<details><summary>Answers</summary>

1. Pipe it to `Get-Member`.
2. It filters at the source, so only matching events are read.

</details>

---

## Session 5: Active Directory basics and review

**Goal:** explain why companies use Active Directory and why attackers want it.

### Notes

```mermaid
flowchart TD
    DC["Domain controller<br/>knows every user and computer"]
    U["User logs in"] --> P["Company PC"] -->|"checks with"| DC
    DC -->|"group policy"| P
    DC -->|"tickets"| P
    P -->|"uses a ticket"| S["File server"]
```

Without a directory, 500 computers would each have their own separate user list. **Active Directory (AD)** gives an organisation one central list of users, computers and rules.

| Term | Meaning |
|---|---|
| Domain | A group of users and computers managed together, such as `corp.example` |
| Domain controller (DC) | A server that holds the directory and checks logons |
| Forest | One or more domains that share a common structure. It is the true security boundary |
| Organisational unit (OU) | A folder for organising users and computers |
| Group Policy (GPO) | Settings pushed to many machines at once |
| Domain Admins | The group that controls the domain |

**Three protocols:**

- **Kerberos** is the normal logon method. You prove yourself once to the DC, receive a ticket, and use it to ask for tickets to services. Your password does not travel around.
- **NTLM** is an older challenge-and-response method, still found where Kerberos cannot be used.
- **LDAP** is the language for asking the directory questions, such as "list all users".

**A domain logon, simply:**

1. You type your password on a domain computer.
2. The computer uses it to prove your identity to the DC.
3. The DC returns a **ticket-granting ticket (TGT)**.
4. When you open a file server, your computer shows the TGT and gets a **service ticket** for it.
5. The file server accepts the service ticket and checks what you may access.

Whoever controls a domain controller controls every account in the domain. That is why defenders guard DCs above everything else.

### Lab

On paper or in a free diagram tool, draw a company with one domain, one DC, a file server, three OUs (Staff, IT, Servers), five users and two groups. Mark which group can reach which folder.

### Week review

1. What does UAC do?
2. Name three places a program can start automatically.
3. What do 4624, 4625, 4688 and 4720 mean?
4. What is the difference between a domain account and a local account?

**Pass this week when:** you can filter events by ID and time from memory, and describe a domain logon without notes.
