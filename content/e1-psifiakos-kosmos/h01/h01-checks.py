"""Έλεγχοι ΜΟΝΟ για την Ώρα 1 (φορτώνεται από build/check.py).
Οι δυαδικές αναπαραστάσεις χαρακτήρων (ASCII, 8 ψηφία) στα φύλλα και στην τράπεζα υπολογίζονται με κώδικα.
"""
import re

def bits8(word):
    return "".join(format(ord(c), "08b") for c in word)

def check_md(md, fname, h):
    # «τη λέξη **Hi** έτσι: **0100…**» και «το γράμμα B ως 01000010»
    for w, b in re.findall(r"λέξη \*\*([A-Za-z]+)\*\* έτσι: \*\*([01]+)\*\*", md):
        if bits8(w) != b: h.err(f"{fname}: {w} → {b}, σωστό {bits8(w)}")
    for w, b in re.findall(r"γράμμα ([A-Z]) (?:ως|γράφεται) ([01]{8})", md):
        if bits8(w) != b: h.err(f"{fname}: {w} → {b}, σωστό {bits8(w)}")

def check_bank(q, h):
    if f"-{h.tag.upper()}-" not in q["id"]: return
    m = re.search(r"λέξη ([A-Za-z]+) ως ([01]+)", q.get("stem", ""))
    if m:
        if bits8(m[1]) != m[2]: h.err(f'{q["id"]}: {m[1]} → {m[2]}')
        if q.get("answer") != len(m[2]): h.err(f'{q["id"]}: πλήθος ψηφίων {q.get("answer")}, σωστό {len(m[2])}')
