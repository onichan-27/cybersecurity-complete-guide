# Week 13: How web applications work, and Burp Suite

Previous: [Week 12](week-12.md) · [Index](README.md) · Next: [Week 14](week-14.md)

**Targets for weeks 13–18:** Juice Shop in your own Kali, and PortSwigger Web Security Academy labs. Nothing else.

---

## Session 1: The parts of a web application

**Goal:** know where each decision is made, and who controls it.

### Notes

```mermaid
flowchart LR
    B["Browser<br/>front end"] -->|"HTTP request"| S["Web server and<br/>application"]
    S -->|query| D[("Database")]
    D -->|rows| S
    S -->|"HTTP response"| B
```

```
Browser  ──request──▶  Web server  ──▶  Application  ──query──▶  Database
         ◀─response──              ◀──              ◀──data────
 (attacker controls)        (owner controls everything from here)
```

Modern sites often load one page, and then JavaScript fetches data from an **API** as JSON. Juice Shop works like this. What you see on screen may be less than what the API sends.

**The trust boundary** sits between the browser and the server. Anything in the browser can be changed by its user: HTML, JavaScript, cookies, hidden fields and requests.

So **client-side checks help honest users, and server-side checks provide security.** If JavaScript blocks a negative quantity but the server does not, an attacker simply sends a negative quantity.

| Method | Meant for | Security note |
|---|---|---|
| GET | Reading | Parameters appear in the URL, history and logs. Never change data with GET |
| POST | Sending or creating | Body is not in the URL, but is **not** hidden from the user |

### Lab

1. Start Juice Shop and open the browser's developer tools (F12).
2. In **Network**, reload and find the requests that return JSON.
3. In **Storage**, list the cookies and local storage.
4. Register a test account with invented details. Watch the request it sends.

### Check yourself

1. A shop hides the Delete button from ordinary users. Is that enough?

<details><summary>Answer</summary>

No. The user can still send the delete request directly. The server must check permission.

</details>

---

## Session 2: Cookies, sessions and origins

**Goal:** explain how a site remembers you, and how that is protected.

### Notes

After login the server gives the browser either:

- a **session ID**: a random value, with the real data kept on the server, or
- a **token** such as a JWT: the data itself, signed so that changes are noticed

Whoever holds either one *is* the user, as far as the server knows.

**Cookie flags:**

| Flag | Effect | Protects against |
|---|---|---|
| `HttpOnly` | JavaScript cannot read it | Cookie theft through XSS |
| `Secure` | Sent only over HTTPS | Reading on the network |
| `SameSite=Lax` or `Strict` | Limits sending from other sites | CSRF |

Good sessions are random and long, get a **new ID after login**, expire, and are destroyed on the server at logout.

**Same-origin policy (SOP).** An origin is scheme + host + port. JavaScript from one origin cannot *read* responses from another. Without this, any site you visit could read your webmail.

| Compared with `https://shop.example` | Same origin? |
|---|---|
| `https://shop.example/cart` | Yes |
| `http://shop.example` | No (scheme) |
| `https://api.shop.example` | No (host) |
| `https://shop.example:8443` | No (port) |

SOP stops *reading*. It does not stop every kind of *sending*, which is why CSRF exists (week 16). **CORS** headers let a server relax the rule for chosen origins. A careless CORS setting opens a hole.

### Check yourself

1. A session cookie has `Secure` but not `HttpOnly`. What is the danger?
2. Why give a new session ID after login?

<details><summary>Answers</summary>

1. A script injected into the page can read and steal it.
2. Otherwise an attacker could plant a known ID before login and use it afterwards (session fixation).

</details>

---

## Session 3: Setting up Burp Suite

**Goal:** see and change your own traffic.

### Notes

```mermaid
flowchart LR
    B["Browser"] <-->|"you can read and change<br/>each request"| P["Burp Suite proxy<br/>127.0.0.1:8080"] <--> S["Your practice site"]
```

**Burp Suite Community** is a proxy that sits between browser and server and lets you pause, read and change each request.

| Tool | Use |
|---|---|
| Proxy > HTTP history | Everything that passed through. Start here |
| Proxy > Intercept | Pause requests to edit them live |
| Repeater | Send one request again and again with changes. Your main tool |
| Decoder | Convert Base64, URL encoding and so on |
| Comparer | Find differences between two responses |
| Intruder | Automated variations. Slowed down in the free edition |

To read HTTPS, Burp presents its own certificate, so the browser must trust **Burp's CA**. Install it only in a browser used for labs, never in your everyday browser.

### Lab

1. In Kali, open Burp with a temporary project. Try **Proxy > Open browser**. If the built-in browser does not work on ARM64, use Firefox instead:
   - Set the manual proxy to `127.0.0.1`, port `8080`, also for HTTPS.
   - Open `http://burp`, download the CA certificate, and import it in Firefox's certificate settings.
   - Firefox skips the proxy for local addresses. In `about:config`, set `network.proxy.allow_hijacking_localhost` to `true`.
2. Browse Juice Shop and watch the HTTP history.
3. Set the scope to `http://127.0.0.1:3000` and filter the history to in-scope items.

### Check yourself

1. Your browser is stuck loading forever. What did you probably forget?

<details><summary>Answer</summary>

Intercept is on and a request is waiting for you to forward it.

</details>

---

## Session 4: Repeater and mapping

**Goal:** change a request by hand and predict the result.

### Notes

A tester's loop:

1. **Map** every page, parameter and API call.
2. **Ask** what the developer assumed about each one.
3. **Break** one assumption at a time.
4. **Compare** the response: status, length, content, time.

Change only one thing at once, or you will not know what caused the difference.

### Lab

1. Use Juice Shop fully as your test user: search, view products, add to basket, leave feedback.
2. Build a map from the history:

   | Method | Path | Parameters | Login needed? | Question to ask |
   |---|---|---|---|---|
   | GET | `/rest/products/search` | `q` | No | Is `q` put into a query? |

3. Send one request to Repeater. Predict the result, then change each in turn: a number to text, a number to a negative, a removed parameter, a removed login token.
4. Work through the Academy's introductory material, and the free HTB Academy Web Requests module if you want more practice.

### Check yourself

1. Removing the token from a request still returns your basket. What have you found?

<details><summary>Answer</summary>

Broken access control: the server is not checking who is asking.

</details>

---

## Session 5: Script and review

### Script task

Log in to **your local** Juice Shop with your test account:

```python
import os
import requests

BASE = "http://127.0.0.1:3000"
session = requests.Session()
reply = session.post(
    f"{BASE}/rest/user/login",
    json={"email": os.environ["LAB_EMAIL"], "password": os.environ["LAB_PASSWORD"]},
    timeout=5,
)
reply.raise_for_status()
token = reply.json()["authentication"]["token"]
session.headers["Authorization"] = f"Bearer {token}"
print("Logged in, token length:", len(token))
```

Check the path and field names against your Burp history, since they can change between versions. The password comes from an environment variable so that it never ends up in Git.

Then write a function that requests a list of paths with and without the token, and prints both status codes side by side.

### Week review

1. Where is the trust boundary?
2. What do `HttpOnly`, `Secure` and `SameSite` each do?
3. What makes two URLs the same origin?
4. Which Burp tool do you use to repeat one request?

**Pass this week when:** you can change a request by hand and correctly predict what comes back. Turn the proxy off when you finish.
