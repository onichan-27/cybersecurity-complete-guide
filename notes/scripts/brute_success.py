"""Week 23: flag a source IP with several failed logins followed by a success."""
import re
import sys
from collections import defaultdict

EVENT = re.compile(r"(Failed|Accepted) \S+ for (?:invalid user )?(\S+) from (\S+) port")
THRESHOLD = 3

if len(sys.argv) != 2:
    sys.exit("Usage: python3 brute_success.py auth.log")

failures = defaultdict(int)
with open(sys.argv[1], encoding="utf-8", errors="replace") as handle:
    for line in handle:
        match = EVENT.search(line)
        if not match:
            continue
        result, user, ip = match.groups()
        if result == "Failed":
            failures[ip] += 1
            continue
        if failures[ip] >= THRESHOLD:
            print(f"ALERT {line.split()[0]} {ip} logged in as {user} after {failures[ip]} failures")
        failures[ip] = 0
