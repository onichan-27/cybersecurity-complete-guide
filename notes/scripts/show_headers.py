"""Week 6: print a page's status and response headers (standard library only).

Usage: python3 show_headers.py http://127.0.0.1:3000
"""
import argparse
from urllib.error import HTTPError
from urllib.request import urlopen

parser = argparse.ArgumentParser()
parser.add_argument("url")
args = parser.parse_args()

if not args.url.startswith(("http://", "https://")):
    parser.error("URL must start with http:// or https://")
try:
    response = urlopen(args.url, timeout=5)
except HTTPError as error:
    response = error  # 4xx and 5xx replies still have headers
print("Status:", response.status)
for name, value in response.headers.items():
    print(f"{name}: {value}")
