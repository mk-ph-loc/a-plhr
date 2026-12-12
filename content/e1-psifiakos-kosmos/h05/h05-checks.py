"""Έλεγχοι ΜΟΝΟ για την Ώρα 5: εκφράσεις Python και δεκαεξαδικές μετατροπές υπολογίζονται με κώδικα."""
import re

def _val(expr):
    if not re.fullmatch(r"[0-9a-fA-FxXbB\*\+\- ]+", expr): return None
    try: return eval(expr)
    except Exception: return None

def check_md(md, fname, h):
    # «75 = 4 · 16 + 11 → 4B»
    for n, a, b, hx in re.findall(r"(\d+) = (\d+) · 16 \+ (\d+) → ([0-9A-F]{2})", md):
        if int(a) * 16 + int(b) != int(n): h.err(f"{fname}: {n} ≠ {a}·16+{b}")
        if int(hx, 16) != int(n): h.err(f"{fname}: {n} → {hx}, σωστό {hex(int(n))[2:].upper()}")
    # «hex(75) δίνει '0x4b'»
    for n, r in re.findall(r"hex\((\d+)\)` δίνει `'(0x[0-9a-f]+)'", md):
        if hex(int(n)) != r: h.err(f"{fname}: hex({n}) = {hex(int(n))}, γράφτηκε {r}")
    for n, r in re.findall(r"bin\((\d+)\)` δίνει `'(0b[01]+)'", md):
        if bin(int(n)) != r: h.err(f"{fname}: bin({n}) = {bin(int(n))}, γράφτηκε {r}")

def check_bank(q, h):
    if f"-{h.tag.upper()}-" not in q["id"]: return
    for it in q.get("items") or []:
        m = re.search(r"έκφραση `([^`]+)` δίνει", it.get("text", ""))
        if m:
            v = _val(m[1])
            if v != it.get("answer"): h.err(f'{q["id"]}: {m[1]} → {it.get("answer")}, σωστό {v}')
    m = re.search(r"αριθμό (\d+) στο δεκαεξαδικό", q.get("stem", ""))
    if m and hex(int(m[1]))[2:].upper() != str(q.get("answer")): h.err(f'{q["id"]}: {m[1]} → {q.get("answer")}')
    m = re.search(r"έκφραση `([^`]+)`;", q.get("stem", ""))
    if m and q.get("type") == "numeric" and _val(m[1]) != q.get("answer"): h.err(f'{q["id"]}: {m[1]} → {q.get("answer")}')
