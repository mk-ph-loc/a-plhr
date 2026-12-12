"""Έλεγχοι ΜΟΝΟ για την Ώρα επανάληψης he2: κώδικας του Καίσαρα στο ελληνικό αλφάβητο των 24 γραμμάτων (υπολογίζεται με κώδικα)."""
import re
AB = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ"

def enc(w, k):
    return "".join(AB[(AB.index(c) + k) % 24] if c in AB else c for c in w)

def check_md(md, fname, h):
    # «ΚΑΛΗΜΕΡΑ → ΜΓΝΙΞΗΤΓ (κλειδί 2)»
    for a, b, k in re.findall(r"([Α-Ω]+) → ([Α-Ω]+) \(κλειδί (\d+)\)", md):
        if enc(a, int(k)) != b: h.err(f"{fname}: {a} με κλειδί {k} → {b}, σωστό {enc(a, int(k))}")

def check_bank(q, h):
    if f"-{h.tag.upper()}-" not in q["id"]: return
    for it in q.get("items", []) or []:
        m = re.search(r"Με κλειδί (\d+), η λέξη ([Α-Ω]+) γίνεται", it.get("text", ""))
        if m and it.get("options"):
            good = it["options"]["ABCD".index(it["answer"])]
            if good != enc(m[2], int(m[1])): h.err(f'{q["id"]}: {m[2]} κλειδί {m[1]} → {good}, σωστό {enc(m[2], int(m[1]))}')
            if len(set(it["options"])) != len(it["options"]): h.err(f'{q["id"]}: διπλές επιλογές')
