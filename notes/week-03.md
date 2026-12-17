# Week 3: Linux and Bash

Previous: [Week 2](week-02.md) · [Index](README.md) · Next: [Week 4](week-04.md)

**Skip any session whose topic you passed in the self-test.** Work on the Ubuntu VM unless told otherwise.

---

## Session 1: Filesystem and permissions

**Goal:** read any permission string at a glance.

### Notes

```mermaid
flowchart LR
    M["rwxr-x---<br/>750"] --> O["Owner: rwx<br/>4+2+1 = 7"]
    M --> G["Group: r-x<br/>4+0+1 = 5"]
    M --> T["Others: ---<br/>0"]
```

Everything in Linux hangs from one root directory, `/`. The places that matter most in security:

| Path | Contains |
|---|---|
| `/etc` | System settings, including users and services |
| `/var/log` | Logs |
| `/home`, `/root` | Users' files, and the root user's files |
| `/tmp` | Temporary files that every user can write |
| `/usr/bin` | Programs |
| `/proc` | Live information about running processes |

**Reading permissions.** `ls -l` prints something like this:

```
-rw-r-----  1 student  staff  812 Dec 20 10:15 report.txt
```

Split the first column into four parts: `-` `rw-` `r--` `---`

- `-` is the type (`-` file, `d` directory, `l` link)
- `rw-` is what the **owner** (`student`) can do
- `r--` is what the **group** (`staff`) can do
- `---` is what **everyone else** can do

The letters mean different things on files and directories. This catches many people out:

| | File | Directory |
|---|---|---|
| `r` | Read the content | List the names inside |
| `w` | Change the content | Create, rename and **delete** entries |
| `x` | Run it | Enter it and reach things inside |

So you can delete a file you cannot read, as long as you can write to its **directory**.

**Octal numbers.** r = 4, w = 2, x = 1. Add them for each part:

| Number | Letters | Typical use |
|---|---|---|
| 644 | `rw-r--r--` | Ordinary files |
| 600 | `rw-------` | Private keys |
| 755 | `rwxr-xr-x` | Programs, directories |
| 700 | `rwx------` | Private directories |

**umask** removes permissions from new files. With umask `022`, new files (starting at 666) become 644, and new directories (starting at 777) become 755.

### Lab

```bash
mkdir -p ~/perm && cd ~/perm
echo "secret" > a.txt
chmod 600 a.txt && ls -l a.txt
chmod u=rw,g=r,o= a.txt && ls -l a.txt
umask
```

1. Predict each `ls -l` line before running it.
2. Run `chmod 500 ~/perm`, then try `touch ~/perm/b.txt`. Explain the error. Restore with `chmod 755 ~/perm`.

### Check yourself

1. Write `rwxr-x---` as a number.
2. A file is `000` and you own the directory it is in. Can you delete it?
3. What can you do in a directory where you have `x` but not `r`?

<details><summary>Answers</summary>

1. 750.
2. Yes. Deleting changes the directory, not the file.
3. Open a file inside if you already know its name, but not list the names.

</details>

**Common mistakes:** using `chmod 777` to make an error go away. Find out which user needs which right, and grant only that.

---

## Session 2: Users, groups, sudo and special bits

**Goal:** understand how Linux lets ordinary users do privileged things.

### Notes

**Two key files.** One line of `/etc/passwd`:

```
student:x:1000:1000:Student User:/home/student:/bin/bash
```

The fields are: name, password placeholder, user ID, group ID, comment, home, login shell. User ID **0 is root**, whatever the name says. Any other account with ID 0 is a red flag. Service accounts usually have `/usr/sbin/nologin` as their shell.

The password **hashes** are in `/etc/shadow`, which only privileged users can read.

**sudo** runs one command with another user's rights, normally root, and logs it. Rules live in `/etc/sudoers` and `/etc/sudoers.d/`. Always edit with `visudo`, which checks for mistakes before saving.

**Special bits:**

| Bit | Looks like | Effect |
|---|---|---|
| SUID (4000) | `-rwsr-xr-x` | The program runs as the file's **owner** |
| SGID (2000) | `drwxrwsr-x` | On a directory, new files inherit its **group** |
| Sticky (1000) | `drwxrwxrwt` | In a shared directory, you can delete only your own files |

`/usr/bin/passwd` needs SUID because changing your password means writing to `/etc/shadow`. It is also why attackers hunt for SUID files: a flawed one owned by root gives root's power to anybody. You will use this in week 22.

### Lab: a safe shared folder

```bash
sudo adduser amir
sudo adduser bela
sudo groupadd project
sudo usermod -aG project amir
sudo usermod -aG project bela
sudo mkdir /srv/shared
sudo chown root:project /srv/shared
sudo chmod 3770 /srv/shared
ls -ld /srv/shared
```

`3770` is sticky (1) plus SGID (2), then `rwx` for the owner and group, and nothing for others. Test it:

```bash
sudo -u amir touch /srv/shared/amir.txt
sudo -u bela rm /srv/shared/amir.txt
```

The second command must fail. Then list SUID files and look up two you do not recognise:

```bash
find / -perm -4000 -type f 2>/dev/null
```

### Check yourself

1. Explain `-rwsr-xr-x` and `drwxrwxrwt`.
2. What does the `-a` in `usermod -aG` protect you from?

<details><summary>Answers</summary>

1. The first is a program that anyone can run and that runs with its owner's rights (SUID). The second is a directory anyone can write to, where only a file's owner (or the directory's owner, or root) can delete it.
2. Without `-a`, the user is removed from all other supplementary groups. You could remove yourself from `sudo`.

</details>

---

## Session 3: Processes, services and ports

**Goal:** answer "what is running, and who can connect to it?"

### Notes

A **process** is a running program. Each has a process ID (PID), an owner and a **parent** process that started it. Security analysts care about parents: a web server starting a shell is very suspicious.

You control processes with **signals**. `kill PID` sends TERM, a polite request to stop. `kill -9 PID` sends KILL, which cannot be refused and gives no chance to clean up. Try the polite one first.

**systemd** starts and supervises services:

| Command | Does |
|---|---|
| `systemctl status ssh` | Shows state and recent log lines |
| `systemctl stop ssh` / `start` / `restart` | Changes it now |
| `systemctl disable ssh` / `enable` | Changes whether it starts at boot |
| `systemctl list-units --type=service --state=running` | Lists running services |

`stop` and `disable` are different. A stopped service comes back after a reboot unless it is also disabled.

**Listening ports:**

```bash
sudo ss -tulpn
```

`-t` TCP, `-u` UDP, `-l` listening, `-p` process, `-n` numbers instead of names. The **Local Address** column shows who can reach each service, as in week 1.

### Lab

1. Start a small web server: `python3 -m http.server 8000 &`
2. Find it with `sudo ss -tulpn | grep 8000` and note the PID.
3. See its parent: `ps -o pid,ppid,user,cmd -p PID`
4. Stop it with `kill PID` and confirm the port has gone.
5. List the running services. Pick three you do not know and find out what they do.

### Check yourself

1. How do you find which program owns port 8000?
2. You ran `systemctl stop` on a service, but it is back today. Why?

<details><summary>Answers</summary>

1. `sudo ss -tulpn | grep 8000`. Without `sudo` you may not see processes belonging to other users.
2. It was stopped but still enabled, so it started at boot. Something else, such as a socket unit, can also start it.

</details>

---

## Session 4: Logs and SSH keys

**Goal:** log in with a key, and find your own failed logins.

### Notes

```mermaid
sequenceDiagram
    participant C as You (private key)
    participant S as Server (public key)
    C->>S: I want to log in with this key
    Note over S: Is it in authorized_keys?
    C->>S: Signature made with the private key
    Note over S: Checks it with the public key
    S-->>C: Logged in
    Note over C: The private key never leaves your machine
```

**Two places for logs.** The **journal** (read with `journalctl`) and text files in `/var/log`. On Ubuntu, logins go to `/var/log/auth.log`.

```
2026-12-20T10:15:09.001742+00:00 ubuntu sshd[2107]: Failed password for student from 192.168.64.2 port 51240 ssh2
```

| Part | Meaning |
|---|---|
| `2026-12-20T10:15:09...+00:00` | Time, with its offset from UTC |
| `ubuntu` | The machine that wrote the line |
| `sshd[2107]` | Program and PID |
| `Failed password for student` | What happened, and to which account |
| `from 192.168.64.2 port 51240` | Where it came from |

Your lines may look slightly different. Older systems write `Dec 20 10:15:09`, and newer SSH versions name the program `sshd-session`.

**SSH keys** come in pairs. The **private key** stays on your computer, and the **public key** goes on the server in `~/.ssh/authorized_keys`. The server checks that you hold the private key without it ever being sent. That beats a password because there is nothing to guess or to capture.

The first time you connect, SSH asks you to confirm the server's **host key**. If it later warns that the key **changed**, either the server was rebuilt or somebody is in the middle. Find out which before continuing.

### Lab

From **Kali**:

```bash
ssh-keygen -t ed25519
ssh-copy-id youruser@UBUNTU_ADDRESS
ssh youruser@UBUNTU_ADDRESS
```

Set a passphrase on the key. Now make some failures, typing wrong passwords:

```bash
ssh -o PubkeyAuthentication=no youruser@UBUNTU_ADDRESS
ssh -o PubkeyAuthentication=no nosuchuser@UBUNTU_ADDRESS
```

On **Ubuntu**, find them in both places:

```bash
sudo grep "Failed password" /var/log/auth.log
sudo journalctl -u ssh --since "10 minutes ago"
```

### Check yourself

1. Which half of the key pair can you safely share?
2. How does the log tell you the username did not exist?

<details><summary>Answers</summary>

1. The public key (the file ending `.pub`).
2. It says `Failed password for invalid user NAME`.

</details>

**Common mistakes:** copying the private key to the server; committing it to GitHub. If that happens, treat the key as stolen: remove it from every server and create a new one.

---

## Session 5: Pipes, Bash script and review

**Goal:** turn a raw log into an answer.

### Notes

```mermaid
flowchart TD
    F["Log file"] --> A["grep<br/>pick lines"] -->|pipe| B["sort<br/>group equal lines"] -->|pipe| C["uniq -c<br/>count them"] -->|pipe| D["sort -rn<br/>biggest first"]
```

Programs read **stdin** and write **stdout** and **stderr** (errors).

| Symbol | Does |
|---|---|
| `a \| b` | Sends a's output into b |
| `> file` | Writes output, **replacing** the file |
| `>> file` | Adds to the end |
| `2>/dev/null` | Throws errors away |

Build pipelines one step at a time, checking the output each time:

| Step | Adds |
|---|---|
| `grep 'Failed password' auth.log` | Only the failures |
| `awk` finding the word after `from` | Only the IP |
| `sort` | Puts equal lines together |
| `uniq -c` | Counts each group (it needs sorted input) |
| `sort -rn \| head -n 5` | Largest first, top five |

**Script basics:**

```bash
#!/usr/bin/env bash
set -euo pipefail          # stop on errors and unset variables
name="${1:-world}"         # first argument, or a default
if [[ -f "$name" ]]; then echo "file"; else echo "not a file"; fi
for n in 1 2 3; do echo "$n"; done
while read -r line; do echo "got: $line"; done < list.txt
```

**Always quote variables.** If `file="my notes.txt"`, then `rm $file` tries to delete `my` and `notes.txt`. `rm "$file"` deletes the right one. An **exit code** of 0 means success and anything else means failure; see it with `echo $?`.

### Script task

Write a script that takes a log file and prints the top five source IPs for failed SSH logins. Test it on [samples/auth.log](samples/auth.log). Expected:

```
   5 192.168.64.2
   1 192.168.64.9
```

Then compare with [scripts/failed_ips.sh](scripts/failed_ips.sh). It looks for the word after `from` instead of a fixed column, because `invalid user` shifts the columns.

### Week review

1. What does `x` mean on a directory?
2. Why does `passwd` have the SUID bit?
3. How is `stop` different from `disable`?
4. Why must you `sort` before `uniq -c`?

**Pass this week when:** you can write the pipeline from memory, log in with a key, and explain both special permission strings.
