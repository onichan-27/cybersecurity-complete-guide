"""Week 38: merge an SSH log and a web log into one UTC timeline.

Usage: python3 timeline.py auth.log web.log
"""
import re
import sys
from datetime import datetime, timezone

if len(sys.argv) != 3:
    sys.exit(__doc__)

events = []
with open(sys.argv[1], encoding="utf-8", errors="replace") as handle:
    for line in handle:
        stamp, _, rest = line.strip().partition(" ")
        if rest:
            events.append((datetime.fromisoformat(stamp), "auth", rest))

with open(sys.argv[2], encoding="utf-8", errors="replace") as handle:
    for line in handle:
        match = re.search(r"\[([^\]]+)\]", line)
        if match:
            when = datetime.strptime(match.group(1), "%d/%b/%Y:%H:%M:%S %z")
            events.append((when, "web", line.strip()))

for when, source, text in sorted(events, key=lambda event: event[0]):
    print(when.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), f"{source:<5}", text[:90])
