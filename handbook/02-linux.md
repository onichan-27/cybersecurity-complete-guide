# Chapter 2: Linux

Previous: [Networking](01-networking.md) · [Handbook index](README.md) · Next: [Windows and Active Directory](03-windows-active-directory.md)

Most servers, containers and security tools run on Linux. Interviewers check two things: whether you understand *why* it behaves as it does, and whether you stay calm at a terminal.

**Contents:** [1 Kernel and user space](#1-kernel-and-user-space) · [2 Boot](#2-the-boot-process) · [3 Processes](#3-processes) · [4 Files and inodes](#4-files-inodes-and-links) · [5 Permissions](#5-permissions-in-depth) · [6 Users and login](#6-users-passwords-and-login) · [7 Services](#7-services-and-scheduled-jobs) · [8 Logs](#8-logs) · [9 Containers](#9-containers-from-the-inside) · [10 Hardening](#10-hardening-a-server) · [11 Text tools](#11-text-tools-that-come-up-in-tests) · [12 Troubleshooting](#12-troubleshooting-method) · [Interview questions](#interview-questions) · [Revision sheet](#revision-sheet)

Linux output shown here is *typical output*. Run the commands on your own VM and compare.

---

## 1. Kernel and user space

```mermaid
flowchart TD
    subgraph US["User space"]
        A["cat"]
        B["Web server"]
        C["Root's programs too"]
    end
    subgraph KS["Kernel space"]
        K["System call handler"] --> P{"Permission<br/>check"}
        P -->|Allowed| D["Files, memory, network, devices"]
        P -->|Refused| E["Permission denied"]
    end
    A -->|"openat()"| K
    B -->|"accept()"| K
    C -->|"any system call"| K
```

The processor runs in two modes. The **kernel** runs with full control over hardware and memory. Everything else, including root's programs, runs in **user space**, and must *ask* the kernel to do anything real: open a file, send a packet, start a process.

That request is a **system call**. When you run `cat notes.txt`:

1. The shell calls `fork` (or `clone`) to make a child process, and the child calls `execve` to become `cat`.
2. `cat` calls `openat("notes.txt")`. **The kernel checks permissions here**, and returns a small number, a file descriptor.
3. `cat` calls `read` on that number, then `write` to descriptor 1, which is your terminal.
4. `cat` exits, and the shell, which was waiting, shows its prompt.

You can watch it: `strace -e trace=openat,read,write cat notes.txt`.

**Why this matters for security:**

- Every access decision is made by the kernel at a system call. Programs cannot skip it.
- A kernel flaw is serious, because it defeats all the checks at once.
- Containers share the kernel, so a kernel flaw can break them all. VMs each have their own.
- Monitoring tools such as `auditd` and modern endpoint agents record system calls, because malware cannot act without them.

**root is not the kernel.** Root is user ID 0, which the kernel lets past most permission checks. Root's power can be reduced with capabilities, namespaces, and SELinux or AppArmor.

---

## 2. The boot process

```mermaid
flowchart TD
    A["UEFI firmware"] --> B["GRUB<br/>boot loader"] --> C["Kernel"] --> D["initramfs<br/>unlock disk"] --> E["systemd<br/>PID 1"] --> F["Services<br/>and login"]
```

| Stage | What happens | Security control |
|---|---|---|
| Firmware (UEFI) | Tests hardware, finds a boot loader | Firmware password, **Secure Boot** checks signatures |
| Boot loader (GRUB) | Loads the kernel and initramfs | GRUB password. Otherwise someone at the console can edit boot options |
| Kernel | Starts hardware, mounts an early file system | Signed modules |
| initramfs | Finds the real disk, and unlocks it if encrypted | LUKS disk encryption |
| systemd (PID 1) | Starts services until the target is reached | Service hardening |

**Interview point:** physical access without disk encryption is enough to win. Someone can boot another system, mount the disk and ignore every file permission, because permissions are enforced by *your* kernel, which is not running.

---

## 3. Processes

```mermaid
flowchart TD
    S["Shell<br/>PID 100"] -->|"fork: copy"| C["Child shell<br/>PID 101"]
    C -->|"exec: replace program"| P["cat<br/>still PID 101"]
    P -->|"exit"| Z["Zombie until<br/>the parent collects it"]
    Z -->|"parent calls wait"| G["Gone"]
```

A process has a PID, a parent (PPID), an owner, memory, open files and an environment.

**fork and exec.** `fork` copies the current process. `exec` replaces the copy's program. Together they mean that a child **inherits** its parent's identity, open files and environment variables. That is why a web server's child process runs as the web server's user, and why secrets in environment variables reach every child.

**Three user IDs:**

| ID | Meaning |
|---|---|
| Real UID | Who started it |
| Effective UID | Whose rights are used for checks |
| Saved UID | Lets a program drop rights and take them back |

When you run a SUID root program, your real UID stays 1000, but the **effective UID becomes 0**.

**States:** `R` running, `S` sleeping, `D` waiting for the disk (cannot be killed), `T` stopped, `Z` zombie.

- **Zombie:** it has finished, but its parent has not collected the exit status. It uses no memory, only a PID. You cannot kill it because it is already dead. Fix or stop the *parent*.
- **Orphan:** the parent has died. PID 1 adopts it.

**Signals:** 15 TERM (please stop), 9 KILL (cannot be caught), 2 INT (Ctrl+C), 1 HUP (often "reload your settings"), 19 STOP, 18 CONT.

**`/proc`** shows live details for each PID:

| Path | Gives |
|---|---|
| `/proc/PID/exe` | A link to the real program, even if it has been deleted |
| `/proc/PID/cmdline` | How it was started |
| `/proc/PID/cwd` | Its current folder |
| `/proc/PID/environ` | Its environment |
| `/proc/PID/fd/` | Its open files and sockets |

A process name in `ps` can be changed by the process itself. `/proc/PID/exe` is harder to fake. If `exe` points to a file marked `(deleted)`, or to something in `/tmp` or `/dev/shm`, that deserves a close look. A package upgrade can cause `(deleted)` too.

**File descriptors:** 0 stdin, 1 stdout, 2 stderr. `2>&1` means "send errors to wherever output is going now", so order matters:

| Command | Errors go to |
|---|---|
| `cmd > file 2>&1` | The file |
| `cmd 2>&1 > file` | The terminal, since 1 still pointed there at that moment |

---

## 4. Files, inodes and links

```mermaid
flowchart LR
    A["report.txt"] -->|name| I["Inode 5012<br/>owner, permissions, times"]
    B["backup.txt<br/>hard link"] -->|name| I
    I --> D[("Data on disk")]
    S["shortcut<br/>symbolic link"] -.->|"holds the path"| A
```

A **file name is not the file.** The file is an **inode**, holding owner, permissions, size, times and the location of the data. A directory is simply a list of names pointing to inode numbers.

That one fact explains a lot:

| Behaviour | Reason |
|---|---|
| Deleting needs write permission on the *directory* | You are editing the list of names |
| Two names can be the same file | A **hard link** is a second name for one inode |
| A deleted file can still use space | The data is freed only when no names *and* no open descriptors remain |
| "No space left" with free space | All inodes are used, often by millions of tiny files. Check `df -i` |

| | Hard link | Symbolic link |
|---|---|---|
| Is | Another name for the same inode | A small file holding a path |
| Across file systems | No | Yes |
| To a directory | No | Yes |
| If the original name is deleted | Still works | Broken |

**Times:** `mtime` content changed, `ctime` inode changed (permissions, owner or content), `atime` last read. `touch` can set mtime to anything. **ctime cannot be set directly**, so an old mtime with a recent ctime suggests that a file was altered and disguised, or simply copied with its times kept. It is a lead, not proof.

**Symlink attacks.** A privileged program writes to a predictable name such as `/tmp/report`. An attacker first creates a link there pointing to a sensitive file. The program follows it and overwrites the target. This is a **TOCTOU** flaw: time of check to time of use. Use `mktemp` for random names, and open files with options that refuse links.

---

## 5. Permissions in depth

### How the kernel decides

```mermaid
flowchart TD
    A["Process wants a file"] --> B{"Effective UID 0?"}
    B -->|Yes| OK["Nearly everything allowed"]
    B -->|No| C{"Is it the owner?"}
    C -->|Yes| O["Use owner bits and stop"]
    C -->|No| D{"In the group?"}
    D -->|Yes| G["Use group bits and stop"]
    D -->|No| E["Use other bits"]
```

1. Is the effective UID 0? Nearly everything is allowed.
2. Is it the **owner**? Use the owner bits, **and stop**.
3. Is it in the **group**? Use the group bits, and stop.
4. Otherwise use the "other" bits.

**It does not add them up.** With mode `077` (`----rwxrwx`), the owner is refused even though everybody else has access. This is an excellent trick question.

To open `/srv/app/config`, you also need `x` on `/`, `/srv` and `/srv/app`. A file with 644 inside a 700 directory cannot be reached by others. Check a whole path with `namei -l /srv/app/config`.

**Special bits** are explained in [week 3](../notes/week-03.md). At placement level, add:

- A capital letter (`S` or `T`) means the special bit is set, but the matching `x` is not.
- Linux **ignores SUID on scripts**, because of a race between checking and running the interpreter.

### ACLs

When owner, group and other are not enough:

```bash
setfacl -m u:auditor:r report.txt
getfacl report.txt
```

`ls -l` then shows a `+` at the end: `-rw-r-----+`. Reviewers who forget the `+` miss real access.

### Capabilities: root in small pieces

Instead of full root, a program can receive only the power it needs:

| Capability | Allows |
|---|---|
| `CAP_NET_BIND_SERVICE` | Ports below 1024 |
| `CAP_NET_RAW` | Raw packets |
| `CAP_DAC_OVERRIDE` | Ignoring file permissions |
| `CAP_SETUID` | Changing user ID. Close to full root |
| `CAP_SYS_ADMIN` | So many things that it is nearly root |

```bash
getcap -r / 2>/dev/null
```

Review these as you review SUID files. A general interpreter with `CAP_SETUID` is as dangerous as a SUID one.

### Discretionary and mandatory control

Ordinary permissions are **discretionary (DAC)**: the owner decides. **Mandatory (MAC)** control is a system-wide policy that even the owner, and often root, cannot override.

| | SELinux | AppArmor |
|---|---|---|
| Found on | Red Hat, Fedora | Ubuntu, SUSE |
| Works by | Labels on files and processes | Profiles based on file paths |
| Modes | Enforcing, permissive, disabled | Enforce, complain |

**Why have it:** suppose an attacker takes over a web server process. DAC lets it read anything the web user can, including files accidentally left readable by everyone. MAC allows only what a web server needs.

**"SELinux is blocking my app. Should I turn it off?"** No. Find the denial (`ausearch -m avc -ts recent`), fix the label (`restorecon`) or the setting (`setsebool`), or use permissive mode for that one domain while you investigate.

---

## 6. Users, passwords and login

**`/etc/shadow`, one line:**

```
student:$y$j9T$...:20450:0:99999:7:::
```

Name, hash, last change (days since 1970), minimum age, maximum age, warning days, then inactivity and expiry.

| Password field | Meaning |
|---|---|
| `$y$`, `$6$` | yescrypt, SHA-512 crypt |
| `!` or `*` | No password can match, so password login is impossible |
| Empty | **No password needed.** A serious finding |

**A trap:** locking with `passwd -l` stops *password* login only. An SSH key still works. To disable a person, also expire the account (`chage -E 0 user`), remove keys, end sessions, and check cron jobs.

**PAM** (Pluggable Authentication Modules) is where login rules are set, in `/etc/pam.d/`. Programs ask PAM, and PAM runs a stack of modules for `auth`, `account`, `password` and `session`. MFA and lockout are added here, without changing any program. Changes to these files need monitoring, since a rogue module could accept a secret password.

**sudo vs su:**

| | `su` | `sudo` |
|---|---|---|
| Password asked | The target user's | Your own |
| Shared root password | Needed | Not needed |
| Logged per command | No | Yes |
| Can be limited | No | Yes |

**Shell start files** such as `~/.bashrc`, `~/.profile` and `/etc/profile.d/` run at login or shell start. They are handy, and also a place where an intruder can leave something behind.

---

## 7. Services and scheduled jobs

**A systemd unit:**

```ini
[Unit]
Description=Report service
After=network-online.target

[Service]
User=report
ExecStart=/opt/report/server
Restart=on-failure
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
ReadWritePaths=/var/lib/report

[Install]
WantedBy=multi-user.target
```

The last five lines of `[Service]` are cheap, powerful hardening:

| Setting | Effect |
|---|---|
| `NoNewPrivileges` | SUID programs cannot raise its rights |
| `ProtectSystem=strict` | The whole file system is read-only to it |
| `ProtectHome` | Home directories are hidden |
| `PrivateTmp` | It has its own `/tmp` |
| `ReadWritePaths` | The one exception it needs |

`systemd-analyze security report.service` rates a service. Few candidates know this command.

**Cron format:**

```
# minute hour day-of-month month day-of-week command
15 2 * * 1-5 /opt/backup.sh        # 02:15, Monday to Friday
*/10 * * * * /opt/check.sh         # every 10 minutes
```

Places to check: `/etc/crontab`, `/etc/cron.d/`, `/etc/cron.daily/` and similar, each user's `crontab -l`, and `systemctl list-timers --all`.

**The classic weakness:** a root job runs a script that an ordinary user can write to. Anyone who can change the script becomes root at the next run. The same holds if the *directory* is writable, or if the script calls a program by name and an earlier PATH directory is writable. **Fix:** root-owned scripts and directories, absolute paths, and a fixed PATH.

---

## 8. Logs

| Log | Where | Holds |
|---|---|---|
| Authentication | `/var/log/auth.log` (Debian, Ubuntu), `/var/log/secure` (Red Hat) | Logins, sudo |
| General | `/var/log/syslog` or `/var/log/messages` | Services |
| Journal | `journalctl` | All systemd services, plus the kernel |
| Audit | `/var/log/audit/audit.log` | System calls and file access, as configured |
| Logins | `wtmp` (read with `last`), `btmp` (read with `lastb`) | Successful / failed logins. Some newer releases have replaced these |
| Web | `/var/log/nginx/`, `/var/log/apache2/` | Requests |

```bash
journalctl -u ssh --since "2 hours ago"
journalctl -b -1 -p err          # errors from the previous boot
journalctl _UID=1000 --since today
```

**An audit rule** that records changes to `/etc/passwd`:

```
-w /etc/passwd -p wa -k identity
```

Then search: `ausearch -k identity`.

**Local logs cannot be trusted after a root compromise.** Root can edit them. Send logs to another machine as they are written. Keep clocks in sync with NTP, or events from different machines cannot be put in order.

---

## 9. Containers from the inside

```mermaid
flowchart TB
    subgraph VM["Virtual machines"]
        direction TB
        V1["App A + its own kernel"] --> H["Hypervisor"]
        V2["App B + its own kernel"] --> H
        H --> HW1["Hardware"]
    end
    subgraph CT["Containers"]
        direction TB
        C1["App A"] --> K["One shared host kernel"]
        C2["App B"] --> K
        K --> HW2["Hardware"]
    end
```

There is no "container" object in Linux. A container is an **ordinary process** with three kernel features around it:

| Feature | Provides |
|---|---|
| **Namespaces** | What it can *see*: its own processes, network, mounts, hostname, users |
| **Cgroups** | How much it can *use*: memory, processor |
| **Union file system** | Its own layered file system from an image |

Capabilities, seccomp (a system call filter) and AppArmor or SELinux then reduce what it can *do*.

Run `ps aux` on the host and you will see the container's processes. Inside, it sees only its own.

| | VM | Container |
|---|---|---|
| Kernel | Its own | Shared with host |
| Isolation | Strong | Weaker |
| Start | Tens of seconds | Under a second |
| Size | Gigabytes | Megabytes |

**Dangerous settings:**

| Setting | Why |
|---|---|
| `--privileged` | Removes nearly all isolation |
| Mounting `/var/run/docker.sock` | Controls Docker, which means root on the host |
| Being in the `docker` group | The same: effectively root |
| Running as root inside | If it escapes, it may be root outside |
| `--network host` | No network isolation |
| Secrets in the image | They remain in the layers, even if "deleted" later |

**Good practice:** non-root user, minimal image, pinned versions, `--read-only`, `--cap-drop ALL`, `--security-opt no-new-privileges`, resource limits, and image scanning.

---

## 10. Hardening a server

**"How would you harden a new Linux server?"** is asked all the time. Do not recite a list. Use a structure:

| Area | Actions |
|---|---|
| **1. Reduce** | Minimal install, remove unused packages, `ss -tulpn` to confirm what listens |
| **2. Patch** | Automatic security updates, a plan for kernel restarts |
| **3. Identity** | Named accounts, sudo with least privilege, keys and MFA for SSH, no root login |
| **4. Network** | Default deny firewall, administration only from a management network |
| **5. Services** | Own user per service, systemd hardening, SELinux or AppArmor on |
| **6. Data** | Disk encryption, correct permissions, tested backups |
| **7. Detect** | Central logs, auditd, file integrity monitoring, time sync |
| **8. Verify** | Check against a CIS Benchmark, scan, repeat |

Finish with: *"I'd put all this in automation such as Ansible, so each server is the same and drift can be noticed."* That sounds like someone who has done the job.

**Kernel settings** (`/etc/sysctl.d/`):

| Setting | Effect |
|---|---|
| `net.ipv4.ip_forward = 0` | It is not a router |
| `net.ipv4.conf.all.accept_redirects = 0` | Ignore ICMP redirects |
| `net.ipv4.conf.all.rp_filter = 1` | Drop packets with an impossible source |
| `net.ipv4.tcp_syncookies = 1` | SYN flood protection |
| `kernel.randomize_va_space = 2` | Full address space randomisation |

Container hosts need `ip_forward`, so know *why* before you change it.

---

## 11. Text tools that come up in tests

Assume a web log in the common format: `IP - - [time] "METHOD path proto" status size`.

| Task | Command |
|---|---|
| Top 10 IPs | `awk '{print $1}' access.log \| sort \| uniq -c \| sort -rn \| head` |
| Count of each status | `awk '{print $9}' access.log \| sort \| uniq -c` |
| Paths returning 404 | `awk '$9 == 404 {print $7}' access.log \| sort \| uniq -c \| sort -rn` |
| Total bytes sent | `awk '{sum += $10} END {print sum}' access.log` |
| Files changed in the last day | `find /etc -type f -mtime -1` |
| Files over 100 MB | `find / -xdev -type f -size +100M 2>/dev/null` |
| World-writable files | `find / -xdev -type f -perm -0002 2>/dev/null` |
| Files with no owner | `find / -xdev -nouser 2>/dev/null` |
| Replace text in a file, keeping a copy | `sed -i.bak 's/old/new/g' file` |
| Text in any file below here | `grep -rn "password" .` |
| Who uses port 443 | `sudo ss -tlnp 'sport = :443'` |
| Largest folders | `du -xh --max-depth=1 / 2>/dev/null \| sort -rh \| head` |

**`find -perm` in detail:** `-perm 4000` means exactly 4000. `-perm -4000` means *at least* those bits. `-perm /6000` means *any* of them.

---

## 12. Troubleshooting method

**"The server is slow."** Look at four resources before guessing:

| Resource | Look with | Sign of trouble |
|---|---|---|
| Processor | `top`, `uptime` | Load well above the number of cores |
| Memory | `free -h` | Low **available** (not "free"), and swap in use |
| Disk | `iostat -x 1`, `df -h`, `df -i` | High wait, full disk, no inodes |
| Network | `ss -s`, `ip -s link` | Errors, too many connections |

**Load average** counts processes running **and** waiting for disk. Load of 8 on 8 cores is fully busy. Load of 40 with an idle processor points to the disk.

**"free" memory looks low** because Linux uses spare memory as a disk cache and gives it back when needed. Read the `available` column.

**"Disk full" but you can't find the files:** a process holds a deleted file open. `sudo lsof +L1` lists them. Restart that process, and the space returns.

**"Permission denied", in order:** `id` (who am I?) → `namei -l /full/path` (every directory) → `getfacl` (the `+`) → `lsattr` (immutable?) → mount options (`mount | grep`) → SELinux or AppArmor denials.

---

## Interview questions

### Level 1: Fundamentals

**1. Explain `-rwsr-xr-x root root /usr/bin/passwd`.**
<details><summary>Answer</summary>

A regular file owned by root. The `s` is the SUID bit, so anyone who runs it gets an effective UID of 0. `passwd` needs that to write to `/etc/shadow`. The program itself must make sure users change only their own password. It is also why SUID files are a favourite target: any flaw gives root.
</details>

**2. What does 750 mean? And 2750 on a directory?**
<details><summary>Answer</summary>

750 is `rwxr-x---`: full for the owner, read and enter for the group, nothing for others. The leading 2 adds SGID, so new files inside take the directory's group. That is useful for shared team folders.
</details>

**3. What is the difference between a process and a thread?**
<details><summary>Answer</summary>

A process has its own memory space. Threads belong to one process and share its memory and open files. Threads are lighter and can share data easily, but a fault in one can bring down the whole process. In Linux the kernel creates both through `clone`, with different amounts of sharing.
</details>

**4. Hard link vs symbolic link?**
<details><summary>Answer</summary>

A hard link is another name for the same inode, so the data remains until the last name is gone. It can't cross file systems or point to directories. A symbolic link is a file that contains a path. It can do both, but breaks if the target is moved.
</details>

**5. How do you find which process is listening on port 8080?**
<details><summary>Answer</summary>

`sudo ss -tlnp 'sport = :8080'`, or `sudo lsof -i :8080`. Without root, other users' process names may not be shown. Then `ls -l /proc/PID/exe` shows the actual program.
</details>

**6. What is the difference between `/etc/passwd` and `/etc/shadow`?**
<details><summary>Answer</summary>

`passwd` holds account details and must be readable by all, because many programs turn user IDs into names. Hashes used to be there too, so anyone could copy and crack them. They were moved to `shadow`, which only root and a special group can read.
</details>

**7. `kill` or `kill -9`?**
<details><summary>Answer</summary>

`kill` sends TERM, which lets the program save its work and clean up. `kill -9` sends KILL. The kernel ends it at once, possibly leaving temporary files, locks or half-written data. Try TERM first. A process in the `D` state does not react even to KILL until its disk operation returns.
</details>

**8. What is a zombie process?**
<details><summary>Answer</summary>

It has finished, but its parent has not read its exit status, so an entry stays in the process table. It can't be killed. A few are harmless. Many mean a fault in the parent, and they can use up all PIDs. Fixing or restarting the parent clears them.
</details>

**9. What is stored in an inode? What is not?**
<details><summary>Answer</summary>

Type, permissions, owner, group, size, times, link count and pointers to the data. **Not the file name.** That is in the directory.
</details>

**10. What runs at 02:15 on weekdays?** Write the cron line.
<details><summary>Answer</summary>

`15 2 * * 1-5 /path/to/script`. The order is minute, hour, day of month, month, day of week. If both day fields are restricted, cron runs when *either* matches, which surprises many people.
</details>

### Level 2: Follow-ups

**11. A file has mode 644, but another user cannot read it. Why?**
<details><summary>Answer</summary>

Most likely a directory in the path lacks `x` for them. I'd check with `namei -l`. Other causes: an ACL that denies them, SELinux or AppArmor, or that they are the owner or group member and those bits are stricter, since the first match is used.
</details>

**12. The owner of a file with mode 077 tries to read it. What happens?**
<details><summary>Answer</summary>

Refused. The kernel matches the owner first and uses only the owner bits, which are 0. It does not continue to group or other. The owner can simply `chmod` it, since changing permissions depends on ownership and not on the bits.
</details>

**13. Why is being in the `docker` group the same as being root?**
<details><summary>Answer</summary>

Members control the Docker daemon, which runs as root. They can start a container that mounts the host's whole disk and then change any file on it. Give the group as carefully as sudo, or use rootless containers.
</details>

**14. Why does `sudo echo "x" > /etc/file` fail?**
<details><summary>Answer</summary>

The redirection is done by your own shell, before `sudo` starts, and your shell is not root. Use `echo "x" | sudo tee /etc/file`.
</details>

**15. You locked an account with `passwd -l`, but the user still logs in. How?**
<details><summary>Answer</summary>

`passwd -l` only makes the password hash invalid. SSH key login does not use it. Existing sessions and cron jobs go on too. Expire the account with `chage -E 0`, remove `authorized_keys`, end their sessions, and review their cron jobs and any API tokens.
</details>

**16. How is a container different from a VM, in security terms?**
<details><summary>Answer</summary>

A VM has its own kernel, so an attacker must break the hypervisor. A container is a process using the host kernel, so a kernel flaw or a careless setting such as `--privileged` may be enough to escape. For untrusted code I'd use VMs, or containers inside lightweight VMs.
</details>

**17. What is the difference between DAC and MAC? Give the Linux examples.**
<details><summary>Answer</summary>

With DAC, the owner sets access: ordinary permissions and ACLs. With MAC, a central policy decides and the owner can't override it: SELinux and AppArmor. They work together, and both must allow the action. MAC limits the damage when a service is taken over.
</details>

**18. What does `2>&1` do, and does its position matter?**
<details><summary>Answer</summary>

It makes descriptor 2 a copy of wherever 1 points *at that moment*. `cmd > f 2>&1` sends both to the file. `cmd 2>&1 > f` sends errors to the terminal, because 1 had not been moved yet.
</details>

**19. Free memory is 200 MB of 16 GB. Is that a problem?**
<details><summary>Answer</summary>

Not by itself. Linux uses idle memory for cache. I'd look at `available`, at whether swap is being used actively (`vmstat 1`), and in the logs for the out-of-memory killer.
</details>

**20. Why put `/tmp` on its own file system with `noexec,nosuid,nodev`?**
<details><summary>Answer</summary>

Everyone can write there, so it is a popular place to drop files. `noexec` stops programs being run directly, `nosuid` ignores SUID bits and `nodev` ignores device files. A separate file system also stops it filling the main disk. `noexec` is only a hurdle, because a script can still be passed to its interpreter, and some installers need it off.
</details>

**21. What happens when you type `ls` and press Enter?**
<details><summary>Answer</summary>

The shell reads the line, expands variables and wildcards, and checks for aliases, functions and built-ins. Then it searches the folders in PATH in order. It forks, and the child calls `execve` on `/usr/bin/ls`. The loader maps shared libraries. `ls` opens the directory, reads the entries, calls `stat` for details if asked, and writes to descriptor 1. It exits with a status, and the shell, which was waiting, shows the prompt. PATH order is also why having `.` in PATH is dangerous.
</details>

**22. What is the difference between `cron` and systemd timers?**
<details><summary>Answer</summary>

Both schedule work. Timers log to the journal, can depend on other units, can catch up after downtime (`Persistent=true`) and can use the same hardening as services. Cron is simpler and found everywhere. When reviewing a machine, check both.
</details>

### Level 3: Scenarios

**23. You are given a Linux server you have never seen. What do you check in the first ten minutes?**
<details><summary>Answer</summary>

What is it: `hostnamectl`, `uptime`, `ip a`. Who is on it: `w`, `last`, accounts with a shell, UID 0, sudo rules. What runs: `ps -ef --forest`, `systemctl list-units --type=service`. What listens: `ss -tulpn`. What starts by itself: enabled services, timers, cron. Health: `df -h`, `free -h`. Updates pending. Recent errors: `journalctl -p err -b`. I write it all down and change nothing until I understand its purpose and its owner.
</details>

**24. You think a server has been compromised. What do you do, and what don't you do?**
<details><summary>Answer</summary>

I follow the incident plan and tell the right people. I don't reboot or clean up, because that destroys evidence in memory. I contain it, usually by isolating it on the network, not by switching it off. I collect volatile data first: processes, connections, logged-in users, memory if we have the tools. Then logs and a disk image, with hashes and notes of every action. I treat the machine's own commands and logs with suspicion and compare with central logs. Then I find how they got in. Afterwards I rebuild from a known good source, change every secret it held, and close the hole. Deleting the bad file is not a recovery.
</details>

**25. Root's crontab contains `* * * * * /opt/scripts/sync.sh`, and `ls -l` shows `-rwxrwxrwx root root`. Explain the risk and the fix.**
<details><summary>Answer</summary>

Any local user can edit the script, and root runs it within a minute, so every local user is effectively root. Fix: `chown root:root`, `chmod 700`, and check that `/opt/scripts` and its parents aren't writable either. Then check whether it was already changed: content, ctime, version control. I'd search for similar cases with `find / -xdev -perm -0002 -type f`. Last, does it need root at all?
</details>

**26. A developer asks for `NOPASSWD: ALL` in sudo "to save time". What do you answer?**
<details><summary>Answer</summary>

It makes their account equal to root with no further check, so a stolen session or a bad script owns the server. I ask which tasks are slow, and give exact commands for those. I avoid programs that can start a shell, such as editors and pagers. If it is for deployment, a pipeline with its own limited account is better. Offering a working alternative matters more than saying no.
</details>

**27. The disk is full and the application is down. Go.**
<details><summary>Answer</summary>

`df -h` finds which file system, and `df -i` rules out inodes. `du -xh --max-depth=1` narrows it down. If `du` shows much less than `df`, a deleted file is still open, so `lsof +L1`. Commonly it is logs. I don't delete a log in use. I rotate it or truncate it, after checking whether we must keep it as evidence. Service first, then cause: log rotation, alerts at 80%, a separate partition for `/var/log`.
</details>

**28. A monitoring alert says `/usr/bin/ssh` has changed. What now?**
<details><summary>Answer</summary>

First the harmless reason: was the package updated? I check the package log, then `dpkg --verify openssh-client` (or `rpm -V`), and compare the hash with the official package from another machine. If it matches an update at that time, I record it and tune the alert. If not, I treat it as an incident, because a replaced `ssh` can steal passwords. I'd use tools from a trusted source, as other programs may be altered too.
</details>

**29. How would you manage SSH access for 200 servers and 50 engineers?**
<details><summary>Answer</summary>

Not with keys copied by hand. Central identity with single sign-on and MFA, and short-lived SSH **certificates** signed by an internal CA, so nothing needs revoking when someone leaves. Servers trust the CA. Access goes through a bastion with session logging, and groups decide who reaches what. No shared accounts, no root login. An emergency account is sealed, monitored and tested.
</details>

**30. An application must listen on port 443, and the team wants to run it as root. Alternatives?**
<details><summary>Answer</summary>

Root is only needed to bind a port below 1024. Options: a reverse proxy on 443 passing to the app on a high port; give it `CAP_NET_BIND_SERVICE`, ideally with `AmbientCapabilities` in its systemd unit; or systemd socket activation. Then the app runs as its own user, so a flaw in it isn't automatically root.
</details>

---

## Misconceptions that cost marks

| People say | Correct |
|---|---|
| "Permissions are added together" | The first match decides: owner, then group, then other |
| "You need write access on a file to delete it" | On its directory |
| "Linux doesn't get malware" | Servers, containers and devices are targeted constantly |
| "Containers are light VMs" | They are isolated processes on a shared kernel |
| "Locking the password locks the user" | Keys still work |
| "chmod 777 to test" | It tends to stay. Find the actual missing right |
| "Low free memory is bad" | Look at `available` |
| "Root can do anything" | Not under SELinux, in a namespace, or on an immutable file until the flag is removed |

---

## Revision sheet

**Numbers:** r4 w2 x1 · SUID 4000 · SGID 2000 · sticky 1000 · UID 0 root

**Files:** `/etc/passwd` accounts · `/etc/shadow` hashes · `/etc/sudoers` · `/var/log/auth.log` or `secure` · `/etc/ssh/sshd_config` · `/proc/PID/exe`

**Who and what:** `id` `w` `last` `ps -ef --forest` `ss -tulpn` `lsof` `systemctl` `journalctl`

**Find:** SUID `-perm -4000` · writable `-perm -0002` · changed today `-mtime -1` · no owner `-nouser` · capabilities `getcap -r /`

**Signals:** 1 HUP · 2 INT · 9 KILL · 15 TERM

**States:** R S D T Z

**Cron:** minute, hour, day, month, weekday

**Container = namespaces + cgroups + layered files**, sharing the host kernel

**Harden:** Reduce → Patch → Identity → Network → Services → Data → Detect → Verify

**Permission denied:** id → path → ACL → attributes → mount → SELinux/AppArmor
