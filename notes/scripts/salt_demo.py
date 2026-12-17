"""Week 8: why salts and slow hashes matter."""
import hashlib
import os
import time

password = b"autumn2026"

print("No salt (two users, same password):")
print(" ", hashlib.sha256(password).hexdigest()[:32])
print(" ", hashlib.sha256(password).hexdigest()[:32])

print("Different salts:")
for _ in range(2):
    salt = os.urandom(16)
    print(" ", hashlib.sha256(salt + password).hexdigest()[:32])

start = time.perf_counter()
for _ in range(1000):
    hashlib.sha256(password).digest()
fast = (time.perf_counter() - start) / 1000

start = time.perf_counter()
hashlib.scrypt(password, salt=os.urandom(16), n=2**14, r=8, p=1)
slow = time.perf_counter() - start
print(f"One SHA-256 guess: {fast * 1e6:.2f} microseconds")
print(f"One scrypt guess:  {slow * 1e3:.1f} milliseconds")
