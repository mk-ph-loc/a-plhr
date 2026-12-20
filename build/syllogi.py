"""Ενιαία PDF μαθητή: ΟΛΑ τα φύλλα τάξης (ft) και ΟΛΑ τα φύλλα σπιτιού (fs) σε ένα αρχείο το καθένα,
για όλο το μάθημα και ανά ενότητα, με εξώφυλλο, πίνακα περιεχομένων και σελιδοδείκτες (ενότητα → ώρα).

Χρήση: python3 build/syllogi.py          (το all.sh το τρέχει μετά το build.py)
Πηγή: dist/hNN/mathitis/hNN-m-<ft|fs>-*.pdf (μόνο κανονικές ώρες). Τίποτα από ΦΑ/τεστ/λύσεις/καθηγητή.
Έξοδος: dist/eclass/syllogi/<code>-m-ft-fylla-taxis[-eN].pdf, <code>-m-fs-fylla-spitiou[-eN].pdf
        + syllogi-eggrafa.zip (διαδρομή <φάκελος eClass>/syllogi/…, για «αποσυμπίεση» στα Έγγραφα).
"""
import io, re, sys, zipfile, pathlib

from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from course import ROOT, CFG, hour_tag

C = CFG["course"]; FOLDER = CFG.get("eclass", {}).get("folder", C["code"])
OUT = ROOT / "dist" / "eclass" / "syllogi"
LEAK = re.compile(r"-k-|-(fa|diag|sm|test)-|-lys[ei]")
KINDS = {"ft": ("fylla-taxis", "Φύλλα εργασίας τάξης"), "fs": ("fylla-spitiou", "Φύλλα εργασίας σπιτιού")}


def _font():
    for name, reg, bold in (("Carlito", "Carlito-Regular.ttf", "Carlito-Bold.ttf"),
                            ("DejaVu", "DejaVuSans.ttf", "DejaVuSans-Bold.ttf")):
        r = list(pathlib.Path("/usr/share/fonts").rglob(reg)); b = list(pathlib.Path("/usr/share/fonts").rglob(bold))
        if r and b:
            pdfmetrics.registerFont(TTFont(name, str(r[0]))); pdfmetrics.registerFont(TTFont(name + "-B", str(b[0])))
            return name
    sys.exit("✗ syllogi: χρειάζεται γραμματοσειρά Carlito ή DejaVu Sans (ελληνικά)")


FONT = _font()
W, H = A4
PER_PAGE = 34          # γραμμές πίνακα περιεχομένων ανά σελίδα


def hours():
    """[(unit, n, tag, title, pdf_ft|None, pdf_fs|None)] με τη σειρά του course.yaml (μόνο κανονικές ώρες)."""
    out = []
    for n, h in CFG["hours"].items():
        if not isinstance(n, int): continue
        tag = hour_tag(n); d = ROOT / "dist" / tag / "mathitis"
        pick = lambda k: next((p for p in sorted(d.glob(f"{tag}-m-{k}-*.pdf")) if not LEAK.search(p.name)), None)
        out.append((h.get("unit"), n, tag, h.get("title", tag), pick("ft"), pick("fs")))
    return out


def front(title, sub, rows):
    """Εξώφυλλο + πίνακας περιεχομένων. rows = [(επίπεδο 0|1, κείμενο, σελίδα)]."""
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=A4)
    c.setFillColorRGB(0.12, 0.3, 0.55); c.rect(0, H - 250, W, 250, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1); c.setFont(FONT + "-B", 26); c.drawString(50, H - 120, title)
    c.setFont(FONT, 16); c.drawString(50, H - 155, sub)
    c.setFont(FONT, 13); c.drawString(50, H - 190, f"{C['title']} · {C.get('year', '')}")
    c.setFillColorRGB(0.15, 0.15, 0.15); c.setFont(FONT, 12)
    y = H - 300
    for line in (C.get("school", ""), C.get("book", "")):
        if line: c.drawString(50, y, line); y -= 20
    c.drawString(50, y - 10, "Γράψε εδώ: Όνομα ………………………………………  Τμήμα ……………")
    c.setFont(FONT, 10); c.setFillColorRGB(0.4, 0.4, 0.4)
    c.drawString(50, 60, "Τα φύλλα είναι με τη σειρά των ωρών. Στο PDF υπάρχουν και σελιδοδείκτες ανά ενότητα και ώρα.")
    c.showPage()
    for i in range(0, len(rows), PER_PAGE):
        c.setFont(FONT + "-B", 18); c.setFillColorRGB(0.12, 0.3, 0.55); c.drawString(50, H - 70, "Περιεχόμενα")
        y = H - 110
        for lvl, text, page in rows[i:i + PER_PAGE]:
            c.setFillColorRGB(0.12, 0.3, 0.55) if lvl == 0 else c.setFillColorRGB(0.1, 0.1, 0.1)
            c.setFont(FONT + ("-B" if lvl == 0 else ""), 12 if lvl == 0 else 11)
            x = 50 if lvl == 0 else 66
            t = text if len(text) < 78 else text[:75] + "…"
            c.drawString(x, y, t)
            if page: c.drawRightString(W - 50, y, str(page))
            y -= 21 if lvl == 0 else 19
        c.setFont(FONT, 9); c.setFillColorRGB(0.4, 0.4, 0.4); c.drawRightString(W - 50, 40, "αριθμός = σελίδα του PDF")
        c.showPage()
    c.save(); buf.seek(0); return PdfReader(buf)


def build(kind, items, suffix, sub):
    """items = [(unit, n, tag, title, pdf)]· γράφει ένα PDF, επιστρέφει τη διαδρομή του ή None."""
    items = [i for i in items if i[4]]
    if not items: return None
    units = CFG["units"]
    rows, cur, readers = [], None, []
    for u, n, tag, title, pdf in items:
        if u != cur:
            rows.append([0, f"Ενότητα {u}: {units.get(u, {}).get('title', '')}", 0]); cur = u
        r = PdfReader(str(pdf)); readers.append((u, n, title, r))
        rows.append([1, f"{n:02d}. {title}", len(r.pages)])
    toc_pages = 1 + (len(rows) + PER_PAGE - 1) // PER_PAGE
    page = toc_pages + 1
    for row in rows:                                  # μήκη → αριθμοί σελίδων
        if row[0] == 1: ln = row[2]; row[2] = page; page += ln
    for i, row in enumerate(rows):                    # η ενότητα δείχνει την πρώτη της ώρα
        if row[0] == 0: row[2] = rows[i + 1][2]
    name, label = KINDS[kind]
    w = PdfWriter()
    for p in front(label, sub, rows).pages: w.add_page(p)
    w.add_outline_item("Περιεχόμενα", 1)
    cur, parent = None, None
    for (u, n, title, r) in readers:
        start = len(w.pages)
        for p in r.pages: w.add_page(p)
        if u != cur:
            parent = w.add_outline_item(f"Ενότητα {u}: {units.get(u, {}).get('title', '')}", start); cur = u
        w.add_outline_item(f"{n:02d}. {title}", start, parent=parent)
    w.add_metadata({"/Title": f"{label} · {C['title']}", "/Author": C.get("school", "")})
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{C['code']}-m-{kind}-{name}{suffix}.pdf"
    with open(out, "wb") as f: w.write(f)
    print(f"  dist/eclass/syllogi/{out.name}  ({len(items)} ώρες, {len(w.pages)} σελ., {out.stat().st_size / 1e6:.1f} MB)")
    return out


def main():
    hs = hours(); made = []
    for kind, idx in (("ft", 4), ("fs", 5)):
        all_items = [(u, n, t, ti, h[idx]) for h in hs for (u, n, t, ti) in [h[:4]]]
        made.append(build(kind, all_items, "", "Όλο το μάθημα"))
        for u in CFG["units"]:
            made.append(build(kind, [i for i in all_items if i[0] == u], f"-e{u}",
                              f"Ενότητα {u}: {CFG['units'][u].get('title', '')}"))
    made = [m for m in made if m]
    if not made: print("  (syllogi: κανένα φύλλο ft/fs στο dist)"); return
    with zipfile.ZipFile(OUT / "syllogi-eggrafa.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for p in made: z.write(p, f"{FOLDER}/syllogi/{p.name}")
    print(f"  dist/eclass/syllogi/syllogi-eggrafa.zip  ({len(made)} PDF)")


if __name__ == "__main__":
    main()
