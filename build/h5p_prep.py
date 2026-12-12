"""Προετοιμασία H5P (Course Presentation, ένα ανά ώρα) πριν από το δείγμα .h5p του eclass.sch.gr.
Χρήση (από τη ρίζα):
  python3 build/h5p_prep.py            → (α) γράφει όσα content/<ενότητα>/hNN/hNN-h5p.yaml λείπουν (δεν αλλάζει όσα υπάρχουν)
                                          (β) dist/h5p-prep/hNN-h5p.model.yaml (ουδέτερο μοντέλο: εξώφυλλο, θεωρία, ασκήσεις, Θυμάμαι)
                                          (γ) dist/h5p-prep/proepiskopisi.html (+ img/) για έλεγχο από τον εκπαιδευτικό (ΜΕ απαντήσεις)
                                          (δ) έλεγχος: κάθε pick υπάρχει, είναι source FT, quiz ≠ false, αυτόματα διορθώσιμη
  python3 build/h5p_prep.py --check    → μόνο ο έλεγχος (δ)
ΣΗΜΕΙΩΣΗ: ώρες με ΠΛΗΡΕΣ hNN-h5p.yaml (κλειδί `slides:`) παραλείπονται· το .h5p βγαίνει από το build/h5p.py (references/h5p-kanones.md).
Το hNN-h5p.yaml έχει μόνο επιλογές (plan/e3-schedio.md § 7): code, pick, slides_from_pres, extra_text.
pick αυτόματα: 3–5 ερωτήσεις FT, μία ανά τύπο με σειρά tf → fill → match → mc → numeric· h07, h11–h18 από τα σχέδια e3/e4/e5 § 7.
Θεωρία: διαφάνειες του hNN-pres.md χωρίς {.title}, {.question}, {.activity}, χωρίς notes και χωρίς «Σήμερα θα μάθω» (→ εξώφυλλο), ≤ 5·
το {.recap} γίνεται σύνοψη στο τέλος (αλλιώς το ::: thymamai του hNN-syn.md).
Αντιστοίχιση τύπων (e3 § 8): tf → H5P.TrueFalse (ή H5P.SingleChoiceSet για ≥ 4 προτάσεις) · mc → H5P.MultiChoice ·
fill/numeric → H5P.Blanks · match → H5P.DragText. Το .h5p το φτιάχνει αργότερα το build/h5p.py μόνο από το μοντέλο.
"""
import html, pathlib, re, shutil, sys, yaml

from course import ROOT, CFG, hour_key
from quiz import atoms
import vivlio

OUT = ROOT / "dist" / "h5p-prep"                       # μοντέλα/προεπισκόπηση (τα .h5p βγαίνουν από το build/h5p.py στο dist/h5p/)
AUTO = ("tf", "fill", "match", "mc", "numeric")          # προτεραιότητα αυτόματης επιλογής
PLAN = {"h07": [1, 4, 5], "h11": [1, 2, 5], "h12": [1, 2, 5], "h13": [1, 3, 4], "h14": [1, 2, 3],
        "h15": [1, 2, 5], "h16": [1, 2, 4], "h17": [1, 2, 4], "h18": [1, 2, 3]}
PLAN_SRC = {"h07": "e3", "h11": "e4", "h12": "e4", "h13": "e4", "h14": "e4", "h15": "e5", "h16": "e5", "h17": "e5", "h18": "e5"}
MAX_THEORY = 5
H5P = {"tf": "H5P.TrueFalse", "tfset": "H5P.SingleChoiceSet", "mc": "H5P.MultiChoice", "fill": "H5P.Blanks",
       "numeric": "H5P.Blanks", "match": "H5P.DragText"}
errors = []
NEWFMT = set()                                       # ώρες με πλήρες hNN-h5p.yaml (σύνταξη references/h5p-kanones.md)


def kind(q):
    """Τύπος για H5P ή None αν δεν διορθώνεται αυτόματα."""
    t = q["type"]
    if t == "steps": t = "numeric" if isinstance(q.get("answer"), (int, float)) else None
    if t not in AUTO or q.get("quiz") is False or not list(atoms(q)): return None
    return t


def hours():
    """Ώρες με αριθμό (όχι he*) που έχουν πακέτο: {tag: φάκελος}."""
    return {t: d for t, d in vivlio.hour_dirs().items() if re.fullmatch(r"h\d\d", t)}


def ft_of(bank, tag):
    code = f"-H{tag[1:]}-Q"
    return [q for q in bank if code in q["id"] and q.get("source") == "FT"]


def auto_pick(ft):
    cand = [q for q in ft if kind(q)]
    out = []
    for t in AUTO:                                        # μία ανά τύπο
        q = next((x for x in cand if kind(x) == t and x not in out), None)
        if q: out.append(q)
    for t in AUTO:                                        # συμπλήρωση ως τις 3
        for q in cand:
            if len(out) >= 3: break
            if q not in out and kind(q) == t: out.append(q)
    return [q["id"] for q in sorted(out, key=lambda q: q["id"])][:5]


def write_yaml(tag, d, bank):
    y = d / f"{tag}-h5p.yaml"
    if y.exists(): return False
    ft, src = ft_of(bank, tag), "αυτόματη επιλογή (build/h5p_prep.py)"
    pick = []
    if tag in PLAN:
        byn = {int(q["id"][-2:]): q for q in ft if re.search(r"Q\d\d$", q["id"])}
        pick = [byn[n]["id"] for n in PLAN[tag] if n in byn and kind(byn[n])]
        src = f"σχέδιο {PLAN_SRC[tag]} § 7"
        if len(pick) < 3:
            pick += [i for i in auto_pick(ft) if i not in pick][:3 - len(pick)]
            src += " + αυτόματη συμπλήρωση"
    if not pick: pick = auto_pick(ft)
    if not pick:
        errors.append(f"{tag}: καμία αυτόματα διορθώσιμη ερώτηση FT για H5P"); return False
    label = vivlio.hour_label(tag)
    y.write_text(
        f"# H5P (Course Presentation) της Ώρας {label}: μόνο επιλογές· περιεχόμενο από {tag}-pres.md, {tag}-syn.md και την τράπεζα.\n"
        f"# pick: μόνο source FT, quiz ≠ false, αυτόματα διορθώσιμες (tf, mc, fill, match, numeric) · {src}.\n"
        f"# Έλεγχος και μοντέλο: python3 build/h5p_prep.py\n"
        f"code: {tag}-h5p\n"
        f"pick: [{', '.join(pick)}]\n"
        f"slides_from_pres: true\n"
        f"extra_text: []\n", encoding="utf-8")
    return True


def check_yaml(tag, d, bank_by):
    y = d / f"{tag}-h5p.yaml"
    if not y.exists(): return None
    cfg = yaml.safe_load(y.read_text(encoding="utf-8")) or {}
    if "slides" in cfg: NEWFMT.add(tag); return None        # πλήρες hNN-h5p.yaml (build/h5p.py)· εδώ μόνο τα παλιά «pick»
    if cfg.get("code") != f"{tag}-h5p": errors.append(f"{y.name}: code ≠ {tag}-h5p")
    pick = cfg.get("pick") or []
    if not 1 <= len(pick) <= 5: errors.append(f"{y.name}: pick με {len(pick)} ερωτήσεις (3–5)")
    for i in pick:
        q = bank_by.get(i)
        if not q: errors.append(f"{y.name}: {i} δεν υπάρχει στην τράπεζα"); continue
        if q.get("source") != "FT": errors.append(f"{y.name}: {i} είναι {q.get('source')} (στο H5P ΜΟΝΟ FT)")
        if f"-H{tag[1:]}-" not in i: errors.append(f"{y.name}: {i} άλλης ώρας")
        if not kind(q): errors.append(f"{y.name}: {i} ({q['type']}) δεν διορθώνεται αυτόματα ή έχει quiz: false")
    return cfg


# ---------------------------------------------------------------- μοντέλο
def blocks_of(slide, tag, d, used_img):
    out = []
    for b in slide["blocks"]:
        if b[0] in ("ul", "ol"): out.append({b[0]: b[1]})
        elif b[0] == "p": out.append({"p": " ".join(b[1])})
        elif b[0] == "img":
            p = pathlib.Path(b[2])
            if p.suffix == ".svg" and p.with_suffix(".png").exists(): p = p.with_suffix(".png")
            rel = p.relative_to(d).as_posix() if p.is_relative_to(d) else p.name
            used_img.add((tag, p)); out.append({"img": rel, "alt": b[1]})
        elif b[0] == "table": out.append({"table": b[1]})
        elif b[0] == "code": out.append({"code": b[1]})
    return out


def exercise(q):
    t, ex = kind(q), {"id": q["id"], "type": q["type"], "stem": q["stem"]}
    if q.get("fig"): ex["fig"] = q["fig"]
    if t == "tf":
        its = q["items"]
        if len(its) >= 4:
            ex["h5p"] = H5P["tfset"]
            ex["questions"] = [{"question": it["text"], "answers": ["Σωστό", "Λάθος"] if it["answer"] else ["Λάθος", "Σωστό"]} for it in its]
            ex["note"] = "SingleChoiceSet: η ΠΡΩΤΗ απάντηση είναι η σωστή (το H5P ανακατεύει)"
        else:
            ex["h5p"] = H5P["tf"]
            ex["questions"] = [{"question": it["text"], "correct": bool(it["answer"])} for it in its]
    elif t == "mc":
        ex["h5p"] = H5P["mc"]
        ex["questions"] = [{"question": it["text"], "answers": [{"text": o, "correct": "ABCD"[i] == it["answer"]} for i, o in enumerate(it["options"])],
                            "randomAnswers": False} for it in q["items"]]
    elif t in ("fill", "numeric"):
        ex["h5p"] = H5P[t]
        lines = []
        if q.get("items"):
            for it in q["items"]:
                a = blank(it["answer"])
                txt = it["text"] if "___" in it["text"] else f'{it["text"]} ___'
                lines.append(txt.replace("___", f"*{a}*", 1))
                if "/" in str(it["answer"]): ex["warning"] = "απάντηση με «/» (στο Blanks σημαίνει εναλλακτική): έλεγξε στο δείγμα"
        else:
            lines.append(f'{q["stem"]} *{blank(q["answer"])}*')
        ex["text"] = lines
        ex["caseSensitive"] = False
    elif t == "match":
        ex["h5p"] = H5P["match"]
        ex["textField"] = [f"{a} → *{b}*" for a, b in q["pairs"]]
        rights = [b for _, b in q["pairs"]]
        dis = [o for o in q.get("options") or [] if o not in rights]
        if dis: ex["distractors"] = dis
    return ex


def blank(v):
    if isinstance(v, float) and v.is_integer(): v = int(v)
    return str(v).replace(".", ",") if isinstance(v, float) else str(v)


def model(tag, d, cfg, bank_by, used_img):
    import slides
    pres = d / f"{tag}-pres.md"
    meta = yaml.safe_load((d / f"{tag}-eclass.yaml").read_text(encoding="utf-8")) if (d / f"{tag}-eclass.yaml").exists() else {}
    title = meta.get("title") or CFG["hours"].get(hour_key(tag), {}).get("title", tag)
    m = {"code": f"{tag}-h5p", "hour": tag, "label": vivlio.hour_label(tag), "title": title,
         "book_pages": vivlio.hour_pages(tag, d), "h5p": "H5P.CoursePresentation",
         "source": f"{tag}-h5p.yaml + {tag}-pres.md + {tag}-syn.md + bank (μόνο FT)", "slides": []}
    subtitle, theory = "", []
    if cfg.get("slides_from_pres", True) and pres.exists():
        fm, body = slides.split_fm(pres.read_text(encoding="utf-8"))
        sl, errs = slides.parse(body, pres)
        for e in errs: errors.append(f"{pres.name}: {e}")
        for s in sl:
            if s["kind"] == "title":
                subtitle = " ".join(" ".join(b[1]) for b in s["blocks"] if b[0] == "p")
            elif s["kind"] in ("", "recap", "example") and not s["title"].lower().startswith("σήμερα θα μάθω"):
                theory.append(s)
    if len(theory) > MAX_THEORY:                            # κρατά Θυμάμαι/παράδειγμα και τις πρώτες διαφάνειες θεωρίας
        keep = [s for s in theory if s["kind"]]
        plain = [s for s in theory if not s["kind"]][:max(MAX_THEORY - len(keep), 1)]
        theory = [s for s in theory if s in keep or s in plain][:MAX_THEORY]
    m["slides"].append({"kind": "cover", "title": f"{m['label']}. {title}", "subtitle": subtitle,
                        "goals": meta.get("goals") or [], "book_pages": m["book_pages"]})
    recap = [s for s in theory if s["kind"] == "recap"]
    for s in theory:
        if s["kind"] == "recap": continue                    # Θυμάμαι → σύνοψη στο τέλος (μετά τις ασκήσεις)
        m["slides"].append({"kind": {"": "theory"}.get(s["kind"], s["kind"]), "title": s["title"], "blocks": blocks_of(s, tag, d, used_img)})
    for t in cfg.get("extra_text") or []:
        m["slides"].append({"kind": "theory", "title": t.get("title", ""), "blocks": [{"p": t.get("text", "")}]} if isinstance(t, dict) else {"kind": "theory", "title": "", "blocks": [{"p": str(t)}]})
    for i in cfg.get("pick") or []:
        if i in bank_by and kind(bank_by[i]): m["slides"].append({"kind": "exercise", **exercise(bank_by[i])})
    if recap:
        for s in recap: m["slides"].append({"kind": "summary", "title": s["title"], "blocks": blocks_of(s, tag, d, used_img)})
    else:
        th = vivlio.fenced((d / f"{tag}-syn.md").read_text(encoding="utf-8"), "thymamai")
        if th: m["slides"].append({"kind": "summary", "title": "Θυμάμαι", "blocks": [{"ul": [l[2:] for l in th.splitlines() if l.startswith("- ")]}]})
    return m


# ---------------------------------------------------------------- προεπισκόπηση
def inl(s):
    s = html.escape(str(s))
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*([^*]+)\*(?!\w)", r"<i>\1</i>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\^([^^]+)\^", r"<sup>\1</sup>", s)
    return s


def ans_html(s):
    """«… *απάντηση* …» → απάντηση με κόκκινο."""
    parts = re.split(r"\*([^*]+)\*", html.escape(str(s)))
    return "".join(f'<span class="ans">{p}</span>' if i % 2 else p for i, p in enumerate(parts))


def preview(models):
    css = ("body{font-family:Calibri,Arial,sans-serif;max-width:980px;margin:1rem auto;padding:0 1rem;color:#1f2937}"
           "h1{color:#1e3a8a}h2{color:#1e3a8a;border-bottom:3px solid #93c5fd;margin-top:2.5rem}"
           ".sl{border:2px solid #cbd5e1;border-radius:8px;padding:.5rem 1rem;margin:.6rem 0;background:#fff}"
           ".sl h3{margin:.2rem 0 .4rem;font-size:1.05rem}.k{font-size:.8rem;color:#475569;text-transform:uppercase;letter-spacing:.04em}"
           ".cover{background:#eff6ff;border-color:#3b82f6}.recap,.summary{background:#eff6ff;border-width:4px;border-color:#2563eb}"
           ".example{background:#ecfdf5;border-color:#059669}.exercise{background:#fff7ed;border-color:#ea580c;border-style:dashed}"
           ".ans{color:#b91c1c;font-weight:700}.warn{color:#b45309}img{max-width:100%;max-height:280px}"
           "table{border-collapse:collapse}td,th{border:1px solid #94a3b8;padding:.2rem .5rem}.toc a{margin-right:.6rem}")
    out = ['<!DOCTYPE html><html lang="el"><head><meta http-equiv="Content-Type" content="text/html; charset=utf-8">',
           f"<title>Προεπισκόπηση H5P · {html.escape(CFG['course']['title'])}</title><style>{css}</style></head><body>",
           f"<h1>Προεπισκόπηση H5P (Course Presentation) · {html.escape(CFG['course']['title'])}</h1>",
           "<p><b>Για τον εκπαιδευτικό</b>: περιέχει τις απαντήσεις (κόκκινο). Δεν ανεβαίνει στο eClass. "
           "Ασκήσεις μόνο από ερωτήσεις ΦΤ (source: FT). Το .h5p θα παραχθεί από τα dist/h5p-prep/hNN-h5p.model.yaml μετά το δείγμα του eclass.sch.gr.</p>",
           '<p class="toc">' + " ".join(f'<a href="#{m["hour"]}">{m["label"]}</a>' for m in models) + "</p>"]
    for m in models:
        n_ex = sum(1 for s in m["slides"] if s["kind"] == "exercise")
        n_th = sum(1 for s in m["slides"] if s["kind"] in ("theory", "recap", "example"))
        out.append(f'<h2 id="{m["hour"]}">{m["label"]}. {inl(m["title"])} <small>(Βιβλίο σελ. {inl(m["book_pages"])} · {n_th} θεωρία, {n_ex} ασκήσεις)</small></h2>')
        for s in m["slides"]:
            k = s["kind"]
            out.append(f'<div class="sl {k}"><div class="k">{ {"cover": "Εξώφυλλο", "theory": "Θεωρία", "recap": "Θυμάμαι (pres)", "example": "Παράδειγμα", "exercise": s.get("h5p", ""), "summary": "Σύνοψη"}.get(k, k)}'
                       + (f' · {s["id"]}' if k == "exercise" else "") + "</div>")
            if k == "cover":
                out.append(f'<h3>{inl(s["title"])}</h3><p>{inl(s["subtitle"])}</p>'
                           + ("<ul>" + "".join(f"<li>{inl(g)}</li>" for g in s["goals"]) + "</ul>" if s["goals"] else ""))
            elif k in ("theory", "recap", "example", "summary"):
                out.append(f'<h3>{inl(s["title"])}</h3>')
                for b in s["blocks"]:
                    if "p" in b: out.append(f"<p>{inl(b['p'])}</p>")
                    elif "ul" in b or "ol" in b:
                        tg = "ul" if "ul" in b else "ol"
                        out.append(f"<{tg}>" + "".join(f"<li>{inl(x)}</li>" for x in b[tg]) + f"</{tg}>")
                    elif "img" in b: out.append(f'<p><img src="img/{m["hour"]}/{html.escape(pathlib.Path(b["img"]).name)}" alt="{html.escape(b["alt"])}"></p>')
                    elif "table" in b: out.append("<table>" + "".join("<tr>" + "".join(f"<td>{inl(c)}</td>" for c in r) + "</tr>" for r in b["table"]) + "</table>")
                    elif "code" in b: out.append(f"<pre>{html.escape(b['code'])}</pre>")
            elif k == "exercise":
                out.append(f'<h3>{inl(s["stem"])}</h3>')
                if s.get("questions"):
                    out.append("<ol>")
                    for q in s["questions"]:
                        if "correct" in q: out.append(f'<li>{inl(q["question"])} → <span class="ans">{"Σωστό" if q["correct"] else "Λάθος"}</span></li>')
                        elif isinstance(q["answers"][0], str): out.append(f'<li>{inl(q["question"])} → <span class="ans">{q["answers"][0]}</span></li>')
                        else: out.append(f'<li>{inl(q["question"])}<br>' + " · ".join(f'<span class="ans">{inl(a["text"])}</span>' if a["correct"] else inl(a["text"]) for a in q["answers"]) + "</li>")
                    out.append("</ol>")
                for line in s.get("text") or s.get("textField") or []: out.append(f"<p>{ans_html(line)}</p>")
                if s.get("distractors"): out.append(f"<p>Επιπλέον (παραπλανητικά): {inl(', '.join(s['distractors']))}</p>")
                if s.get("warning"): out.append(f'<p class="warn">⚠ {inl(s["warning"])}</p>')
            out.append("</div>")
    out.append("</body></html>")
    return "\n".join(out)


def main(argv):
    only_check = "--check" in argv
    bank = yaml.safe_load((ROOT / "bank" / "questions.yaml").read_text(encoding="utf-8")) or []
    bank_by = {q["id"]: q for q in bank}
    hs = hours()
    new = [] if only_check else [t for t, d in hs.items() if write_yaml(t, d, bank)]
    cfgs = {t: c for t, c in ((t, check_yaml(t, d, bank_by)) for t, d in hs.items()) if c}
    missing = [t for t in hs if t not in cfgs and t not in NEWFMT]
    if not only_check and not errors:
        if OUT.exists(): shutil.rmtree(OUT)
        OUT.mkdir(parents=True)
        used_img, models = set(), []
        for t in vivlio.ORDER:
            if t not in cfgs: continue
            m = model(t, hs[t], cfgs[t], bank_by, used_img)
            models.append(m)
            (OUT / f"{t}-h5p.model.yaml").write_text(
                f"# Ουδέτερο μοντέλο H5P της Ώρας {m['label']} · παράγεται από το build/h5p_prep.py · ΜΗΝ το διορθώνεις με το χέρι\n"
                + yaml.safe_dump(m, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")
        for tag, p in used_img:
            if p.exists():
                (OUT / "img" / tag).mkdir(parents=True, exist_ok=True); shutil.copy(p, OUT / "img" / tag / p.name)
        (OUT / "proepiskopisi.html").write_text(preview(models), encoding="utf-8")
        leaks = [s["id"] for m in models for s in m["slides"] if s["kind"] == "exercise" and bank_by[s["id"]].get("source") != "FT"]
        if leaks: errors.append(f"μοντέλο με ερωτήσεις εκτός FT: {leaks}")
        print(f"  dist/h5p-prep/: {len(models)} μοντέλα + proepiskopisi.html"
              + (f" · νέα hNN-h5p.yaml: {', '.join(new)}" if new else ""))
    else:
        print(f"[h5p] {len(cfgs)} hNN-h5p.yaml ελέγχθηκαν" + (f" · χωρίς hNN-h5p.yaml: {', '.join(missing)}" if missing else ""))
    for e in errors: print("  ✗", e)
    if not errors: print("  ✓ όλα σωστά (μόνο source FT, αυτόματα διορθώσιμες)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
