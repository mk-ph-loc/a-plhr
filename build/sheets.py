"""Αρχεία Calc (.ods/.xlsx) από το δηλωτικό content/<ενότητα>/hNN/hNN-calc.yaml και ΜΙΑ πηγή δεδομένων
(μοντέλο στο checks/<ενότητα>.py: συνάρτηση f(stage, **args) → {κελί: τιμή ή «=τύπος»} και evaluate(τύπος, κελιά)):
ίδια δεδομένα με τους ελέγχους των φύλλων.
Χρήση: python3 build/sheets.py                 (όλες οι ώρες που έχουν hNN-calc.yaml)
       python3 build/sheets.py content/<ενότητα>/hNN (μόνο αυτές)
Έξοδος: dist/hNN/mathitis/hNN-m-calc-<όνομα>.ods + .xlsx (αρχεία εκκίνησης· ανεβαίνουν στα Έγγραφα eClass)
        dist/hNN/kathigitis/hNN-k-calc-<όνομα>.ods       (λύσεις· ΠΟΤΕ στα Έγγραφα)
Ροή: openpyxl → .xlsx (τύποι στη σύνταξη του αρχείου: αγγλικά ονόματα, «,» ανάμεσα στα ορίσματα)
     → soffice --convert-to ods (το LibreOffice ξαναϋπολογίζει) → .ods
     → (μαθητής) soffice ods → xlsx: το .xlsx που δίνεται έχει τις τιμές ήδη υπολογισμένες.
Επαλήθευση (σταματά με σφάλμα): το .ods ξαναδιαβάζεται μέσω LibreOffice (ods → xlsx) και το .xlsx απευθείας, με
openpyxl data_only: ΚΑΘΕ κελί με τύπο = evaluate() του ελεγκτή, ο τύπος υπάρχει ακόμα, κείμενα/αριθμοί σωστού τύπου,
κανένα κελί εκτός μοντέλου, όνομα φύλλου, μορφοποίηση (ή απουσία της), γραφήματα στο .ods, «τι θα γίνει αν» (what_if:
αλλάζει ένα κελί, ξαναϋπολογίζει το LibreOffice, συγκρίνεται με το evaluate() στο τροποποιημένο μοντέλο).
Το LibreOffice τρέχει με δικό του προφίλ (δεν συγκρούεται με άλλο soffice που τρέχει ταυτόχρονα).
"""
import copy, importlib.util, pathlib, re, shutil, subprocess, sys, tempfile, zipfile
import yaml
from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import range_boundaries, get_column_letter
from course import ROOT

NAME = re.compile(r"^(h(?:\d\d|e\d))-(m|k)-calc-[a-z0-9-]+$")
errors = []
def err(m): errors.append(m); print("  ✗", m)

# ---------------------------------------------------------------- μοντέλο (μία πηγή)
_mods = {}
def model_fn(spec):
    path = ROOT / spec["module"]
    if path not in _mods:
        sys.path.insert(0, str(ROOT / "build"))
        s = importlib.util.spec_from_file_location("calc_model_" + re.sub(r"\W", "_", path.stem), path)
        m = importlib.util.module_from_spec(s); s.loader.exec_module(m); _mods[path] = m
    m = _mods[path]
    return getattr(m, spec["function"]), m.evaluate

def model_cells(fn, f):
    """Τα κελιά του αρχείου: ό,τι δίνει το μοντέλο για το στάδιο, χωρίς τύπους αν formulas: false."""
    kw = dict(f.get("args") or {}); kw.update({k: f[k] for k in ("cost",) if k in f})   # επιπλέον ορίσματα του μοντέλου
    s = fn(f["stage"], **kw)
    if not f.get("formulas", True):
        s = {a: v for a, v in s.items() if not (isinstance(v, str) and v.startswith("="))}
    return s

def is_formula(v): return isinstance(v, str) and v.startswith("=")

def file_syntax(fm):
    """Σύνταξη αρχείου (OOXML): «;» → «,» έξω από τα εισαγωγικά. Το Calc τα δείχνει με τις ρυθμίσεις του σταθμού."""
    return "".join(p if i % 2 else p.replace(";", ",") for i, p in enumerate(re.split(r'("[^"]*")', fm)))

def addr_range(rng):
    c1, r1, c2, r2 = range_boundaries(rng)
    return [f"{get_column_letter(c)}{r}" for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)]

# ---------------------------------------------------------------- γράψιμο
THIN = Side(style="thin", color="000000")

def write_xlsx(cells, f, sheet, path):
    wb = Workbook(); ws = wb.active; ws.title = sheet
    for a, v in cells.items():
        ws[a] = file_syntax(v) if is_formula(v) else v
    st = f.get("style") or {}
    if st == "none": st = {}
    for rng in st.get("merge", []): ws.merge_cells(rng)
    for rng in st.get("bold", []):
        for a in addr_range(rng): ws[a].font = Font(name="Calibri", size=11, bold=True)   # με όνομα: αλλιώς το LO βάζει serif
    for rng, color in (st.get("fill") or {}).items():
        for a in addr_range(rng): ws[a].fill = PatternFill("solid", fgColor=str(color))
    for rng in st.get("wrap", []):
        for a in addr_range(rng): ws[a].alignment = Alignment(wrap_text=True, vertical="center")
    for rng in st.get("borders", []):
        for a in addr_range(rng): ws[a].border = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
    for col, wd in (st.get("widths") or {}).items():
        for c in range(range_boundaries(f"{col.split(':')[0]}1")[0], range_boundaries(f"{col.split(':')[-1]}1")[0] + 1):
            ws.column_dimensions[get_column_letter(c)].width = wd
    for ch in f.get("charts", []):
        c = BarChart() if ch["type"] == "col" else PieChart()
        if ch["type"] == "col": c.type = "col"; c.legend = None
        c.title = ch["title"]
        c1, r1, c2, r2 = range_boundaries(ch["data"])
        c.add_data(Reference(ws, min_col=c1, min_row=r1, max_col=c2, max_row=r2), titles_from_data=True,
                   from_rows=bool(ch.get("rows")))
        k1, q1, k2, q2 = range_boundaries(ch["categories"])
        c.set_categories(Reference(ws, min_col=k1, min_row=q1, max_col=k2, max_row=q2))
        ws.add_chart(c, ch["anchor"])
    wb.save(path)

PROFILE = pathlib.Path(tempfile.gettempdir()) / "bg-sheets-lo-profile"
def lo(src, fmt, outdir):
    """soffice --convert-to με δικό του προφίλ· γυρίζει το νέο αρχείο."""
    outdir.mkdir(parents=True, exist_ok=True)
    flt = {"ods": "ods", "xlsx": "xlsx:Calc MS Excel 2007 XML"}[fmt]
    r = subprocess.run(["soffice", f"-env:UserInstallation={PROFILE.as_uri()}", "--headless", "--convert-to", flt,
                        "--outdir", str(outdir), str(src)], capture_output=True, text=True, timeout=240)
    out = outdir / (pathlib.Path(src).stem + "." + fmt)
    if r.returncode or not out.exists(): raise SystemExit(f"soffice: αποτυχία μετατροπής {src} → {fmt}\n{r.stderr}")
    return out

# ---------------------------------------------------------------- επαλήθευση
def same(a, b):
    if isinstance(b, bool) or isinstance(a, bool): return a == b
    if isinstance(b, (int, float)): return isinstance(a, (int, float)) and abs(a - b) < 1e-9
    return a == b

def verify_values(xlsx, cells, evaluate, sheet, label):
    """Σύγκριση κάθε κελιού του αρχείου (μέσω openpyxl) με το μοντέλο· γυρίζει πλήθος κελιών με τύπο."""
    wv = load_workbook(xlsx, data_only=True); wf = load_workbook(xlsx)
    if wv.sheetnames != [sheet]: err(f"{label}: φύλλα {wv.sheetnames}, αναμενόταν [{sheet!r}]")
    sv, sf = wv[wv.sheetnames[0]], wf[wf.sheetnames[0]]
    nform = 0
    for a, v in cells.items():
        got, raw = sv[a].value, sf[a].value
        if is_formula(v):
            want = evaluate(v, cells); nform += 1
            if not same(got, want): err(f"{label}: {a} {v} → αρχείο {got!r}, ελεγκτής {want!r}")
            if not (isinstance(raw, str) and raw.replace(" ", "") == file_syntax(v).replace(" ", "")):
                err(f"{label}: {a}: ο τύπος στο αρχείο είναι {raw!r}, αναμενόταν {file_syntax(v)!r}")
        else:
            if isinstance(v, str) and not isinstance(got, str): err(f"{label}: {a}: κείμενο «{v}» διαβάστηκε ως {type(got).__name__} {got!r}")
            elif isinstance(v, (int, float)) and (isinstance(got, (bool, str)) or got is None): err(f"{label}: {a}: αριθμός {v} διαβάστηκε ως {got!r}")
            elif not same(got, v): err(f"{label}: {a}: αρχείο {got!r}, μοντέλο {v!r}")
    extra = [c.coordinate for row in sv.iter_rows() for c in row if c.value is not None and c.coordinate not in cells]
    if extra: err(f"{label}: κελιά εκτός μοντέλου: {extra}")
    return nform, sv

def verify_style(sv, f, label):
    st = f.get("style") or "none"
    if st == "none":
        if sv.merged_cells.ranges: err(f"{label}: έχει συγχωνεύσεις {list(map(str, sv.merged_cells.ranges))}, ενώ δηλώνεται χωρίς μορφοποίηση")
        for row in sv.iter_rows():
            for c in row:
                if c.font and c.font.b: err(f"{label}: {c.coordinate} έντονο, ενώ δηλώνεται χωρίς μορφοποίηση"); return
                if c.fill and c.fill.fill_type == "solid": err(f"{label}: {c.coordinate} χρώμα παρασκηνίου χωρίς δήλωση"); return
                if c.border and any(getattr(c.border, s).style for s in ("left", "right", "top", "bottom")):
                    err(f"{label}: {c.coordinate} περίγραμμα χωρίς δήλωση"); return
        return
    merged = {str(r) for r in sv.merged_cells.ranges}
    for rng in st.get("merge", []):
        if rng not in merged: err(f"{label}: λείπει η συγχώνευση {rng} (υπάρχουν {sorted(merged)})")
    for rng in st.get("bold", []):
        for a in addr_range(rng):
            if not sv[a].font.b: err(f"{label}: {a} όχι έντονο")
    for rng, color in (st.get("fill") or {}).items():
        for a in addr_range(rng):
            rgb = str(sv[a].fill.fgColor.rgb or "")
            if sv[a].fill.fill_type != "solid" or not rgb.upper().endswith(str(color).upper()): err(f"{label}: {a} χρώμα {rgb}, αναμενόταν {color}")
    for rng in st.get("wrap", []):
        for a in addr_range(rng):
            if not sv[a].alignment.wrap_text: err(f"{label}: {a} χωρίς αναδίπλωση")
    for rng in st.get("borders", []):
        for a in addr_range(rng):
            b = sv[a].border
            if not all(getattr(b, s).style for s in ("left", "right", "top", "bottom")): err(f"{label}: {a} χωρίς περίγραμμα σε όλες τις πλευρές")
    for col, wd in (st.get("widths") or {}).items():
        for c in range(range_boundaries(f"{col.split(':')[0]}1")[0], range_boundaries(f"{col.split(':')[-1]}1")[0] + 1):
            got = next((d.width for d in sv.column_dimensions.values() if d.min and d.max and d.min <= c <= d.max), None)  # ομάδες στηλών <col min max>
            if abs((got or 0) - wd) > 1: err(f"{label}: πλάτος στήλης {get_column_letter(c)} {got}, αναμενόταν {wd}")

def verify_charts(ods, f, label):
    want = [{"col": "chart:bar", "pie": "chart:circle"}[c["type"]] for c in f.get("charts", [])]
    got = []
    with zipfile.ZipFile(ods) as z:
        for n in sorted(z.namelist()):
            if re.fullmatch(r"Object \d+/content\.xml", n):
                m = re.search(r'<chart:chart[^>]*chart:class="([^"]+)"', z.read(n).decode("utf-8"))
                if m: got.append(m.group(1))
    if sorted(got) != sorted(want): err(f"{label}: γραφήματα {got}, αναμενόταν {want}")
    return len(got)

def verify_order(sv, mod, label):
    """Προαιρετικό: αν το μοντέλο ορίζει CLASSES/FIRST_ROW, οι γραμμές FIRST_ROW… έχουν στη στήλη A τη σειρά του."""
    if not hasattr(mod, "CLASSES"): return
    got = [sv[f"A{mod.FIRST_ROW + i}"].value for i in range(len(mod.CLASSES))]
    if got != [c[0] for c in mod.CLASSES]: err(f"{label}: σειρά τμημάτων {got}, αναμενόταν {[c[0] for c in mod.CLASSES]}")

# ---------------------------------------------------------------- ώρα
def build_hour(y, tmp):
    tag = y.parent.name
    spec = yaml.safe_load(y.read_text(encoding="utf-8"))
    fn, evaluate = model_fn(spec["model"]); mod = _mods[ROOT / spec["model"]["module"]]
    sheet = spec.get("sheet", "Φύλλο1")
    if len(sheet) > 31 or re.search(r"[\\/?*\[\]:]", sheet): raise SystemExit(f"{y.name}: μη έγκυρο όνομα φύλλου «{sheet}»")
    made, stats = [], {"formulas": 0, "cells": 0, "what_if": 0, "charts": 0}
    for f in spec["files"]:
        m = NAME.match(f["name"])
        if not m or m.group(1) != tag: raise SystemExit(f"{y.name}: όνομα «{f['name']}» ≠ {tag}-<m|k>-calc-<όνομα> (λατινικά πεζά)")
        who = m.group(2)
        formats = f.get("formats") or (["ods", "xlsx"] if who == "m" else ["ods"])
        outdir = ROOT / "dist" / tag / ("mathitis" if who == "m" else "kathigitis"); outdir.mkdir(parents=True, exist_ok=True)
        cells = model_cells(fn, f)
        if not f.get("formulas", True) and any(is_formula(v) for v in cells.values()): raise SystemExit("formulas: false με τύπους")
        w = tmp / tag / f["name"]; w.mkdir(parents=True, exist_ok=True)
        src = w / f"{f['name']}.xlsx"; write_xlsx(cells, f, sheet, src)
        ods = lo(src, "ods", w / "ods")
        outs = {"ods": outdir / ods.name}; shutil.copyfile(ods, outs["ods"])
        if "xlsx" in formats:
            x = lo(outs["ods"], "xlsx", w / "xlsx"); outs["xlsx"] = outdir / x.name; shutil.copyfile(x, outs["xlsx"])
        # επαλήθευση: .ods μέσω LibreOffice, .xlsx απευθείας
        checks = [(lo(outs["ods"], "xlsx", w / "verify"), outs["ods"].name)] + ([(outs["xlsx"], outs["xlsx"].name)] if "xlsx" in outs else [])
        for xl, label in checks:
            n, sv = verify_values(xl, cells, evaluate, sheet, label)
            verify_style(sv, f, label); verify_order(sv, mod, label)
            stats["formulas"] += n; stats["cells"] += len(cells)
        stats["charts"] += verify_charts(outs["ods"], f, outs["ods"].name)
        for k, (case) in enumerate(f.get("what_if", [])):          # αλλάζει ένα δεδομένο → το LibreOffice ξαναϋπολογίζει
            mod_cells = {**cells, **case}
            wb = load_workbook(src); ws = wb.active
            for a, v in case.items(): ws[a] = v
            wi = w / f"wi{k}"; wi.mkdir(exist_ok=True); p = wi / f"{f['name']}-wi.xlsx"; wb.save(p)
            back = lo(lo(p, "ods", wi / "ods"), "xlsx", wi / "xlsx")
            n, _ = verify_values(back, mod_cells, evaluate, sheet, f"{outs['ods'].name} με {case}")
            stats["what_if"] += n
            print(f"   τι θα γίνει αν {case}: {n} κελιά με τύπο ίδια με τον ελεγκτή")
        for p in outs.values():
            made.append(p); print(f"   {p.relative_to(ROOT)}  ({p.stat().st_size:,} B)".replace(",", "."))
    # παλιά αρχεία Calc της ώρας που δεν δηλώνονται πια
    keep = set(made)
    for p in (ROOT / "dist" / tag).glob(f"*/{tag}-[mk]-calc-*"):
        if p not in keep: p.unlink(); print(f"   (διαγράφηκε το παλιό {p.relative_to(ROOT)})")
    return made, stats

def main(args):
    ys = [pathlib.Path(a).resolve() / f"{pathlib.Path(a).name}-calc.yaml" for a in args] if args else \
         sorted((ROOT / "content").glob("*/h*/h*-calc.yaml"))
    ys = [y for y in ys if y.exists()]
    if not ys: print("  (καμία ώρα με hNN-calc.yaml)"); return 0
    if not shutil.which("soffice"): raise SystemExit("χρειάζεται LibreOffice (soffice)")
    tot = {"formulas": 0, "cells": 0, "what_if": 0, "charts": 0}; files = 0
    with tempfile.TemporaryDirectory() as t:
        for y in ys:
            print(f"[sheets] {y.parent.relative_to(ROOT)}")
            made, st = build_hour(y, pathlib.Path(t)); files += len(made)
            for k in tot: tot[k] += st[k]
    print(f"[sheets] {files} αρχεία · επαλήθευση: {tot['cells']} κελιά, από αυτά {tot['formulas']} με τύπο, "
          f"{tot['what_if']} κελιά με τύπο σε «τι θα γίνει αν», {tot['charts']} γραφήματα")
    print("  ✓ όλα ίδια με τον ελεγκτή" if not errors else f"  {len(errors)} αποκλίσεις")
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
