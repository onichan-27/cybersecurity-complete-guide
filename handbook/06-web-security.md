# Chapter 6: Web application security

Previous: [Security concepts](05-security-concepts.md) · [Handbook index](README.md) · Next: [Vulnerability management](07-vulnerability-management.md)

For application security and testing roles, this chapter decides the interview. For defensive roles, it is still tested in almost every one. The labs are in weeks [13](../notes/week-13.md) to [18](../notes/week-18.md). Here you learn to *explain* and *fix*.

**Contents:** [1 One idea](#1-one-idea-behind-most-flaws) · [2 Browser model](#2-the-browser-security-model) · [3 Sessions](#3-sessions-and-tokens) · [4 SQL injection](#4-sql-injection) · [5 XSS](#5-cross-site-scripting) · [6 CSRF](#6-csrf) · [7 Access control](#7-broken-access-control) · [8 SSRF](#8-ssrf) · [9 Other classes](#9-other-classes-you-must-know) · [10 APIs](#10-api-security) · [11 Headers](#11-security-headers) · [12 OWASP 2025](#12-owasp-top-102025) · [13 Code review](#13-code-review-practice) · [14 Testing method](#14-how-to-describe-a-test) · [Interview questions](#interview-questions) · [Revision sheet](#revision-sheet)

**How to answer any "explain vulnerability X" question, in five steps:**

> **What it is → why it happens → how it is used, with one example → impact → fix, and how to verify it**

Most candidates stop at step three. Steps four and five get the job.

---

## 1. One idea behind most flaws

```mermaid
flowchart LR
    U["Untrusted input"] --> J{"Joined into<br/>instructions?"}
    J -->|Yes| A["Interpreter obeys the input:<br/>injection flaw"]
    J -->|"No, passed separately"| S["Interpreter sees only data:<br/>safe"]
```

Applications build instructions for other systems: a database, a shell, a browser, a template engine. A flaw appears when **untrusted data crosses into the instructions**.

| Interpreter | Flaw |
|---|---|
| SQL database | SQL injection |
| Browser | XSS |
| Operating system shell | Command injection |
| Template engine | Server-side template injection |
| XML parser | XXE |
| File system | Path traversal |
| Object loader | Insecure deserialisation |

**The same three defences always apply, in this order:**

1. **Separate** data from instructions (parameters, argument lists, safe APIs)
2. **Encode** for the exact place, where separation is impossible (HTML output)
3. **Validate** against what is expected (allow-list), as an extra layer

Input validation is *not* the main defence. A person really can be called O'Brien, and a comment may contain `<`. The fix belongs where data meets the interpreter.

The other large group is **missing decisions**: the code works, but nobody asked "is this person allowed?" No scanner can know your business rules, so these are found by thinking.

---

## 2. The browser security model

**Origin** = scheme + host + port. The **same-origin policy** lets a page *send* many kinds of request elsewhere, but not *read* the answers.

**Site** is wider than origin: `app.example.com` and `api.example.com` are the same *site* but different *origins*. `SameSite` cookies use *site*. So a weak subdomain can undermine `SameSite` protection.

### CORS

```mermaid
sequenceDiagram
    participant P as Page on partner.example
    participant B as Browser
    participant A as API on another origin
    P->>B: Request with JSON
    B->>A: Preflight OPTIONS: may this origin do this?
    A-->>B: Allowed origin: partner.example
    B->>A: The real request
    A-->>B: Response
    B-->>P: Page may read it, because the origin was allowed
```

CORS **loosens** the same-origin policy. It is not a protection that you add.

```
Origin: https://partner.example
   ↓
Access-Control-Allow-Origin: https://partner.example
Access-Control-Allow-Credentials: true
```

**The dangerous mistake:** the server copies whatever `Origin` it receives into the answer, and also allows credentials. Now *any* website can read a logged-in user's data. Browsers refuse `*` together with credentials, and developers "fix" that by copying the origin.

**Preflight:** for requests beyond simple ones (for example with `Content-Type: application/json` or a custom header), the browser first sends `OPTIONS` to ask permission. Simple requests are sent with no question, and only reading is blocked.

> CORS protects users' data in *browsers*. It does nothing against `curl`. It is not access control.

---

## 3. Sessions and tokens

```mermaid
sequenceDiagram
    participant U as Browser
    participant S as Server
    U->>S: Username and password
    Note over S: Creates a new random session ID
    S-->>U: Set-Cookie: session ID
    U->>S: Next request, cookie sent automatically
    Note over S: Looks up the session, then checks permission
    S-->>U: Page
```

| | Server-side session | JWT |
|---|---|---|
| State | On the server | In the token |
| Logout | Immediate | Hard, until it expires |
| Scaling | Needs a shared store | Easy |
| Change of rights | Immediate | Old rights until expiry |

**Where to keep a token in the browser:**

| Place | XSS can read it | Sent automatically (CSRF) |
|---|---|---|
| `localStorage` | **Yes** | No |
| `HttpOnly` cookie | No | Yes, so add `SameSite` and a CSRF token |

Usual advice: an `HttpOnly; Secure; SameSite` cookie. Add that XSS can still *act* as the user without reading the cookie, so this limits harm but does not remove it.

**A good session cookie:**

```
Set-Cookie: __Host-session=<random>; Path=/; Secure; HttpOnly; SameSite=Lax
```

The `__Host-` prefix makes browsers insist on `Secure`, `Path=/` and no `Domain`, so that subdomains can't set or overwrite it.

**Session fixation:** the attacker makes the victim use a known session ID before login. **Fix:** create a new ID at login and at every change of privilege.

---

## 4. SQL injection

**What:** user input changes the meaning of a query.
**Why:** text is joined into SQL.

```python
query = "SELECT * FROM users WHERE name = '" + name + "'"
```

```mermaid
flowchart TD
    N["Name typed by the user"]
    N --> V["Joined into the SQL text"] --> V2["Database parses input and query together"] --> V3["Input can change the query"]
    N --> P["Sent as a parameter"] --> P2["Database has already parsed the query"] --> P3["Input can only be a value"]
```

**Types:**

| Type | How the result comes back |
|---|---|
| In-band (union, error) | In the response |
| Blind boolean | The page differs between true and false |
| Blind time | The response is slower |
| Out-of-band | Through another channel, such as DNS |
| **Second order** | Stored safely first, then joined into a query *later* elsewhere |

**Second order** is a great follow-up topic. Registration uses parameters and stores a name with a quote in it. A report job reads the name *from the database*, trusts it, and joins it into a query. Lesson: data does not become trusted by being in your database.

**Impact:** read or change all data, log in as others, and, depending on the database and its rights, read files or run commands.

**Fix:**

```python
db.execute("SELECT * FROM users WHERE name = ?", (name,))
```

**Why it works:** the database parses the query *first*, with the placeholder. The value arrives afterwards and can only be a value. It is *not* "escaping done for you".

**Where parameters can't be used:** table names, column names, `ASC` or `DESC`. Use a fixed map:

```python
SORT_COLUMNS = {"name": "name", "date": "created_at"}
column = SORT_COLUMNS.get(user_choice, "name")
query = f"SELECT name, created_at FROM users ORDER BY {column}"
```

**An ORM is not a guarantee.** Most have a raw query function, and people join text there too. Stored procedures are also vulnerable if they build SQL inside.

**Verify the fix:** the same test input is now treated as plain text, and an automated test proves it.

---

## 5. Cross-site scripting

```mermaid
sequenceDiagram
    participant A as Attacker
    participant S as Your site
    participant V as Victim's browser
    A->>S: Comment containing a script
    Note over S: Stored, and not encoded on output
    V->>S: Opens the page
    S-->>V: Page including the script
    Note over V: Script runs as the victim
```

**What:** an attacker's script runs in a victim's browser, as part of your site.

**Types:** reflected, stored and DOM-based are explained in [week 16](../notes/week-16.md). For interviews, be ready to say *which side is at fault*: reflected and stored are normally server-side output mistakes, and DOM-based is a mistake in your own JavaScript. With DOM XSS, the payload may never reach the server (anything after `#` is not sent), so **server logs and a WAF may never see it**.

**Impact, stated properly:**

> "The script runs with the user's session. It can read anything they can see and do anything they can do. For an administrator, that could mean creating another administrator. `HttpOnly` prevents cookie theft, but not those actions."

**Encoding by context:**

| Place | Right encoding | Example |
|---|---|---|
| HTML text | HTML entities | `<` → `&lt;` |
| Attribute | HTML entities, **and always quotes around it** | `"` → `&quot;` |
| JavaScript string | JavaScript escapes, or put data in JSON | `<` |
| URL parameter | Percent encoding | `%3C` |
| A whole link | Check the scheme is `https:` | refuse `javascript:` |

**Content Security Policy**, the strict form:

```
Content-Security-Policy: script-src 'nonce-r4nd0m' 'strict-dynamic'; object-src 'none'; base-uri 'none'
```

The server makes a new random nonce for each response and puts it on its own script tags. An injected script has no nonce, so it doesn't run. Lists of allowed domains are weaker, because one of those domains often hosts something abusable.

Introduce it with `Content-Security-Policy-Report-Only`, read the reports, fix, then enforce.

**Fix order:** framework auto-encoding → safe DOM functions (`textContent`) → a sanitiser library if HTML is needed → CSP → `HttpOnly`.

---

## 6. CSRF

```mermaid
sequenceDiagram
    participant V as Victim's browser (logged in)
    participant E as Other site
    participant S as Your site
    V->>E: Opens a page
    E-->>V: Page that sends a hidden form
    V->>S: Change email, with the victim's cookie
    Note over S: With no token or SameSite, it looks genuine
```

**What:** another site makes the victim's browser send a request that changes something, with their cookies attached.

**Why:** cookies are sent according to the *destination*, and the server cannot tell who caused the request.

| Needs | So the defence is |
|---|---|
| Cookies sent automatically | `SameSite` |
| A predictable request | A random CSRF token |
| No extra confirmation | Password or MFA for sensitive actions |

**Is CSRF dead because of `SameSite=Lax`?** A good, balanced answer: *"Much less common, but not gone. Chromium-based browsers treat cookies without the attribute as Lax, but other browsers may not. Lax still sends cookies on top-level GET, so a state change through GET is exposed. `SameSite=None` is needed for some integrations. And a weak subdomain counts as same-site. So I set it explicitly **and** use tokens."*

**JSON APIs:** a cross-site JSON request triggers a preflight, which helps. But if the server also accepts the same body as `text/plain`, that protection is gone. Check the content type strictly.

---

## 7. Broken access control

```mermaid
flowchart TD
    R["Request"] --> A{"Logged in?"}
    A -->|No| X1["401"]
    A -->|Yes| B{"May this role<br/>use this feature?"}
    B -->|No| X2["403"]
    B -->|Yes| C{"Does this record<br/>belong to them?"}
    C -->|No| X3["404 or 403"]
    C -->|Yes| D{"Are these fields<br/>allowed?"}
    D -->|No| X4["Leave out or refuse"]
    D -->|Yes| OK["Do it"]
```

**What:** the server does not check whether *this* user may do *this* action on *this* object.

Three checks are needed for every request:

| Check | Question |
|---|---|
| Function level | May this role use this feature? |
| Object level | Does this record belong to them? |
| Field level | May they see or change this field? |

**The safest pattern puts the owner into the query**, so forgetting a separate check is impossible:

```python
order = db.execute(
    "SELECT id, total FROM orders WHERE id = ? AND customer_id = ?",
    (order_id, current_user_id),
).fetchone()
if order is None:
    return 404
```

**403 or 404?** 403 confirms the object exists. 404 hides it. For private objects, 404 is often better. Log it internally either way.

**Why scanners miss it:** a 200 with valid data looks like success. Only someone who knows that order 1042 belongs to another customer sees the problem. This is the strongest argument for manual testing.

**Business logic flaws** are relatives: using a discount code many times, ordering −1 items, skipping the payment step, sending two withdrawals in the same millisecond (**race condition**). The fix for a race is an atomic database operation:

```sql
UPDATE accounts SET balance = balance - 100 WHERE id = 7 AND balance >= 100;
```

One statement checks and changes together. If it changed zero rows, refuse.

---

## 8. SSRF

```mermaid
sequenceDiagram
    participant A as Attacker
    participant S as Your web server
    participant I as Internal service
    A-xI: Direct request, blocked by the firewall
    A->>S: Normal request containing a URL
    S->>I: Server fetches the URL, trusted because it is inside
    I-->>S: Internal data
    S-->>A: Internal data in the response
```

**What:** the server sends a request to an address chosen by the attacker.
**Why it matters:** the server sits *inside*, and internal systems trust it.

**The cloud case**, which interviewers love: cloud machines can ask a metadata service at `169.254.169.254` for information, including **temporary credentials for the machine's role**. An SSRF flaw can therefore turn into access to the cloud account.

**Why AWS IMDSv2 helps:** the caller must first send a `PUT` request and get a session token, then include it as a header. A simple SSRF usually allows only a GET with no control over headers. The answer also has a hop limit of 1 by default, which hinders some container paths.

**Defence in layers:**

1. Don't accept URLs. Accept an ID, and let the server build the address
2. If a URL is necessary: allow-list scheme, host and port
3. Resolve the name, check that the address isn't internal, and **connect to that checked address**, so that a second DNS lookup can't return something different
4. Turn off redirects, or check each one
5. Block outgoing traffic at the network level
6. Give the machine's role few rights, and require IMDSv2

---

## 9. Other classes you must know

| Flaw | Cause | Fix |
|---|---|---|
| **Command injection** | Input in a shell command | No shell, argument list, or a library |
| **Path traversal** | Input in a file path | Map IDs to files, or resolve and check the result stays in the folder |
| **File upload** | Server stores something it later runs | Store outside the web root, new random name, check content, separate domain |
| **XXE** | XML parser loads external entities | Turn off DTDs and external entities |
| **SSTI** | Input becomes part of the *template* | Pass data as variables, never build templates from input |
| **Insecure deserialisation** | Untrusted data rebuilt into objects, running code on the way | Use JSON with a schema. Never `pickle` on untrusted data |
| **Open redirect** | Redirect target from a parameter | Allow only internal paths or a list |
| **Clickjacking** | Your page is framed invisibly | `frame-ancestors` in CSP |
| **Request smuggling** | Front and back servers disagree where a request ends | HTTP/2 end to end, refuse ambiguous requests, keep servers updated |
| **Web cache poisoning** | An input affects the response but isn't part of the cache key | Don't use unkeyed input, cache only static content |
| **Prototype pollution** | JavaScript merges input into `__proto__` | Safe merge functions, reject these keys |
| **Mass assignment** | All received fields are saved | List the allowed fields |

**XXE** shows why defaults matter: it is a *feature* of XML that a document can load external content. The parser does exactly what the standard says. Secure defaults, not clever filters, solve it.

---

## 10. API security

**The OWASP API Security Top 10 (2023)** in short:

| | Problem | In one line |
|---|---|---|
| 1 | Broken object level authorisation | Change the ID, get someone else's object |
| 2 | Broken authentication | Weak tokens or login |
| 3 | Broken object property level authorisation | Too much shown, or too much accepted |
| 4 | Unrestricted resource consumption | No limits |
| 5 | Broken function level authorisation | User can call admin functions |
| 6 | Unrestricted access to sensitive business flows | Bots buy all the tickets |
| 7 | SSRF | Server fetches attacker's address |
| 8 | Security misconfiguration | Verbose errors, open CORS |
| 9 | Improper inventory management | Old versions still running |
| 10 | Unsafe consumption of APIs | Trusting partners' data |

**GraphQL** adds: introspection revealing the schema, very deep queries that exhaust the server (limit depth and cost), and permission checks needed for each *field*.

**Rate limiting:** by account *and* by address. Limits only by address punish shared networks and fail against distributed attackers. Reply with `429` and `Retry-After`.

---

## 11. Security headers

| Header | Purpose | Good value |
|---|---|---|
| `Strict-Transport-Security` | HTTPS only | `max-age=31536000; includeSubDomains` |
| `Content-Security-Policy` | Limits scripts and framing | Nonce-based, `frame-ancestors 'none'` |
| `X-Content-Type-Options` | No type guessing | `nosniff` |
| `Referrer-Policy` | Limits what URLs leak | `strict-origin-when-cross-origin` |
| `Permissions-Policy` | Turns off camera, location | Only what is needed |
| `Cache-Control` | No storage of private pages | `no-store` |

`X-Frame-Options` is the older form of `frame-ancestors`. `X-XSS-Protection` is obsolete, and recommending it today is a mark against you.

---

## 12. OWASP Top 10:2025

| | Category | One example |
|---|---|---|
| A01 | Broken Access Control (now includes SSRF) | Reading another user's invoice |
| A02 | Security Misconfiguration | Default password, public storage |
| A03 | Software Supply Chain Failures | A poisoned package |
| A04 | Cryptographic Failures | Passwords as MD5 |
| A05 | Injection (includes XSS) | Joined SQL |
| A06 | Insecure Design | No limit on password resets |
| A07 | Authentication Failures | Sessions that never end |
| A08 | Software or Data Integrity Failures | Unsigned updates |
| A09 | Security Logging and Alerting Failures | Nobody notices 10,000 failed logins |
| A10 | Mishandling of Exceptional Conditions | An error that lets you in |

**What changed from 2021** shows that you are up to date: *Supply Chain* grew out of "Vulnerable and Outdated Components", *Exceptional Conditions* is new, *SSRF* moved into Access Control, and *Misconfiguration* rose from fifth to second.

**Insecure design vs insecure implementation:** perfect code cannot fix a missing rule. If nobody decided that reset codes need a limit, there is no bug to find in the code, and it is still a flaw.

---

## 13. Code review practice

Interviewers often show a few lines and ask "what's wrong?" Say what you see **in order of severity**, then the fix. Try each one before opening.

**Exercise 1**

```python
@app.get("/invoice/<int:invoice_id>")
@login_required
def invoice(invoice_id):
    row = db.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,)).fetchone()
    return jsonify(dict(row))
```

<details><summary>Review</summary>

The query is parameterised, so there is no SQL injection. Many candidates stop there. The flaw is **broken object-level authorisation**: any logged-in user can read any invoice. Add `AND customer_id = ?` with the current user's ID. Second, `SELECT *` returns every column, including internal ones. List the needed fields. Third, a missing invoice makes `row` `None` and causes a 500 error. Return 404.
</details>

**Exercise 2**

```python
def reset_password(email):
    token = str(random.randint(100000, 999999))
    db.execute("UPDATE users SET reset_token = ? WHERE email = ?", (token, email))
    link = f"https://{request.headers['Host']}/reset?token={token}"
    send_mail(email, link)
    return "Email sent" if user_exists(email) else "No such user"
```

<details><summary>Review</summary>

1. `random` is predictable, and six digits can be guessed. Use `secrets.token_urlsafe(32)`.
2. The link uses the `Host` header, which the sender of the request controls, so the victim's token could be sent to an attacker's site. Use a configured address.
3. No expiry and no single use.
4. The token is stored in plain text. Store a hash.
5. The different replies reveal who has an account.
6. No rate limit.
</details>

**Exercise 3**

```javascript
const name = new URLSearchParams(location.search).get("name");
document.getElementById("greeting").innerHTML = "Hello " + name;
```

<details><summary>Review</summary>

DOM-based XSS. The source is the URL, and the sink is `innerHTML`. Use `textContent`. A CSP would be a second layer. The server never sees this as wrong, so it must be found in the client code.
</details>

**Exercise 4**

```python
def is_allowed(user, resource):
    try:
        return permission_service.check(user, resource)
    except Exception:
        return True
```

<details><summary>Review</summary>

It **fails open**. If the service is down, or an attacker can make it fail, everyone is allowed. Return `False`, log it and raise an alert. `except Exception` also hides programming errors. This is A10 in the 2025 list.
</details>

**Exercise 5**

```python
@app.post("/profile")
@login_required
def update_profile():
    for key, value in request.json.items():
        setattr(current_user, key, value)
    db.session.commit()
    return "ok"
```

<details><summary>Review</summary>

Mass assignment. Sending `is_admin: true` sets it. Allow only named fields, such as `display_name` and `bio`, and check their type and length. If login uses cookies, also check for CSRF protection.
</details>

**Exercise 6**

```python
def withdraw(user_id, amount):
    balance = get_balance(user_id)
    if balance >= amount:
        set_balance(user_id, balance - amount)
        pay_out(user_id, amount)
```

<details><summary>Review</summary>

A race condition: two requests at once both read the old balance and both pay out. Use one atomic `UPDATE ... WHERE balance >= ?` or a transaction with a row lock. Second, a **negative amount** raises the balance, so validate it. Third, there is no record of the transaction, and no protection against the same request arriving twice (an idempotency key).
</details>

---

## 14. How to describe a test

```mermaid
flowchart TD
    A["Agree<br/>scope"] --> B["Understand"] --> C["Map"] --> D["Test"] --> E["Confirm"] --> F["Report"] --> G["Retest"]
```

*"You get a web application to test. What do you do?"*

> 1. **Agree** scope, dates, accounts, contacts and rules in writing.
> 2. **Understand** what the application is for, and what would hurt the owner most.
> 3. **Map** pages, roles, APIs, technology.
> 4. **Test** by area: configuration, authentication, sessions, access control, input handling, business logic, files, APIs. I use the OWASP Web Security Testing Guide so nothing is forgotten.
> 5. **Confirm** each finding by hand with the least harmful proof.
> 6. **Report** with impact and a specific fix, and tell the owner **immediately** of anything critical.
> 7. **Retest** after the fixes.

Points that show maturity: you use your own test accounts, avoid touching real users' data, stop once the point is proven, and clean up afterwards.

---

## Interview questions

### Level 1: Fundamentals

**1. Explain SQL injection to a developer, with the fix.**
<details><summary>Answer</summary>

Input is joined into a query, so it can change the query and not just fill in a value. An attacker could skip a login check or read other tables. Use parameterised queries: the database parses the structure first and receives values separately. Add a low-privilege database account and generic errors as extra layers.
</details>

**2. What are the types of XSS?**
<details><summary>Answer</summary>

Reflected comes from the current request, stored is saved and shown to others, and DOM-based happens in client-side code. Stored is usually worst because no special link is needed. The main fix is encoding output for its context, with CSP as a second layer.
</details>

**3. XSS vs CSRF?**
<details><summary>Answer</summary>

XSS runs the attacker's code *in* your site, so it can read and act. CSRF sends a request *from another* site using the victim's cookies. It can only cause actions and can't read replies. XSS abuses the user's trust in the site, and CSRF abuses the site's trust in the browser. XSS also defeats CSRF tokens.
</details>

**4. What is the same-origin policy?**
<details><summary>Answer</summary>

A browser rule: scripts from one origin (scheme, host, port) can't read data from another. Without it, any page could read your email. It limits reading more than sending. CORS lets a server make exceptions.
</details>

**5. What is IDOR?**
<details><summary>Answer</summary>

The application uses an identifier from the user to fetch an object without checking that it's theirs. Changing the number shows someone else's data. Fix it with a server-side ownership check on each request. Random IDs alone are not a fix.
</details>

**6. What do `HttpOnly`, `Secure` and `SameSite` do?**
<details><summary>Answer</summary>

`HttpOnly`: scripts can't read the cookie, which limits theft by XSS. `Secure`: only sent over HTTPS. `SameSite`: controls sending with cross-site requests, which limits CSRF.
</details>

**7. What is a WAF, and is it enough?**
<details><summary>Answer</summary>

A filter for HTTP requests based on rules and behaviour. It helps against common attacks and buys time before a patch (virtual patching). It isn't enough: it can be bypassed, doesn't understand your business rules, and can't see DOM XSS. Fix the code.
</details>

**8. GET vs POST, security-wise?**
<details><summary>Answer</summary>

GET puts parameters in the URL, so they reach history, logs and the Referer header. GET should never change data. POST puts them in the body, which isn't secret either. Both need HTTPS. Neither is "secure" by itself.
</details>

**9. 401 vs 403?**
<details><summary>Answer</summary>

401: not authenticated, please log in. 403: refused, whoever you are. For private objects, an application may return 404 to avoid confirming that they exist.
</details>

**10. What is the OWASP Top 10? Name five.**
<details><summary>Answer</summary>

An awareness list of the main web application risks, updated every few years. From 2025: Broken Access Control, Security Misconfiguration, Software Supply Chain Failures, Cryptographic Failures, Injection. It isn't a complete standard. For testing I'd use the WSTG, and for requirements the ASVS.
</details>

### Level 2: Follow-ups

**11. Why do parameterised queries work? Isn't it just escaping?**
<details><summary>Answer</summary>

No. Escaping tries to make dangerous text harmless inside the query text, and it can be done wrongly. With parameters, the database parses the query with placeholders first, so its structure is fixed. Values are supplied afterwards and can't add structure. Some drivers do emulate this with escaping on the client side, so I'd check that real prepared statements are on.
</details>

**12. The input is stored safely with parameters. Can it still cause SQL injection?**
<details><summary>Answer</summary>

Yes, second order. If another part later reads that value and joins it into a query, it's injected there. Use parameters in *every* query, including for data from your own database.
</details>

**13. React escapes output. Can a React app still have XSS?**
<details><summary>Answer</summary>

Yes: `dangerouslySetInnerHTML`, links with a `javascript:` address from user input, direct DOM access through refs, flawed third-party components, and server-side rendering that puts JSON into the page unsafely.
</details>

**14. If cookies are `HttpOnly`, is XSS harmless?**
<details><summary>Answer</summary>

No. The script can't read the cookie, but it runs in the page, so its requests include it. It can read data on the page, change settings, or show a fake login form. `HttpOnly` stops the session from being carried away. It doesn't stop actions.
</details>

**15. A server replies `Access-Control-Allow-Origin: *`. Is that a vulnerability?**
<details><summary>Answer</summary>

It depends. For public data with no login, it's fine. Browsers don't send credentials with `*`, so it doesn't expose logged-in data. It's a problem if the service relies on network position, such as an internal tool. The truly dangerous form is reflecting any origin together with `Allow-Credentials: true`.
</details>

**16. Why can't a scanner find broken access control well?**
<details><summary>Answer</summary>

It doesn't know who *should* see what. The response is a normal 200. You need two accounts and knowledge of the rules. Tools help by replaying one user's requests as another, but a person decides whether the result is wrong.
</details>

**17. Client-side or server-side validation?**
<details><summary>Answer</summary>

Both, for different reasons. The client side gives quick feedback. Only the server side provides security, because users control everything in their browser and can call the API directly.
</details>

**18. How would you prevent brute force without locking out real users?**
<details><summary>Answer</summary>

Growing delays per account *and* per source, MFA, blocking leaked passwords, a challenge when behaviour is suspicious, and alerts for many accounts failing from one source. A hard lock lets an attacker lock out anyone, so I'd keep it short if used at all.
</details>

**19. What makes insecure deserialisation so severe?**
<details><summary>Answer</summary>

Some formats, such as Python's pickle or Java's native one, rebuild objects and can run code while doing so. An attacker who controls the data can often reach code execution. Use data-only formats such as JSON with a strict schema. If you can't, sign the data and verify it *before* loading.
</details>

**20. What is a nonce-based CSP, and why is it better than a domain list?**
<details><summary>Answer</summary>

The server puts a fresh random value in the header and on its own script tags. Only scripts with that value run. A domain list trusts everything on those domains, and popular ones often host files that can be abused. A nonce must be unpredictable and new for each response, and so must not be cached.
</details>

### Level 3: Scenarios

**21. You find that changing the ID in a URL shows another customer's order. Write it up verbally.**
<details><summary>Answer</summary>

"Title: any customer can view other customers' orders. Severity high: only an ordinary account is needed, IDs are sequential, so all orders could be collected, with names and addresses. I confirmed it with two test accounts of my own and didn't access real customers. Cause: the endpoint checks login but not ownership. Fix: include the customer ID in the query and return 404 otherwise. Check sibling endpoints for the same pattern and add an automated two-account test. Also check the logs for past abuse, since there may be a reporting duty." Then I'd tell the owner at once rather than wait for the report.
</details>

**22. A developer says "nobody will guess these URLs". Answer.**
<details><summary>Answer</summary>

They don't need guessing. URLs appear in history, logs, Referer headers, shared links, JavaScript and analytics tools. A former employee also knows them. I'd agree that random IDs make mass collection harder, so keep them, and add the check, which is one line in the query. I'd offer to show them with two test accounts.
</details>

**23. How would you secure a file upload for profile pictures?**
<details><summary>Answer</summary>

Login required, with size and rate limits. Accept only two or three image types, checked by content and not just the extension. Re-encode the image, which drops hidden content and metadata such as location. Give it a random name, and store it in object storage, not on the web server. Serve it from a separate domain with the right `Content-Type` and `nosniff`. No SVG, since it can contain scripts. Process images in an isolated, updated service, because image libraries have flaws too.
</details>

**24. A feature lets users enter a URL, and the server shows a preview. Review the design.**
<details><summary>Answer</summary>

The obvious risk is SSRF. I'd allow only http and https on standard ports, resolve the name, refuse internal, loopback and link-local addresses, for IPv6 too, then connect to the checked address. Limited or no redirects, each checked. Short timeout, small maximum size. Run it as a separate service on a network that can't reach anything internal, with a role that has no rights. Treat the fetched title as untrusted, or the preview becomes stored XSS. The network isolation matters most, because the checks may have gaps.
</details>

**25. A critical flaw is published in a library you use. First hours?**
<details><summary>Answer</summary>

Are we affected? Search the SBOM and lock files, including indirect dependencies. Is the vulnerable function reachable, and is it exposed to the internet? Is it being exploited? Then reduce: update if possible, otherwise the vendor's workaround, a WAF rule, or switching the feature off. Look through the logs for signs since it was published. Deploy, verify the running version, not just the repository, and tell the stakeholders. Later: why did finding it take as long as it did?
</details>

**26. Your scan report has 400 findings, and developers ignore it. What do you change?**
<details><summary>Answer</summary>

A list of 400 is my problem, not theirs. I'd remove false positives, group by root cause (200 may be one missing header or one library), and rank by real exposure. Give them the top five, with a specific fix, as tickets in their own system. Put quick checks into the pipeline so new ones appear while the code is fresh, and block only on serious, reliable findings. Measure time to fix rather than number found. And sit with one team to see what slows them down.
</details>

**27. Same bug class appears in every test. How do you stop it for good?**
<details><summary>Answer</summary>

Stop treating single cases. Provide a safe default, such as a data access layer that always includes the owner, or a template engine that always encodes. Make the unsafe way hard, with a lint rule or a code search that fails the build. Add tests for it and short training with the team's own example. Then check whether the class has disappeared. Removing a whole class is worth far more than fixing 50 bugs.
</details>

---

## Misconceptions that cost marks

| People say | Correct |
|---|---|
| "Validate input to stop SQL injection" | Use parameters. Validation is extra |
| "CORS protects my API" | It loosens a browser rule. It isn't access control |
| "XSS is just a popup" | It acts as the user |
| "UUIDs fix IDOR" | They hide it |
| "HTTPS stops web attacks" | It protects the journey, not the application |
| "NoSQL means no injection" | Those databases have their own forms |
| "SameSite killed CSRF" | Reduced it |
| "The framework handles security" | Until someone uses the raw function |
| "Our WAF blocks it" | It slows it |

---

## Revision sheet

**Answer pattern:** what → why → example → impact → fix and verify

**Flaw → main fix:** SQLi → parameters · XSS → context encoding · CSRF → token + SameSite · IDOR → owner in the query · SSRF → allow-list + network block · Command injection → no shell · XXE → no DTD · Traversal → resolve and check · Race → atomic update · Mass assignment → field allow-list

**Origin** = scheme + host + port · **Site** = registrable domain with scheme

**Cookie:** `__Host-`, Secure, HttpOnly, SameSite, new ID at login

**Headers:** HSTS, CSP, nosniff, Referrer-Policy, frame-ancestors

**Top 10:2025:** Access control · Misconfiguration · Supply chain · Crypto · Injection · Design · Authentication · Integrity · Logging · Exceptions

**Documents:** Top 10 = awareness · WSTG = testing · ASVS = requirements · Cheat Sheets = how to fix
