# Week 1: Lab setup

[Index](README.md) · Next: [Week 2](week-02.md)

**By the end:** two VMs that can talk to each other, a vulnerable web app that only Kali can open, and a notes system you will actually use.

---

## Session 1: Virtual machines and your first install

**Goal:** Kali Linux running on your Mac.

### Notes

A **virtual machine (VM)** is a whole computer simulated in software. Your Mac is the **host**. Each VM is a **guest** with its own disk, memory, operating system and network address. Security people use VMs because a guest can be broken, infected or misconfigured and then thrown away without touching the host.

**Processor type matters.** Your Mac has an ARM64 chip (also written `arm64` or `aarch64`). Most PCs use x86-64 (also written `amd64`). Software is built for one or the other:

| Situation | Result on your Mac |
|---|---|
| ARM64 guest | Runs at close to full speed (virtualisation) |
| x86-64 guest | Every instruction is translated (emulation), so it is slow |

So every image you download should say **ARM64**. If a tool later fails with `Exec format error`, you almost certainly downloaded the x86-64 version.

**Memory budget (16 GB total).** Leave at least 6 GB for macOS.

| VM | Memory | Processors | Disk |
|---|---|---|---|
| Kali | 4 GB | 2–4 | 40 GB |
| Ubuntu Server | 2 GB | 2 | 25 GB |

### Lab

1. Install **UTM** from its official website, or VMware Fusion.
2. Download the **ARM64 installer image** of Kali from kali.org.
3. Check the download has not been altered. On your Mac, run the command below and compare the result with the SHA-256 value on the Kali download page.

   ```bash
   shasum -a 256 ~/Downloads/kali-linux-*-arm64.iso
   ```

4. Create a new VM: choose **Virtualize** (not Emulate), then Linux, then the image.
5. Install with the defaults. Choose your own username and a password you use nowhere else.
6. Update it:

   ```bash
   sudo apt update && sudo apt full-upgrade -y
   ```

7. Confirm the architecture with `uname -m`. You want `aarch64`.

### Check yourself

1. What is the difference between virtualisation and emulation?
2. Why compare the SHA-256 value?

<details><summary>Answers</summary>

1. Virtualisation runs guest instructions directly on a matching processor. Emulation translates instructions made for a different processor, which is much slower.
2. If even one byte of the file changed, through corruption or tampering, the hash would be completely different.

</details>

**Common mistakes:** picking Emulate; downloading the `amd64` image; leaving the installer image attached, so the VM boots the installer again.

---

## Session 2: Ubuntu Server and VM networking

**Goal:** both VMs on the same private network.

### Notes

```mermaid
flowchart TD
    subgraph MAC["Your Mac (the host)"]
        H["Virtualisation app"]
        H --> K["Kali VM<br/>practice tools"]
        H --> U["Ubuntu VM<br/>server to harden"]
        K <-->|"virtual network"| U
    end
```

A VM's virtual network card can be connected in different ways:

| Mode | Guest can reach | Who can reach the guest | Use it for |
|---|---|---|---|
| NAT / Shared | Internet, usually other guests | Host | Normal use, updates |
| Host-only | Host and other guests | Host and other guests | Vulnerable targets |
| Bridged | Everything on your home network | Everyone on your home network | Avoid for lab targets |

**Bridged** puts the guest directly on your Wi-Fi as if it were another laptop. That would expose a deliberately weak machine to every device in the house.

Useful commands:

| Command | Tells you |
|---|---|
| `ip a` | Your network cards and addresses |
| `ip r` | Your routes, including the default gateway |
| `ping -c 4 ADDRESS` | Whether a machine replies |

In `ip a`, look for a line such as `inet 192.168.64.5/24`. The address is `192.168.64.5`, and `/24` is the size of the network (week 4). Ignore `lo`, which is the loopback card, meaning "this machine itself".

### Lab

1. Install **Ubuntu Server for ARM** in a second VM. Tick **Install OpenSSH server** when asked.
2. Put both VMs on the same network mode (Shared is fine for now).
3. Run `ip a` in each and write down both addresses.
4. Ping Ubuntu from Kali, then Kali from Ubuntu.
5. From Kali, connect over SSH: `ssh youruser@UBUNTU_ADDRESS`. Type `exit` to leave.

### Check yourself

1. Which address in `ip a` would you give another VM so it can reach you?
2. Ping fails, but both VMs have internet. What do you check first?

<details><summary>Answers</summary>

1. The `inet` address on the ethernet card (for example `enp0s1` or `eth0`), not `127.0.0.1`.
2. That both are on the same network mode and their addresses are in the same range.

</details>

**Common mistakes:** pinging `127.0.0.1` (that is yourself); assuming addresses never change. They can change after a restart, so check again.

---

## Session 3: Snapshots and recovery

**Goal:** break a VM on purpose and bring it back.

### Notes

```mermaid
flowchart LR
    A["Clean install"] -->|"take snapshot"| B["Snapshot"]
    B --> C["Experiment"]
    C -->|"it broke"| D["Restore"]
    D --> B
```

A **snapshot** saves a VM's state at one moment so you can return to it. Take one **before** any risky change. A snapshot is not a backup: it lives on the same disk as the VM, so losing that disk loses both.

VMware Fusion has snapshots in its menu. If your version of UTM has no snapshot option, shut the VM down and use **Clone** instead. It takes more disk space but does the same job.

Name them so your future self understands: `2026-12-20 clean + updated`, not `snapshot 3`.

### Lab

1. Shut down both VMs cleanly: `sudo poweroff`.
2. Take a snapshot or clone of each, named `clean + updated`.
3. Start **Ubuntu** and break it. Check the prompt says Ubuntu, **not your Mac**, before you run this:

   ```bash
   sudo mv /etc/ssh/sshd_config /etc/ssh/sshd_config.broken
   sudo systemctl restart ssh
   ```

4. See what failed: `systemctl status ssh`.
5. Try SSH from Kali and note the exact error.
6. Restore the snapshot and confirm SSH works again.

### Check yourself

1. When should you take a snapshot?
2. Why is it not a backup?

<details><summary>Answers</summary>

1. After a clean setup, and before every risky or hard-to-undo change.
2. It depends on the same disk and VM files. If those are lost, so is the snapshot.

</details>

**Common mistakes:** keeping dozens of old snapshots, which fill your disk; running lab commands in the Mac terminal by accident. Give each terminal a different colour.

---

## Session 4: A safe practice target

**Goal:** Juice Shop running inside Kali and reachable from nowhere else.

### Notes

A **container** packages an application with everything it needs, and shares the host system's kernel. It starts in seconds and is lighter than a VM, but it is also less strongly isolated. **Docker** is the tool that runs containers.

**Listening addresses** decide who can connect to a service:

| Address | Who can connect |
|---|---|
| `127.0.0.1` | Only this same machine |
| `0.0.0.0` | Anyone who can reach this machine on any of its addresses |

This one detail is behind many real breaches: a database or admin page meant for local use was listening on `0.0.0.0`.

Reading the command you are about to run:

```bash
sudo docker run --rm -p 127.0.0.1:3000:3000 bkimminich/juice-shop
```

- `run` starts a new container, and `--rm` deletes it when it stops
- `-p 127.0.0.1:3000:3000` means: local address, port on Kali, port inside the container
- `bkimminich/juice-shop` is the image to download and run

### Lab (inside Kali)

1. Install and start Docker:

   ```bash
   sudo apt install -y docker.io
   ```

   ```bash
   sudo systemctl start docker
   ```

2. Run the command above. If it reports a platform or `exec format` error, the image has no ARM64 build for that version. Look at the project's official docs for a supported tag or for running it with Node.js.
3. Open `http://127.0.0.1:3000` in Kali's browser.
4. In another terminal, check what it listens on:

   ```bash
   ss -tln | grep 3000
   ```

   You want `127.0.0.1:3000`. If you see `0.0.0.0:3000` or `*:3000`, stop it and fix the `-p` option.
5. Prove it from **Ubuntu**: `curl -m 5 http://KALI_ADDRESS:3000` must fail.
6. Press Ctrl+C in the first terminal to stop it.

### Check yourself

1. What changes if you write `-p 3000:3000`?
2. Why test from Ubuntu instead of trusting the setting?

<details><summary>Answers</summary>

1. Docker publishes on all addresses, so any machine that can reach Kali can open the vulnerable app.
2. A control only counts once you have tested it from where an attacker would be.

</details>

**Common mistakes:** leaving the app running all day; using real passwords in it.

---

## Session 5: Notes, GitHub and review

**Goal:** a place where every week's work goes.

### Notes

You will forget most commands within days. Good notes are searchable and written in your own words. One note per topic, always with the same headings:

```
# Topic
Idea in one sentence:
Commands (with what each option does):
What went wrong:
How I fixed it:
Question I still have:
```

"What went wrong" is the most valuable part, because you will hit the same errors again.

**MFA (multi-factor authentication)** means proving who you are with two different kinds of evidence, such as a password plus a code from your phone. Your GitHub account will represent you to employers, so protect it.

### Lab

1. Create a notes folder. Plain Markdown files are enough.
2. Create a GitHub account with a long, unique password and turn on MFA. Save the recovery codes somewhere safe and offline.
3. Write three notes: VM network modes, Docker listening addresses, and one problem you hit this week.

### Week review

Answer aloud without looking:

1. What is the difference between a host and a guest?
2. What are the three network modes, and which one is wrong for a vulnerable target?
3. What does listening on `127.0.0.1` mean?
4. How do you recover a broken VM?

**Pass this week when:** your VMs can reach each other, you have restored one from a snapshot or clone, and Juice Shop opens inside Kali but not from Ubuntu.
