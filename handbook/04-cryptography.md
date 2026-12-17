# Chapter 4: Cryptography

Previous: [Windows and Active Directory](03-windows-active-directory.md) · [Handbook index](README.md) · Next: [Security concepts](05-security-concepts.md)

You will not be asked to invent a cipher. You will be asked to choose the right tool, explain why the wrong one fails, and follow keys through a system. Every number here was calculated for real, so you can check it yourself.

**Contents:** [1 Goals](#1-what-cryptography-can-and-cannot-do) · [2 Symmetric](#2-symmetric-encryption) · [3 Hashes](#3-hash-functions) · [4 MAC and HMAC](#4-message-authentication-hmac) · [5 Diffie–Hellman](#5-diffiehellman-agreeing-a-secret-in-public) · [6 RSA and signatures](#6-rsa-and-digital-signatures) · [7 PKI](#7-certificates-and-pki) · [8 Passwords](#8-passwords) · [9 JWT](#9-jwt-taken-apart) · [10 Key management](#10-key-management) · [11 Choosing](#11-choosing-the-right-tool) · [Interview questions](#interview-questions) · [Revision sheet](#revision-sheet)

---

## 1. What cryptography can and cannot do

| Goal | Question | Tool |
|---|---|---|
| Confidentiality | Can others read it? | Encryption |
| Integrity | Was it changed? | Hash, MAC, signature |
| Authentication | Who sent it? | MAC, signature |
| Non-repudiation | Can the sender deny it? | Signature only |

**Why only signatures give non-repudiation:** a MAC uses a shared key, so either side could have made it. Only one party holds a private signing key.

**Kerckhoffs's principle:** a system must stay secure even if everything about it except the key is public. This is why secret home-made ciphers are a warning sign. Published ciphers have survived years of attack by experts.

**What it cannot do:** protect data while it is in use in a compromised machine, fix a weak password, or help if keys sit beside the data. In practice, systems fail through key handling and misuse far more often than through the mathematics.

---

## 2. Symmetric encryption

```mermaid
flowchart LR
    P["Plaintext"] --> E["Encrypt"] --> X["Ciphertext"] --> D["Decrypt"] --> P2["Plaintext"]
    K["One shared key"] --> E
    K --> D
```

One key for both directions. It is fast, so it handles all bulk data.

**AES** is a block cipher: it turns 16 bytes into 16 other bytes, with a key of 128, 192 or 256 bits. Real messages are longer, so you need a **mode of operation**, and that is where the mistakes happen.

### ECB: why the mode matters

ECB encrypts each block separately. Encrypting `ATTACK AT DAWN!!` twice in one message:

```
ECB   8a21cef935d8587bea999da471a91c41
      8a21cef935d8587bea999da471a91c41      ← identical

CBC   fd75d96ed110debb63e83a050ffe96ba
      3bdbf3a3db431214611c34cafafbc7ae      ← different
```

With ECB, **equal input gives equal output**, so patterns show through. Encrypt a picture with ECB, and you can still see its outline. AES is not broken here. The mode is wrong.

| Mode | Idea | Gives integrity? | Watch out |
|---|---|---|---|
| ECB | Each block alone | No | Never use |
| CBC | Mix each block with the previous ciphertext | No | Needs an unpredictable IV. Padding oracle attacks |
| CTR | Turn AES into a stream | No | Never repeat a nonce |
| **GCM** | CTR plus a built-in check | **Yes** | Never repeat a nonce |
| ChaCha20-Poly1305 | A different cipher with a check | **Yes** | Fast where there is no AES hardware |

**Use authenticated encryption (AEAD):** AES-GCM or ChaCha20-Poly1305. Encryption without integrity lets an attacker *change* the ciphertext and cause useful changes in the plaintext, without ever reading it.

**IV and nonce.** They are not secret and are sent with the message. Their job is to make the same message encrypt differently each time. In GCM, using the same nonce twice with one key is catastrophic: it reveals relations between the two messages, and can allow forgery.

**Padding oracle, in one paragraph.** CBC needs padding. If a server replies differently for "bad padding" and "bad data", an attacker can change bytes and use those replies to recover the plaintext, one byte at a time, without the key. Lessons: use AEAD, and do not reveal *why* decryption failed.

**Stream vs block:** a stream cipher makes a running key and XORs it with the data. If the same key stream is used twice, XORing the two ciphertexts removes it. This is the "two-time pad", and was part of what sank WEP.

---

## 3. Hash functions

Input of any length, output of fixed length, with no key and no way back.

| Property | Meaning |
|---|---|
| Preimage resistance | From a hash, you cannot find an input |
| Second preimage resistance | Given one input, you cannot find another with the same hash |
| Collision resistance | You cannot find *any* two inputs with the same hash |

**The avalanche effect**, measured: SHA-256 of `hello` and of `hellp` differ in **131 of 256 bits**, about half, though only one letter changed. Similar inputs give unrelated outputs.

**Why collisions arrive sooner than expected.** In a room of 23 people, two probably share a birthday, because there are many *pairs*. Likewise an n-bit hash gives about n/2 bits of collision resistance. SHA-256 gives 128.

| Hash | Status |
|---|---|
| MD5 | Collisions are easy. Not for security |
| SHA-1 | Collisions shown in practice. Not for signatures |
| SHA-2 (SHA-256, SHA-512) | Good |
| SHA-3 | Good, with a different internal design |
| BLAKE2, BLAKE3 | Good and fast |

**Precision that impresses:** MD5's *collision* resistance is broken. Nobody can practically *reverse* an MD5 hash of a random value. Passwords hashed with MD5 are cracked by **guessing** and not by reversing.

**Why publish a hash beside a download?** It detects corruption. If an attacker controls the website, they change both. A **signature** solves that.

---

## 4. Message authentication (HMAC)

```mermaid
flowchart TD
    M["Message"] --> H1["HMAC"]
    K1["Shared key"] --> H1
    H1 --> T["Message + tag sent"]
    T --> H2["Receiver calculates<br/>HMAC again"]
    K2["Same shared key"] --> H2
    H2 --> Q{"Tags equal?"}
    Q -->|Yes| A["Accept"]
    Q -->|No| R["Reject: changed or forged"]
```

A hash alone does not stop tampering, because the attacker can simply hash the changed message again. A MAC mixes in a shared key.

```
HMAC-SHA256(key "k1", "amount=100")  =  e3b44dc2cb8596823f38b4a9caf4821d...
HMAC-SHA256(key "k1", "amount=900")  =  45725c08e858cd842ddb55e13577ee64...
```

An attacker who changes 100 to 900 cannot make the second value without `k1`.

**Why not simply `SHA256(key + message)`?** SHA-256 can be *continued*. Someone who knows the result and the length of the key can add data to the message and work out a valid new hash, without the key. This is a **length extension attack**. HMAC hashes twice in a nested way, which prevents it.

**Compare in constant time.** An ordinary comparison stops at the first wrong byte. The tiny time difference can reveal how much was right. Use `hmac.compare_digest`.

**Order:** encrypt, then MAC the ciphertext. The receiver checks first and never decrypts anything altered. AEAD modes do this for you.

---

## 5. Diffie–Hellman: agreeing a secret in public

Two people who have never met agree on a key while everyone listens. With toy numbers, p = 23 and g = 5 (public):

| | Amir | Bela |
|---|---|---|
| Picks a secret | a = 6 | b = 15 |
| Sends | 5⁶ mod 23 = **8** | 5¹⁵ mod 23 = **19** |
| Calculates | 19⁶ mod 23 = **2** | 8¹⁵ mod 23 = **2** |

```mermaid
sequenceDiagram
    participant A as Amir (secret 6)
    participant E as Listener
    participant B as Bela (secret 15)
    Note over A,B: Public: p = 23, g = 5
    A->>B: 8
    B->>A: 19
    Note over A: 19^6 mod 23 = 2
    Note over B: 8^15 mod 23 = 2
    Note over E: Sees 23, 5, 8 and 19, but not 2
```

Both reach **2**. A listener sees 23, 5, 8 and 19, but would need to find the exponent: the **discrete logarithm problem**. With real sizes, that is not feasible. **ECDH** is the same idea on elliptic curves, with much smaller numbers.

**The weakness: there is no authentication.** Someone in the middle can do one exchange with Amir and another with Bela, and neither notices. So the exchange must be **signed**. That is why TLS needs both a key exchange *and* a certificate.

**Ephemeral** (the E in ECDHE) means new secrets for each session, thrown away afterwards. This gives **forward secrecy**.

---

## 6. RSA and digital signatures

With toy numbers:

| Step | Value |
|---|---|
| Two primes | p = 61, q = 53 |
| n = p × q | 3233 (public) |
| φ = 60 × 52 | 3120 (secret) |
| Public exponent | e = 17 |
| Private exponent, with e × d = 1 mod φ | d = 2753 |

**Encrypt** 65: 65¹⁷ mod 3233 = **2790**. **Decrypt:** 2790²⁷⁵³ mod 3233 = **65**.

**Sign** 65: 65²⁷⁵³ mod 3233 = **588**. **Verify:** 588¹⁷ mod 3233 = **65**. Correct.

Anyone who can split 3233 into 61 and 53 can calculate d. For real 2048-bit numbers, nobody can. Security rests on **factoring** being hard.

Real RSA never works on the raw message. It needs random padding: **OAEP** for encryption and **PSS** for signatures. Without it, the same message always gives the same result, and other attacks are possible.

| | RSA | Elliptic curve |
|---|---|---|
| Based on | Factoring | Elliptic curve discrete logarithm |
| Key size for about 128-bit security | 3072 | 256 |
| Typical use | Older systems, certificates | ECDHE, ECDSA, Ed25519 |

**Signing correctly:** hash the message, then sign the hash with your **private** key. Others verify with your **public** key.

```mermaid
flowchart TD
    subgraph S["Signer"]
        M["Message"] --> H["Hash"] --> G["Sign with<br/>PRIVATE key"]
    end
    G --> X["Message + signature"]
    subgraph V["Verifier"]
        X2["Hash the message"] --> C{"Check with<br/>PUBLIC key"}
        C -->|Valid| Y["Genuine and unchanged"]
        C -->|Invalid| N["Reject"]
    end
    X --> X2
```

> "Encrypting with the private key" is a common but poor description of signing. Say "sign with the private key". ECDSA and Ed25519 do not encrypt at all.

**Hybrid encryption.** Public-key methods are slow and limited in size. So systems use them to agree a random symmetric key, then use AES for the data. TLS, PGP and Signal all do this.

**Quantum computers** would break RSA, DH and elliptic curves (Shor's algorithm). Symmetric ciphers and hashes are only weakened, so AES-256 and SHA-256 remain fine. The replacements standardised by NIST include **ML-KEM** for key agreement and **ML-DSA** for signatures. Real connections already use hybrids: see `X25519MLKEM768` in [Chapter 1](01-networking.md#10-tls-13).

---

## 7. Certificates and PKI

```mermaid
flowchart TD
    R["Root CA<br/>already trusted by your device, key kept offline"] -->|signs| I["Intermediate CA"]
    I -->|signs| L["Website certificate<br/>example.com and its public key"]
    L -->|"server proves it holds the private key"| B["Browser shows the page"]
```

An X.509 certificate says: *"This public key belongs to this name, until this date. Signed, this CA."*

**What a browser checks:**

1. Does each signature in the chain lead to a root the device trusts?
2. Is the date valid?
3. Is the name in the Subject Alternative Name?
4. Is it allowed for this purpose (server authentication)?
5. Is it revoked?
6. Is it in Certificate Transparency logs?
7. Does the server **prove it has the private key**, by signing the handshake?

Number 7 is often forgotten. Certificates are public, so showing one proves nothing.

**Why intermediates?** The root's private key stays offline. If an intermediate is compromised, only that one is revoked, and nobody needs to update every device in the world.

**Revocation is the weak part.** CRLs are lists that can be large and old. OCSP asks about one certificate, which is slow and shows the CA what you visit. Browsers often continue if no answer comes. That is why the industry moves to **short-lived certificates**. The real one examined in Chapter 1 lasts 90 days.

**Certificate pinning** means that an app accepts only particular keys. It stops a rogue CA, but a lost or badly rotated key can lock out every user. Use it rarely, with a backup pin.

**How domain validation works:** the CA asks you to place a value on your website or in DNS. It proves **control of the domain** and nothing about honesty.

---

## 8. Passwords

Basics are in [week 8](../notes/week-08.md). At placement level, you should be able to reason with numbers.

**Search space**, calculated:

| Password | Combinations | Bits |
|---|---|---|
| 8 lowercase letters | 2.1 × 10¹¹ | 38 |
| 8 characters, all 95 kinds | 6.6 × 10¹⁵ | 53 |
| 12 characters, all 95 kinds | 5.4 × 10²³ | 79 |
| **16 lowercase letters** | 4.4 × 10²² | 75 |

Sixteen lowercase letters beat eight complicated characters by far: **length matters more than symbols**. These numbers only hold for *random* passwords. `Password123!` has 12 characters and falls at once, because attackers try lists and patterns first.

**What each defence stops:**

| | Precomputed tables | Guessing one user | Attacking all users together | Database theft alone |
|---|---|---|---|---|
| Salt | Yes | No | Yes | No |
| Slow hash | Helps | **Yes** | Helps | No |
| Pepper, stored elsewhere | Yes | Yes | Yes | **Yes** |

**Choose:** Argon2id first, then scrypt, then bcrypt. PBKDF2 where FIPS compliance requires it. Argon2id and scrypt also need **memory**, which removes much of the advantage of graphics cards. bcrypt ignores everything after 72 bytes. This surprises people who feed it long passphrases.

```mermaid
flowchart LR
    P["Password"] --> H["Slow hash<br/>Argon2id"]
    S["Random salt<br/>different for each user"] --> H
    H --> D[("Database stores<br/>salt + hash")]
    L["Password at login"] --> H2["Same slow hash<br/>with the stored salt"]
    D --> H2
    H2 --> Q{"Equal?"}
```

**Upgrading old hashes without resetting everyone:** wrap the old hash in a new one, such as `argon2(md5(password))`, today. Then, when each user logs in, replace it with a clean `argon2(password)`. This is a fine answer to a common scenario question.

---

## 9. JWT taken apart

A real token, made with a lab key:

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9
.eyJzdWIiOiIxMDAxIiwicm9sZSI6InVzZXIiLCJleHAiOjE3OTg3NjE2MDB9
.E7KQmLklpmERmd9zvyK0IzbHEwd_LBdQi4tQnwM01ng
```

| Part | Decoded |
|---|---|
| Header | `{"alg":"HS256","typ":"JWT"}` |
| Payload | `{"sub":"1001","role":"user","exp":1798761600}` |
| Signature | HMAC-SHA256 over the first two parts |

Anyone can decode the first two. **Signed does not mean secret.**

**Tampering:** change `user` to `admin`. The payload now needs a signature that begins `eZpKcju9UD44`, but the token still carries `E7KQmLklpmER`. The server calculates, compares and refuses. Without the key, the attacker cannot produce the right one.

**Where real systems fail:**

| Mistake | Result | Fix |
|---|---|---|
| Decoding without verifying | Anyone can be admin | Use the library's *verify* function |
| Trusting the `alg` in the token | Attacker chooses the method, even "none" | Fix the algorithm on the server |
| Weak HMAC secret | Guessed offline | 256 random bits |
| No expiry | A stolen token lasts for ever | Short `exp`, refresh tokens |
| Not checking `aud` and `iss` | A token for one service works at another | Check both |
| Stored where scripts can read | Theft through XSS | `HttpOnly` cookie |

**HS256 vs RS256:** HS256 uses one shared key, so every service that can *verify* can also *create* tokens. With RS256 or ES256, only the login service has the private key and others need just the public one. Prefer the second when several services are involved.

**Logout is hard**, because the server keeps no list. Use short lifetimes, plus a list of revoked token IDs when you need instant removal.

---

## 10. Key management

*"Cryptography turns a data protection problem into a key protection problem."*

| Stage | Good practice |
|---|---|
| Generate | Secure random source (`secrets`, `os.urandom`), never `random` |
| Store | HSM, cloud KMS or a secret manager. Never in code or Git |
| Use | One key for one purpose |
| Rotate | Regularly, and at once after suspicion |
| Revoke and destroy | Planned and tested |

**Envelope encryption**, which every cloud uses:

```mermaid
flowchart TD
    MK["Master key<br/>never leaves the KMS"] -->|"encrypts the data key"| E1["Encrypted data key"]
    DK["Data key<br/>new for each object"] --> E1
    DK -->|"encrypts the data"| E2["Encrypted data"]
    D["Data"] --> E2
    E1 --> S[("Stored together")]
    E2 --> S
```

You store the encrypted data and the encrypted data key together. Rotating the master key means encrypting the small data keys again, not petabytes of data. Every use is logged in the KMS, and permission can be withdrawn in one place.

**Crypto-shredding:** destroy the key, and every copy of the data, backups included, becomes unreadable.

**At rest, in transit, in use:** disk encryption protects a *stolen disk*. It does nothing against an attacker who is logged in to the running system, since the data is already unlocked for them. Candidates who say this clearly do well.

---

## 11. Choosing the right tool

| Need | Use | Not |
|---|---|---|
| Store passwords | Argon2id | SHA-256, AES |
| Encrypt a file or field | AES-256-GCM | AES-ECB |
| Check that a download is genuine | Signature | Hash from the same site |
| Show that an API request is from a partner | HMAC, with a timestamp | Plain hash |
| Protect traffic | TLS 1.3 | Your own protocol |
| Prove who signed a contract | Digital signature | HMAC |
| Make a session ID | Secure random, 128 bits or more | Time, counter, `random` |
| Hide card numbers from staff | Tokenisation | Encoding |

---

## Interview questions

### Level 1: Fundamentals

**1. Encoding, encryption and hashing?**
<details><summary>Answer</summary>

Encoding changes format and anyone can reverse it: Base64. Encryption hides data and needs a key to reverse: AES. Hashing makes a fixed fingerprint that can't be reversed: SHA-256. Purposes: compatibility, confidentiality, integrity.
</details>

**2. Symmetric vs asymmetric, and why use both?**
<details><summary>Answer</summary>

Symmetric uses one shared key. It is fast, but sharing the key is hard. Asymmetric uses a key pair. It solves key agreement and signatures, but it is slow and limited in size. So systems combine them: asymmetric to authenticate and agree a key, symmetric for the data. TLS works this way.
</details>

**3. What is a salt? Is it secret?**
<details><summary>Answer</summary>

Random data, unique for each user, added before hashing and stored with the hash. It isn't secret. It makes equal passwords look different, defeats precomputed tables, and forces attackers to work on each user separately. It does not make guessing one user's weak password slower. A slow hash does.
</details>

**4. How does a digital signature work?**
<details><summary>Answer</summary>

The sender hashes the message and signs the hash with the private key. The receiver hashes the message and checks the signature with the sender's public key. It proves origin, integrity and non-repudiation. It does not hide the message. You also need to trust that the public key is really theirs, which is what certificates are for.
</details>

**5. Why is MD5 considered broken?**
<details><summary>Answer</summary>

Two different inputs with the same hash can be made quickly, so it can't be trusted for signatures or certificates. It isn't reversible as such. For passwords, the problem is different: it is very fast and usually unsalted, so guessing is cheap.
</details>

**6. What is a certificate authority?**
<details><summary>Answer</summary>

An organisation that checks control of a name and signs a certificate joining that name to a public key. Devices trust a set of roots, and roots sign intermediates, which sign sites. If a CA misbehaves, browsers can remove it, and Certificate Transparency makes wrong certificates visible.
</details>

**7. What is the difference between AES-128 and AES-256?**
<details><summary>Answer</summary>

Key length and number of rounds (10 and 14). Both use 128-bit blocks. AES-128 is secure against classical attack. AES-256 gives a larger margin, including against quantum search, and some policies demand it. The mode and key handling matter far more than this choice.
</details>

**8. What does Diffie–Hellman do? What doesn't it do?**
<details><summary>Answer</summary>

Two parties agree a shared secret over a public channel. It does not authenticate anyone, so without signatures a man in the middle can agree separate keys with both. It also doesn't encrypt anything by itself.
</details>

**9. What is an IV or nonce?**
<details><summary>Answer</summary>

A value that makes encryption of the same message differ each time. It isn't secret. CBC needs it unpredictable, and GCM needs it never repeated for one key.
</details>

**10. MAC vs signature?**
<details><summary>Answer</summary>

Both show integrity and origin. A MAC uses a shared key, is fast, and can't settle a dispute, because either side could have made it. A signature uses a private key, can be checked by anyone, and gives non-repudiation.
</details>

### Level 2: Follow-ups

**11. Why is AES in ECB mode unsafe if AES is unbroken?**
<details><summary>Answer</summary>

ECB encrypts each block alone, so equal blocks give equal ciphertext. Patterns stay visible, and blocks can be swapped or repeated without detection. The cipher is fine and the way of using it is not. Use GCM.
</details>

**12. Data is encrypted with AES-CBC. Can an attacker change it without the key?**
<details><summary>Answer</summary>

Yes. Changing a ciphertext block changes the next plaintext block in a predictable way, at the cost of garbling the current one. CBC gives no integrity. If the server reveals padding errors, the attacker may even read the data. Use AEAD, or encrypt then HMAC.
</details>

**13. Why not use SHA-256 for passwords if you add a salt?**
<details><summary>Answer</summary>

It is still fast. Salt stops tables, but graphics cards can test enormous numbers of guesses per second against each user. On my own laptop, one SHA-256 took about 0.2 microseconds and one scrypt about 20 milliseconds, around 100,000 times more. That difference is the protection.
</details>

**14. A server's private key is stolen. Can old recorded traffic be read?**
<details><summary>Answer</summary>

Not if ephemeral key exchange was used, as in TLS 1.3 and the ECDHE suites of 1.2. With old RSA key transport, yes. But in both cases the thief can impersonate the server from now on, so revoke and replace the certificate immediately.
</details>

**15. Why is `hash(secret + message)` not a good MAC?**
<details><summary>Answer</summary>

With SHA-256 and similar designs, the output is the internal state, so an attacker can continue the calculation and add data without knowing the secret: length extension. HMAC nests two hashes and prevents it. SHA-3 doesn't have this property, but HMAC is still the usual choice.
</details>

**16. Where do you store the key that encrypts your database?**
<details><summary>Answer</summary>

Not on the database server or in the code. In a KMS or HSM, with envelope encryption: a data key encrypts the data, and a master key that never leaves the KMS encrypts the data key. The application gets access through its own identity, with logging and rotation. If the key sits beside the data, a thief takes both.
</details>

**17. Does full-disk encryption protect against ransomware?**
<details><summary>Answer</summary>

No. While the system runs, the disk is unlocked, and malware reads and writes like any program. It protects a lost or stolen device that is switched off. For ransomware you need offline backups, least privilege, patching and detection.
</details>

**18. Can two different files have the same SHA-256 hash?**
<details><summary>Answer</summary>

They must exist, since inputs are unlimited and outputs are not. But nobody has found a pair, and finding one would take about 2¹²⁸ work. For practical purposes, the same hash means the same file.
</details>

**19. What is the difference between `random` and `secrets` in Python?**
<details><summary>Answer</summary>

`random` is a predictable generator made for simulations. After seeing enough outputs, someone can predict the next. `secrets` uses the operating system's secure source. Tokens, passwords and keys must use `secrets`.
</details>

**20. What happens to cryptography when large quantum computers arrive?**
<details><summary>Answer</summary>

RSA, DH and elliptic curves would be broken. AES-256 and SHA-256 remain usable. Data recorded today may be decrypted later, so information that must stay secret for many years needs action now. The plan: list where cryptography is used, make algorithms replaceable ("crypto agility") and move to hybrid post-quantum key exchange, which browsers and large providers already use.
</details>

### Level 3: Scenarios

**21. You find that passwords are stored as unsalted MD5. What do you do?**
<details><summary>Answer</summary>

Report it as high severity, since a leak exposes most users, and others through password reuse. Don't wait for logins: wrap all existing hashes now as `argon2id(md5)` with a salt each, and mark them. At the next login, replace them with a direct Argon2id hash and remove the mark. Force a reset for accounts that remain inactive. Then ask whether the old table was ever exposed, including in backups, and destroy old copies. If there is evidence of a leak, reset everyone and follow the breach process.
</details>

**22. A developer wrote their own encryption "so hackers don't know the algorithm". Respond.**
<details><summary>Answer</summary>

I'd avoid mocking it and explain Kerckhoffs's principle: the algorithm will be discovered, through the code, a leak or an ex-employee. Then nothing protects the data. Public algorithms have been attacked by experts for decades. I'd suggest a high-level library that makes safe choices, such as libsodium, help replace it, and plan how to re-encrypt existing data. Then I'd find out why they did it. Perhaps no approved library was available.
</details>

**23. Design secure communication between your server and a partner's, for payment messages.**
<details><summary>Answer</summary>

TLS 1.3 with mutual certificates, so both ends are authenticated. In addition, sign each message, so that integrity and origin remain provable after TLS ends and neither side can deny it. Include a unique ID and time, and refuse repeats, to prevent replay. Keys in an HSM or KMS, rotation agreed in writing, logging without sensitive data. Also business limits: cryptography doesn't stop a correct message with a wrong amount.
</details>

**24. An API key was pushed to a public GitHub repository ten minutes ago. Steps?**
<details><summary>Answer</summary>

Assume it's stolen, because bots scan constantly. First, revoke or rotate it. Deleting the commit is not enough. Second, check the provider's logs for use since the push. Third, undo any damage found. Fourth, clean the history, knowing that copies may exist. Fifth, prevent it: secret scanning before commit and on the server, a secret manager, short-lived credentials, and narrow permissions. I'd treat it without blame, so that people report quickly next time.
</details>

**25. Users get certificate warnings on the company site since this morning. Diagnose.**
<details><summary>Answer</summary>

Read the exact error. Expired: renewal failed, so renew and add monitoring. Wrong name: the wrong certificate or virtual host was deployed, or DNS points elsewhere. Unknown issuer: the intermediate is missing, which often affects only some clients. I check with `openssl s_client -connect site:443 -servername site`. If only some users see it, I look at their network, since a proxy or interception is possible, and at their clock. Nobody should be told to click through.
</details>

**26. Management asks: "We encrypt the database. Are we safe if someone gets SQL injection?"**
<details><summary>Answer</summary>

Not with disk or transparent database encryption. The application is authorised, so the database decrypts for it, and the injection receives plain data. That encryption protects stolen disks and backups. Against injection: parameterised queries first, a limited database account, and for the most sensitive fields encryption in the application, so that the database never holds the key.
</details>

---

## Misconceptions that cost marks

| People say | Correct |
|---|---|
| "Decrypt the hash" | You can't. You guess |
| "Base64 encrypted" | Encoded |
| "SSL" | The current protocol is TLS. All SSL versions are obsolete |
| "The salt must be secret" | No. The pepper must |
| "JWTs are encrypted" | Usually only signed |
| "A valid certificate means a trustworthy site" | It shows control of the domain |
| "Longer keys fix everything" | Mode, randomness and key storage matter more |
| "Encrypted means unchanged" | Only with AEAD or a MAC |

---

## Revision sheet

**Use:** AES-256-GCM or ChaCha20-Poly1305 · SHA-256 · HMAC-SHA256 · Argon2id · ECDHE/X25519 · Ed25519 or ECDSA · TLS 1.3

**Avoid:** ECB · MD5 · SHA-1 · DES, 3DES · RC4 · SSL, TLS 1.0/1.1 · home-made ciphers

**Sign** = sender's private key · **Verify** = sender's public key · **Encrypt to** = receiver's public key

**DH alone** = no authentication → man in the middle

**Salt** = unique and public · **Pepper** = secret and separate · **Slow hash** = expensive guesses

**Forward secrecy** = temporary keys

**JWT:** verify, fix the algorithm, `exp`, `aud`, `iss`

**Envelope:** data key encrypts data, master key encrypts data key

**Disk encryption** protects a stolen disk and not a running system
