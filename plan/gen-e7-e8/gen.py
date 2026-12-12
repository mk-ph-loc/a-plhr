#!/usr/bin/env python3
"""Γεννήτρια Πακέτου Ώρας για τις Ενότητες 7-8 (Α΄ Γυμνασίου): specs/hNN.yaml → έντυπα .md + τράπεζα + quiz + eclass + H5P + σελίδα Ηλεκτρονικού Βιβλίου.
Χρήση (από τη ρίζα): python3 plan/gen-e7-e8/gen.py h22 [h23 …]   ή  --all
Οι προδιαγραφές (specs) είναι ο μόνος χειρόγραφος χώρος των δραστηριοτήτων· τα .md και η τράπεζα παράγονται (ίδια δομή με την πιλοτική Ώρα 1)."""
import pathlib, re, sys, yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
SPECS = pathlib.Path(__file__).resolve().parent / "specs"
CFG = yaml.safe_load((ROOT / "course.yaml").read_text(encoding="utf-8"))
PFX = CFG["course"]["qid_prefix"]
GR = "ΑΒΓΔΕΖ"; AB = "αβγδεζηθ"
BEGIN, END = "# ── BEGIN e7-e8 (παράγεται από plan/gen-e7-e8/gen.py) ──", "# ── END e7-e8 ──"

def yd(o): return yaml.safe_dump(o, allow_unicode=True, sort_keys=False, width=220, default_flow_style=False)
def fm(d): return "---\n" + yd(d) + "---\n\n"
def w(s, lo=4, hi=14): return max(lo, min(hi, len(str(s)) + 2))
def ans(a, ww=None): return f"[{a}]{{.ans w={ww or w(a)}}}"

# ------------------------------------------------------------------ σχήματα δραστηριοτήτων
def stem_of(a):
    t = a["t"]
    if a.get("stem"): return a["stem"]
    if t == "tf": return a["title"]
    if t == "fill": return "Συμπλήρωσε τα κενά" + (f" με μία από τις λέξεις: {a['words'].replace(' · ', ', ')}." if a.get("words") else ".")
    if t == "mc": return "Σημείωσε τη σωστή απάντηση."
    if t == "match": return a["title"]
    return a["title"]

def render(a, kind):
    """Markdown σώμα δραστηριότητας (χωρίς επικεφαλίδα)."""
    t, out = a["t"], []
    intro = a.get("intro")
    if t == "tf":
        if intro is None and kind == "ft": intro = "Γράψε **Σ** για το σωστό και **Λ** για το λάθος."
        if intro: out += [intro, ""]
        out += ["| Πρόταση | Σ ή Λ |", "|:--------------------------------------------|:-----:|"]
        for k, (txt, ok) in enumerate(a["items"]): out.append(f"| {AB[k]}) {txt} | {ans('Σ' if ok else 'Λ', 4)} |")
    elif t in ("fill", "numeric"):
        if a.get("words"): out += [f"Διάλεξε λέξη: **{a['words']}**", ""]
        elif intro: out += [intro, ""]
        for k, (txt, an) in enumerate(a["items"]):
            out += [f"{AB[k]}) " + txt.replace("___", ans(an), 1), ""]
        out.pop()
    elif t == "mc":
        if intro: out += [intro, ""]
        for k, it in enumerate(a["items"]):
            out += [f"**{AB[k]})** {it['q']}", ""]
            for i, o in enumerate(it["o"]): out.append(f"| ☐ [{GR[i]}) {o}]{{.ok}}" if i == it["a"] else f"| ☐ {GR[i]}) {o}")
            out.append("")
        out.pop()
    elif t == "match":
        L = a["letters"]
        out += [(intro or "Γράψε το γράμμα δίπλα σε κάθε παράδειγμα:") + " " + ", ".join(f"{GR[i]}) {x}" for i, x in enumerate(L)) + ".", "",
                f"| {a.get('left', 'Παράδειγμα')} | Γράμμα |", "|:--------------------------------------------------|:-----:|"]
        for k, (lf, rt) in enumerate(a["pairs"]): out.append(f"| {AB[k]}) {lf} | {ans(GR[L.index(rt)], 3)} |")
    elif t == "practical":
        if intro: out += [intro, ""]
        out += ["| Βήμα | ✓ |", "|:--------------------------------------------------------|:---:|"]
        for k, s in enumerate(a["steps"], 1): out.append(f"| {k}. {s} | ☐ |")
    elif t == "short":
        if intro: out += [intro, ""]
        out += [a["stem"], "", f"::: {{.answer lines={a.get('lines', 3)}}}", a["rubric"], ":::"]
    else:
        raise SystemExit(f"άγνωστος τύπος {t}")
    return "\n".join(out)

def bank_entry(a, qid, source, sheet, pts=None, practice=None):
    t = a["t"]
    e = {"id": qid, "type": t, "difficulty": a.get("d", 1), "source": source, "sheet": sheet}
    if pts: e["points"] = pts
    if practice: e["practice"] = practice
    e["stem"] = stem_of(a)
    if t == "tf": e["items"] = [{"text": x, "answer": bool(y)} for x, y in a["items"]]
    elif t in ("fill", "numeric"): e["items"] = [{"text": x, "answer": y} for x, y in a["items"]]
    elif t == "mc": e["items"] = [{"text": it["q"], "options": it["o"], "answer": "ABCD"[it["a"]]} for it in a["items"]]
    elif t == "match": e["pairs"] = [[x, y] for x, y in a["pairs"]]; e["options"] = a["letters"]
    elif t == "practical": e["rubric"] = a.get("rubric", "✓ σε κάθε βήμα."); e["quiz"] = False
    elif t == "short": e["rubric"] = a["rubric"]; e["quiz"] = False
    if a.get("quiz") is False: e["quiz"] = False
    return e

def acts_md(acts, kind, h, qbase):
    """kind: ft | fs | fa → (md, bank entries)"""
    out, bank = [], []
    tag = f"{PFX}-E{h['unit']}-H{h['hour']:02d}-Q"
    for n, a in enumerate(acts, 1):
        qid = f"{tag}{qbase + n - 1:02d}"
        if kind == "ft": head = f"## Δραστηριότητα {n} · {a['title']} {{q={qid}}}"; sheet = f"h{h['hour']:02d}-ft Δ{n}"
        elif kind == "fs": head = f"## Άσκηση {n} · {a['title']} {{q={qid}}}"; sheet = f"h{h['hour']:02d}-fs Ασκ.{n}"
        else: head = f"## {n}. {a['title']} {{q={qid} pts={a.get('pts', 2)}}}"; sheet = f"h{h['hour']:02d}-fa {n}"
        body = render(a, kind)
        extra = "\n\n" + a["ff"] if a.get("ff") else ""
        out.append(head + "\n\n" + body + extra)
        practice = [f"{tag}{int(p):02d}" for p in a.get("p", [])] if kind == "fa" else None
        bank.append(bank_entry(a, qid, kind.upper(), sheet, a.get("pts", 2) if kind == "fa" else None, practice))
    return "\n\n".join(out), bank

# ------------------------------------------------------------------ έντυπα
def build(h):
    n = h["hour"]; tag = f"h{n:02d}"; d = ROOT / "content" / h["unit_slug"] / tag
    (d / "fig").mkdir(parents=True, exist_ok=True)
    base = {"unit": h["unit"], "hour": n}
    pages = {"book_pages": h["pages"]}
    files = {}
    # σχέδιο μαθήματος
    sm = fm({"code": f"{tag}-sm", "type": "sm", **base, "title": f"Ώρα {n}: {h['title']}", **pages, "duration": 45, "always_teacher": True, "compact": 10.5})
    sm += "## Στόχοι\n\nΟ/η μαθητής/τρια να:\n\n" + "\n".join(f"- {g}" for g in h["goals"]) + "\n\n"
    sm += "## Ροή\n\n| Χρόνος | Φάση | Τι γίνεται | Υλικό |\n|:----------|:------------|:----------------------------------------------|:----------|\n"
    sm += "\n".join("| " + " | ".join(r) + " |" for r in h["flow"]) + "\n\n"
    sm += "## Υλικά και προετοιμασία\n\n" + h["materials"].strip() + "\n\n## Διαφοροποίηση\n\n" + "\n".join(f"- {x}" for x in h["diff"]) + "\n\n::: teacher\n" + h["teacher"].strip() + "\n:::\n"
    files[f"{tag}-sm.md"] = sm
    key = "Χρωματικός κώδικας: [Θυμάμαι / θεωρία]{.key-thymamai} · [Λυμένο παράδειγμα]{.key-paradeigma} · [Ξέρεις ότι…]{.key-info} · [Για τους γρήγορους]{.key-forfast}\n\n"
    files[f"{tag}-th.md"] = fm({"code": f"{tag}-th", "type": "th", **base, "title": h["short"], **pages}) + key + h["th"].strip() + "\n"
    files[f"{tag}-syn.md"] = (fm({"code": f"{tag}-syn", "type": "syn", **base, "title": "Σύνοψη θεωρίας"}) +
        "<!-- Μπαίνει αυτόματα στην αρχή κάθε φύλλου μαθητή με «synopsi: true» (ΦΤ, ΦΣ). Όχι στο ΦΑ. -->\n\n" +
        f"### Σύνοψη θεωρίας (Βιβλίο σελ. {h['pages']})\n\n" + h["syn"].strip() + "\n")
    bank = []
    ftm, b1 = acts_md(h["ft"]["acts"], "ft", h, 1); bank += b1
    files[f"{tag}-ft.md"] = fm({"code": f"{tag}-ft", "type": "ft", **base, "title": h["short"], **pages, "synopsi": True, "duration": h["ft"].get("duration", 20)}) + "### Δραστηριότητες\n\n" + ftm + (f"\n\n::: teacher\n{h['ft']['teacher'].strip()}\n:::" if h["ft"].get("teacher") else "") + "\n"
    fsm, b2 = acts_md(h["fs"]["acts"], "fs", h, 11); bank += b2
    files[f"{tag}-fs.md"] = fm({"code": f"{tag}-fs", "type": "fs", **base, "title": f"{h['short']} (εξάσκηση στο σπίτι)", **pages, "synopsi": True}) + "### Ασκήσεις\n\n" + fsm + (f"\n\n::: teacher\n{h['fs']['teacher'].strip()}\n:::" if h["fs"].get("teacher") else "") + "\n"
    fam, b3 = acts_md(h["fa"]["acts"], "fa", h, 21); bank += b3
    tot = sum(a.get("pts", 2) for a in h["fa"]["acts"])
    assert tot == 10, f"{tag}: ΦΑ /{tot}"
    bs = "Βαθμολόγηση: " + " · ".join(f"{i} → {a['grade']}" for i, a in enumerate(h["fa"]["acts"], 1)) + "."
    pm = " · ".join(f"{i} ↔ ΦΤ Δ" + "-".join(str(p) for p in a["p"]) for i, a in enumerate(h["fa"]["acts"], 1))
    files[f"{tag}-fa.md"] = fm({"code": f"{tag}-fa", "type": "fa", **base, "title": h["short"], **pages, "duration": 7}) + fam + f"\n\n::: teacher\n{bs}\nΑντιστοίχιση με εξάσκηση στην τάξη (το ΦΑ γράφεται πριν από το ΦΣ, άρα μόνο τύποι του ΦΤ): {pm}.\n:::\n"
    files[f"{tag}-pres.md"] = fm({"code": f"{tag}-pres", "type": "pres", **base, "title": h["short"], **pages}) + h["pres"].strip() + "\n"
    # quiz: ΦΑ + 5 από ΦΣ (αυτόματα διορθώσιμες)
    auto = lambda e: e["type"] in ("tf", "mc", "fill", "match", "numeric") and e.get("quiz") is not False
    fs_ids = [e["id"] for e in b2 if auto(e)]
    extra = (fs_ids + [e["id"] for e in b1 if auto(e)])[:5]
    files[f"{tag}-quiz.yaml"] = (f"# Quiz Ώρας {n}: ερωτήσεις ΦΑ + 5 από την τράπεζα (ΦΣ/ΦΤ). Παράγεται με: python3 build/quiz.py\n" +
        yd({"code": f"{tag}-quiz", "title": f"Ώρα {n} · {h['short']}", "category": f"Α Γυμνασίου/Ενότητα {h['unit']}/Ώρα {n}",
            "use": "Εξάσκηση μετά το ΦΣ (eClass Ασκήσεις, Moodle Quiz). Όχι για βαθμό.", "shuffle": True,
            "items": {"fa": [e["id"] for e in b3 if auto(e)], "extra": extra}}))
    files[f"{tag}-eclass.yaml"] = yd(h["eclass"])
    if h.get("h5p"): files[f"{tag}-h5p.yaml"] = yd(h["h5p"])
    if h.get("writer"):
        files[f"{tag}-wr.yaml"] = yd({"files": [{"name": f"{tag}-m-wr-{x['name']}", "label": x["label"], "source": f"wr/{x['name']}.md", "formats": ["odt"]} for x in h["writer"]]})
        (d / "wr").mkdir(exist_ok=True)
        for x in h["writer"]: files[f"wr/{x['name']}.md"] = x["md"]
    if h.get("checks"): files[f"{tag}-checks.py"] = h["checks"]
    for name, text in files.items():
        (d / name).parent.mkdir(parents=True, exist_ok=True)
        (d / name).write_text(text, encoding="utf-8")
    pg = h.get("page")
    if pg:
        (ROOT / "ebook-src" / "pages").mkdir(parents=True, exist_ok=True); (ROOT / "ebook-src" / "data").mkdir(parents=True, exist_ok=True)
        pgy = {"file": pg["file"], "hour": tag}
        if pg.get("intro"): pgy["intro"] = pg["intro"]
        pgy["tabs"] = pg["tabs"]
        (ROOT / "ebook-src" / "pages" / (pg["file"].rsplit(".", 1)[0] + ".yaml")).write_text(yd(pgy), encoding="utf-8")
        for nm, obj in (pg.get("data") or {}).items():
            (ROOT / "ebook-src" / "data" / f"{nm}.yaml").write_text(yd(obj), encoding="utf-8")
    return bank

def write_bank(allbank):
    p = ROOT / "bank" / "questions.yaml"
    txt = p.read_text(encoding="utf-8")
    keep_ids = {e["id"] for e in allbank}
    if BEGIN in txt:
        pre, rest = txt.split(BEGIN, 1); mid, post = rest.split(END, 1)
        old = yaml.safe_load(mid) or []
    else: pre, post, old = txt.rstrip("\n") + "\n\n", "\n", []
    hours_new = {re.match(rf"{PFX}-E\d+-(H\w+)-", e["id"]).group(1) for e in allbank}
    old = [e for e in old if re.match(rf"{PFX}-E\d+-(H\w+)-", e["id"]).group(1) not in hours_new]
    merged = sorted(old + allbank, key=lambda e: e["id"])
    p.write_text(pre + BEGIN + "\n" + yd(merged) + END + post, encoding="utf-8")

def main(args):
    hs = sorted(SPECS.glob("h*.yaml")) if "--all" in args else [SPECS / f"{a}.yaml" for a in args if not a.startswith("--")]
    bank = []
    for f in hs:
        h = yaml.safe_load(f.read_text(encoding="utf-8"))
        if h.get("kind") == "he": continue
        bank += build(h); print("✓", f.stem)
    if bank: write_bank(bank)

if __name__ == "__main__": main(sys.argv[1:])
