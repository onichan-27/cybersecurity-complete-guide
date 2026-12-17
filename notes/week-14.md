# Week 14: Access control and authentication

Previous: [Week 13](week-13.md) · [Index](README.md) · Next: [Week 15](week-15.md)

---

## Session 1: Broken access control

**Goal:** understand the most important web weakness.

### Notes

Broken Access Control is number one in the OWASP Top 10:2025. It is common because a framework cannot guess your business rules. A developer must add the check to every action, and forgetting one is enough.

| Type | Meaning | Example |
|---|---|---|
| **Vertical** | Reaching a higher role's power | A user opens `/admin` |
| **Horizontal** | Reaching another user's data | A user reads someone else's order |

**IDOR (insecure direct object reference)** is the classic horizontal case:

```
GET /api/orders/1041      my order
GET /api/orders/1042      somebody else's order, and the server sends it
```

**Vulnerable and fixed logic:**

```python
# Vulnerable: any logged-in user can read any order
order = find_order(order_id)

# Fixed: the owner is part of the question
order = find_order(order_id, owner_id=current_user.id)
if order is None:
    return not_found()
```

**Things that are not access control:**

- Hiding a button
- A secret URL such as `/admin-x7f3`
- A hidden form field such as `role=user`
- Checking in JavaScript
- Random IDs. They make guessing harder, but IDs leak through links and logs

**The fix:** deny by default, check on the server for *every* request, use one shared piece of code for the check, and test with two accounts.

### Lab

PortSwigger Academy, **Access control** topic: do the Apprentice labs. For each, note which assumption was wrong, and the server-side fix.

---

## Session 2: Testing with two accounts

**Goal:** a repeatable method for finding access control bugs.

### Notes

```mermaid
flowchart LR
    A["Account A<br/>owns order 1"] -->|"asks for order 1"| S["Server"]
    B["Account B<br/>owns order 2"] -->|"also asks for order 1"| S
    S --> Q{"Does B get<br/>A's order?"}
    Q -->|Yes| V["Broken access control"]
    Q -->|No| OK["Check works"]
```

1. Create accounts **A** and **B**.
2. As A, use every feature. Save the requests.
3. Repeat A's requests with **B's** token. Can B see or change A's data?
4. Repeat them with **no** token.
5. Repeat an administrator's requests as an ordinary user, if a lab gives you one.
6. Try other methods. A server may guard `GET` but forget `PUT` or `DELETE`.

Record the results as a table:

| Request | A | B | No login | Expected | Problem? |
|---|---|---|---|---|---|
| GET A's basket | 200 | 200 | 401 | B refused | **Yes** |

A `200` status alone is not proof. Read the body: it might be an error message, or B's own data.

### Lab

Do this in Juice Shop with two test accounts. Test baskets first.

### Check yourself

1. B gets A's data, but only if B knows A's random 128-bit ID. Is it still a bug?

<details><summary>Answer</summary>

Yes, though harder to use. The server still fails to check permission, and IDs can leak.

</details>

---

## Session 3: Breaking authentication

**Goal:** find the weak part of a login process.

### Notes

| Weakness | How it shows | Fix |
|---|---|---|
| Username enumeration | "Wrong password" vs "No such user", or a different response time | Same message and similar time |
| No rate limit | Unlimited guesses | Slow down by account **and** address, add MFA |
| Weak reset | Predictable or reusable link, or the site trusts the `Host` header | Random, single use, short life |
| MFA skipped | After the password, open `/account` directly | Check that MFA is complete on every page |
| Code brute force | Unlimited tries at a 6-digit code | Few attempts, then start again |
| Session remains | Old session works after a password change | End all sessions |

Think of login as a **state machine**: no login → password correct → MFA correct → logged in. Most logic bugs let you jump over a state.

**Reset pages are logins too.** An attacker picks whichever door is weakest.

### Lab

PortSwigger Academy, **Authentication** topic: the Apprentice labs. For brute-force labs, use the wordlists the Academy supplies. Expect Intruder to be slow in the free edition.

### Check yourself

1. A signup page says "this email is already registered". Why might that matter?

<details><summary>Answer</summary>

It confirms who has an account. A safer design shows the same message always and sends the detail by email.

</details>

---

## Session 4: Path traversal

**Goal:** escape from a folder you should be kept in.

### Notes

A page loads images with `GET /image?file=cat.png`. The server joins the name to a folder:

```
/var/www/images/ + cat.png
/var/www/images/ + ../../../etc/passwd   →   /etc/passwd
```

`..` means the parent folder. Enough of them reach the root, and extra ones do no harm.

**Why filters fail:** removing `../` once turns `....//` back into `../`. Attackers also use encoding such as `%2e%2e%2f`, or an absolute path.

**Fix:** best is not to use a user-supplied path at all. Map an ID to a file. Otherwise, work out the real path and check that it is still inside the folder:

```python
from pathlib import Path

BASE = Path("/var/www/images").resolve()

def safe_path(name):
    target = (BASE / name).resolve()
    if not target.is_relative_to(BASE):
        raise ValueError("outside the allowed folder")
    return target
```

### Lab

1. PortSwigger Academy, **Path traversal** topic: the Apprentice lab, then try a harder one.
2. Copy the function above, point `BASE` at a lab folder, and test it with `cat.png`, `../x` and `/etc/passwd`.

### Check yourself

1. Why check *after* resolving the path?

<details><summary>Answer</summary>

Only the final path shows where the file really is, after `..`, links and absolute paths are applied.

</details>

---

## Session 5: Script and review

### Script task

Automate the two-account table for your local Juice Shop. For each path, request it as A, as B and with no login, then print:

```
path                       A     B     none
/rest/basket/1             200   200   401   CHECK
```

Print `CHECK` when B gets the same body as A. Read each one by hand, because some pages *should* be the same for everybody.

### Week review

1. Vertical or horizontal: reading another customer's invoice?
2. Why is hiding the link not a fix?
3. Name three ways a password reset can go wrong.
4. How does `....//` defeat a simple filter?

**Pass this week when:** for each lab you solved, you can state the server-side fix in one sentence.
