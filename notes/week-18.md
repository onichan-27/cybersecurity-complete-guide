# Week 18: APIs, OWASP Top 10 and your report

Previous: [Week 17](week-17.md) · [Index](README.md) · Next: week 19 in the [study plan](../STUDY_PLAN.md)

This week's split is different: 2 hours learning, 3 hours practice, 5 hours writing the report.

---

## Session 1: API security

**Goal:** test an API with no buttons to guide you.

### Notes

A **REST API** exposes resources at URLs and uses HTTP methods on them:

| Request | Means |
|---|---|
| `GET /api/orders/7` | Read order 7 |
| `POST /api/orders` | Create an order |
| `PATCH /api/orders/7` | Change part of it |
| `DELETE /api/orders/7` | Delete it |

**Frequent API problems:**

| Problem | Example |
|---|---|
| Broken object-level authorisation | Changing 7 to 8 shows another person's order |
| Broken function-level authorisation | An ordinary user can call `DELETE` |
| Excessive data exposure | The app shows a name, but the JSON also contains the birth date |
| Mass assignment | Adding `"role":"admin"` to a profile update, and the server saves it |
| No rate limit | Unlimited guesses or downloads |
| Forgotten versions | `/v1/` is still running without the fixes in `/v2/` |

**JWT (JSON Web Token)** has three parts separated by dots: `header.payload.signature`. The first two are only Base64url **encoded**, so anyone can read them. The signature stops changes, as long as the server really checks it. Never put secrets in a JWT, always check the signature and expiry, and fix the accepted algorithm on the server.

**API keys in JavaScript or mobile apps are public.** Anyone can extract them.

### Lab

1. PortSwigger Academy, **API testing** topic: the Apprentice lab.
2. Take your own Juice Shop token and decode the payload in Burp's Decoder. What does it contain that it should not?

---

## Session 2: The OWASP Top 10:2025

**Goal:** place everything you have learned on one map.

### Notes

| | Category | Seen in |
|---|---|---|
| A01 | Broken Access Control (now includes SSRF) | Weeks 14, 17 |
| A02 | Security Misconfiguration | Weeks 1, 9 |
| A03 | Software Supply Chain Failures | This session |
| A04 | Cryptographic Failures | Week 8 |
| A05 | Injection (includes XSS) | Weeks 15–17 |
| A06 | Insecure Design | Week 14 |
| A07 | Authentication Failures | Weeks 7, 14 |
| A08 | Software or Data Integrity Failures | Week 8 |
| A09 | Security Logging and Alerting Failures | Week 19 |
| A10 | Mishandling of Exceptional Conditions | This session |

Read each category's page on the OWASP site, especially its prevention section. The Top 10 raises awareness. It is **not** a complete test plan. For that, OWASP has the Web Security Testing Guide and the ASVS.

**Software supply chain:** most of an application is other people's code. Attackers may take over a popular package, publish one with a similar name, or break into a build system. Defences: keep a list of components (an **SBOM**), pin versions with a lock file, scan for known flaws, review new packages, and protect build accounts with MFA.

**Mishandled errors:** what happens when something fails? A check that errors and then lets you in has **failed open**. It should **fail closed**.

### Lab

1. Find three real dependencies in a project of yours or any open-source one, and check whether each has known flaws.
2. Match each lab you solved in weeks 14–17 to a category.

---

## Session 3: Report, part 1 (plan and evidence)

**Goal:** everything needed before writing.

### Notes

The report is the only thing a client keeps. A brilliant test with a poor report is a poor test.

**Structure:**

1. **Summary** (half a page, no jargon): what was tested, the overall result, the three things to do first
2. **Scope**: what was and was not tested, dates, version
3. **Method**: how you worked, and which tools
4. **Findings**, most serious first
5. **Conclusion** and an appendix

**Two readers:** a manager reads the summary and stops. A developer reads only their finding. Each part must work alone.

### Lab

1. Choose four or five findings from your own work in Juice Shop, with at least two from different categories.
2. Repeat each from a clean start and save the request, response and a screenshot.
3. Remove tokens and anything personal.

---

## Session 4: Report, part 2 (writing)

### A finding, written well

```mermaid
flowchart TD
    A["Title"] --> B["Severity<br/>and why"] --> C["Evidence"] --> D["Impact"] --> E["Fix"] --> F["How to verify"]
```

> **Any customer can view another customer's basket**
>
> **Severity:** High
> **Category:** A01 Broken Access Control
>
> **What we found.** The basket endpoint returns any basket by its number. It does not check that the basket belongs to the person asking.
>
> **Why it matters.** Any registered customer can see what others are buying.
>
> **Evidence.** Logged in as test user B, we requested test user A's basket and received its contents (Figure 1).
>
> **Recommendation.** On the server, look the basket up using both its number and the logged-in user's ID. Return "not found" if they do not match. Add an automated test using two accounts.

**What makes it good:** the title states the impact, the evidence can be repeated, and the fix is specific. Compare it with "IDOR found. Fix access control."

**Severity needs a reason.** Say who can do it, how easily, and with what result.

### Lab

Write the whole report. Keep the full technical detail in a private copy. In the public version, describe the weakness and the fix without step-by-step solutions to Juice Shop challenges.

---

## Session 5: Edit, publish and review

### Checklist

- [ ] Would someone with no technical background understand the summary?
- [ ] Does each finding have evidence, impact and a fix?
- [ ] Are the most serious first?
- [ ] No tokens, real names or private addresses?
- [ ] Does it say that the target is a deliberately vulnerable application in your own lab?
- [ ] Read aloud once, and spell-checked?

Leave it for a day, then edit again. Cutting is usually an improvement.

### Phase 3 review

1. What is the difference between mass assignment and IDOR?
2. Can someone read a JWT without the key? Can they change it?
3. What does "fail closed" mean?
4. Which category does XSS belong to in the 2025 list?

<details><summary>Answers</summary>

1. Mass assignment: the server accepts fields you should not be able to set. IDOR: the server gives you an object that is not yours.
2. They can read it. They cannot change it unnoticed if the server checks the signature.
3. When a security check breaks, access is refused.
4. A05 Injection.

</details>

**Pass this week when:** you have solved Apprentice labs in at least five topics, and published one report (**portfolio piece 3**). Phase 3 is complete.
