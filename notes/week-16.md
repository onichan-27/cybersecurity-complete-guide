# Week 16: XSS and CSRF

Previous: [Week 15](week-15.md) · [Index](README.md) · Next: [Week 17](week-17.md)

---

## Session 1: What XSS is

**Goal:** tell the three types apart.

### Notes

**Cross-site scripting (XSS)** makes a website deliver an attacker's JavaScript to a victim. The browser trusts it, because it came from the real site.

| Type | Where the script comes from | Who is hit |
|---|---|---|
| **Reflected** | The current request, sent straight back | Someone who follows a crafted link |
| **Stored** | Saved on the server, such as a comment | Everyone who views it. Usually the worst |
| **DOM-based** | The page's own JavaScript handles input unsafely | Someone who follows a crafted link |

Reflected example:

```
Request:   /search?q=<b>hi</b>
Response:  <p>Results for <b>hi</b></p>
```

If "hi" appears in bold, your input became HTML instead of text.

**Impact:** acting as the victim on that site, reading what they can see, changing the page, or stealing a session if cookies lack `HttpOnly`. An `alert(1)` box is only a harmless sign that code ran. In a report, describe the real impact.

**DOM-based** has a **source** (where input enters, such as `location.hash`) and a **sink** (where it becomes dangerous, such as `innerHTML`, `document.write` or `eval`).

### Check yourself

1. Why is stored XSS often worse than reflected?

<details><summary>Answer</summary>

It needs no crafted link. Every visitor to the page is affected, including administrators.

</details>

---

## Session 2: Context is everything

**Goal:** choose a test that fits the place your input lands.

### Notes

Send a unique harmless word such as `zx9q` and search for it in the response. Where it lands decides what would work:

| Context | Example | What must be broken out of |
|---|---|---|
| HTML body | `<p>zx9q</p>` | Nothing. A tag is enough |
| Attribute | `<input value="zx9q">` | The quote |
| Link address | `<a href="zx9q">` | Nothing. `javascript:` may be accepted |
| JavaScript text | `var a = 'zx9q';` | The quote, then the statement |

Then test which characters survive: `< > " ' /`. If `<` comes back as `&lt;`, it was encoded.

A script tag added through `innerHTML` does not run, so DOM labs often use an event handler such as `<img src=x onerror=alert(1)>`.

### Lab

PortSwigger Academy, **Cross-site scripting** topic: the Apprentice labs. Write for each: type, context, characters that survived, and the fix.

---

## Session 3: Stopping XSS

**Goal:** give a developer correct advice.

### Notes

```mermaid
flowchart LR
    D["User data"] --> E["Encode for<br/>its context"] --> P["Page"]
    P --> C["CSP blocks<br/>unexpected scripts"] --> H["HttpOnly keeps<br/>cookies unreadable"]
```

**1. Encode on output, for the right context.** This is the main fix. [scripts/escape_demo.py](scripts/escape_demo.py) shows it:

```
Unsafe: <p><script>alert(1)</script></p>
Safe:   <p>&lt;script&gt;alert(1)&lt;/script&gt;</p>
```

The browser *displays* the second as text. HTML encoding is right for HTML, but wrong inside JavaScript or a URL. Each context has its own rules.

**2. Let the framework do it.** React, Angular and most template engines encode by default. The bugs appear where a developer turns that off, for example with `dangerouslySetInnerHTML`.

**3. Use safe functions.** `textContent` instead of `innerHTML`.

**4. If users must write HTML**, clean it with a maintained sanitiser library. Do not write your own.

**5. Add a Content Security Policy (CSP)** as a second layer:

```
Content-Security-Policy: script-src 'self'; object-src 'none'; base-uri 'none'
```

This runs scripts only from your own site and blocks inline ones. A policy with `'unsafe-inline'` for scripts loses most of its value.

**6. `HttpOnly` cookies** limit the damage.

**Why block-lists fail:** forbid `<script>` and there are still hundreds of tags and event handlers, plus encodings and odd capital letters.

### Lab

1. Solve one XSS challenge in Juice Shop.
2. Write its impact in two sentences a manager would understand.

### Check yourself

1. Why encode on output rather than when saving?

<details><summary>Answer</summary>

The same data may be used in HTML, JavaScript, a URL or an email, and each needs different encoding.

</details>

---

## Session 4: CSRF

**Goal:** explain an attack where nothing is stolen.

### Notes

**Cross-site request forgery** uses the fact that browsers attach cookies automatically.

1. You are logged in to `bank.example`.
2. You visit another site, which contains:

   ```html
   <form action="https://bank.example/email" method="POST">
     <input type="hidden" name="email" value="attacker@example.org">
   </form>
   <script>document.forms[0].submit()</script>
   ```

3. Your browser sends the form **with your cookie**. The bank sees a valid request from you.

The attacker never sees your cookie or the response. They only cause an action.

**Three conditions:** a useful action, login carried only by cookies, and no unpredictable value in the request.

**Defences:**

| Defence | How |
|---|---|
| CSRF token | A random value in the form, checked by the server. The other site cannot read it, because of the same-origin policy |
| `SameSite=Lax` or `Strict` | The browser leaves the cookie out of cross-site POSTs |
| Ask for the password again | For sensitive changes |
| Never change data with GET | `Lax` still sends cookies on top-level GET links |

An API that expects an `Authorization` header is generally not affected, because the browser does not add that header by itself.

**XSS defeats CSRF protection.** A script running on the real site can read the token.

| | XSS | CSRF |
|---|---|---|
| Runs code on the site | Yes | No |
| Can read responses | Yes | No |
| Main defence | Output encoding | Token, `SameSite` |

### Lab

PortSwigger Academy, **CSRF** topic: the Apprentice lab. Burp's automatic page generator is a paid feature, so write the HTML form by hand. You will learn more.

### Check yourself

1. Does HTTPS stop CSRF?

<details><summary>Answer</summary>

No. The forged request comes from the victim's own browser over a perfectly good HTTPS connection.

</details>

---

## Session 5: Script and review

### Script task

Use Python's `http.server` to make a tiny page on `127.0.0.1` that prints a `name` parameter:

1. First version: put the value straight into the HTML.
2. Test it with `<b>hi</b>`.
3. Second version: wrap it with `html.escape()`.
4. Add a CSP header and watch the browser console.

Bind it to `127.0.0.1`, as in week 1.

### Week review

1. Name the three types of XSS and where the script comes from in each.
2. What are a source and a sink?
3. Why can CSRF not read your inbox?
4. Which defence stops which attack: output encoding, CSRF token, `HttpOnly`?

**Pass this week when:** you can fill in the XSS and CSRF comparison table from memory.
