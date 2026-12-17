# Week 8: Cryptography and passwords

Previous: [Week 7](week-07.md) · [Index](README.md) · Next: [Week 9](week-09.md)

---

## Session 1: Encoding, hashing and encryption

**Goal:** never mix these three up again.

### Notes

```mermaid
flowchart TD
    A["Change data into another form"] --> B{"Can it be reversed?"}
    B -->|"Yes, by anyone"| E["Encoding: Base64"]
    B -->|"Yes, with a key"| C["Encryption: AES"]
    B -->|No| H["Hashing: SHA-256"]
```

| | Purpose | Reversible? | Needs a key? | Example |
|---|---|---|---|---|
| **Encoding** | Change format | Yes, by anyone | No | Base64, URL encoding |
| **Hashing** | Fingerprint data | No | No | SHA-256 |
| **Encryption** | Hide content | Yes, with the key | Yes | AES |

The word `hello`:

- Base64: `aGVsbG8=`
- SHA-256: `2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824`

Anyone can turn the first back. Nobody can reverse the second, but they can **guess** inputs and compare hashes. That is password cracking.

**A good hash function:**

- always gives the same output for the same input
- changes completely if one bit of input changes
- makes it infeasible to find two inputs with the same output (a **collision**)

Collisions have been found for **MD5** and **SHA-1**, so do not use them for security. Use SHA-256 or newer.

**Symmetric encryption** uses one shared key for both directions. **AES** is the standard. It is fast, but both sides need the same key, and sending it safely is the hard part.

### Lab

```bash
echo -n "hello" | base64
echo -n "aGVsbG8=" | base64 -d
echo -n "hello" | sha256sum
echo -n "Hello" | sha256sum
echo "my secret" > note.txt
gpg --symmetric --cipher-algo AES256 note.txt
gpg --decrypt note.txt.gpg
```

`-n` matters. Without it, `echo` adds a newline and the hash is completely different.

### Check yourself

1. A developer says passwords are "encrypted with Base64". What is wrong?
2. How could you check that a 4 GB download is intact without comparing every byte?

<details><summary>Answers</summary>

1. Base64 is encoding. Anyone can reverse it with no key.
2. Hash your copy and compare with the hash published by the source.

</details>

---

## Session 2: Public keys, signatures and certificates

**Goal:** explain how your browser trusts a site it has never seen.

### Notes

```mermaid
flowchart TD
    subgraph E["Keep a message secret"]
        A["Encrypt with the<br/>receiver's PUBLIC key"] --> B["Decrypt with the<br/>receiver's PRIVATE key"]
    end
    subgraph S["Prove who wrote it"]
        C["Sign with the<br/>sender's PRIVATE key"] --> D["Verify with the<br/>sender's PUBLIC key"]
    end
```

**Asymmetric cryptography** uses a pair: a public key everyone can have, and a private key only you have. Common kinds are **RSA** and **elliptic curve**.

| Job | Uses | Result |
|---|---|---|
| Encrypt to Bela | Bela's **public** key | Only Bela can read it |
| Sign as Amir | Amir's **private** key | Anyone can check it came from Amir |

A **digital signature** signs a hash of the message. It proves who signed it and that it has not changed. It does not hide the message.

**The trust problem:** how do you know a public key really belongs to `example.com`? A **certificate** ties a name to a public key, signed by a **certificate authority (CA)**. Your device ships with a list of trusted CAs.

```
Root CA (in your device)  signs →  Intermediate CA  signs →  example.com
```

The browser checks: is the chain signed up to a trusted root, does the name match, and is the date valid?

**TLS puts it together.** Asymmetric methods verify the server and agree a fresh key. Then fast symmetric encryption protects the actual data. With modern key exchange, each session has its own key, so stealing the server's private key later does not unlock old recordings. This is **forward secrecy**.

### Lab

```bash
openssl req -x509 -newkey rsa:2048 -nodes -keyout lab.key -out lab.crt -days 30 -subj "/CN=lab.local"
openssl x509 -in lab.crt -noout -text
```

Find the subject, issuer, validity and public key. Subject and issuer are identical because you signed it yourself.

### Check yourself

1. Why does a browser warn about your certificate?
2. You want to send Bela a secret that she can prove came from you. Which keys do you use?

<details><summary>Answers</summary>

1. No trusted CA signed it, so nothing confirms the name. The encryption itself would still work.
2. Sign with your private key and encrypt with Bela's public key.

</details>

**Common mistake:** inventing your own cipher or protocol. Use well-tested libraries with their default settings.

---

## Session 3: How passwords are stored

**Goal:** judge a password database.

### Notes

From worst to best:

| Storage | When the database leaks |
|---|---|
| Plain text | Everything is lost at once |
| Encrypted | Everything is lost if the key leaks too |
| Fast hash, no salt | Common passwords fall in seconds; same password, same hash |
| Fast hash with salt | Each must be attacked separately, but guessing is still quick |
| **Slow hash with salt** | Each guess is expensive, so strong passwords survive |

A **salt** is random data, different for each user, stored beside the hash. It stops attackers using precomputed tables, and hides that two users chose the same password. It is not secret.

A **pepper** is a secret value added to every password and stored somewhere else, outside the database.

**Slow password hashes:** Argon2id, scrypt, bcrypt. Run [scripts/salt_demo.py](scripts/salt_demo.py). On your Mac it measured roughly:

| One guess with | Time |
|---|---|
| SHA-256 | 0.2 microseconds |
| scrypt | 20 milliseconds |

That is about 100,000 times slower for the attacker, and the real user never notices.

**Reading a Linux hash:**

```
$6$labsalt$kfJmUkSfKKXsETb41sVb...
```

The parts are the method (`6` = SHA-512 crypt), the salt, and the hash. `$y$` means yescrypt, the modern default on Ubuntu and Debian, and `$2b$` means bcrypt.

### Check yourself

1. Two users have the same password and the same hash. What does that prove?
2. If the salt is stored next to the hash, what use is it?

<details><summary>Answers</summary>

1. There is no per-user salt.
2. It forces the attacker to attack each user separately instead of one table for everybody.

</details>

---

## Session 4: Password attacks, and stopping them

**Goal:** crack your own weak password, then explain every defence.

### Notes

| Attack | How it works | Best defence |
|---|---|---|
| Dictionary | Try known words and leaked passwords | Block common passwords |
| Rules | Change words: `summer` → `Summer1!` | Length |
| Brute force | Try every combination | Length, slow hashes |
| Spraying | One common password against many accounts | MFA, alerts across accounts |
| Credential stuffing | Reuse leaked username and password pairs | Unique passwords, MFA |

**Online** attacks go against a live login and can be slowed by rate limits. **Offline** attacks run against stolen hashes at full speed, with nobody watching.

**Lockout has a cost:** an attacker can lock out everyone on purpose. Slowing attempts down is often better than a hard lock.

### Lab (Kali, only hashes you made)

1. Make a hash for a made-up password:

   ```bash
   openssl passwd -6 -salt labsalt summer2026 > hash.txt
   ```

2. Make a small wordlist:

   ```bash
   printf 'winter2026\npassword\nsummer2026\nletmein\n' > words.txt
   ```

3. Crack it and show the result:

   ```bash
   john --format=sha512crypt --wordlist=words.txt hash.txt
   john --show hash.txt
   ```

4. Hash a random 16-character password and try the same list. It fails, which is the whole lesson.
5. Optional: create a throwaway user on Ubuntu, copy only that user's line from `/etc/shadow`, and try it with `--format=crypt`. Yescrypt hashes are very slow to test. Delete the user afterwards.

### Check yourself

1. Why does spraying avoid account lockout?
2. Which defence works even when the password is already known?

<details><summary>Answers</summary>

1. Each account sees only one or two failures.
2. MFA.

</details>

---

## Session 5: Script and review

### Script task

Without looking at the demo, write a script that:

1. hashes one password twice without a salt, and shows the results match
2. hashes it twice with different random salts (`os.urandom(16)`), and shows they differ
3. times one SHA-256 and one `hashlib.scrypt`

To compare secrets in real code, use `hmac.compare_digest`, which does not reveal through timing how much matched.

### Week review

1. Encoding, hashing or encryption: Base64, AES, SHA-256, bcrypt?
2. Which key signs, and which key checks the signature?
3. What three things does a browser check on a certificate?
4. Why is SHA-256 a poor choice for storing passwords by itself?

<details><summary>Answer to 4</summary>

It is designed to be fast, so attackers can try enormous numbers of guesses.

</details>

**Pass this week when:** you can say why Base64 is not encryption, and why a salted slow hash resists cracking.
