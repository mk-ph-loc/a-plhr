"""Έλεγχοι ΜΟΝΟ για την Ώρα 4: δυαδικές μετατροπές στα έντυπα και στην τράπεζα υπολογίζονται με κώδικα."""
import re

def check_md(md, fname, h):
    # «26 = 16 + 8 + 2 → 11010»
    for n, parts, b in re.findall(r"(\d+) = ((?:\d+ \+ )*\d+) → ([01]+)", md):
        if sum(int(x) for x in parts.split(" + ")) != int(n): h.err(f"{fname}: {n} ≠ {parts}")
        if int(b, 2) != int(n): h.err(f"{fname}: {n} → {b}, σωστό {bin(int(n))[2:]}")
    # «n = a + b + … = m»
    for m in re.finditer(r"\b([01]{2,}) = ((?:\d+ \+ )*\d+)(?: = (\d+))?", md):
        if m[3] and int(m[1], 2) != int(m[3]): h.err(f"{fname}: {m[1]} = {m[3]}, σωστό {int(m[1], 2)}")

def check_bank(q, h):
    if f"-{h.tag.upper()}-" not in q["id"]: return
    for it in q.get("items") or []:
        m = re.search(r"δυαδικός ([01]+) είναι ο δεκαδικός", it.get("text", ""))
        if m and int(m[1], 2) != it.get("answer"): h.err(f'{q["id"]}: {m[1]} → {it.get("answer")}, σωστό {int(m[1], 2)}')
    m = re.search(r"αριθμό (\d+) στο δυαδικό", q.get("stem", ""))
    if m and bin(int(m[1]))[2:] != str(q.get("answer")): h.err(f'{q["id"]}: {m[1]} → {q.get("answer")}')
    m = re.search(r"δυαδικός ([01]+);?$", q.get("stem", "").rstrip("."))
    if m and q.get("type") == "numeric" and int(m[1], 2) != q.get("answer"): h.err(f'{q["id"]}: {m[1]} → {q.get("answer")}')
