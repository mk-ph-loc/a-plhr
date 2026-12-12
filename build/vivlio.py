"""Ένα Ηλεκτρονικό Βιβλίο eClass από το ebook-src/ (πυρήνας, μηχανές, σελίδες, δεδομένα) + content/ + bank/.
Χρήση (από τη ρίζα):
  python3 build/vivlio.py              → interactives/vivlio/ (το all.sh το κάνει zip: dist/eclass/vivlio-ebook.zip)
                                          + dist/eclass/vivlio-enotites.txt (σειρά αρχείων, ενότητα, τίτλος)
  python3 build/vivlio.py --hour h03   → μικρό βιβλίο μίας ώρας: dist/eclass/vivlio-h03/ + dist/eclass/vivlio-h03-ebook.zip
  python3 build/vivlio.py --oroi       → πρόταση όρων (έντονα των ::: thymamai) για το ebook-src/data/oroi.yaml
Η έξοδος παράγεται· δεν διορθώνεται με το χέρι. Συμβόλαιο σελίδων/μηχανών/δεδομένων: ebook-src/README.md.
Κανόνες διαρροών: στο βιβλίο ΜΟΝΟ ερωτήσεις source: FT (quiz ≠ false). Ποτέ FS/FA/TEST/ANA/DIAG, hNN-quiz.yaml, dist/quiz, clone.
Σελίδες ωρών που δεν υπάρχουν ακόμη (π.χ. h25, he3) και δεδομένα που λείπουν παραλείπονται σιωπηλά.
"""
import html, importlib.util, itertools, json, pathlib, re, shutil, subprocess, sys, yaml

from course import ROOT, CFG, hour_tag, hour_key
from quiz import atoms, sup
import ebook

SRC = ROOT / "ebook-src"
OUT = ROOT / "interactives" / "vivlio"
TEMPLATE = ROOT / "templates" / "bg-ebook-page-template.html"
NOJS = "Αν βλέπετε αυτό το μήνυμα, η JavaScript δεν εκτελέστηκε."
SECTION9 = "Εξάσκηση και παιχνίδια"
FORBID_SRC = {"FA", "TEST", "ANA", "DIAG"}            # για τον έλεγχο γεννητριών
ORDER = [hour_tag(k) for k in CFG["hours"]]           # h01 … h06, he1, h07 …
TAB_TITLES = {"syn": "Θυμάμαι", "steps": "Βήμα-βήμα", "quiz": "Ελέγχω τον εαυτό μου", "lab": "Στο εργαστήριο"}


def die(msg): raise SystemExit(f"vivlio.py: {msg}")


# ---------------------------------------------------------------- πηγές
def hour_dirs():
    out = {}
    for d in sorted((ROOT / "content").glob("e*/h*")):
        if d.is_dir() and (d / f"{d.name}-syn.md").exists(): out[d.name] = d
    return out

def unit_of_dir(d):
    m = re.match(r"e(\d+)", d.parent.name)
    return int(m.group(1)) if m else 0

def hour_label(tag):
    k = hour_key(tag)
    return str(k) if isinstance(k, int) else "Ε" + k[1:]

def hour_pages(tag, d=None):
    meta = {}
    if d and (d / f"{tag}-eclass.yaml").exists():
        meta = yaml.safe_load((d / f"{tag}-eclass.yaml").read_text(encoding="utf-8")) or {}
    p = meta.get("pages") or CFG["hours"].get(hour_key(tag), {}).get("pages", "")
    return str(p or "").replace("-", "–")

def pandoc(md):
    if not md.strip(): return ""
    r = subprocess.run(["pandoc", "-f", "markdown", "-t", "html", "--wrap=none"], input=md, capture_output=True, text=True, check=True)
    return r.stdout.strip()

def inline_html(md):
    h = pandoc(md)
    return re.sub(r"^<p>(.*)</p>$", r"\1", h, flags=re.S)

def fenced(md, name):
    m = re.search(rf"^::: {name}\n(.*?)\n:::", md, re.S | re.M)
    return m.group(1).strip() if m else ""

SENT = re.compile(r"(?:(?<=[.;!])|(?<=[.;!]\*\*))\s+(?=\S)")

def sentences(line):
    parts, out = SENT.split(line.strip()), []
    for p in parts:
        if out and re.search(r"(σελ|π\.χ)\.$", out[-1]): out[-1] += " " + p
        else: out.append(p)
    return [p for p in out if p.strip()]

def split_steps(block):
    """::: paradeigma → [εκφώνηση, βήμα1, …] (markdown)."""
    lines = [l.strip() for l in block.splitlines() if l.strip()]
    if not lines: return []
    if len(lines) > 1:
        q, rest = lines[0], [s for l in lines[1:] for s in sentences(l)]
    else:
        m = re.match(r"^(\*\*.+?\*\*)\s*(.*)$", lines[0])
        q, rest = (m.group(1), sentences(m.group(2))) if m else (lines[0], [])
        if not q.rstrip("*").endswith(";"):
            cut = next((i for i, s in enumerate(rest) if s.rstrip("*»").endswith(";") and "Απάντηση" not in s), None)
            if cut is not None: q, rest = q + " " + " ".join(rest[:cut + 1]), rest[cut + 1:]
    return [q] + rest


# ---------------------------------------------------------------- δεδομένα
class Book:
    def __init__(self):
        self.dirs = hour_dirs()
        self.bank = yaml.safe_load((ROOT / "bank" / "questions.yaml").read_text(encoding="utf-8")) or []
        self.data, self.copies = {}, {}               # name → obj · προορισμός (assets/…) → πηγή
        self.hmeta = {}
        for tag, d in self.dirs.items():
            y = d / f"{tag}-eclass.yaml"
            self.hmeta[tag] = yaml.safe_load(y.read_text(encoding="utf-8")) if y.exists() else {}

    def fig(self, tag, name):
        """fig/<name>(.png|.svg) της ώρας → assets/img/<tag>/… (None αν λείπει)."""
        d = self.dirs.get(tag)
        if not d: return None
        stem = pathlib.Path(name).name
        for cand in ([stem] if pathlib.Path(stem).suffix else [stem + ".png", stem + ".svg"]):
            p = d / "fig" / cand
            if p.exists():
                dest = f"assets/img/{tag}/{p.name}"; self.copies[dest] = p
                return dest
        return None

    def build_meta(self):
        units = {str(k): {"title": v.get("title", ""), "pages": str(v.get("pages", ""))} for k, v in CFG["units"].items()}
        hours = {}
        for tag in ORDER:
            if tag not in self.dirs: continue
            hours[tag] = {"label": hour_label(tag), "unit": unit_of_dir(self.dirs[tag]),
                          "title": self.hmeta[tag].get("title") or CFG["hours"].get(hour_key(tag), {}).get("title", ""),
                          "pages": hour_pages(tag, self.dirs[tag])}
        self.data["meta"] = {"course": CFG["course"]["title"], "units": units, "hours": hours}

    def build_banks(self):
        banks = {}
        for q in self.bank:
            if q.get("source") != "FT" or q.get("quiz") is False: continue
            m = re.search(r"-H(\d+)-Q", q["id"])
            if not m: continue                            # HE*: ώρες ασφαλείας, ποτέ στο βιβλίο
            tag = f"h{int(m.group(1)):02d}"
            if tag not in self.dirs: continue
            fig = self.fig(tag, q["fig"]) if q.get("fig") else None
            for qid, kind, text, data in atoms(q):
                if kind == "fill" and str(q.get("stem", "")).startswith("Συμπλήρωσε με"): text = f'{q["stem"]} → {text}'   # τράπεζα λέξεων
                a = {"id": qid, "h": tag, "src": "FT", "t": kind, "q": sup(text), "p": hour_pages(tag, self.dirs[tag])}
                if kind == "mc":
                    opts, ans = data
                    a["opts"] = [sup(o) for o in opts]; a["a"] = "ABCD".index(ans)
                elif kind == "match":
                    a["pairs"] = [[sup(x), sup(y)] for x, y in data]
                    extra = [sup(o) for o in q.get("options") or [] if sup(o) not in [p[1] for p in a["pairs"]]]
                    if extra: a["opts"] = extra
                else:
                    a["a"] = sup(data) if isinstance(data, str) else data
                if fig: a["fig"] = fig
                banks.setdefault(tag, []).append(a)
        for tag, items in banks.items(): self.data[f"bank-{tag}"] = {"items": items}

    def build_syn(self):
        for tag, d in self.dirs.items():
            syn = (d / f"{tag}-syn.md").read_text(encoding="utf-8")
            meta = self.hmeta[tag]
            figs = []
            for alt, src in re.findall(r"!\[([^\]]*)\]\(([^)\s]+)\)", fenced(syn, "figure")):
                dest = self.fig(tag, pathlib.Path(src).name)
                if dest: figs.append({"src": dest, "alt": alt})
            self.data[f"syn-{tag}"] = {
                "thymamai": pandoc(fenced(syn, "thymamai")),
                "steps": [inline_html(s) for s in split_steps(fenced(syn, "paradeigma"))],
                "figs": figs,
                "lab": inline_html(meta.get("lab", "")) if meta.get("lab") else "",
                "goals": [inline_html(g) for g in meta.get("goals") or []]}

    def build_extra(self):
        """ebook-src/data/*.yaml (όνομα = stem) και *.py (συνάρτηση data() → dict)."""
        for p in sorted((SRC / "data").glob("*")):
            if p.suffix in (".yaml", ".yml"):
                obj = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
            elif p.suffix == ".py":
                spec = importlib.util.spec_from_file_location(f"vivlio_data_{p.stem}", p)
                mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
                obj = mod.data()
            else: continue
            if not isinstance(obj, dict): die(f"{p.name}: πρέπει να είναι λεξικό (dict)")
            for g in (obj.get("gen") if isinstance(obj.get("gen"), list) else [obj["gen"]] if obj.get("gen") else []):
                self.gen_leak(p.name, g)
            if p.stem == "oroi": obj = self.oroi(obj)
            self.data[p.stem] = obj

    def oroi(self, obj):
        items = []
        for it in obj.get("items") or []:
            if not it.get("term") or not it.get("def"): continue
            h = it.get("h")
            if h and h not in self.dirs: continue          # όρος ώρας που δεν υπάρχει ακόμη
            items.append({k: (sup(v) if isinstance(v, str) else v) for k, v in it.items()})
        return {**obj, "items": items}

    # ---- έλεγχος γεννητριών: κανένας συνδυασμός με τους αριθμούς ερώτησης FA/TEST/ANA της ίδιας ώρας
    @staticmethod
    def numbers(s):
        out = set()
        for m in re.findall(r"\d{1,3}(?:\.\d{3})+(?![\d,])|\d+(?:[.,]\d+)?", str(s)):
            out.add(float(m.replace(".", "")) if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", m) else float(m.replace(",", ".")))
        return out

    def gen_leak(self, fname, g):
        tag = g.get("hour"); code = f"-H{int(tag[1:]):02d}-" if tag and tag[1:].isdigit() else None
        if not code or not g.get("vars"): die(f"{fname}: gen χρειάζεται hour (π.χ. h03) και vars")
        forb = []
        for q in self.bank:
            if q.get("source") in FORBID_SRC and code in q["id"]:
                texts = [q.get("stem", ""), q.get("answer", "")] + [f'{it.get("text", "")} {it.get("answer", "")}' for it in q.get("items") or []]
                for t in texts: forb.append((q["id"], self.numbers(f'{q.get("stem", "")} {t}')))
        names = list(g["vars"])
        for combo in itertools.product(*[g["vars"][n] for n in names]):
            vals = {float(v) for v in combo}
            if len(vals) < 2: continue
            for qid, nums in forb:
                if vals <= nums: die(f"{fname}: ο συνδυασμός {dict(zip(names, combo))} υπάρχει στην {qid} (ΦΑ/τεστ). Άλλαξε τα εύρη.")


# ---------------------------------------------------------------- σελίδες
def esc(s): return html.escape(str(s), quote=True)

def prefix(file):
    m = re.match(r"h(\d+)-", file)
    if m: return f"{int(m.group(1))}. "
    m = re.match(r"he(\d+)-", file)
    if m: return f"Ε{m.group(1)}. "
    m = re.match(r"p(\d+)-", file)
    if m: return f"Π{int(m.group(1))}. "
    return ""

def load_pages(book, only=None):
    pages, skipped = [], []
    for y in sorted((SRC / "pages").glob("*.yaml")):
        pg = yaml.safe_load(y.read_text(encoding="utf-8")) or {}
        f = pg.get("file") or ""
        if not re.fullmatch(r"[a-z0-9_-]+\.html", f): die(f"{y.name}: file «{f}» (μόνο λατινικά πεζά, αριθμοί, - _ και .html)")
        hour = pg.get("hour")
        if hour and hour not in book.dirs: skipped.append(f); continue     # ώρα που δεν έχει παραχθεί ακόμη
        if only and hour != only: continue
        title = pg.get("title") or (book.hmeta.get(hour, {}).get("title") if hour else None)
        if not title: die(f"{y.name}: λείπει title")
        sec = pg.get("section")
        if sec is None: sec = unit_of_dir(book.dirs[hour]) if hour else 9 if f.startswith("p") else 0
        pages.append({**pg, "src": y.name, "title": prefix(f) + str(title), "section": int(sec)})
    def key(p):
        h = p.get("hour")
        return (p["section"], 0 if p["file"].startswith("00") else 1, ORDER.index(h) if h in ORDER else 999, p["file"])
    pages.sort(key=key)
    files = [p["file"] for p in pages]
    if len(set(files)) != len(files): die("δύο σελίδες με το ίδιο file")
    titles = [p["title"] for p in pages]
    if len(set(titles)) != len(titles): die("δύο σελίδες με τον ίδιο τίτλο (<title> = υποενότητα eClass, πρέπει να είναι μοναδικός)")
    return pages, skipped

def resolve_data(book, spec, hour):
    if not spec: return []
    names = spec if isinstance(spec, list) else str(spec).split(",")
    out = []
    for n in (x.strip() for x in names):
        if not n: continue
        n = n.replace("{hour}", hour or "")
        if n.endswith("*"):
            hits = [k for k in book.data if k.startswith(n[:-1])]
            hits.sort(key=lambda k: (ORDER.index(k.rsplit("-", 1)[-1]) if k.rsplit("-", 1)[-1] in ORDER else 999, k))
            out += hits
        elif n in book.data: out.append(n)
    return list(dict.fromkeys(out))

def section_title(n):
    if n == 0: return "Αρχική"
    if n == 9: return SECTION9
    return f"Ενότητα {n}: {CFG['units'].get(n, {}).get('title', '')}"

def eng_div(eng, data, opt):
    return (f'<div class="bg-app"><div data-bg-eng="{esc(eng)}"' + (f' data-bg-data="{esc(",".join(data))}"' if data else "")
            + (f' data-bg-opt="{esc(opt)}"' if opt else "") + f">{NOJS}</div></div>")

def box(cls, title, body): return f'<div class="{cls}"><p class="bg-boxtitle">{title}</p>{body}</div>'

def render_tab(book, pg, tab, pages, need):
    """→ (τίτλος, html) ή None (σιωπηλή παράλειψη)."""
    hour = pg.get("hour"); syn = book.data.get(f"syn-{hour}") if hour else None
    if isinstance(tab, str):
        if tab == "syn" and syn:
            body = ""
            if syn["goals"]: body += box("bg-goals", "🎯 Σήμερα θα μάθω", "<ul>" + "".join(f"<li>{g}</li>" for g in syn["goals"]) + "</ul>")
            body += box("bg-thymamai", "📘 Θυμάμαι", syn["thymamai"])
            for f in syn["figs"]:
                body += f'<figure class="bg-fig"><img data-bg-src="{esc(f["src"])}" alt="{esc(f["alt"])}"><figcaption>{esc(f["alt"])}</figcaption></figure>'
            return TAB_TITLES["syn"], body
        if tab == "steps" and syn and len(syn["steps"]) > 1:
            need["eng"].add("steps"); need["data"].add(f"syn-{hour}")
            return TAB_TITLES["steps"], eng_div("steps", [f"syn-{hour}"], "")
        if tab == "quiz" and hour and f"bank-{hour}" in book.data:
            need["eng"].add("quiz"); need["data"].add(f"bank-{hour}")
            return TAB_TITLES["quiz"], eng_div("quiz", [f"bank-{hour}"], "n=6")
        if tab == "lab" and syn and syn["lab"]:
            return TAB_TITLES["lab"], box("bg-labbox", "💻 Στο εργαστήριο", f"<p>{syn['lab']}</p>")
        if tab in TAB_TITLES: return None
        die(f"{pg['src']}: άγνωστη καρτέλα «{tab}» (syn, steps, quiz, lab ή λεξικό)")
    body = pandoc(tab["md"]) if tab.get("md") else ""
    body = (tab.get("html") or "") + body
    if tab.get("toc"):
        body += toc(pages)
    if tab.get("eng"):
        data = resolve_data(book, tab.get("data"), hour)
        if tab.get("data") and not data: return None                 # δεδομένα ωρών που δεν υπάρχουν ακόμη
        need["eng"].add(tab["eng"]); need["data"].update(data)
        body += eng_div(tab["eng"], data, tab.get("opt") or "")
    title = tab.get("title") or ("Ελέγχω τον εαυτό μου" if tab.get("eng") == "quiz" else "Δοκιμάζω" if tab.get("eng") else "Περιεχόμενα" if tab.get("toc") else "")
    if not title: die(f"{pg['src']}: καρτέλα χωρίς title")
    return title, body

def link(p, text=None):
    return f'<a data-bg-href="{esc(p["file"])}" data-bg-title="{esc(p["title"])}" href="{esc(p["file"])}">{esc(text or p["title"])}</a>'

def toc(pages):
    out, cur = '<div class="bg-toc">', None
    for p in pages:
        if p["file"].startswith("00"): continue
        if p["section"] != cur:
            if cur is not None: out += "</ul>"
            cur = p["section"]; out += f"<h2>{esc(section_title(cur))}</h2><ul>"
        out += f"<li>{link(p)}</li>"
    return out + ("</ul>" if cur is not None else "") + "</div>"

def page_html(book, pg, pages, nav, template):
    need = {"eng": set(), "data": {"meta"}}
    tabs = [t for t in (render_tab(book, pg, t, pages, need) for t in pg.get("tabs") or []) if t]
    hour = pg.get("hour")
    home = next((p for p in pages if p["file"].startswith("00")), None)
    top = '<div class="bg-top">' + (link(home, "⌂ Περιεχόμενα") if home and home is not pg else "<span></span>")
    top += f"<span>{esc(section_title(pg['section']))}</span>" + '<button type="button" class="bg-bigbtn">⛶ Προβολέας</button></div>'
    body = f'<div class="bg-lab">\n{top}\n<h1>{esc(pg["title"])}</h1>\n'
    if hour and hour_pages(hour, book.dirs[hour]): body += f'<p class="bg-pages">Βιβλίο σελ. {esc(hour_pages(hour, book.dirs[hour]))}</p>\n'
    if pg.get("intro"): body += pandoc(pg["intro"]) + "\n"
    if len(tabs) == 1: body += tabs[0][1] + "\n"
    elif tabs: body += '<div class="bg-tabsrc">\n' + "".join(f'<section data-bg-title="{esc(t)}">{h}</section>\n' for t, h in tabs) + "</div>\n"
    if nav and pg.get("nav", True):
        i = pages.index(pg); prev = pages[i - 1] if i > 0 else None; nxt = pages[i + 1] if i + 1 < len(pages) else None
        body += '<nav class="bg-nav">' + (link(prev, "◀ " + prev["title"]) if prev else "<span></span>") + (link(nxt, nxt["title"] + " ▶") if nxt else "<span></span>") + "</nav>\n"
    body += "</div>"
    engs = sorted(e for e in need["eng"] if (SRC / "eng" / f"eng-{e}.js").exists())   # μηχανή που λείπει → φιλικό μήνυμα από το BG.mount
    datas = [d for d in ["meta"] + sorted(need["data"] - {"meta"}) if d in book.data]
    assets = {"css": ["assets/css/bg-ebook.css"] + [f"assets/css/eng-{e}.css" for e in engs if (SRC / "eng" / f"eng-{e}.css").exists()],
              "js": ["assets/js/bg-core.js"] + [f"assets/js/eng-{e}.js" for e in engs] + [f"assets/js/data/{d}.js" for d in datas] + ["assets/js/bg-start.js"]}
    t = template
    t = re.sub(r"<title>.*?</title>", lambda m: f"<title>{esc(pg['title'])}</title>", t, count=1, flags=re.S)
    t = re.sub(r"<script>window\.bgAssets = .*?;</script>", lambda m: "<script>window.bgAssets = " + json.dumps(assets, ensure_ascii=False) + ";</script>", t, count=1)
    t = re.sub(r"<body>.*</body>", lambda m: "<body>\n" + body + "\n</body>", t, count=1, flags=re.S)
    return t, engs, datas


# ---------------------------------------------------------------- έξοδος & έλεγχοι
def js_data(name, obj):
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return f'BG.data({json.dumps(name)}, {s});\n'

def check_out(out, pages_html):
    bad = []
    for p in out.rglob("*"):
        if p.is_dir(): continue
        rel = p.relative_to(out).as_posix()
        if p.suffix.lstrip(".").lower() not in ebook.ALLOWED: bad.append(f"{rel}: κατάληξη εκτός ALLOWED")
        if not re.fullmatch(r"[a-z0-9_./-]+", rel): bad.append(f"{rel}: όνομα με μη επιτρεπτούς χαρακτήρες")
        if p.suffix in (".js", ".html"):
            s = re.sub(r"<!--.*?-->", "", p.read_text(encoding="utf-8"), flags=re.S)
            for pat in ("../", "fetch(", "XMLHttpRequest", "localStorage", "sessionStorage", "import(", "<script src", "<link "):
                if pat in s: bad.append(f"{rel}: περιέχει «{pat}»")
            if rel.startswith("assets/js/data/"):
                if re.search(r'"id":"[^"]*(-Q2\d|-HE)', s): bad.append(f"{rel}: id ΦΑ/ώρας ασφαλείας")
                if rel.startswith("assets/js/data/bank-") and re.search(r'"src":"(?!FT")', s): bad.append(f"{rel}: ερώτηση που δεν είναι FT")
    titles = []
    for f, h in pages_html.items():
        m = re.search(r"<title>(.*?)</title>", h); titles.append(m.group(1))
        a = json.loads(re.search(r"window\.bgAssets = (.*?);</script>", h).group(1))
        for x in a["css"] + a["js"]:
            if re.match(r"(https?:)?//", x) or x.endswith(".json") or ".." in x: bad.append(f"{f}: asset «{x}»")
            if not (out / x).exists(): bad.append(f"{f}: λείπει το {x}")
        if 'http-equiv="Content-Type"' not in h: bad.append(f"{f}: λείπει το meta charset")
        if "<script" in h.split("</head>", 1)[1]: bad.append(f"{f}: <script> εκτός <head>")
        for href in re.findall(r'data-bg-href="([^"]+)"', h):
            if href not in pages_html: bad.append(f"{f}: σύνδεσμος σε {href} που δεν υπάρχει")
    if len(set(titles)) != len(titles): bad.append("διπλός <title>")
    if bad: die("έλεγχος εξόδου:\n  " + "\n  ".join(bad))

def write(out, pages, book, nav=True):
    template = TEMPLATE.read_text(encoding="utf-8")
    if "bg-loader v2: ΜΗΝ ΤΡΟΠΟΠΟΙΗΣΕΙΣ" not in template: die("το πρότυπο σελίδας άλλαξε (λείπει ο bg-loader v2)")
    if out.exists(): shutil.rmtree(out)
    (out / "assets" / "js" / "data").mkdir(parents=True); (out / "assets" / "css").mkdir(parents=True)
    pages_html, engs, datas = {}, set(), set()
    for pg in pages:
        h, e, d = page_html(book, pg, pages, nav, template)
        pages_html[pg["file"]] = h; engs |= set(e); datas |= set(d)
    for f, h in pages_html.items(): (out / f).write_text(h, encoding="utf-8")
    for n in ("bg-core.js", "bg-start.js"): shutil.copy(SRC / "core" / n, out / "assets" / "js" / n)
    shutil.copy(SRC / "core" / "bg-ebook.css", out / "assets" / "css" / "bg-ebook.css")
    for e in engs:
        shutil.copy(SRC / "eng" / f"eng-{e}.js", out / "assets" / "js")
        if (SRC / "eng" / f"eng-{e}.css").exists(): shutil.copy(SRC / "eng" / f"eng-{e}.css", out / "assets" / "css")
    for d in datas:
        (out / "assets" / "js" / "data" / f"{d}.js").write_text(js_data(d, book.data[d]), encoding="utf-8")
    used = set()
    for d in datas: used |= set(re.findall(r"assets/img/[a-z0-9_./-]+", json.dumps(book.data[d], ensure_ascii=False)))
    for h in pages_html.values(): used |= set(re.findall(r'data-bg-src="(assets/img/[^"]+)"', h))
    for dest in used:
        if dest in book.copies:
            (out / dest).parent.mkdir(parents=True, exist_ok=True); shutil.copy(book.copies[dest], out / dest)
    img = SRC / "img"
    if img.exists():
        for p in img.rglob("*"):
            if p.is_file() and not p.name.startswith("."):
                dest = out / "assets" / "img" / p.relative_to(img); dest.parent.mkdir(parents=True, exist_ok=True); shutil.copy(p, dest)
    check_out(out, pages_html)
    return pages_html

def enotites_txt(pages):
    lines = ["# Ηλεκτρονικό Βιβλίο eClass · αντιστοίχιση σελίδων σε ενότητες (σειρά, ενότητα, αρχείο, τίτλος υποενότητας)", ""]
    cur = None
    for i, p in enumerate(pages, 1):
        if p["section"] != cur:
            cur = p["section"]; lines += ["", f"## {cur}. {section_title(cur)}"]
        lines.append(f"{i:02d}\t{cur}\t{p['file']}\t{p['title']}")
    d = ROOT / "dist" / "eclass"; d.mkdir(parents=True, exist_ok=True)
    (d / "vivlio-enotites.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

def suggest_oroi(book):
    for tag in ORDER:
        if tag not in book.dirs: continue
        syn = (book.dirs[tag] / f"{tag}-syn.md").read_text(encoding="utf-8")
        for line in fenced(syn, "thymamai").splitlines():
            for t in re.findall(r"\*\*(.+?)\*\*", line):
                t = t.strip(" :")
                if len(t) > 1 and not re.fullmatch(r"[\d\W]+", t):
                    print(f"- {{term: {json.dumps(t, ensure_ascii=False)}, def: ..., unit: {unit_of_dir(book.dirs[tag])}, h: {tag}, p: \"{hour_pages(tag, book.dirs[tag])}\"}}  # {line[2:70]}")

def main(argv):
    book = Book()
    if "--oroi" in argv: return suggest_oroi(book)
    book.build_meta(); book.build_banks(); book.build_syn(); book.build_extra()
    if "--hour" in argv:
        tag = argv[argv.index("--hour") + 1]
        pages, _ = load_pages(book, only=tag)
        if not pages: die(f"καμία σελίδα για {tag} στο ebook-src/pages/")
        out = ROOT / "dist" / "eclass" / f"vivlio-{tag}"
        write(out, pages, book, nav=False)
        ebook.make(out, f"vivlio-{tag}-ebook")
        return
    pages, skipped = load_pages(book)
    write(OUT, pages, book)
    enotites_txt(pages)
    n = sum(1 for k in book.data if k.startswith("bank-"))
    print(f"  {OUT.relative_to(ROOT)}/  ({len(pages)} σελίδες, {n} τράπεζες FT, {len(book.data)} αρχεία δεδομένων)"
          + (f"  · δεν υπάρχουν ακόμη: {', '.join(skipped)}" if skipped else ""))
    print("  dist/eclass/vivlio-enotites.txt")

if __name__ == "__main__":
    main(sys.argv[1:])
