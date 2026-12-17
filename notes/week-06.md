# Week 6: Python and Git

Previous: [Week 5](week-05.md) · [Index](README.md) · Next: [Week 7](week-07.md)

**Skip any session whose topic you passed in the self-test.** Try each script yourself before opening the finished version in [scripts/](scripts/).

---

## Session 1: The Python you need

**Goal:** read and write short scripts with confidence.

### Notes

```python
name = "ssh"                      # text (str)
ports = [22, 80, 443]             # list: ordered
service = {22: "ssh", 80: "http"} # dictionary: look up by key
seen = {"10.0.0.1", "10.0.0.2"}   # set: no duplicates

def describe(port):
    return service.get(port, "unknown")   # a default instead of an error

for port in ports:
    print(f"{port} -> {describe(port)}")
```

**Files and errors:**

```python
try:
    with open("auth.log", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            print(line.strip())
except FileNotFoundError:
    print("No such file")
```

`with` closes the file for you. `errors="replace"` matters for logs, because attackers and broken programs put strange bytes in them. Catch **specific** errors. A bare `except:` hides real bugs.

**Virtual environments** keep each project's packages separate:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install requests
```

Check a package's exact name before installing. Attackers publish packages with names one letter away from popular ones.

### Lab

Write a script that takes the text below and prints each word with its count, most common first. Do it once with a plain dictionary, then again with `collections.Counter`.

`"failed failed accepted failed closed accepted"`

### Check yourself

1. When would you use a set instead of a list?
2. What does `service.get(99, "unknown")` do that `service[99]` does not?

<details><summary>Answers</summary>

1. When you care about unique items or fast "is it in there?" checks.
2. It returns the default. `service[99]` raises a `KeyError`.

</details>

---

## Session 2: Script 1, the log parser

**Goal:** turn log lines into counts with regular expressions.

### Notes

A **regular expression** describes a text pattern:

| Piece | Matches |
|---|---|
| `\d+` | One or more digits |
| `\S+` | One or more non-space characters |
| `( )` | Captures a part to use later |
| `(?: )?` | An optional part that is not captured |

The pattern for failed logins:

```python
r"Failed password for (?:invalid user )?(\S+) from (\S+) port"
```

Read it aloud: the fixed text, then optionally `invalid user `, then capture the username, then `from`, then capture the address, then `port`.

`argparse` gives your script proper options and a free `--help`.

**A trap in real logs:** the logging system may squash repeats into one line, such as `message repeated 3 times: [ Failed password ...]`. Counting lines would give 1 instead of 3.

### Lab

1. Write the parser. It should take a file name and an optional `--top N`.
2. Test on [samples/auth.log](samples/auth.log). You should get student 3, admin 2, root 1, and 5 and 1 for the two addresses.
3. Add a line with `message repeated` to a copy of the sample and make sure you still count correctly.
4. Compare with [scripts/failed_logins.py](scripts/failed_logins.py).

### Check yourself

1. What does the `r` before the pattern do?
2. Why is the `invalid user` part optional?

<details><summary>Answers</summary>

1. It makes a raw string, so backslashes reach the regex engine unchanged.
2. The log only includes it when the account does not exist.

</details>

---

## Session 3: Script 2, the port checker

**Goal:** understand what a scanner does underneath.

### Notes

`socket.create_connection((host, port), timeout=1)` performs the full TCP handshake. Three things can happen:

| Result | What came back | Meaning |
|---|---|---|
| Success | SYN-ACK | Open |
| `ConnectionRefusedError` | RST | Closed, but the host is there |
| `TimeoutError` | Nothing | Filtered by a firewall, or no host |

Without a timeout, one filtered port could hang your script for over a minute.

### Lab

1. Write a script that takes a host and a list of ports.
2. Run it against **your own Ubuntu VM** for ports 22, 80 and 8000.
3. Start `python3 -m http.server 8000` on Ubuntu and run it again.
4. Compare with [scripts/port_check.py](scripts/port_check.py).

Expected, with a web server running on only the first port:

```
127.0.0.1:8765   open
127.0.0.1:8766   closed
```

### Check yourself

1. Why does "refused" prove the host is up?
2. What would change for UDP?

<details><summary>Answers</summary>

1. Something had to send the RST.
2. UDP has no handshake, so silence could mean open or filtered. That makes UDP scanning slow and uncertain.

</details>

---

## Session 4: Script 3, web headers

**Goal:** make web requests from code and read security headers.

### Notes

With `requests`:

```python
import requests
response = requests.get("http://127.0.0.1:3000", timeout=5)
print(response.status_code)
for name, value in response.headers.items():
    print(f"{name}: {value}")
```

Always set `timeout`, because `requests` has none by default.

**Headers to notice:**

| Header | Purpose |
|---|---|
| `Content-Security-Policy` | Limits where scripts can come from (week 16) |
| `Strict-Transport-Security` | Tells browsers to use HTTPS only |
| `X-Content-Type-Options: nosniff` | Stops browsers guessing file types |
| `X-Frame-Options` | Stops other sites framing the page |
| `Server` | May reveal software and version |

A missing header is usually a minor finding, not a break-in.

### Lab

1. Start Juice Shop in Kali (week 1) and print its headers.
2. Report which of the headers above are missing.
3. Make it handle a 404 without crashing.
4. Compare with [scripts/show_headers.py](scripts/show_headers.py), which uses only the standard library.

### Check yourself

1. What happens to a script with no timeout if a server accepts the connection but never replies?

<details><summary>Answer</summary>

It can wait forever.

</details>

---

## Session 5: Git, publishing and review

**Goal:** your first portfolio piece.

### Notes

```mermaid
flowchart TD
    W["Working folder"] -->|"git add"| S["Staging area"] -->|"git commit"| L["Local history"] -->|"git push"| G["GitHub"]
    G -->|"git pull"| W
```

Git keeps the history of a folder. Changes move through three places: your **working folder**, the **staging area** (`git add`), then the **repository** (`git commit`). `git push` sends commits to GitHub.

```bash
git init
git status
git add failed_logins.py README.md
git diff --staged
git commit -m "Add failed login summary script"
git remote add origin git@github.com:YOURNAME/security-scripts.git
git push -u origin main
```

If the push says `main` does not exist, your branch has another name. Rename it with `git branch -M main`.

**Secrets are forever.** Deleting a password in a later commit leaves it in the history. If you push a secret, **change the secret first**, then clean up. Prevent it with a `.gitignore`:

```
.venv/
.env
*.pem
*.key
*.log
```

`git diff --staged` before each commit is the habit that catches mistakes.

**A good README** answers four questions: what does it do, how do I run it, what does the output look like, and what are its limits?

### Lab

1. Create a repository named `security-scripts` with your three scripts and a README.
2. Include only invented sample data, never your real logs.
3. State in the README that the port checker is for your own systems.
4. Push, then open the page while logged out and read it as a stranger would.

### Final check for Phase 1

Repeat the [week 2](week-02.md) tasks you failed.

- [ ] Bandit level 20
- [ ] Subnet a /24 by hand
- [ ] Explain a website visit
- [ ] Log summary script
- [ ] Explain the Windows terms
- [ ] Push to GitHub

**Pass this week when:** every box is ticked and your scripts are on GitHub (**portfolio piece 1**).
