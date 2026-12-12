"""Τεστ ώρας ασφαλείας από την τράπεζα: heN-test-a.md / heN-test-b.md, ώστε τα έντυπα να ταυτίζονται με τις εγγραφές TEST.

Χρήση: python3 build/gen_test.py content/<ενότητα>/he1 [--intro "…"] [--force]

- Ομάδα Α = εγγραφές {qid_prefix}-E*-HE1-Q31…Q40, Ομάδα Β = Q41…Q50 (ζεύγος = +10), `source: TEST`, `quiz: false`.
- Σειρά: ενότητα, μετά αριθμός ερώτησης. Front matter από course.yaml → hours (unit, pages, title)· duration 20, score 20.
- Τύποι: fill, tf, mc, match (επιλογές: πεδίο `options` της εγγραφής, αλλιώς τα δεξιά μέλη με τη σειρά τους), short,
  numeric, steps/practical (εκφώνηση + χώρος απάντησης· στις λύσεις answer/rubric).
- Πίνακας βαθμολόγησης και αντιστοίχιση με εξάσκηση (practice) σε πλαίσιο teacher (μόνο στις λύσεις καθηγητή).
- Δεν αντικαθιστά υπάρχον αρχείο χωρίς --force (τα τεστ διορθώνονται στην τράπεζα και ξαναπαράγονται).
Μετά: python3 build/check.py content/<ενότητα>/he1 (ισοδυναμία Α/Β, άθροισμα pts = score, διαρροές).
"""
import argparse, pathlib, re, sys
import yaml
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from course import ROOT, CFG, PREFIX, hour_code, hour_key   # ROOT = φάκελος του μαθήματος (σχετικό με αυτό το αρχείο)

GR = "ΑΒΓΔΕΖΗΘ"
LONG_PTS = 5
DEFAULT_INTRO = "Διάρκεια 20΄. Γράφω καθαρά. Στις ερωτήσεις με βήματα γράφω όλες τις πράξεις."

def fmt(n):
    return f"{n:,}".replace(",", ".") if isinstance(n, int) and not isinstance(n, bool) else str(n)

def width(a): return max(3, min(8, len(fmt(a)) + 2))

def hdr(n, q):
    """Επικεφαλίδα ερώτησης = εκφώνηση· αν η εγγραφή έχει `title`, η επικεφαλίδα είναι ο σύντομος τίτλος και η εκφώνηση ακολουθεί σε παράγραφο."""
    if q.get("title"):
        return f"## {n}. {q['title']} {{q={q['id']} pts={q['points']}}}\n\n{q['stem']}"
    return f"## {n}. {q['stem'].rstrip('.').replace('*', chr(92) + '*')} {{q={q['id']} pts={q['points']}}}"

def r_fill(n, q):
    out = [hdr(n, q), ""]
    for it in q["items"]:
        out.append("- " + it["text"].replace("___", f"[{fmt(it['answer'])}]{{.ans w={width(it['answer'])}}}", 1))
    return out

def r_tf(n, q):
    out = [hdr(n, q), "", "| Πρόταση | Σ ή Λ |", "|:--------------------------------------------|:-----:|"]
    for k, it in enumerate(q["items"]):
        out.append(f"| {'αβγδεζηθ'[k]}) {it['text']} | [{'Σ' if it['answer'] else 'Λ'}]{{.ans w=4}} |")
    return out

def r_match(n, q):
    opts = q.get("options") or list(dict.fromkeys(r for _, r in q["pairs"]))
    lab = {o: GR[i] for i, o in enumerate(opts)}
    out = [hdr(n, q), "", "Γράφω το γράμμα: " + ", ".join(f"{GR[i]}) {o}" for i, o in enumerate(opts)) + ".", "",
           f"| {q.get('left_label', 'Περιγραφή')} | Γράμμα |", "|:--------------------------------------------|:-----:|"]
    for left, right in q["pairs"]:
        out.append(f"| {left} | [{lab[right]}]{{.ans w=3}} |")
    return out

def r_mc(n, q):
    out = [hdr(n, q), ""]
    for k, it in enumerate(q["items"]):
        out += [f"**{'αβγδεζ'[k]})** {it['text']}", ""]
        for i, o in enumerate(it["options"]):
            out.append(f"| ☐ [{GR[i]}) {o}]{{.ok}}" if "ABCD"[i] == it["answer"] else f"| ☐ {GR[i]}) {o}")
        out.append("")
    return out[:-1]

def r_open(n, q, lines=3):
    dflt = {"steps": "Υπολογίζω με βήματα", "practical": "Εργάζομαι στον υπολογιστή"}.get(q["type"], "Απαντώ")
    out = [f"## {n}. {q.get('title', dflt)} {{q={q['id']} pts={q['points']}}}", "", q["stem"], ""]
    ans = q.get("answer"); rub = q.get("rubric", "")
    body = (f"**{fmt(ans)}.** " if ans not in (None, "") else "") + rub
    out += [f"::: {{.answer lines={q.get('lines', lines)}}}", body.strip() or "…", ":::"]
    return out

def r_numeric(n, q):
    """numeric με items: μία γραμμή ανά υποερώτημα με πεδίο απάντησης· χωρίς items: εκφώνηση + χώρος απάντησης."""
    if not q.get("items"): return r_open(n, q, 2)
    out = [hdr(n, q), ""]
    for it in q["items"]:
        out.append(f"- {it['text']} → [{fmt(it['answer'])}]{{.ans w={width(it['answer'])}}}")
    return out

RENDER = {"fill": r_fill, "tf": r_tf, "mc": r_mc, "match": r_match,
          "short": lambda n, q: r_open(n, q, 2), "numeric": r_numeric,
          "steps": lambda n, q: r_open(n, q, 4), "practical": lambda n, q: r_open(n, q, 4)}

def doc(tag, variant, qs, args):
    long = bool(getattr(args, "long", False))
    if long: qs = [dict(q, points=LONG_PTS) for q in qs]
    key = hour_key(tag); hr = CFG["hours"].get(key, {})
    unit = hr.get("unit", 1)
    units = unit if isinstance(unit, list) else [unit]
    grp = "Α" if variant == "a" else "Β"
    kind = "Διαγώνισμα" if long else "Τεστ"
    label = f"{kind} {'Ενοτήτων' if len(units) > 1 else 'Ενότητας'} {'-'.join(map(str, units))} · Ομάδα {grp}"
    score = sum(float(q["points"]) for q in qs)
    want = 100 if long else 20
    if abs(score - want) > 1e-9: print(f"  ! {tag}-test-{variant}: άθροισμα βαθμών {score:g} ≠ {want}")
    parts = []
    for n, q in enumerate(qs, 1):
        if q["type"] not in RENDER: raise SystemExit(f"{q['id']}: άγνωστος τύπος {q['type']}")
        parts.append("\n".join(RENDER[q["type"]](n, q)))
    prac = " · ".join(f"{n} ↔ " + "/".join(re.sub(rf"^{PREFIX}-E\d+-", "", p) for p in q.get("practice", []))
                      for n, q in enumerate(qs, 1))
    head = "| Ερώτηση | " + " | ".join(str(n) for n in range(1, len(qs) + 1)) + f" | Σύνολο /{score:g} |"
    grading = "\n".join(["::: teacher", f"**Βαθμολόγηση (σύνολο {score:g} μ.)**", "",
                         "| Ερώτηση | Βαθμοί | Κριτήριο |", "|:------:|:------:|:----------------------------------------------|"] +
                        [f"| {n} | {q['points']} | {q.get('rubric') or 'Ίσα μέρη ανά υποερώτημα.'} |" for n, q in enumerate(qs, 1)] +
                        ["", f"Εξάσκηση (ΦΤ/ΦΣ): {prac}", "", head,
                         "|:--------|" + ":---:|" * len(qs) + ":-----:|", "| Βαθμοί |" + "  |" * len(qs) + "  |", ":::"])
    vname = variant + "45" if long else variant
    fm = {"code": f"{tag}-test{'45' if long else ''}-{variant}", "type": "test", "variant": vname, "unit": unit, "hour": key,
          "label": label, "title": hr.get("title", ""), "book_pages": str(hr.get("pages", "")), "duration": 45 if long else 20,
          "score": int(score) if score == int(score) else score, "compact": 11,
          "intro": args.intro}
    return "---\n" + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False, width=200) + "---\n\n" + "\n\n".join(parts) + "\n\n" + grading + "\n"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--intro", default=DEFAULT_INTRO)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--long", action="store_true", help="Διαγώνισμα 45΄ /100: Ομάδα Α = Q31–Q40 + Q71–Q80, Ομάδα Β = Q41–Q50 + Q81–Q90, 5 μ. η ερώτηση")
    a = ap.parse_args()
    folder = pathlib.Path(a.folder).resolve(); tag = folder.name
    if not re.fullmatch(r"he\d+", tag): raise SystemExit("μόνο για ώρες ασφαλείας (he1, he2…)")
    bank = yaml.safe_load((ROOT / "bank" / "questions.yaml").read_text(encoding="utf-8")) or []
    code = hour_code(tag)
    tests = [q for q in bank if f"-{code}-" in q["id"] and q.get("source") == "TEST"]
    order = lambda q: (int(re.search(r"-E(\d+)-", q["id"]).group(1)), q["id"])
    A = sorted((q for q in tests if 31 <= int(q["id"][-2:]) <= 40), key=order)
    B = sorted((q for q in tests if 41 <= int(q["id"][-2:]) <= 50), key=order)
    if not A: raise SystemExit(f"καμία εγγραφή TEST Q31–Q40 για {code} στην τράπεζα")
    if [q["id"][:-2] + str(int(q["id"][-2:]) + 10) for q in A] != [q["id"] for q in B]:
        raise SystemExit("οι ομάδες Α/Β δεν είναι ζεύγη (Q3x ↔ Q4x, ίδια ενότητα)")
    if a.long:
        A2 = [q for q in tests if 71 <= int(q["id"][-2:]) <= 80]; B2 = [q for q in tests if 81 <= int(q["id"][-2:]) <= 90]
        if len(A2) != 10 or len(B2) != 10: raise SystemExit("--long: χρειάζονται Q71–Q80 και Q81–Q90 (TEST)")
        hk = lambda q: (int(re.search(r"H(\d+)$", (q.get("practice") or ["H99"])[0].rsplit("-", 1)[0]).group(1)), q["id"])
        A, B = sorted(A + A2, key=hk), sorted(B + B2, key=hk)
        a.intro = a.intro if a.intro != DEFAULT_INTRO else "Διάρκεια 45΄. Γράφω καθαρά. Στις ερωτήσεις με βήματα γράφω όλες τις πράξεις. Κάθε ερώτηση: 5 μονάδες."
    for v, qs in (("a", A), ("b", B)):
        p = folder / (f"{tag}-test45-{v}.md" if a.long else f"{tag}-test-{v}.md")
        if p.exists() and not a.force: print(f"  (υπάρχει {p.name}· --force για αντικατάσταση)"); continue
        p.write_text(doc(tag, v, qs, a), encoding="utf-8"); print(f"  {p.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
