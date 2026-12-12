"""Έλεγχος Ώρας Ε3 (Ενότητες 7-8): κάθε αριθμητική ή κρυπτογραφική απάντηση σε εγγραφή TEST/ANA υπολογίζεται ξανά με κώδικα.
Μοτίβα: Καίσαρας (24 ελληνικά κεφαλαία, μετάθεση εμπρός), υπόλοιπο και ΜΚΔ (Ευκλείδης), Γέμισε/Μετακίνησε σε μπιτόνια (έναρξη με άδεια μπιτόνια)."""
import re
from math import gcd
AL = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ"
def shift(s, k): return "".join(AL[(AL.index(c) + k) % 24] for c in s)

def check_bank(q, h):
    if "-HE3-" in q["id"] and q.get("type") == "mc":
        for it in q.get("items", []):
            m = re.search(r"πρώτο υπόλοιπο στον Ευκλείδη για x = (\d+) και y = (\d+)", it["text"])
            if m and it["options"]["ABCD".index(it["answer"])] != str(int(m.group(1)) % int(m.group(2))): h.err(f"{q['id']}: λάθος πρώτο υπόλοιπο")
        return
    if "-HE3-" not in q["id"] or q.get("type") != "fill": return
    for it in q.get("items", []):
        t, a = it["text"], str(it["answer"]); want = None
        m = re.search(r"κλειδί (\d+) \(Α→Δ\) η λέξη (\S+) γίνεται", t)
        if m: want = shift(m.group(2), int(m.group(1)))
        m = re.search(r"[Ηη] λέξη (\S+) αποκρυπτογραφείται με κλειδί (\d+) σε", t)
        if m: want = shift(m.group(1), -int(m.group(2)))
        m = re.search(r"υπόλοιπο της διαίρεσης (\d+) : (\d+) είναι", t)
        if m: want = str(int(m.group(1)) % int(m.group(2)))
        m = re.search(r"ΜΚΔ\((\d+), (\d+)\) = ___", t)
        if m: want = str(gcd(int(m.group(1)), int(m.group(2))))
        m = re.search(r"μπιτόνια (\d+) και (\d+) λίτρων.*Γέμισε\(\1\) και Μετακίνησε\(\1,\2\) το (\d+)λιτρο έχει", t)
        if m:
            c1, c2, which = int(m.group(1)), int(m.group(2)), int(m.group(3)); mv = min(c1, c2); want = str(c1 - mv if which == c1 else mv)
        m = re.search(r"Με τις ίδιες εντολές το (\d+)λιτρο έχει", t)
        if m:
            # βρίσκει τη χωρητικότητα από το προηγούμενο υποερώτημα
            first = q["items"][0]["text"]; mm = re.search(r"μπιτόνια (\d+) και (\d+) λίτρων", first)
            c1, c2 = int(mm.group(1)), int(mm.group(2)); mv = min(c1, c2); want = str(c1 - mv if int(m.group(1)) == c1 else mv)
        if want is not None and want != a: h.err(f"{q['id']}: «{t}» → έπρεπε {want}, στην τράπεζα {a}")
        if want is None and re.search(r"\d|κλειδί|ΜΚΔ", t) and any(k in t for k in ("κλειδί", "ΜΚΔ", "διαίρεσης", "μπιτόνια")):
            h.err(f"{q['id']}: αριθμητική/κρυπτογραφική απάντηση χωρίς έλεγχο: «{t}»")
