"""Week 6: count failed SSH logins per user and per source IP.

Usage: python3 failed_logins.py ../samples/auth.log
"""
import argparse
import re
from collections import Counter

FAILED = re.compile(r"Failed password for (?:invalid user )?(\S+) from (\S+) port")
REPEAT = re.compile(r"message repeated (\d+) times")


def count_failures(lines):
    users, ips = Counter(), Counter()
    for line in lines:
        match = FAILED.search(line)
        if not match:
            continue
        repeat = REPEAT.search(line)
        times = int(repeat.group(1)) if repeat else 1
        user, ip = match.groups()
        users[user] += times
        ips[ip] += times
    return users, ips


def main():
    parser = argparse.ArgumentParser(description="Summarise failed SSH logins")
    parser.add_argument("logfile")
    parser.add_argument("--top", type=int, default=5)
    args = parser.parse_args()

    with open(args.logfile, encoding="utf-8", errors="replace") as handle:
        users, ips = count_failures(handle)

    for title, counter in (("User", users), ("Source IP", ips)):
        print(f"{title:<18}Failures")
        for name, total in counter.most_common(args.top):
            print(f"{name:<18}{total}")
        print()


if __name__ == "__main__":
    main()
