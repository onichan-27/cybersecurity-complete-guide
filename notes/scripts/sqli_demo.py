"""Week 15: a vulnerable query and its fix, in a throwaway in-memory database."""
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE users (name TEXT, password TEXT, role TEXT)")
db.executemany("INSERT INTO users VALUES (?, ?, ?)",
               [("alice", "a-secret", "user"), ("admin", "b-secret", "admin")])


def login_vulnerable(name, password):
    query = f"SELECT name, role FROM users WHERE name = '{name}' AND password = '{password}'"
    print("  SQL sent:", query)
    return db.execute(query).fetchone()


def login_fixed(name, password):
    query = "SELECT name, role FROM users WHERE name = ? AND password = ?"
    return db.execute(query, (name, password)).fetchone()


attack = "admin' --"
print("Normal login:      ", login_vulnerable("alice", "a-secret"))
print("Vulnerable version:", login_vulnerable(attack, "wrong"))
print("Fixed version:     ", login_fixed(attack, "wrong"))
