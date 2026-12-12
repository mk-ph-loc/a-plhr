"""Πακέτα SCORM 1.2 (Γραμμή Μάθησης eClass): αυτοαξιολόγηση ανά ενότητα, υπολογισμοί (γεννήτρια), τελική.
Χρήση (από τη ρίζα):
  python3 build/scorm.py                       → όλα τα πακέτα του ebook-src/scorm/paketa.yaml
  python3 build/scorm.py scorm-e1-aftoaxiologisi [scorm-teliki …]   → μόνο αυτά
  python3 build/scorm.py --keep                → κρατά και τους φακέλους (dist/eclass/scorm/<όνομα>/) για δοκιμή
Έξοδος: dist/eclass/scorm/<όνομα>.zip  (imsmanifest.xml στη ρίζα, ένα SCO, adlcp:masteryscore)
Πηγές: ebook-src/core (bg-core, bg-start, bg-ebook.css) + ebook-src/eng/eng-quiz.* (mode=exam) + ebook-src/scorm/
(bg-scorm12.js, bg-scorm-pick.js, bg-scorm.css, paketa.yaml, gen-ypologismoi.yaml) + bank/questions.yaml.
Κανόνες: ΜΟΝΟ source FT/FS (quiz ≠ false, αυτόματα διορθώσιμες). ΠΟΤΕ FA/TEST/ANA/DIAG, clone, hNN-quiz.yaml, dist/quiz.
Γεννήτρια: σταματά αν συνδυασμός έχει όλους τους αριθμούς ερώτησης FA/TEST/ANA της ενότητας (όπως το vivlio.py).
Δοκιμή: python3 ebook-src/scorm/test_scorm.py dist/eclass/scorm/scorm-e1-aftoaxiologisi.zip
"""
import html, itertools, json, pathlib, re, shutil, sys, tempfile, zipfile, yaml

from course import ROOT, CFG, PREFIX
from quiz import atoms, sup
import vivlio
from vivlio import Book, hour_pages, js_data, die as _die

SRC = ROOT / "ebook-src"
SC = SRC / "scorm"
OUT = ROOT / "dist" / "eclass" / "scorm"
FORBID = {"FA", "TEST", "ANA", "DIAG"}
OK_ID = re.compile(rf"^{re.escape(PREFIX)}-E\d+-H\d\d-Q(0\d|1\d)[a-z]?$")      # FT Q01–Q09, FS Q11–Q19 (ποτέ HE*, Q2x+)


def die(msg): raise SystemExit(f"scorm.py: {msg}")
def esc(s): return html.escape(str(s), quote=True)


def fmt(n):
    """Ελληνική γραφή: 2.000, 12.000.000 (όπως η τράπεζα)."""
    n = int(n)
    return f"{n:,}".replace(",", ".") if n >= 1000 else str(n)


# ---------------------------------------------------------------- ερωτήσεις τράπεζας (FT + FS)
def bank_atoms(book, exclude):
    """→ {ώρα: [άτομα]} από FT + FS (quiz ≠ false). Ίδια μορφή με τα bank-hNN.js του βιβλίου (src: FT|FS)."""
    out = {}
    for q in book.bank:
        if q.get("source") not in ("FT", "FS") or q.get("quiz") is False: continue
        m = re.search(r"-H(\d+)-Q", q["id"])
        if not m: continue
        tag = f"h{int(m.group(1)):02d}"
        if tag not in book.dirs: continue
        fig = book.fig(tag, q["fig"]) if q.get("fig") else None
        for qid, kind, text, data in atoms(q):
            if qid in exclude or q["id"] in exclude: continue
            if kind == "fill" and ":" in q.get("stem", ""):        # «Συμπλήρωσε με: …» → οι λέξεις χρειάζονται
                text = f'{q["stem"]} {text}'
            a = {"id": qid, "h": tag, "src": q["source"], "t": kind, "q": sup(text), "p": hour_pages(tag, book.dirs[tag])}
            if kind == "mc":
                opts, ans = data
                a["opts"] = [sup(o) for o in opts]; a["a"] = "ABCD".index(ans)
            elif kind == "match":
                a["pairs"] = [[sup(x), sup(y)] for x, y in data]
                extra = [sup(o) for o in q.get("options") or [] if sup(o) not in [p[1] for p in a["pairs"]]]
                if extra: a["opts"] = extra
            else:
                v = sup(data) if isinstance(data, str) else data
                if isinstance(v, str) and ", " in v: v = [v, v.replace(", ", ",")]   # λίστα: «20, 10» ή «20,10»
                a["a"] = v
            if fig: a["fig"] = fig
            out.setdefault(tag, []).append(a)
    return out


def unit_of(book, tag): return vivlio.unit_of_dir(book.dirs[tag])


# ---------------------------------------------------------------- γεννήτρια υπολογισμών
def forbidden_numbers(book, unit):
    """[(id, σύνολο αριθμών)] για κάθε FA/TEST/ANA/DIAG της ενότητας (όλες οι ώρες της, και he*)."""
    pre, out = f"{PREFIX}-E{unit}-", []
    for q in book.bank:
        if q.get("source") in FORBID and q["id"].startswith(pre):
            texts = [q.get("answer", "")] + [f'{it.get("text", "")} {it.get("answer", "")}' for it in q.get("items") or []]
            for t in texts: out.append((q["id"], Book.numbers(f'{q.get("stem", "")} {t}')))
    return out


def gen_items(book, spec_name):
    p = SC / f"{spec_name}.yaml"
    if not p.exists(): die(f"λείπει το {p.relative_to(ROOT)}")
    spec = yaml.safe_load(p.read_text(encoding="utf-8"))
    forb = forbidden_numbers(book, spec.get("unit", 1))
    groups, clash = [], []
    for g in spec["groups"]:
        names, items = list(g["vars"]), []
        for combo in itertools.product(*[g["vars"][n] for n in names]):
            env = dict(zip(names, combo))
            if g.get("when") and not eval(g["when"], {"__builtins__": {}, "min": min, "max": max}, env): continue
            ans = eval(g["a"], {"__builtins__": {}, "min": min, "max": max}, env)
            if ans != int(ans) or ans <= 0: continue
            shown = {k: fmt(v) for k, v in env.items()}
            for nm, lst in (g.get("names") or {}).items(): shown[nm] = lst[env["k"]]
            text = g["q"].format(**shown)
            nums = Book.numbers(f"{text} {fmt(ans)}")
            for qid, fn in forb:
                if len(nums) >= 2 and nums <= fn:
                    clash.append(f"{g['id']} {env} → «{text}» = {fmt(ans)}: όλοι οι αριθμοί υπάρχουν στην {qid}")
            tag = g["hour"]
            items.append({"id": f"GEN-{g['id']}-{len(items) + 1:03d}", "h": tag, "src": "GEN", "t": "num",
                          "q": text, "a": int(ans), "p": hour_pages(tag, book.dirs.get(tag))})
        if not items: die(f"{p.name}: η ομάδα {g['id']} δεν βγάζει καμία ερώτηση")
        groups.append({"n": g.get("n", 1), "items": items})
    if clash: die(f"{p.name}: συνδυασμοί ίδιοι με ΦΑ/τεστ (άλλαξε τα εύρη):\n  " + "\n  ".join(clash))
    return spec, groups


# ---------------------------------------------------------------- σελίδα & πακέτο
def page(template, title, sub, n, cfg_assets):
    assets = {"css": ["assets/css/bg-ebook.css", "assets/css/eng-quiz.css", "assets/css/bg-scorm.css"],
              "js": ["assets/js/bg-core.js", "assets/js/eng-quiz.js", "assets/js/data/scorm-cfg.js",
                     "assets/js/bg-scorm-pick.js", "assets/js/bg-scorm12.js", "assets/js/bg-start.js"]}
    body = (f'<div class="bg-lab">\n<h1>{esc(title)}</h1>\n'
            + (f'<p class="bg-pages">{esc(sub)}</p>\n' if sub else "")
            + f'<div class="bg-goals bg-scorm-info"><p class="bg-boxtitle">Πώς δουλεύει</p><ul>'
            f'<li>{n} ερωτήσεις, διαφορετικές σε κάθε άνοιγμα.</li>'
            f'<li>Απαντάς σε όλες και πατάς «Τέλος». Τις σωστές απαντήσεις τις βλέπεις στο τέλος.</li>'
            f'<li>Βαθμός = σωστές · {100 // n if 100 % n == 0 else round(100 / n, 1)}. Επιτυχία από 50/100.</li></ul></div>\n'
            '<p class="bg-scorm-status" aria-live="polite"></p>\n'
            f'<div class="bg-app bg-scorm-once"><div data-bg-eng="quiz" data-bg-data="scorm-items" data-bg-opt="mode=exam;mix=0;n={n}">{vivlio.NOJS}</div></div>\n'
            "</div>")
    t = template
    t = re.sub(r"<title>.*?</title>", lambda m: f"<title>{esc(title)}</title>", t, count=1, flags=re.S)
    t = re.sub(r"<script>window\.bgAssets = .*?;</script>", lambda m: "<script>window.bgAssets = " + json.dumps(assets, ensure_ascii=False) + ";</script>", t, count=1)
    t = re.sub(r"<body>.*</body>", lambda m: "<body>\n" + body + "\n</body>", t, count=1, flags=re.S)
    return t


def manifest(name, title, files, mastery):
    res = "\n".join(f'      <file href="{esc(f)}"/>' for f in files)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<manifest identifier="bg-{esc(name)}" version="1.0"
  xmlns="http://www.imsproject.org/xsd/imscp_rootv1p1p2"
  xmlns:adlcp="http://www.adlnet.org/xsd/adlcp_rootv1p2"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://www.imsproject.org/xsd/imscp_rootv1p1p2 imscp_rootv1p1p2.xsd http://www.imsglobal.org/xsd/imsmd_rootv1p2p1 imsmd_rootv1p2p1.xsd http://www.adlnet.org/xsd/adlcp_rootv1p2 adlcp_rootv1p2.xsd">
  <metadata>
    <schema>ADL SCORM</schema>
    <schemaversion>1.2</schemaversion>
  </metadata>
  <organizations default="bg-org">
    <organization identifier="bg-org">
      <title>{esc(title)}</title>
      <item identifier="bg-item-1" identifierref="bg-res-1" isvisible="true">
        <title>{esc(title)}</title>
        <adlcp:masteryscore>{int(mastery)}</adlcp:masteryscore>
      </item>
    </organization>
  </organizations>
  <resources>
    <resource identifier="bg-res-1" type="webcontent" adlcp:scormtype="sco" href="index.html">
{res}
    </resource>
  </resources>
</manifest>
"""


def leak_check(name, groups):
    bad = []
    for g in groups:
        for it in g["items"]:
            if it["src"] == "GEN":
                if not it["id"].startswith("GEN-"): bad.append(it["id"])
                continue
            if it["src"] not in ("FT", "FS") or not OK_ID.match(it["id"]): bad.append(f'{it["id"]} ({it["src"]})')
    if bad: die(f"{name}: ερωτήσεις που δεν επιτρέπονται σε SCORM: {', '.join(bad[:10])}")


def build_package(book, template, pk, conf, keep):
    name, n = pk["name"], int(pk.get("n", 10))
    if not re.fullmatch(r"[a-z0-9_-]+", name): die(f"όνομα πακέτου «{name}»: μόνο λατινικά πεζά, αριθμοί, - _")
    by_hour = book._scorm_atoms
    keep_order, sub = False, ""
    if pk.get("gen"):
        spec, groups = gen_items(book, pk["gen"])
        title = pk.get("title") or spec.get("title", name)
        keep_order = True
        hrs = sorted({it["h"] for g in groups for it in g["items"]}, key=vivlio.ORDER.index)
        sub = "Βιβλίο σελ. " + ", ".join(hour_pages(h, book.dirs.get(h)) for h in hrs if hour_pages(h, book.dirs.get(h)))
    elif pk.get("hour"):
        tag = pk["hour"]
        groups = [{"items": by_hour[tag]}]
        title = pk.get("title") or f"Αυτοαξιολόγηση Ώρας {vivlio.hour_label(tag)}: {book.hmeta.get(tag, {}).get('title', '')}"
        if hour_pages(tag, book.dirs.get(tag)): sub = "Βιβλίο σελ. " + hour_pages(tag, book.dirs.get(tag))
    elif pk.get("unit") == "all":
        units = {}
        for tag, items in by_hour.items(): units.setdefault(unit_of(book, tag), []).extend(items)
        groups = [{"items": units[u]} for u in sorted(units)]
        title = pk.get("title") or "Τελική αυτοαξιολόγηση"
    else:
        u = int(pk["unit"])
        tags = [t for t in vivlio.ORDER if t in by_hour and unit_of(book, t) == u]
        groups = [{"items": by_hour[t]} for t in tags]
        total = sum(len(g["items"]) for g in groups)
        if total < int(conf.get("min_pool", 2 * n)):
            print(f"  – {name}: μόνο {total} αυτόματα διορθώσιμες ερωτήσεις FT/FS (< {conf.get('min_pool')}), δεν φτιάχνεται")
            return None
        ut = CFG["units"].get(u, {})
        title = pk.get("title") or f"Αυτοαξιολόγηση Ενότητας {u}: {ut.get('title', '')}"
        if ut.get("pages"): sub = f"Βιβλίο σελ. {str(ut['pages']).replace('-', '–')}"
    leak_check(name, groups)
    pool = sum(len(g["items"]) for g in groups)
    if pool < n: die(f"{name}: μόνο {pool} ερωτήσεις για {n}")
    cfg = {"n": n, "maxPerParent": int(conf.get("max_per_parent", 2)), "keepOrder": keep_order,
           "mastery": int(conf.get("mastery", 50)), "groups": groups}

    d = pathlib.Path(tempfile.mkdtemp(prefix="bg-scorm-")) / name
    (d / "assets" / "js" / "data").mkdir(parents=True); (d / "assets" / "css").mkdir(parents=True)
    (d / "index.html").write_text(page(template, title, sub, n, cfg), encoding="utf-8")
    for f in ("bg-core.js", "bg-start.js"): shutil.copy(SRC / "core" / f, d / "assets" / "js" / f)
    shutil.copy(SRC / "core" / "bg-ebook.css", d / "assets" / "css")
    shutil.copy(SRC / "eng" / "eng-quiz.js", d / "assets" / "js"); shutil.copy(SRC / "eng" / "eng-quiz.css", d / "assets" / "css")
    for f in ("bg-scorm12.js", "bg-scorm-pick.js"): shutil.copy(SC / f, d / "assets" / "js")
    shutil.copy(SC / "bg-scorm.css", d / "assets" / "css")
    (d / "assets" / "js" / "data" / "scorm-cfg.js").write_text(js_data("scorm-cfg", cfg), encoding="utf-8")
    for dest in sorted({it["fig"] for g in groups for it in g["items"] if it.get("fig")}):
        (d / dest).parent.mkdir(parents=True, exist_ok=True); shutil.copy(book.copies[dest], d / dest)
    files = sorted(p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file())
    (d / "imsmanifest.xml").write_text(manifest(name, title, files, cfg["mastery"]), encoding="utf-8")
    check_dir(d)

    OUT.mkdir(parents=True, exist_ok=True)
    z = OUT / f"{name}.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
        for p in sorted(d.rglob("*")):
            if p.is_file(): f.write(p, p.relative_to(d).as_posix())
    if keep:
        tgt = OUT / name
        if tgt.exists(): shutil.rmtree(tgt)
        shutil.copytree(d, tgt)
    shutil.rmtree(d.parent)
    src = {}
    for g in groups:
        for it in g["items"]: src[it["src"]] = src.get(it["src"], 0) + 1
    print(f"  {z.relative_to(ROOT)}  ({n} ανά άνοιγμα από {pool}: " + ", ".join(f"{k} {v}" for k, v in sorted(src.items())) + ")")
    return z


def check_dir(d):
    bad = []
    for p in d.rglob("*"):
        if p.is_dir(): continue
        rel = p.relative_to(d).as_posix()
        if not re.fullmatch(r"[a-z0-9_./-]+", rel): bad.append(f"{rel}: όνομα")
        if p.suffix in (".js", ".html"):
            s = re.sub(r"<!--.*?-->", "", p.read_text(encoding="utf-8"), flags=re.S)
            for pat in ("../", "fetch(", "XMLHttpRequest", "localStorage", "sessionStorage", "<script src", "<link "):
                if pat in s: bad.append(f"{rel}: περιέχει «{pat}»")
            if rel.endswith("scorm-cfg.js") and re.search(r'"id":"[^"]*(-Q[2-9]\d|-HE)', s): bad.append(f"{rel}: id ΦΑ/τεστ/ώρας ασφαλείας")
    h = (d / "index.html").read_text(encoding="utf-8")
    if 'http-equiv="Content-Type"' not in h: bad.append("index.html: λείπει το meta charset")
    if "<script" in h.split("</head>", 1)[1]: bad.append("index.html: <script> εκτός <head>")
    a = json.loads(re.search(r"window\.bgAssets = (.*?);</script>", h).group(1))
    for x in a["css"] + a["js"]:
        if not (d / x).exists(): bad.append(f"λείπει το {x}")
    if bad: die("έλεγχος πακέτου:\n  " + "\n  ".join(bad))


def main(argv):
    keep = "--keep" in argv
    only = [a for a in argv if not a.startswith("--")]
    conf = yaml.safe_load((SC / "paketa.yaml").read_text(encoding="utf-8"))
    template = vivlio.TEMPLATE.read_text(encoding="utf-8")
    if "bg-loader v2: ΜΗΝ ΤΡΟΠΟΠΟΙΗΣΕΙΣ" not in template: die("το πρότυπο σελίδας άλλαξε (λείπει ο bg-loader v2)")
    book = Book()
    book._scorm_atoms = bank_atoms(book, set(conf.get("exclude") or []))
    allpk = list(conf["packages"])
    ph = conf.get("per_hour") or {}                # ένα πακέτο ανά ώρα: scorm-hNN-aftoaxiologisi (≥ min_pool ερωτήσεις FT/FS)
    if ph:
        for tag in vivlio.ORDER:
            if tag in book._scorm_atoms and len(book._scorm_atoms[tag]) >= int(ph.get("min_pool", 8)):
                allpk.append({"name": f"scorm-{tag}-aftoaxiologisi", "hour": tag, "n": min(int(ph.get("n", 8)), len(book._scorm_atoms[tag]))})
    pk = [p for p in allpk if not only or p["name"] in only]
    if only and len(pk) != len(only): die(f"άγνωστο πακέτο: {sorted(set(only) - {p['name'] for p in pk})}")
    made = [z for z in (build_package(book, template, p, conf, keep) for p in pk) if z]
    print(f"  {len(made)} πακέτα SCORM 1.2 στο {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    main(sys.argv[1:])
