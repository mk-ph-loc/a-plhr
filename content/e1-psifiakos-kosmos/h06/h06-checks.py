"""Έλεγχοι ΜΟΝΟ για την Ώρα 6: κωδικοί ASCII και bits υπολογίζονται με κώδικα."""
import re

def check_md(md, fname, h):
    # «Το S είναι το 19ο γράμμα, ... 64 + 19 = 83»
    for a, b in re.findall(r"64 \+ (\d+) = (\d+)", md):
        if 64 + int(a) != int(b): h.err(f"{fname}: 64 + {a} ≠ {b}")
    # «S = 83, U = 85, N = 78»  ·  «68 → D»
    for ch, n in re.findall(r"\b([A-Z]) = (\d{2})\b", md):
        if ord(ch) != int(n): h.err(f"{fname}: ο κωδικός του {ch} είναι {ord(ch)}, γράφτηκε {n}")
    for n, ch in re.findall(r"\b(\d{2}) → ([A-Z])\b", md):
        if ord(ch) != int(n): h.err(f"{fname}: ο κωδικός του {ch} είναι {ord(ch)}, γράφτηκε {n}")

def check_bank(q, h):
    if f"-{h.tag.upper()}-" not in q["id"]: return
    for it in q.get("items") or []:
        t = it.get("text", "")
        m = re.search(r"γράμματος ([A-Z]) είναι", t)
        if m and ord(m[1]) != it.get("answer"): h.err(f'{q["id"]}: {m[1]} → {it.get("answer")}, σωστό {ord(m[1])}')
        m = re.search(r"Τα (\d+) bytes έχουν bits", t)
        if m and 8 * int(m[1]) != it.get("answer"): h.err(f'{q["id"]}: {m[1]} bytes → {it.get("answer")}')
        m = re.search(r"Τα (\d+) (KB|MB) έχουν (bytes|KB)", t)
        if m and 1000 * int(m[1]) != it.get("answer"): h.err(f'{q["id"]}: {m[0]} → {it.get("answer")}')
    m = re.search(r"μήνυμα ((?:\d+ ?)+) με", q.get("stem", ""))
    if m and "".join(chr(int(x)) for x in m[1].split()) != str(q.get("answer")): h.err(f'{q["id"]}: {m[1]} → {q.get("answer")}')
    m = re.search(r"Πόσα bits έχουν τα (\d+) bytes", q.get("stem", ""))
    if m and 8 * int(m[1]) != q.get("answer"): h.err(f'{q["id"]}: {q.get("answer")}')
    m = re.search(r"Πόσα bytes έχουν τα (\d+) bits", q.get("stem", ""))
    if m and int(m[1]) // 8 != q.get("answer"): h.err(f'{q["id"]}: {q.get("answer")}')
