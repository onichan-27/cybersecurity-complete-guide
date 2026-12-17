# Week 15: SQL injection

Previous: [Week 14](week-14.md) · [Index](README.md) · Next: [Week 16](week-16.md)

---

## Session 1: Enough SQL to be dangerous

**Goal:** write the queries that an application writes.

### Notes

A relational database stores **tables** of **rows** and **columns**.

```sql
SELECT name, price FROM products WHERE category = 'Gifts' AND released = 1;
```

| Part | Meaning |
|---|---|
| `SELECT name, price` | Which columns |
| `FROM products` | Which table |
| `WHERE ...` | Which rows |
| `ORDER BY 2` | Sort by the second column |
| `UNION SELECT ...` | Add the rows of a second query. Needs the **same number** of columns, with compatible types |
| `--` | Comment: ignore the rest of the line (MySQL needs a space after it) |

Text goes in single quotes. Numbers do not.

### Lab

```bash
sqlite3 lab.db
```

```sql
CREATE TABLE products (name TEXT, price INTEGER, released INTEGER);
INSERT INTO products VALUES ('Lamp', 20, 1), ('Secret phone', 900, 0);
CREATE TABLE users (name TEXT, password TEXT);
INSERT INTO users VALUES ('admin', 'lab-only');
SELECT name, price FROM products WHERE released = 1;
SELECT name, price FROM products WHERE released = 1 UNION SELECT name, password FROM users;
```

Look carefully at that last result: user data has appeared in a product list. Leave with `.quit`.

---

## Session 2: How injection happens

**Goal:** explain the root cause without mentioning any tool.

### Notes

```python
query = "SELECT name, role FROM users WHERE name = '" + name + "' AND password = '" + password + "'"
```

The program builds **code** by joining text. With the name `admin' --`, the database receives:

```sql
SELECT name, role FROM users WHERE name = 'admin' --' AND password = 'wrong'
```

The quote ended the text early. `--` turned the password check into a comment. The database is not broken: it did exactly what it was told.

**Root cause: data is treated as code.** The same cause returns in XSS (week 16) and command injection (week 17).

**The fix is a parameterised query:**

```python
db.execute("SELECT name, role FROM users WHERE name = ? AND password = ?", (name, password))
```

The database receives the query and the values **separately**, so a value can never become code.

Run [scripts/sqli_demo.py](scripts/sqli_demo.py):

```
Vulnerable version: ('admin', 'admin')
Fixed version:      None
```

**What is not a fix on its own:** removing quotes (numbers need no quotes), blocking the word `SELECT` (there are countless ways round it), or hiding errors.

A placeholder cannot stand for a table or column name. For those, use a fixed allow-list. And real applications compare password *hashes*, as in week 8.

### Check yourself

1. Why does removing single quotes not protect `WHERE id = ` + user input?

<details><summary>Answer</summary>

A number is not inside quotes, so the attacker can add `OR 1=1` without needing one.

</details>

---

## Session 3: UNION attacks

**Goal:** read data from another table, in a lab.

### Notes

This works when results appear on the page. Work in order:

1. **Detect.** Add `'` and see whether the response changes. Then compare `' AND 1=1--` with `' AND 1=2--`. Different pages mean your input is being run.
2. **Count columns.** `' ORDER BY 1--`, then 2, then 3, until it fails. If 4 fails, there are 3.
3. **Find text columns.** `' UNION SELECT 'a',NULL,NULL--`, moving the `'a'` along.
4. **List tables and columns**, normally from `information_schema`.
5. **Read** the data the lab asks for.

Details differ between databases. Oracle needs a `FROM` in every `SELECT`. MySQL needs a space after `--`, often written `-- -` or `--+` in a URL. Academy has a cheat sheet that compares them.

### Lab

PortSwigger Academy, **SQL injection** topic: the Apprentice labs first, then the UNION labs. Work by hand in Repeater, and write down the full query you believe the server ran.

### Check yourself

1. Why must a UNION have the same number of columns?

<details><summary>Answer</summary>

The results are combined into one table, so the rows must line up.

</details>

---

## Session 4: Blind injection and the full defence

**Goal:** get an answer even when the page shows no data.

### Notes

| Type | What you can observe |
|---|---|
| Error-based | The message contains data |
| Boolean blind | The page differs between true and false |
| Time-based blind | A delay happens only when the condition is true |

Blind injection is a game of yes and no questions: "Is the first letter of the password after `m`?" It is slow by hand, so tools automate it. **sqlmap** is the well-known one. Use it only after you can do it yourself, and only in a lab, because it sends a great many requests and some options change data.

**Defence in layers:**

| Layer | Does |
|---|---|
| Parameterised queries | Removes the cause |
| Allow-list validation | Rejects impossible values |
| Database account with few rights | Limits the damage |
| Generic error messages | Gives attackers less to learn from |
| Web application firewall | Slows attackers. It is not a fix |
| Logging and alerts | Notices the attempts |

### Lab

Try one blind lab. It is **Practitioner** level, so it is fine to need the solution. Afterwards, explain each step in your own words.

### Check yourself

1. The database account of a news site only has read rights on one table. Injection still exists. What has improved?

<details><summary>Answer</summary>

The attacker cannot change data or read other tables, so the impact is much lower.

</details>

---

## Session 5: Script and review

### Script task

Close the demo and write your own version from nothing:

1. An in-memory SQLite table with two users
2. A vulnerable search that joins text
3. The fixed version with `?`
4. Three inputs: a normal one, `' OR '1'='1`, and one using `UNION`
5. Print the query and result each time

Add a comment explaining, in one sentence, why the fixed version is safe.

### Week review

1. State the root cause in five words or fewer.
2. What do you do after finding the number of columns?
3. Why is a firewall not a fix?
4. What can a placeholder not be used for?

<details><summary>Answer to 1</summary>

Data treated as code.

</details>

**Pass this week when:** you have solved an Apprentice lab by hand and can explain the fix to a developer.
