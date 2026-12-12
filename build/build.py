"""Build εντύπων: Markdown → Word (pandoc + reference.docx + sheet.lua) → PDF (LibreOffice).
Χρήση:
  python3 build/build.py content/e1-<ενότητα>/h01              # μία ώρα
  python3 build/build.py --all                                 # όλο το content/
  python3 build/build.py ... --no-pdf                          # μόνο Word
Έξοδος (κάθε έγγραφο ξεχωριστό αρχείο):
  dist/h01/mathitis/  h01-m-<τύπος>-<όνομα>.docx/.pdf     έντυπα μαθητή (κενά για συμπλήρωση)
  dist/h01/kathigitis/h01-k-<τύπος>-<όνομα>.docx/.pdf     σχέδιο μαθήματος + λύσεις ανά φύλλο
Η σύνοψη θεωρίας (hNN-syn.md) μπαίνει αυτόματα στην αρχή κάθε φύλλου με «synopsi: true».
Η παρουσίαση (hNN-pres.md, type: pres) ΔΕΝ περνά από pandoc: τη χτίζει το build/slides.py
  → dist/hNN/kathigitis/hNN-k-pres-parousiasi.pptx (με σημειώσεις) + dist/hNN/mathitis/hNN-m-pres-parousiasi.pdf.
"""
import argparse, pathlib, subprocess, sys, tempfile, re
import yaml, docx
from course import ROOT, CFG, hour_tag as _tag, unit_title
import slides
from docx.shared import Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

COL = CFG["colors"]
REF = ROOT / "templates" / "reference.docx"
LUA = ROOT / "templates" / "sheet.lua"
ORDER = ["sm", "kan", "diag", "th", "ana", "ft", "fs", "fa", "test"]

def split_fm(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m: raise ValueError("λείπει YAML front matter")
    return yaml.safe_load(m.group(1)), m.group(2)

def enrich(fm):
    t = CFG["doc_types"][fm["type"]]
    fm.setdefault("label", t["label"])
    fm.setdefault("student", t.get("student", False))
    if t.get("score"): fm.setdefault("score", 10)
    if "unit" in fm and "unit_title" not in fm:
        fm["unit_title"] = unit_title(fm["unit"])
    if isinstance(fm.get("unit"), list):               # ώρες ασφαλείας: unit: [1, 2] → «1-2»
        fm["unit"] = "-".join(map(str, fm["unit"]))
    fm.setdefault("pages_label", CFG["course"]["pages_label"])
    if not str(fm.get("book_pages") or "").strip(): fm.pop("book_pages", None)
    return fm

def hour_tag(fm):
    return _tag(fm["hour"])

def out_name(fm, who):
    t = CFG["doc_types"][fm["type"]]
    tag = hour_tag(fm)
    suf = f"-{fm['variant']}" if fm.get("variant") else ""   # πολλά έγγραφα ίδιου τύπου στην ίδια ώρα (π.χ. ana e1/e2, test a/b)
    if who == "k" and t["who"] == "m":                 # λύσεις φύλλου μαθητή
        return f"{tag}-k-{fm['type']}-lyseis{suf}"
    return f"{tag}-{t['who']}-{fm['type']}-{t['slug']}{suf}"

def pandoc(md_text, fm, out, mode, resdir):
    fm = dict(fm, mode=mode)
    stripe = CFG["doc_types"][fm["type"]].get("stripe")   # χρώμα λωρίδας από άλλον τύπο (χωρίς νέα χρώματα/στυλ)
    if stripe: fm["type"] = stripe
    if not str(fm.get("hour", "")).isdigit() and fm.get("hour"):
        fm["hour"] = "ασφαλείας Ε" + str(fm["hour"]).lstrip("Ee")   # E1 → «Ώρα ασφαλείας Ε1» με ελληνικό Ε
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write("---\n" + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False) + "---\n" + md_text)
        src = f.name
    subprocess.run(["pandoc", src, "-f", "markdown+task_lists-implicit_figures", "-o", str(out), "--columns=20",
                    "--resource-path", str(resdir), "--reference-doc", str(REF), "--lua-filter", str(LUA)], check=True)
    post(out, out.stem, fm.get("compact"))

def field(par, instr):
    for kind, text in (("begin", None), (None, instr), ("end", None)):
        r = OxmlElement("w:r")
        if kind:
            fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), kind); r.append(fc)
        else:
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {text} "; r.append(it)
        par._p.append(r)

def post(path, code, compact=None):
    d = docx.Document(str(path))
    if compact:                                  # front matter compact: πυκνότερο έντυπο (π.χ. σχέδιο μαθήματος)
        for st in d.styles:
            if st.type in (1, 3) and st.font is not None and st.name in ("Normal", "Body Text", "First Paragraph", "Compact", "Table", "Box Teacher", "Box Thymamai"):
                st.font.size = Pt(float(compact))
    for s in d.sections:                         # υποσέλιδο: όνομα αρχείου · σελίδα Χ/Υ
        p = s.footer.paragraphs[0]; p.text = ""
        r = p.add_run(f"{code}   ·   σελ. "); r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
        field(p, "PAGE"); p.add_run("/"); field(p, "NUMPAGES")
        for run in p.runs: run.font.size = Pt(8.5)
    for t in d.tables:                           # πίνακες: πλήρες πλάτος, χρωματιστή 1η γραμμή, χώρος γραφής
        tpr = t._tbl.tblPr
        w = tpr.find(qn("w:tblW"))
        if w is None: w = OxmlElement("w:tblW"); tpr.append(w)
        w.set(qn("w:type"), "pct"); w.set(qn("w:w"), "5000")
        for i, row in enumerate(t.rows):
            trpr = row._tr.get_or_add_trPr()
            trpr.append(OxmlElement("w:cantSplit"))
            empty = all(not c.text.strip() for c in row.cells)       # κενή γραμμή = χώρος γραφής/υπογραφής
            h = OxmlElement("w:trHeight"); h.set(qn("w:val"), "900" if (empty and i > 0) else "390"); h.set(qn("w:hRule"), "atLeast"); trpr.append(h)
            for c in row.cells:
                tcpr = c._tc.get_or_add_tcPr()
                if i == 0:                                   # shd πριν από vAlign (σειρά OOXML)
                    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), COL["table_head"]); tcpr.append(sh)
                va = OxmlElement("w:vAlign"); va.set(qn("w:val"), "center"); tcpr.append(va)
                for par in c.paragraphs:
                    par.paragraph_format.space_before = Pt(2); par.paragraph_format.space_after = Pt(2)
                    if i == 0:
                        for r in par.runs: r.font.bold = True
    d.save(str(path))

def to_pdf(files, outdir):
    if files:
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(outdir), *map(str, files)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def build_hour(folder, pdf=True):
    folder = pathlib.Path(folder).resolve()
    docs, syn, names = [], "", {}
    for md in sorted(folder.glob("*.md")):
        fm, body = split_fm(md.read_text(encoding="utf-8"))
        fm = enrich(fm)
        if fm["type"] == "syn": syn = body; continue
        if fm["type"] == "pres": continue              # παρουσίαση: build/slides.py (παρακάτω)
        if fm["type"] not in ORDER: raise SystemExit(f"{md.name}: ο τύπος «{fm['type']}» λείπει από το ORDER του build.py")
        nm = out_name(fm, "m")
        if nm in names: raise SystemExit(f"{md.name}: ίδιο όνομα εξόδου με το {names[nm]} (λείπει διαφορετικό variant;)")
        names[nm] = md.name
        docs.append((fm, body))
    made_p = slides.build_hour(folder, pdf=pdf)       # hNN-pres.md → pptx (καθηγητής) + pdf (μαθητής)
    if not docs:
        if not made_p: print(f"  (κανένα έντυπο στο {folder.name})")
        return made_p
    tag = hour_tag(docs[0][0])
    dm, dk = ROOT / "dist" / tag / "mathitis", ROOT / "dist" / tag / "kathigitis"
    dm.mkdir(parents=True, exist_ok=True); dk.mkdir(parents=True, exist_ok=True)
    made_m, made_k = [], []
    for fm, body in sorted(docs, key=lambda d: (ORDER.index(d[0]["type"]), d[0]["code"])):
        t = fm["type"]
        if fm.get("synopsi") and syn:
            body = syn.rstrip() + "\n\n" + body
        info = CFG["doc_types"][t]
        if info["who"] == "m":
            o = dm / f"{out_name(fm, 'm')}.docx"; pandoc(body, fm, o, "student", folder); made_m.append(o)
        if info["who"] == "k" or info.get("solutions"):
            o = dk / f"{out_name(fm, 'k')}.docx"; pandoc(body, fm, o, "teacher", folder); made_k.append(o)
    if pdf: to_pdf(made_m, dm); to_pdf(made_k, dk)
    for m in made_m + made_k: print("  ", m.relative_to(ROOT))
    return made_m + made_k + made_p

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folders", nargs="*"); ap.add_argument("--all", action="store_true"); ap.add_argument("--no-pdf", action="store_true")
    a = ap.parse_args()
    if not REF.exists():
        subprocess.run([sys.executable, str(ROOT / "build" / "make_reference.py")], check=True)
    folders = sorted({p.parent for p in (ROOT / "content").glob("*/h*/*.md")}) if a.all else a.folders
    for f in folders:
        print(f"[build] {f}"); build_hour(f, pdf=not a.no_pdf)
