"""Week 19: pull sender details, links and IPs from a saved email, defanged."""
import re
import sys
from email import policy
from email.parser import BytesParser

if len(sys.argv) != 2:
    sys.exit("Usage: python3 email_info.py message.eml")


def defang(text):
    return text.replace("http", "hxxp").replace(".", "[.]")


with open(sys.argv[1], "rb") as handle:
    message = BytesParser(policy=policy.default).parse(handle)

for header in ("From", "Reply-To", "Return-Path", "Subject", "Authentication-Results"):
    print(f"{header}: {message.get(header, '(missing)')}")

received = " ".join(message.get_all("Received", []))
for ip in sorted(set(re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", received))):
    print("IP:", defang(ip))

body = message.get_body(preferencelist=("plain", "html"))
text = body.get_content() if body else ""
for url in sorted(set(re.findall(r"https?://[^\s\"'<>]+", text))):
    print("Link:", defang(url))
