# Week 9: Threats, defences and hardening

Previous: [Week 8](week-08.md) · [Index](README.md) · Next: [Week 10](week-10.md)

---

## Session 1: Malware and social engineering

**Goal:** classify an attack from its description.

### Notes

| Type | What defines it |
|---|---|
| Virus | Attaches to a file and spreads when that file is run |
| Worm | Spreads by itself across a network |
| Trojan | Pretends to be something useful |
| Ransomware | Encrypts files, often steals them too, and demands money |
| Spyware / infostealer | Secretly collects data such as saved passwords and cookies |
| Rootkit | Hides itself deep in the system |
| Botnet | Many infected machines controlled together |

These overlap. A trojan may install spyware, which leads to ransomware.

**Social engineering** attacks people:

| Method | Looks like |
|---|---|
| Phishing | Bulk fake emails |
| Spear phishing | Aimed at one person, using real details |
| Vishing / smishing | By phone call / by text message |
| Pretexting | An invented story: "I'm from IT" |
| Business email compromise | A fake or hijacked boss asks for a payment |

Most use the same levers: **urgency, authority, fear, reward**. The best defence is checking through a *different* channel: call the person on a number you already have.

**Denial of service (DoS)** overwhelms a service. With many sources it is **distributed (DDoS)**. A **man-in-the-middle** sits between two parties to read or change traffic. TLS with proper certificate checks defeats it.

### Check yourself

Classify: (a) a free game that also steals saved passwords; (b) a program that spreads to every unpatched machine overnight with no clicks; (c) a text message saying your parcel needs a fee.

<details><summary>Answers</summary>

(a) Trojan carrying an infostealer. (b) Worm. (c) Smishing.

</details>

---

## Session 2: MITRE ATT&CK

**Goal:** describe an attack in the language professionals use.

### Notes

MITRE ATT&CK is a free public catalogue of what real attackers do.

- A **tactic** is the goal, the *why*. Example: Persistence.
- A **technique** is the method, the *how*. Example: Scheduled Task/Job (T1053).
- A **procedure** is the exact way one group did it.

Main tactics, roughly in order: Reconnaissance → Resource Development → Initial Access → Execution → Persistence → Privilege Escalation → Defense Evasion → Credential Access → Discovery → Lateral Movement → Collection → Command and Control → Exfiltration → Impact.

MITRE revises names and groupings, so use the live site as the reference. Attackers skip, repeat and reorder steps. It is a map, not a script.

**Why it helps:** an attacker changes an IP address in minutes but changes *habits* slowly. Detecting behaviour lasts longer.

### Lab

Choose one public incident report from a government agency or security company. Fill in five rows:

| What the report says | Tactic | Technique and ID | What could have detected it |
|---|---|---|---|
| "The user opened an attached document" | Initial Access | Phishing (T1566) | Email filtering, user report |

### Check yourself

Tactic or technique: Lateral Movement; Brute Force; Exfiltration; Phishing?

<details><summary>Answers</summary>

Tactic, technique, tactic, technique.

</details>

---

## Session 3: Firewalls, detection and patching

**Goal:** a working firewall on Ubuntu.

### Notes

```mermaid
flowchart TD
    I(("Internet")) --> F["Firewall<br/>block by rule"] --> P["IPS<br/>block known attacks"] --> S["Patched server"]
    S --> L["Logs"]
    L --> A["Alert to a person"]
```

- A **network firewall** protects a whole network. A **host firewall** protects one machine, even from its neighbours.
- **Default deny** means blocking everything and then allowing what you need.
- A **stateful** firewall remembers connections, so replies to your own requests are let in automatically.
- An **IDS** watches and alerts. An **IPS** sits in the path and can block. A wrong IPS rule can stop real customers.

**Attack surface** is everything an attacker could reach. The cheapest security work is removing what you do not need: a service that is not installed needs no patch.

**Patching** matters because attackers study each fix to learn what it repaired, then attack those who have not updated.

**Backups, 3-2-1:** three copies, two kinds of storage, one offline or somewhere else. Ransomware looks for connected backups first. A backup you have never restored is only a hope.

### Lab (Ubuntu, snapshot first)

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow from KALI_ADDRESS to any port 22 proto tcp
sudo ufw enable
sudo ufw status verbose
```

**Add the SSH rule before `enable`**, or you may lock yourself out. Start `python3 -m http.server 8000` on Ubuntu and show that Kali can no longer reach it.

### Check yourself

1. Why does browsing still work with "deny incoming"?
2. Why would you want a host firewall behind a network firewall?

<details><summary>Answers</summary>

1. The firewall is stateful, so replies to connections you started are allowed.
2. It limits an attacker who is already inside the network.

</details>

---

## Session 4: Hardening SSH and measuring the result

**Goal:** a before-and-after comparison with evidence.

### Lab (Ubuntu)

Keep **one SSH session open the whole time**. If you make a mistake, it still works.

1. Baseline:

   ```bash
   sudo apt install -y lynis fail2ban unattended-upgrades
   sudo lynis audit system | tee ~/lynis-before.txt
   ```

   Note the **hardening index** and the first ten suggestions.

2. Confirm that key login works (week 3) **before** turning passwords off.
3. Create `/etc/ssh/sshd_config.d/00-hardening.conf`:

   ```
   PermitRootLogin no
   PasswordAuthentication no
   KbdInteractiveAuthentication no
   MaxAuthTries 3
   ```

   For most SSH settings the **first value read wins**. Files in that folder are read in name order, so `00-` comes before a file such as `50-cloud-init.conf`, which may say the opposite.

4. Check the syntax, apply it, then check what is really in force:

   ```bash
   sudo sshd -t
   sudo systemctl restart ssh
   sudo sshd -T | grep -E 'permitrootlogin|passwordauthentication'
   ```

5. From a **new** Kali terminal, test that the key works and that this fails:

   ```bash
   ssh -o PubkeyAuthentication=no youruser@UBUNTU_ADDRESS
   ```

6. Check the other tools: `sudo fail2ban-client status sshd` and `sudo unattended-upgrade --dry-run`.
7. Audit again into `~/lynis-after.txt` and compare.

**Do not chase a perfect score.** The index is a guide. Each change must have a reason you can explain.

### Check yourself

1. Why run `sshd -T` if you already edited the file?
2. What does fail2ban do, and what does it not solve?

<details><summary>Answers</summary>

1. It prints the settings actually in effect, after every file has been combined.
2. It blocks addresses after repeated failures. It does not stop slow guessing from many addresses.

</details>

---

## Session 5: Script, write-up and review

### Script task: what is newly listening?

Save a baseline now:

```bash
sudo ss -tuln | awk 'NR > 1 { print $1, $5 }' | sort -u > ports-before.txt
```

Later, compare:

```bash
sudo ss -tuln | awk 'NR > 1 { print $1, $5 }' | sort -u > ports-now.txt
comm -13 ports-before.txt ports-now.txt
```

`comm -13` shows only lines that are new in the second file. Test it by starting a web server on port 8000.

### Portfolio: hardening write-up

For each of five changes, write:

| Part | Example |
|---|---|
| Change | Disabled SSH password login |
| Risk it reduces | Password guessing |
| How I verified it | Login without a key was refused |
| Possible downside | Losing the key means losing access |

Add the before and after index. Remove real usernames and addresses before you publish.

### Week review

1. Virus, worm or trojan: which one spreads by itself?
2. Tactic or technique?
3. What order do you use for changing firewall rules over SSH?
4. Explain 3-2-1 backups.

**Pass this week when:** your VM is hardened and the write-up is published (**portfolio piece 2**). Phase 2 is complete.
