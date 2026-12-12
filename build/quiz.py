"""quiz.yaml + bank/questions.yaml → GIFT (Moodle, eClass) και JSON-σε-JS για διαδραστικό quiz.
Χρήση: python3 build/quiz.py [content/e1-<ενότητα>/h01/h01-quiz.yaml ...]   (χωρίς όρισμα: όλα)
Έξοδος: dist/quiz/<code>.gift.txt  (εισαγωγή: Moodle → Τράπεζα ερωτήσεων → Εισαγωγή → GIFT)
Κανόνες: κάθε υπο-ερώτηση (items) γίνεται ξεχωριστή ερώτηση με id + a, b, c…
"""
import sys, pathlib, yaml, re, json

from course import ROOT
LETTERS = "ABCD"

def load_bank():
    bank = yaml.safe_load((ROOT / "bank" / "questions.yaml").read_text(encoding="utf-8")) or []
    return {q["id"]: q for q in bank}

def esc(s):
    s = str(s)
    for ch in "\\~=#{}:":
        s = s.replace(ch, "\\" + ch)
    return s

def sup(s):                       # 2^3 → 2³ για οθόνη
    return re.sub(r"\^(\d+)", lambda m: m.group(1).translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")), str(s))

def atoms(q):
    """Σπάει μια εγγραφή σε αυτόνομες ερωτήσεις: (id, kind, text, data)."""
    t = q["type"]; items = q.get("items")
    if items:
        for i, it in enumerate(items):
            qid = f'{q["id"]}{chr(97 + i)}'
            if t == "tf":
                yield qid, "tf", f'{q["stem"]} {it["text"]}', it["answer"]
            elif t == "mc":
                yield qid, "mc", it["text"], (it["options"], it["answer"])
            elif t in ("fill",):
                yield qid, "fill", it["text"], it["answer"]
            elif t in ("numeric",):
                yield qid, "num", f'{q["stem"]} {it["text"]}', it["answer"]
    elif t == "match":
        yield q["id"], "match", q["stem"], q["pairs"]
    elif t in ("numeric", "steps") and isinstance(q.get("answer"), (int, float)):
        yield q["id"], "num", q["stem"], q["answer"]

def gift(qid, kind, text, data):
    name = f"::{qid}::"
    text = sup(text)
    if kind == "tf":
        return f"{name}{esc(text)} {{{'T' if data else 'F'}}}"
    if kind == "mc":
        opts, ans = data
        body = " ".join(("=" if LETTERS[i] == ans else "~") + esc(o) for i, o in enumerate(opts))
        return f"{name}{esc(text)} {{ {body} }}"
    if kind == "fill":
        a, b = text.split("___", 1)
        return f"{name}{esc(a)}{{={esc(data)}}}{esc(b)}"
    if kind == "num":
        return f"{name}{esc(text)} {{#{data}}}"
    if kind == "match":
        return f"{name}{esc(text)} {{ " + " ".join(f"={esc(a)} -> {esc(b)}" for a, b in data) + " }"
    raise ValueError(kind)

def build(path):
    path = pathlib.Path(path)
    qz = yaml.safe_load(path.read_text(encoding="utf-8"))
    bank = load_bank()
    ids = [i for group in qz["items"].values() for i in group]
    out = [f"// {qz['title']}  ({qz['code']})", f"// {qz.get('use', '')}", f"$CATEGORY: $course$/{qz['category']}", ""]
    js = []
    for i in ids:
        if i not in bank: raise SystemExit(f"Λείπει από την τράπεζα: {i}")
        q = bank[i]
        if q.get("quiz") is False: raise SystemExit(f"{i}: quiz: false, δεν μπαίνει σε αυτόματο quiz")
        for a in atoms(q):
            out.append(gift(*a)); out.append("")
            js.append({"id": a[0], "kind": a[1], "text": sup(a[2]), "data": a[3]})
    d = ROOT / "dist" / "quiz"; d.mkdir(parents=True, exist_ok=True)
    (d / f"{qz['code']}.gift.txt").write_text("\n".join(out), encoding="utf-8")
    (d / f"{qz['code']}.data.js").write_text(
        "window.bgQuiz = " + json.dumps({"title": qz["title"], "items": js}, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
    print(f"  dist/quiz/{qz['code']}.gift.txt  ({len(js)} ερωτήσεις)")

if __name__ == "__main__":
    for p in sys.argv[1:] or sorted(map(str, (ROOT / "content").glob("*/h*/*quiz.yaml"))):
        build(p)
