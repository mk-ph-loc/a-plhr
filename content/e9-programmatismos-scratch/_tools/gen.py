"""Γεννήτρια υλικού Ενότητας 9 (εργαλείο συγγραφής): περιγραφή ώρας (Python) → hNN-*.md + εγγραφές τράπεζας + eclass/quiz/h5p yaml.
Ο μόνος σκοπός είναι να μη γράφονται δύο φορές οι ίδιες ερωτήσεις (φύλλο + τράπεζα). Μετά τη δημιουργία, πηγή αλήθειας είναι τα .md και η τράπεζα.
Χρήση: python3 gen.py h32 [h33 …]   (από τον φάκελο _tools)"""
import importlib, json, pathlib, re, sys, yaml
HERE = pathlib.Path(__file__).resolve().parent
UNIT = HERE.parent
ROOT = UNIT.parent.parent
BANK = ROOT / "bank" / "questions.yaml"
GL = "αβγδεζηθ"; LET = "ΑΒΓΔΕΖΗΘ"
PREF, UN = "A", 9

class Q:
    def __init__(s, type, title, stem="", items=None, pairs=None, options=None, answer=None, rubric=None, fig=None, figw=12,
                 diff=1, note=None, fast=None, prac=None, steps=None, quiz=None, words=None, lines=2, left="Παράδειγμα", pts=2, intro=None):
        s.__dict__.update(locals()); s.__dict__.pop("s")
    # ---- md
    def body(s):
        o = []
        if s.intro: o += [s.intro, ""]
        if s.fig: o += ["::: figure", f"![{s.title}](fig/{s.fig}.png){{width={s.figw}cm}}", ":::", ""]
        t = s.type
        if t == "tf":
            o += ["| Πρόταση | Σ ή Λ |", "|:--------------------------------------------|:-----:|"]
            o += [f"| {GL[k]}) {x[0]} | [{'Σ' if x[1] else 'Λ'}]{{.ans w=4}} |" for k, x in enumerate(s.items)]
        elif t == "fill":
            if s.words: o += [f"Διάλεξε λέξη από τον πίνακα: **{' · '.join(s.words)}**", ""]
            for k, x in enumerate(s.items):
                o += [f"{GL[k]}) " + x[0].replace("___", f"[{x[1]}]{{.ans w={max(8, len(str(x[1])) + 3)}}}", 1), ""]
            o.pop()
        elif t == "mc":
            for k, x in enumerate(s.items):
                o += [f"**{GL[k]})** {x[0]}", ""]
                for i, op in enumerate(x[1]):
                    o.append(f"| ☐ [{LET[i]}) {op}]{{.ok}}" if "ABCD"[i] == x[2] else f"| ☐ {LET[i]}) {op}")
                o.append("")
            o.pop()
        elif t == "match":
            opts = s.options or list(dict.fromkeys(r for _, r in s.pairs))
            o += ["Γράψε το γράμμα: " + ", ".join(f"{LET[i]}) {p}" for i, p in enumerate(opts)) + ".", "",
                  f"| {s.left} | Γράμμα |", "|:--------------------------------------------------|:-----:|"]
            o += [f"| {GL[k]}) {l} | [{LET[opts.index(r)]}]{{.ans w=3}} |" for k, (l, r) in enumerate(s.pairs)]
        elif t == "numeric":
            o += ["| Ερώτηση | Απάντηση |", "|:--------------------------------------------------|:------:|"]
            o += [f"| {GL[k]}) {x[0]} | [{x[1]}]{{.ans w=5}} |" for k, x in enumerate(s.items)]
        elif t in ("short", "steps"):
            o += [f"::: {{.answer lines={s.lines}}}", (s.answer or s.rubric or "…"), ":::"]
        elif t == "practical":
            o += ["| Βήμα | ✓ |", "|:--------------------------------------------------------|:---:|"]
            o += [f"| {k + 1}. {x} | ☐ |" for k, x in enumerate(s.steps)]
        return o
    def bank(s, id, source, sheet, pts=None, prac=None):
        d = {"id": id, "type": s.type, "difficulty": s.diff, "source": source, "sheet": sheet}
        if pts: d["points"] = pts
        if prac: d["practice"] = prac
        d["stem"] = s.stem or s.title
        if s.fig: d["fig"] = s.fig
        if s.type == "tf": d["items"] = [{"text": x[0], "answer": bool(x[1])} for x in s.items]
        elif s.type == "fill": d["items"] = [{"text": x[0], "answer": x[1]} for x in s.items]
        elif s.type == "mc": d["items"] = [{"text": x[0], "options": x[1], "answer": x[2]} for x in s.items]
        elif s.type == "match":
            d["pairs"] = [[l, r] for l, r in s.pairs]; d["options"] = s.options or list(dict.fromkeys(r for _, r in s.pairs))
        elif s.type == "numeric": d["items"] = [{"text": x[0], "answer": x[1]} for x in s.items]
        elif s.type in ("short", "steps", "practical"):
            d["rubric"] = s.rubric or s.answer or "Δεκτή κάθε λογική απάντηση."
            if s.type != "steps" or not isinstance(s.answer, (int, float)): d["quiz"] = False
        if s.quiz is False: d["quiz"] = False
        return d
    def auto(s):
        return s.type in ("tf", "mc", "fill", "match", "numeric") and s.quiz is not False

def hq(n): return f"{PREF}-E{UN}-H{n:02d}-Q"

def fm(code, type_, n, title, pages, extra=""):
    return f"---\ncode: h{n:02d}-{code}\ntype: {type_}\nunit: {UN}\nhour: {n}\ntitle: {json.dumps(title, ensure_ascii=False)}\nbook_pages: \"{pages}\"\n{extra}---\n\n"

def sheet(H, kind, qs):
    n = H["n"]; out = []
    if kind == "ft": head, fr = "### Δραστηριότητες", "duration: 20\nsynopsi: true\n"
    elif kind == "fs": head, fr = "### Ασκήσεις", "synopsi: true\n"
    else: head, fr = "", "duration: 7\n"
    ttl = H["title"] + (" (εξάσκηση στο σπίτι)" if kind == "fs" else "")
    if kind == "fa": ttl = H["title"]
    txt = fm(kind, kind, n, ttl, H["pages"], fr)
    if kind == "fa": txt = txt.replace("duration: 7\n", "duration: 7\nscore: 10\n")
    if head: txt += head + "\n\n"
    base = {"ft": 1, "fs": 11, "fa": 21}[kind]
    notes = []
    for k, q in enumerate(qs, 1):
        qid = f"{hq(n)}{base + k - 1:02d}"
        if kind == "ft": h = f"## Δραστηριότητα {k} · {q.title} {{q={qid}}}"
        elif kind == "fs": h = f"## Άσκηση {k} · {q.title} {{q={qid}}}"
        else: h = f"## {k}. {q.title} {{q={qid} pts={q.pts}}}"
        txt += h + "\n\n" + "\n".join(q.body()) + "\n\n"
        if q.fast: txt += f"::: forfast\n{q.fast}\n:::\n\n"
        if q.note: notes.append(f"{'Δ' if kind == 'ft' else 'Ασκ. ' if kind == 'fs' else ''}{k}: {q.note}")
    if kind == "fa":
        mp = " · ".join(f"{k} ↔ ΦΤ Δ" + "/".join(str(p) for p in q.prac) for k, q in enumerate(qs, 1))
        notes.append("Βαθμολόγηση: 2 μονάδες ανά ερώτηση, ίσα μέρη ανά υποερώτημα (0,5 ανά πρόταση αν είναι 4, 1 αν είναι 2).")
        notes.append(f"Αντιστοίχιση με εξάσκηση στην τάξη (το ΦΑ γράφεται πριν από το ΦΣ, άρα μόνο τύποι του ΦΤ): {mp}.")
    if H.get(f"{kind}_teacher"): notes.append(H[f"{kind}_teacher"])
    if notes: txt += "::: teacher\n" + "\n".join(notes) + "\n:::\n"
    return txt.rstrip() + "\n"

def sm(H):
    n = H["n"]
    t = fm("sm", "sm", n, f"Ώρα {n}: {H['title']}", H["pages"], "duration: 45\nalways_teacher: true\ncompact: 10.5\n")
    t += "## Στόχοι\n\nΟ/η μαθητής/τρια να:\n\n" + "\n".join(f"- {g}" for g in H["goals"]) + "\n\n"
    if H.get("sm_note"): t += H["sm_note"] + "\n\n"
    t += "## Ροή\n\n| Χρόνος | Φάση | Τι γίνεται | Υλικό |\n|:----------|:------------|:----------------------------------------------|:----------|\n"
    for r in H["flow"]: t += "| " + " | ".join(r) + " |\n"
    t += f"\n## Υλικά και προετοιμασία\n\n{H['materials']}\n\n## Διαφοροποίηση\n\n" + "\n".join(f"- {d}" for d in H["diff"]) + "\n\n"
    t += f"::: teacher\n{H['teacher']}\n:::\n"
    return t

def write(path, text):
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True); pathlib.Path(path).write_text(text, encoding="utf-8")

def update_bank(tag, entries):
    txt = BANK.read_text(encoding="utf-8")
    a, b = f"# >>> {tag} (gen)\n", f"# <<< {tag} (gen)\n"
    class ND(yaml.SafeDumper):
        ignore_aliases = lambda self, d: True
    body = a + yaml.dump(entries, Dumper=ND, allow_unicode=True, sort_keys=False, width=100) + b
    if a in txt:
        txt = re.sub(re.escape(a) + r".*?" + re.escape(b), lambda m: body, txt, flags=re.S)
    else:
        txt = txt.rstrip("\n") + "\n\n" + body
    BANK.write_text(txt, encoding="utf-8")

def h5p_slides(H):
    n = H["n"]; S = []
    S.append({"kind": "cover", "title": H["title"], "body": f"**Σήμερα θα μάθω:**\n\n" + "\n".join(f"- {g}" for g in H["eclass"]["goals"]) + f"\n\nΒιβλίο σελ. {H['pages']} · Πάτησε «Επόμενη» ➜"})
    for t, b in H["h5p_theory"]: S.append({"kind": "theory", "title": t, "body": b})
    if H.get("h5p_know"): S.append({"kind": "know", "title": H["h5p_know"][0], "body": H["h5p_know"][1]})
    S.append({"kind": "example", "title": H["h5p_example"][0], "body": H["h5p_example"][1]})
    cnt = 0
    for q in H["ft"]:
        if not q.auto() or cnt >= 4: continue
        cnt += 1
        if q.type == "tf":
            for x in q.items[:2]:
                S.append({"kind": "l1", "title": "Σωστό ή Λάθος;", "ex": {"type": "tf", "q": x[0], "correct": bool(x[1]), "ok": "Σωστά!", "no": "Ξαναδές τη θεωρία της ώρας."}})
        elif q.type == "mc":
            sets = [{"q": x[0], "a": [x[1]["ABCD".index(x[2])]] + [o for i, o in enumerate(x[1]) if "ABCD"[i] != x[2]]} for x in q.items[:3]]
            S.append({"kind": "l1", "title": "Γρήγορες ερωτήσεις ⚡", "ex": {"type": "single", "sets": sets}})
        elif q.type == "fill":
            S.append({"kind": "l2", "title": q.title, "ex": {"type": "blanks", "intro": q.stem or q.title, "case": False,
                       "lines": [x[0].replace("___", f"[[{x[1]}]]") for x in q.items]}})
        elif q.type == "match":
            S.append({"kind": "l2", "title": q.title, "body_h": 9, "size": 1.1, "body": q.stem or q.title,
                      "ex": {"type": "match", "avail_em": 10.5, "pairs": [[l, r] for l, r in q.pairs]}})
        elif q.type == "numeric":
            S.append({"kind": "l3", "title": q.title, "ex": {"type": "blanks", "intro": q.stem or q.title, "case": False,
                       "lines": [f"{x[0]} → [[{x[1]}]]" for x in q.items]}})
    S.append({"kind": "lab", "title": "Τώρα στον υπολογιστή", "body": H["lab_md"]})
    return S

def run(tag):
    mod = importlib.import_module(f"hours.{tag}"); H = mod.H; n = H["n"]; d = UNIT / f"h{n:02d}"
    d.mkdir(exist_ok=True); (d / "fig").mkdir(exist_ok=True)
    if hasattr(mod, "build"): mod.build(d)
    for k, nm in (("th", "th"), ("syn", "syn"), ("pres", "pres")):
        pass
    write(d / f"h{n:02d}-th.md", fm("th", "th", n, H["title"], H["pages"]) + H["th"].strip() + "\n")
    write(d / f"h{n:02d}-syn.md", fm("syn", "syn", n, "Σύνοψη θεωρίας", H["pages"]).replace(f'book_pages: "{H["pages"]}"\n', "") + "<!-- Μπαίνει αυτόματα στην αρχή κάθε φύλλου μαθητή με «synopsi: true» (ΦΤ, ΦΣ). Όχι στο ΦΑ. -->\n\n" + H["syn"].strip() + "\n")
    write(d / f"h{n:02d}-pres.md", fm("pres", "pres", n, H["title"], H["pages"]) + H["pres"].strip() + "\n")
    write(d / f"h{n:02d}-sm.md", sm(H))
    entries = []
    for kind, src, key in (("ft", "FT", "ft"), ("fs", "FS", "fs"), ("fa", "FA", "fa")):
        qs = H[key]; write(d / f"h{n:02d}-{kind}.md", sheet(H, kind, qs))
        base = {"ft": 1, "fs": 11, "fa": 21}[kind]
        for k, q in enumerate(qs, 1):
            qid = f"{hq(n)}{base + k - 1:02d}"
            sh = {"ft": f"h{n:02d}-ft Δ{k}", "fs": f"h{n:02d}-fs Ασκ.{k}", "fa": f"h{n:02d}-fa {k}"}[kind]
            prac = [f"{hq(n)}{p:02d}" for p in q.prac] if kind == "fa" else None
            entries.append(q.bank(qid, src, sh, q.pts if kind == "fa" else None, prac))
    update_bank(f"h{n:02d}", entries)
    # quiz: FA αυτόματα (χωρίς εικόνα) + 5 από ΦΣ
    ok = lambda q: q.auto() and not q.fig
    fa = [f"{hq(n)}{21 + k:02d}" for k, q in enumerate(H["fa"]) if ok(q)]
    ex = [f"{hq(n)}{11 + k:02d}" for k, q in enumerate(H["fs"]) if ok(q)][:5]
    write(d / f"h{n:02d}-quiz.yaml", f"# Quiz Ώρας {n}: ερωτήσεις ΦΑ (όσες διορθώνονται αυτόματα) + όσες του ΦΣ διορθώνονται αυτόματα (χωρίς εικόνα).\n# Παράγεται με: python3 build/quiz.py content/e9-programmatismos-scratch/h{n:02d}/h{n:02d}-quiz.yaml\n"
          + yaml.safe_dump({"code": f"h{n:02d}-quiz", "title": f"Ώρα {n} · {H['title']}", "category": f"Α Γυμνασίου/Ενότητα 9/Ώρα {n}",
                            "use": "Εξάσκηση μετά το ΦΣ (eClass Ασκήσεις, Moodle Quiz). Όχι για βαθμό.", "shuffle": True,
                            "items": {"fa": fa, "extra": ex}}, allow_unicode=True, sort_keys=False))
    E = H["eclass"]
    write(d / f"h{n:02d}-eclass.yaml", yaml.safe_dump({"title": H["title"], "tags": E["tags"], "goals": E["goals"], "schema": E["schema"], "lab": E["lab"], "gif": E["gif"]},
                                                     allow_unicode=True, sort_keys=False, width=200))
    h5 = {"name": f"h{n:02d}-scratch", "title": f"Ώρα {n} · {H['title']}", "lang": "el", "author": "Μανώλης", "slides": h5p_slides(H)}
    write(d / f"h{n:02d}-h5p.yaml", f"# H5P εξάσκησης Ώρας {n} (Course Presentation)· ασκήσεις από ΦΤ (όχι ΦΑ/τεστ). Σύνταξη: references/h5p-kanones.md\n" + yaml.safe_dump(h5, allow_unicode=True, sort_keys=False, width=200))
    print(f"✓ h{n:02d}: {len(entries)} ερωτήσεις")

if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    for t in sys.argv[1:]: run(t)
