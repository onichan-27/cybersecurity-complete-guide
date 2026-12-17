# Week 17: SSRF, file upload and command injection

Previous: [Week 16](week-16.md) · [Index](README.md) · Next: [Week 18](week-18.md)

Skip labs that need Burp Suite Professional, such as those that rely on Burp Collaborator.

---

## Session 1: Server-side request forgery

**Goal:** use a server as your messenger, in a lab.

### Notes

Some features make the *server* fetch a URL: link previews, importing a picture from a web address, webhooks. With SSRF, the attacker chooses the URL.

```
POST /check-stock
stockApi=http://stock.internal/item/5      normal
stockApi=http://localhost/admin            attack
```

**Why that is serious:** the request comes from *inside*. The server may reach things that the attacker cannot:

| Target | Why it is interesting |
|---|---|
| `127.0.0.1` | Admin pages that trust local visitors |
| Private ranges such as `10.x` | Internal systems behind the firewall |
| `169.254.169.254` | Cloud metadata service, which may hand out credentials |

**Blind SSRF** means the request happens but you never see the answer.

**Why block-lists fail:** `127.0.0.1` can be written in other ways, such as `127.1` or as a single number. A name you control can point to an internal address, and an allowed site can redirect to a forbidden one.

**Fix:**

- Allow-list the exact hosts needed
- Better still, accept an ID and let the server build the URL
- Check the final resolved address, and do not follow redirects blindly
- Block outgoing traffic the server has no need for
- In the cloud, require the newer, token-based metadata service

### Lab

PortSwigger Academy, **SSRF** topic: the Apprentice labs.

### Check yourself

1. A feature fetches `https://` addresses only. Is it safe from SSRF?

<details><summary>Answer</summary>

No. Internal services may use HTTPS, and an allowed address can redirect somewhere else.

</details>

---

## Session 2: File upload

**Goal:** list everything that can go wrong with one upload button.

### Notes

```mermaid
flowchart TD
    U["Upload"] --> S{"Size and type<br/>allowed?"}
    S -->|No| X["Reject"]
    S -->|Yes| R["New random name"] --> T["Store outside<br/>the web root"] --> D["Serve as data,<br/>never run it"]
```

The worst case is uploading a file that the server then **runs**. A **web shell** is a script that takes commands from the attacker through web requests.

| Check | Can the attacker control it? |
|---|---|
| `Content-Type: image/png` | Yes, it is only a header |
| File extension | Yes. Also tricks such as `.php5` or double extensions |
| First bytes of the file | Yes. A file can start like an image and still hold code |
| Name | Yes. `../../x` is path traversal |
| Size | Yes. A huge file fills the disk |

**The strongest defence is where and how you store it:**

1. Store outside the web folder, or on a separate service
2. Make sure nothing in that place can be executed
3. Create a new random name and keep the original only as text
4. Allow-list extensions, and check that the content matches
5. Limit size
6. Re-encode images, which discards most hidden content
7. Serve from a separate domain, with `Content-Disposition: attachment` where suitable

An uploaded SVG or HTML file can also carry JavaScript, which gives you stored XSS.

### Lab

PortSwigger Academy, **File upload vulnerabilities** topic: the Apprentice labs. Only upload the simple file the lab describes.

### Check yourself

1. Which single change removes the most risk if you can only make one?

<details><summary>Answer</summary>

Storing files where the server will never execute them.

</details>

---

## Session 3: OS command injection

**Goal:** see "data treated as code" for the third time.

### Notes

A network tool page runs `ping` for you:

```python
subprocess.run("ping -c 1 " + host, shell=True)     # vulnerable
```

With `host` set to `127.0.0.1; id`, the shell sees **two** commands.

| Characters | Meaning in a Linux shell |
|---|---|
| `;` or a new line | Then run the next |
| `&&` | Run the next if the first worked |
| `\|\|` | Run the next if the first failed |
| `\|` | Send output to the next |
| `$( )` or backticks | Run this first and insert its output |

**Fix, best first:**

1. Do not call the shell. Use a library for the job.
2. Pass arguments as a **list**, with no shell:

   ```python
   subprocess.run(["ping", "-c", "1", host], check=True)
   ```

3. Check the input against an allow-list. For an address, let `ipaddress.ip_address(host)` refuse anything else.

The list form stops shell tricks, but **argument injection** may remain: a value beginning with `-` could be taken as an option. That is why step 3 still matters.

Run [scripts/command_demo.py](scripts/command_demo.py):

```
shell=True:
hello
INJECTED
argument list:
hello; echo INJECTED
```

### Lab

PortSwigger Academy, **OS command injection** topic: the Apprentice lab.

---

## Session 4: One root cause

**Goal:** connect weeks 14 to 17.

### Notes

| Attack | Untrusted data reaches | Fix |
|---|---|---|
| SQL injection | Database query | Parameters |
| XSS | HTML or JavaScript | Output encoding |
| Command injection | Shell | Argument list, no shell |
| Path traversal | File path | Resolve, then check |
| SSRF | Server's outgoing request | Allow-list |
| File upload | Server's file system | Safe storage, new name |

Ask these four questions about **any** input in **any** application:

1. Where does this value go?
2. Who interprets it there?
3. Could that interpreter mistake data for instructions?
4. What can it reach if it does?

### Lab

Go back to your Juice Shop map from week 13. Beside each parameter write where you think it goes and which attack fits. Test three of them.

---

## Session 5: Script and review

### Script task

Write a safe ping wrapper:

1. Takes one address from the command line
2. Refuses anything that `ipaddress.ip_address()` does not accept
3. Uses an argument list and a timeout
4. Prints "reachable" or "not reachable" from the exit code

Test it with `127.0.0.1`, `127.0.0.1; id`, `-h` and an empty value. Only the first should run `ping`.

### Week review

1. Why is SSRF dangerous in the cloud?
2. Why is `Content-Type` worthless as a security check?
3. What does `shell=True` change?
4. Give one strong defence for each of the three attacks.

**Pass this week when:** you can fill in the "one root cause" table from memory.
