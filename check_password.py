#!/usr/bin/env python3

import sys
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Hash from the database
admin_hash = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/lewF/aODC5qEQZ5sC"

# Common passwords to test
test_passwords = [
    "admin123",
    "password",
    "admin", 
    "secret",
    "123456",
    "logicore123",
    "admin@logicore.mx",
    "logicore"
]

print("Testing common passwords against the admin hash...")
for password in test_passwords:
    if pwd_context.verify(password, admin_hash):
        print(f"✅ Found matching password: '{password}'")
        break
else:
    print("❌ None of the common passwords match")

# Generate new hashes for known passwords
print("\nGenerating new password hashes:")
print(f"'Maximiliano15.' -> {pwd_context.hash('Maximiliano15.')}")
print(f"'password' -> {pwd_context.hash('password')}")
print(f"'demo123' -> {pwd_context.hash('demo123')}")