#!/usr/bin/env bash
# Week 3: top source IPs for failed SSH logins.
# Usage: ./failed_ips.sh /var/log/auth.log
set -euo pipefail

logfile="${1:?Usage: $0 LOGFILE}"
grep 'Failed password' "$logfile" |
  awk '{ for (i = 1; i < NF; i++) if ($i == "from") print $(i + 1) }' |
  sort | uniq -c | sort -rn | head -n 5
