"""Έλεγχος Ώρας Ε5 (Ενότητες 1-10): κάθε αριθμητική απάντηση σε εγγραφή TEST/ANA με ταυτότητα HE5 υπολογίζεται ξανά με κώδικα.
Μοτίβα: δυαδικός → δεκαδικός, γωνία στροφής κανονικού πολυγώνου (360/n), θέση μετά από κάθε πλευρά τετραγώνου, κλειδί Καίσαρα (24 γράμματα)."""
import re
AL = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ"
def shift(s, k): return "".join(AL[(AL.index(c) + k) % 24] for c in s)

def check_bank(q, h):
    if "-HE5-" not in q["id"]: return
    t = q.get("type")
    if t == "numeric":
        stem = q["stem"]
        m0 = re.search(r"ξεκινά από το \((−?\d+), (−?\d+)\).* (\d+) βήματα", stem)
        for k, it in enumerate(q.get("items", [])):
            txt, a = it["text"], it["answer"]; want = None
            m = re.search(r"δυαδικός (\d+) είναι ο δεκαδικός", txt)
            if m: want = int(m.group(1), 2)
            m = re.search(r"^(\d+) πλευρές$", txt)
            if m: want = 360 // int(m.group(1)); 
            if m and 360 % int(m.group(1)): h.err(f"{q['id']}: το 360 δεν διαιρείται με {m.group(1)}")
            if m0:
                x0, y0, s = int(m0.group(1).replace("−", "-")), int(m0.group(2).replace("−", "-")), int(m0.group(3))
                pos = [(x0 + s, y0), (x0 + s, y0 - s), (x0, y0 - s), (x0, y0)]
                want = pos[k][0] if "x =" in txt else pos[k][1]
            if want is None: h.err(f"{q['id']}: αριθμητική απάντηση χωρίς έλεγχο: «{txt}»")
            elif want != a: h.err(f"{q['id']}: «{txt}» → έπρεπε {want}, στην τράπεζα {a}")
    if t == "mc":
        for it in q.get("items", []):
            m = re.search(r"Με κλειδί (\d+), η λέξη (\S+) γίνεται", it["text"])
            if m and it["options"]["ABCD".index(it["answer"])] != shift(m.group(2), int(m.group(1))): h.err(f"{q['id']}: λάθος κρυπτογράφηση Καίσαρα")
