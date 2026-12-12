#!/usr/bin/env python3
"""Γεννήτρια πακέτου ώρας από ΜΙΑ δηλωτική προδιαγραφή (specs/hNN.py → S).
Γράφει: content/<ενότητα>/hNN/{th,syn,ft,fs,fa,sm,pres,quiz,eclass,h5p}, εγγραφές τράπεζας, ebook-src/{pages,data}.
Η ίδια πηγή γράφει τα έντυπα και την τράπεζα: οι εκφωνήσεις/απαντήσεις δεν γράφονται δύο φορές. Δεν είναι μέρος του αποθετηρίου."""
import importlib.util, pathlib, re, sys, yaml

REPO = pathlib.Path(__file__).resolve().parents[2]
yaml.SafeDumper.ignore_aliases = lambda self, data: True
GR = "ΑΒΓΔΕΖΗΘ"; AB = "αβγδεζηθ"

def load(n):
    spec = importlib.util.spec_from_file_location(f"spec{n}", str(pathlib.Path(__file__).resolve().parent / "specs" / f"h{n:02d}.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m.S

def q(s): return str(s)
def wans(a):
    a = str(a); return max(6, len(a) + 2) if len(a) > 8 else 12

# ---------------------------------------------------------------- δραστηριότητες → md + τράπεζα
def default_intro(a):
    t = a["type"]
    return {"tf": "Γράψε **Σ** για το σωστό και **Λ** για το λάθος.",
            "mc": "Σημείωσε ✓ στη σωστή απάντηση.",
            "fill": "Συμπλήρωσε τα κενά.",
            "match": "Γράψε το γράμμα δίπλα σε κάθε παράδειγμα."}.get(t, "")

def activity_md(a, head, qid, pts=None):
    t = a["type"]; out = []
    h = (f"## {head} {a['title']}" if head.endswith(".") else f"## {head} · {a['title']}") + f" {{q={qid}" + (f" pts={pts}" if pts else "") + "}"
    out += [h, ""]
    intro = a.get("intro", default_intro(a))
    if t == "match" and "intro" not in a:
        intro = "Γράψε το γράμμα δίπλα σε κάθε παράδειγμα: " + ", ".join(f"{GR[i]}) {o}" for i, o in enumerate(a["options"])) + "."
    if a.get("words"): intro = (intro + " " if intro else "") + "Διάλεξε λέξη: **" + " · ".join(a["words"]) + "**"
    if intro: out += [intro, ""]
    if t == "tf":
        out += ["| Πρόταση | Σ ή Λ |", "|:--------------------------------------------|:-----:|"]
        for k, (txt, ans) in enumerate(a["items"]):
            out.append(f"| {AB[k]}) {txt} | [{'Σ' if ans else 'Λ'}]{{.ans w=4}} |")
        out.append("")
    elif t == "fill":
        for k, (txt, ans) in enumerate(a["items"]):
            out += [f"{AB[k]}) " + txt.replace("___", f"[{ans}]{{.ans w={wans(ans)}}}", 1), ""]
    elif t == "mc":
        for k, (txt, opts, ans) in enumerate(a["items"]):
            out += [f"**{AB[k]})** {txt}", ""]
            for i, o in enumerate(opts):
                out.append(f"| ☐ [{GR[i]}) {o}]{{.ok}}" if i == ans else f"| ☐ {GR[i]}) {o}")
            out.append("")
    elif t == "match":
        out += [f"| {a.get('left', 'Παράδειγμα')} | Γράμμα |", "|:--------------------------------------------------|:-----:|"]
        for k, (l, r) in enumerate(a["pairs"]):
            out.append(f"| {AB[k]}) {l} | [{GR[a['options'].index(r)]}]{{.ans w=3}} |")
        out.append("")
    elif t == "short":
        out += [a["stem"], "", f"::: {{.answer lines={a.get('lines', 2)}}}", a["answer"], ":::", ""]
    elif t == "practical":
        out += [a["md"].strip(), ""]
    return out

def bank_entry(a, qid, source, sheet, diff, practice=None, points=None):
    t = a["type"]; e = {"id": qid, "type": t, "difficulty": a.get("diff", diff), "source": source, "sheet": sheet}
    if points: e["points"] = points
    if practice: e["practice"] = practice
    e["stem"] = a.get("stem", a["title"])
    if t == "tf": e["items"] = [{"text": x, "answer": bool(v)} for x, v in a["items"]]
    elif t == "fill": e["items"] = [{"text": x, "answer": v} for x, v in a["items"]]
    elif t == "mc": e["items"] = [{"text": x, "options": o, "answer": "ABCD"[i]} for x, o, i in a["items"]]
    elif t == "match":
        e["pairs"] = [[l, r] for l, r in a["pairs"]]; e["options"] = a["options"]
    elif t == "short":
        e["rubric"] = a.get("rubric", "Δεκτή κάθε λογική απάντηση."); e["quiz"] = False
    elif t == "practical":
        e["rubric"] = a["rubric"]; e["quiz"] = False
    return e

# ---------------------------------------------------------------- έγγραφα
def fm(d):
    return "---\n" + "\n".join(f"{k}: {v}" for k, v in d.items()) + "\n---\n\n"

def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True); path.write_text(text, encoding="utf-8")

def spread_mc(n, S):
    """Η σωστή απάντηση των mc δεν είναι πάντα η πρώτη: κυκλική θέση ανά ερώτηση (σταθερή, αναπαραγώγιμη)."""
    cyc = [1, 3, 0, 2, 2, 0, 3, 1]; k = n  # διαφορετική αρχή ανά ώρα
    for key in ("ft", "fs", "fa"):
        for a in S.get(key, []):
            if a["type"] != "mc": continue
            new = []
            for x, o, i in a["items"]:
                pos = cyc[k % len(cyc)]; k += 1
                good = o[i]; rest = [t for j, t in enumerate(o) if j != i]
                rest.insert(pos, good); new.append((x, rest, pos))
            a["items"] = new

def build(n, S):
    spread_mc(n, S)
    tag = f"h{n:02d}"; u = S["unit"]; d = REPO / "content" / S["udir"] / tag
    H = f"{n:02d}"; base = {"unit": u, "hour": n, "title": S["title"], "book_pages": f'"{S["pages"]}"'}
    qid = lambda k: f"A-E{u}-H{H}-Q{k:02d}"
    bank = []
    # --- θεωρία
    write(d / f"{tag}-th.md", fm({"code": f"{tag}-th", "type": "th", **base}) + S["th"].strip() + "\n")
    # --- σύνοψη
    sy = S["syn"]
    body = [f"<!-- Μπαίνει αυτόματα στην αρχή κάθε φύλλου μαθητή με «synopsi: true» (ΦΤ, ΦΣ). Όχι στο ΦΑ. -->", "",
            f"### Σύνοψη θεωρίας (Βιβλίο σελ. {S['pages'].replace('-', '–')})", "", "::: thymamai"]
    body += [f"- {x}" for x in sy["thymamai"]] + [":::", ""]
    if sy.get("fig"):
        body += ["::: figure", f"![{sy['fig'][1]}](fig/{sy['fig'][0]}.png){{width=11cm}}", "", f"*Σχήμα 1. {sy['fig'][1]}.*", ":::", ""]
    body += ["::: paradeigma", sy["paradeigma"].strip(), ":::"]
    write(d / f"{tag}-syn.md", fm({"code": f"{tag}-syn", "type": "syn", "unit": u, "hour": n, "title": "Σύνοψη θεωρίας"}) + "\n".join(body) + "\n")
    # --- ΦΤ
    ft = ["### Δραστηριότητες", ""]
    for i, a in enumerate(S["ft"], 1):
        ft += activity_md(a, f"Δραστηριότητα {i}", qid(i)); bank.append(bank_entry(a, qid(i), "FT", f"{tag}-ft Δ{i}", 1))
    if S.get("ft_forfast"): ft += ["::: forfast", S["ft_forfast"].strip(), ":::", ""]
    if S.get("ft_teacher"): ft += ["::: teacher", S["ft_teacher"].strip(), ":::"]
    write(d / f"{tag}-ft.md", fm({"code": f"{tag}-ft", "type": "ft", **base, "synopsi": "true", "duration": 20}) + "\n".join(ft) + "\n")
    # --- ΦΣ
    fs = ["### Ασκήσεις", ""]
    if S.get("fs_info"): fs += ["::: info", S["fs_info"].strip(), ":::", ""]
    for j, a in enumerate(S["fs"], 1):
        ft_ = 10 + j
        fs += activity_md(a, f"Άσκηση {j}", qid(ft_)); bank.append(bank_entry(a, qid(ft_), "FS", f"{tag}-fs Ασκ.{j}", 1))
    if S.get("fs_forfast"): fs += ["::: forfast", S["fs_forfast"].strip(), ":::", ""]
    if S.get("fs_teacher"): fs += ["::: teacher", S["fs_teacher"].strip(), ":::"]
    write(d / f"{tag}-fs.md", fm({"code": f"{tag}-fs", "type": "fs", **{**base, "title": S["title"] + " (εξάσκηση στο σπίτι)"}, "synopsi": "true"}) + "\n".join(fs) + "\n")
    # --- ΦΑ
    fa = []; mapnote = []; faids = []
    for k, a in enumerate(S["fa"], 1):
        pr = [qid(x) for x in a["practice"]]; ptsv = a.get("pts", 2)
        for x in a["practice"]:
            if S["ft"][x - 1]["type"] != a["type"]: sys.exit(f"{tag} ΦΑ {k}: τύπος ≠ ΦΤ {x}")
        fa += activity_md(a, f"{k}.", qid(20 + k), ptsv)
        # επικεφαλίδα ΦΑ: «## 1. Τίτλος»
        bank.append(bank_entry(a, qid(20 + k), "FA", f"{tag}-fa {k}", 1, practice=pr, points=ptsv)); faids.append(qid(20 + k))
        mapnote.append(f"{k} ↔ ΦΤ Δ" + ",".join(str(x) for x in a["practice"]))
    tot = sum(a.get("pts", 2) for a in S["fa"])
    if tot != 10: sys.exit(f"{tag}: ΦΑ άθροισμα {tot} ≠ 10")
    fa += ["::: teacher", S.get("fa_teacher", "Βαθμολόγηση: 2 μ. ανά ερώτηση, μοιρασμένα ισόποσα στα υποερωτήματα.").strip() +
           "\nΑντιστοίχιση με εξάσκηση στην τάξη (το ΦΑ γράφεται πριν από το ΦΣ, άρα μόνο τύποι του ΦΤ): " + " · ".join(mapnote) + ".", ":::"]
    write(d / f"{tag}-fa.md", fm({"code": f"{tag}-fa", "type": "fa", **base, "duration": 7}) + "\n".join(fa) + "\n")
    if S.get("figs"): S["figs"](d / "fig")
    # --- τράπεζα
    put_bank(u, n, bank)
    # --- σχέδιο μαθήματος
    sm = S["sm"]
    rows = [("0–5΄", "Αφόρμηση", sm["afor"], "pres"), ("5–15΄", "Θεωρία", sm["theory"], "th, pres"), ("15–35΄", "ΦΤ", sm["ft"], "ft"),
            ("35–42΄", "ΦΑ", "5 ερωτήσεις, ατομικά, στο χαρτί.", "fa"), ("42–45΄", "Κλείσιμο", sm["close"], "fs")]
    t = ["## Στόχοι", "", "Ο/η μαθητής/-τρια να:", ""] + [f"- {g}·" if i < len(sm["goals"]) - 1 else f"- {g}." for i, g in enumerate(sm["goals"])]
    t += ["", "## Ροή", "", "| Χρόνος | Φάση | Τι γίνεται | Υλικό |", "|:----------|:------------|:----------------------------------------------|:----------|"]
    t += [f"| {a} | {b} | {c} | {e} |" for a, b, c, e in rows]
    t += ["", "## Υλικά και προετοιμασία", "", sm["materials"], "", "## Διαφοροποίηση", ""]
    t += [f"- **Δυσκολεύονται:** {sm['diff'][0]}", f"- **Γρήγοροι:** {sm['diff'][1]}", "", "::: teacher", sm["teacher"].strip(), ":::"]
    write(d / f"{tag}-sm.md", fm({"code": f"{tag}-sm", "type": "sm", "unit": u, "hour": n, "title": f'"Ώρα {n}: {S["hour_title"]}"', "book_pages": f'"{S["pages"]}"',
                                  "duration": 45, "always_teacher": "true", "compact": 10.5}) + "\n".join(t) + "\n")
    # --- παρουσίαση
    write(d / f"{tag}-pres.md", fm({"code": f"{tag}-pres", "type": "pres", **base}) + S["pres"].strip() + "\n")
    # --- quiz
    extra = [qid(10 + j) for j, a in enumerate(S["fs"], 1) if a["type"] in ("tf", "mc", "fill", "match")][:5]
    qz = {"code": f"{tag}-quiz", "title": f"Ώρα {n} · {S['title']}", "category": f"Α Γυμνασίου/Ενότητα {u}/Ώρα {n}",
          "use": "Εξάσκηση μετά το ΦΣ (eClass Ασκήσεις, Moodle Quiz). Όχι για βαθμό.", "shuffle": True,
          "items": {"fa": [x for x, a in zip(faids, S["fa"]) if a["type"] in ("tf", "mc", "fill", "match")], "extra": extra}}
    write(d / f"{tag}-quiz.yaml", f"# Quiz Ώρας {n}: ερωτήσεις ΦΑ (όσες διορθώνονται αυτόματα) + 5 από την τράπεζα (ΦΣ).\n" + yaml.safe_dump(qz, allow_unicode=True, sort_keys=False, width=200))
    # --- eclass
    e = S["eclass"]; ey = {"title": S["title"], "tags": e["tags"], "goals": e["goals"], "schema": e["schema"], "lab": e["lab"], "gif": e["gif"]}
    if e.get("pages"): ey["pages"] = e["pages"]
    write(d / f"{tag}-eclass.yaml", yaml.safe_dump(ey, allow_unicode=True, sort_keys=False, width=200))
    # --- H5P
    write(d / f"{tag}-h5p.yaml", h5p_yaml(n, S))
    # --- ebook
    ebook(n, S, tag)
    print(f"✓ {tag}: {len(bank)} εγγραφές τράπεζας")

def put_bank(u, n, entries):
    p = REPO / "bank" / "questions.yaml"; txt = p.read_text(encoding="utf-8")
    marker = f"# ── Ενότητα {u} · Ώρα {n} "
    block = marker + "─" * 40 + "\n" + yaml.safe_dump(entries, allow_unicode=True, sort_keys=False, width=1000)
    parts = re.split(r"(?m)^(?=# ── )", txt)
    out, done = [], False
    for part in parts:
        if part.startswith(marker): out.append(block); done = True
        else: out.append(part)
    if not done: out.append(("" if txt.endswith("\n") else "\n") + block)
    p.write_text("".join(out), encoding="utf-8")

# ---------------------------------------------------------------- H5P από την ίδια προδιαγραφή
def h5p_yaml(n, S):
    H = S["h5p"]; tag = f"h{n:02d}"
    sl = [{"kind": "cover", "title": S["title"], "body": H["cover"].strip() + "\n\n**Σήμερα θα μάθω:**\n\n" + "\n".join(f"- {g}" for g in S["eclass"]["goals"]) + f"\n\nΒιβλίο σελ. {S['pages'].replace('-', '–')} · Πάτησε «Επόμενη» ➜"}]
    for t_, b in H["theory"]: sl.append({"kind": "theory", "title": t_, "body": b.strip() + "\n"})
    if H.get("know"): sl.append({"kind": "know", "title": H["know"][0], "body": H["know"][1].strip() + "\n"})
    sl.append({"kind": "example", "title": "Λυμένο παράδειγμα", "body": S["syn"]["paradeigma"].strip() + "\n"})
    sl.append({"kind": "cards", "title": "Κάρτες επανάληψης", "ex": {"type": "cards", "intro": "Γύρισε την κάρτα και δες αν το ήξερες", "cards": [list(c) for c in H["cards"]]}})
    # ασκήσεις από ΦΤ/ΦΣ (ποτέ ΦΑ)
    acts = [(a, "FT") for a in S["ft"]] + [(a, "FS") for a in S["fs"]]
    l1, l2, l3 = [], [], []
    for a, _ in acts:
        t = a["type"]
        if t == "tf":
            for txt, ans in a["items"][:2]:
                l1.append({"kind": "l1", "title": "Σωστό ή Λάθος;", "ex": {"type": "tf", "q": txt, "correct": bool(ans), "ok": "Σωστά! " + (a.get("why", "") if ans else ""), "no": "Ξαναδές τη θεωρία και δοκίμασε ξανά."}})
        elif t == "mc":
            sets = [{"q": x, "a": [o[i]] + [z for j, z in enumerate(o) if j != i]} for x, o, i in a["items"]]
            l1.append({"kind": "l1", "title": "Γρήγορες ερωτήσεις ⚡", "ex": {"type": "single", "sets": sets}})
        elif t == "match" and len(a["pairs"]) >= 3:
            l2.append({"kind": "l2", "title": "Αντιστοίχιση", "body_h": 9, "size": 1.1, "body": a.get("stem", a["title"]) + "\n",
                       "ex": {"type": "match", "avail_em": 10.5, "pairs": [list(p) for p in a["pairs"][:5]]}})
        elif t == "fill":
            l3.append({"kind": "l3", "title": "Συμπλήρωσε ✍️", "ex": {"type": "blanks", "intro": a.get("intro", "Συμπλήρωσε τα κενά.") if not a.get("words") else "Συμπλήρωσε με μία από τις λέξεις: " + ", ".join(a["words"]) + ".", "case": False,
                       "lines": [x.replace("___", f"[[{v}]]", 1) for x, v in a["items"]]}})
    # ασφαλής περιορισμός: ≤3 tf, ≤2 single, ≤2 match, ≤2 blanks
    tfs = [s for s in l1 if s["ex"]["type"] == "tf"][:3]; sing = [s for s in l1 if s["ex"]["type"] == "single"][:2]
    sl += tfs + sing + l2[:2] + l3[:2]
    if H.get("drag"): sl.append({"kind": "l2", "title": "Σύρε τις λέξεις", "ex": {"type": "drag", "intro": "Σύρε τις σωστές λέξεις στα κενά.", "lines": H["drag"][0], "distractors": H["drag"][1]}})
    if H.get("mark"): sl.append({"kind": "l2", "title": "Βρες τα λάθη 🔍", "ex": {"type": "mark", "intro": H["mark"][0], "lines": H["mark"][1]}})
    sl.append({"kind": "lab", "title": "Τώρα στον υπολογιστή", "body": H["lab"].strip() + "\n"})
    doc = {"name": H["name"], "title": f"Ώρα {n} · {S['title']}", "lang": "el", "author": "Μανώλης", "slides": sl}
    head = (f"# H5P (Course Presentation) της Ώρας {n}: εξάσκηση (ποτέ ΦΑ/τεστ), από τα ΦΤ/ΦΣ και τη θεωρία της ώρας.\n"
            f"# Σύνταξη: references/h5p-kanones.md · Δημιουργία: python3 build/h5p.py content/…/{tag}/{tag}-h5p.yaml\n")
    return head + yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=200)

# ---------------------------------------------------------------- Ηλεκτρονικό Βιβλίο
def ebook(n, S, tag):
    E = S["ebook"]; src = REPO / "ebook-src"
    for name, obj in E["data"].items():
        write(src / "data" / f"{name}.yaml", yaml.safe_dump(obj, allow_unicode=True, sort_keys=False, width=200))
    tabs = ["syn", "steps"] + E["tabs"] + ["quiz", "lab"]
    pg = {"file": f"{tag}-{E['slug']}.html", "hour": tag, "intro": E["intro"], "tabs": tabs}
    write(src / "pages" / f"{tag}-{E['slug']}.yaml", yaml.safe_dump(pg, allow_unicode=True, sort_keys=False, width=200))

if __name__ == "__main__":
    for a in sys.argv[1:]: build(int(a), load(int(a)))
