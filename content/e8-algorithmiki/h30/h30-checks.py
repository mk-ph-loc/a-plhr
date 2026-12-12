"""Έλεγχος Ώρας 30: ΜΚΔ, υπόλοιπα και πίνακες του Ευκλείδη με κώδικα."""
from math import gcd
def trace(x, y):
    rows = []
    while y:
        rows.append((x, y, x % y)); x, y = y, x % y
    return rows, x
def _all():
    e = []
    if trace(512, 120)[0] != [(512, 120, 32), (120, 32, 24), (32, 24, 8), (24, 8, 0)]: e.append("πίνακας 512,120")
    for a, b, g in [(512, 120, 8), (48, 18, 6), (60, 24, 12), (35, 14, 7), (30, 12, 6), (42, 15, 3)]:
        if trace(a, b)[1] != g or gcd(a, b) != g: e.append(f"ΜΚΔ({a},{b}) ≠ {g}")
    for a, b, r in [(48, 18, 12), (35, 14, 7), (42, 15, 12), (60, 24, 12)]:
        if a % b != r: e.append(f"{a} mod {b} ≠ {r}")
    if 18 % 12 != 6: e.append("18 mod 12")
    # ψευδοκώδικας του βιβλίου (σελ. 99): z←y; Όσο z≠0: z←x mod y; x←y; y←z; Γράψε x
    x, y = 512, 120; z = y
    while z != 0: z = x % y; x = y; y = z
    if x != 8: e.append("ψευδοκώδικας 512,120")
    return e
def check_bank(q, h):
    if q["id"] == f"{h.prefix}-E8-H30-Q01":
        for m in _all(): h.err(m)
