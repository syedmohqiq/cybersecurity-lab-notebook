#!/usr/bin/env python3
"""Toy RSA calculation; educational example, not a TryHackMe answer."""
from math import gcd

p, q, e = 61, 53, 17
n = p * q
phi = (p - 1) * (q - 1)
assert gcd(e, phi) == 1
d = pow(e, -1, phi)
message = 65
ciphertext = pow(message, e, n)
recovered = pow(ciphertext, d, n)
assert recovered == message
print(f"n={n}, phi={phi}, d={d}")
print(f"ciphertext={ciphertext}, recovered={recovered}")
