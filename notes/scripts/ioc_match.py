"""Week 36: search log files for a list of indicators.

Usage: python3 ioc_match.py iocs.txt log1 [log2 ...]
"""
import re
import sys

if len(sys.argv) < 3:
    sys.exit(__doc__)

with open(sys.argv[1], encoding="utf-8") as handle:
    indicators = [line.strip() for line in handle if line.strip() and not line.startswith("#")]

# The look-arounds stop 10.0.0.1 from matching inside 10.0.0.15 or 110.0.0.1
patterns = {i: re.compile(rf"(?<![\w.]){re.escape(i)}(?![\w]|\.\w)", re.IGNORECASE) for i in indicators}

for path in sys.argv[2:]:
    with open(path, encoding="utf-8", errors="replace") as handle:
        for number, line in enumerate(handle, 1):
            for indicator, pattern in patterns.items():
                if pattern.search(line):
                    print(f"{path}:{number}: {indicator}")
