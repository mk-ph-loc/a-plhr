"""Παρουσίαση ώρας: hNN-pres.md → PowerPoint (καθηγητής, με σημειώσεις) + PDF (μαθητής, χωρίς σημειώσεις).
Χρήση:
  python3 build/slides.py content/e2-diktya/h06          # μία ώρα
  python3 build/slides.py --all [--no-pdf]               # όλες οι ώρες που έχουν hNN-pres.md
(Καλείται και αυτόματα από το build/build.py.)
Έξοδος:
  dist/hNN/kathigitis/hNN-k-pres-parousiasi.pptx   επεξεργάσιμο, με speaker notes (ΠΟΤΕ στους μαθητές)
  dist/hNN/mathitis/hNN-m-pres-parousiasi.pdf      από το ίδιο pptx με LibreOffice headless (οι σημειώσεις δεν εξάγονται)
Σύμβαση πηγής: templates/slides-konvensia.md. Χρώματα, κεφαλίδα, γραμματοσειρά: course.yaml (colors, print).
"""
import argparse, pathlib, re, shutil, subprocess, sys, tempfile
import yaml
from PIL import Image, ImageFont
from pptx import Presentation
from pptx.util import Emu, Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from course import ROOT, CFG, hour_tag, unit_title

# ---------------------------------------------------------------- ρυθμίσεις
COL = CFG["colors"]; BOX = COL["boxes"]; DT = COL["doc_types"]
FONT = CFG["print"].get("font", "Calibri")
MONO = "Consolas"                          # Windows· στο Linux το LibreOffice βάζει ισοδύναμη monospace
W, H = 13.333, 7.5                          # 16:9 σε ίντσες
MX = 0.6                                    # πλευρικό περιθώριο
BODY_TOP, BODY_BOTTOM = 1.62, 6.78          # περιοχή σώματος (κάτω από τον τίτλο, πάνω από το υποσέλιδο)
MAX_BULLETS = 6
BODY_SIZES = [32, 30, 28]                   # σώμα: ξεκινά από 32 και μικραίνει ως το 28 (ελάχιστο για προβολή)
TABLE_SIZES = [28, 26, 24]                  # πίνακες: ελάχιστο 24
BIG_SIZES = [40, 36, 32, 28]                # αφόρμηση: μεγάλη ερώτηση

def rgb(h): return RGBColor.from_string(h.upper())
GREY, DARK = "595959", "1F1F1F"

# Τύπος διαφάνειας → (ετικέτα στην κεφαλίδα, γέμισμα, γραμμή, χρώμα τίτλου, στυλ περιγράμματος πλαισίου)
# Ίδιος χρωματικός κώδικας με τα έντυπα: μπλε θεωρία, πορτοκαλί δραστηριότητα, κίτρινο «σκέψου», πράσινο παράδειγμα.
KINDS = {
    "":         ("Θεωρία",        DT["th"]["fill"],          DT["th"]["line"],          COL["title"],    None),
    "title":    ("",              BOX["thymamai"]["fill"],   BOX["thymamai"]["line"],   COL["title"],    None),
    "question": ("Αφόρμηση",      BOX["info"]["fill"],       BOX["info"]["line"],       COL["title"],    "dot"),
    "activity": ("Δραστηριότητα", DT["ft"]["fill"],          DT["ft"]["line"],          COL["activity"], "solid"),
    "recap":    ("Θυμάμαι",       BOX["thymamai"]["fill"],   BOX["thymamai"]["line"],   COL["title"],    "thick"),
    "example":  ("Παράδειγμα",    BOX["paradeigma"]["fill"], BOX["paradeigma"]["line"], COL["title"],    "solid"),
}
FORBIDDEN = re.compile(r"\{\.ans|\{\.ok\}|\{q=")     # λύσεις/κωδικοί εντύπων δεν μπαίνουν σε διαφάνειες

# ---------------------------------------------------------------- μέτρηση κειμένου (για υπερχειλίσεις)
def _font_path(bold=False):
    if shutil.which("fc-match"):
        p = subprocess.run(["fc-match", "-f", "%{file}", "Carlito:bold" if bold else "Carlito"],
                           capture_output=True, text=True).stdout.strip()
        if p: return p
    return None
_FP = {b: _font_path(b) for b in (False, True)}
_FC = {}
def _font(size, bold):
    k = (size, bold)
    if k not in _FC:
        try: _FC[k] = ImageFont.truetype(_FP[bold], size * 10) if _FP[bold] else None
        except OSError: _FC[k] = None
    return _FC[k]

def text_width(runs, size):
    """Πλάτος σε pt μιας σειράς runs [(κείμενο, bold, italic, code)]."""
    w = 0.0
    for t, b, _, code in runs:
        f = _font(size, b)
        tw = (f.getlength(t) / 10) if f else len(t) * size * 0.5
        w += tw * (1.18 if code else 1.0)
    return w

def wrap_lines(runs, size, width_pt):
    """Πόσες γραμμές πιάνει μια παράγραφος σε πλάτος width_pt (αναδίπλωση ανά λέξη)."""
    words = []
    for t, b, i, c in runs:
        for part in re.split(r"(\s+)", t):
            if part: words.append((part, b, i, c))
    lines, cur = 1, 0.0
    for wd in words:
        ww = text_width([wd], size)
        if wd[0].isspace():
            cur += ww; continue
        if cur > 0 and cur + ww > width_pt:
            lines += 1; cur = ww
        else:
            cur += ww
    return lines

# ---------------------------------------------------------------- ανάλυση πηγής
def split_fm(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m: raise SystemExit("λείπει YAML front matter")
    return yaml.safe_load(m.group(1)), m.group(2)

INLINE = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\*[^*]+\*)")
def runs_of(s):
    """**έντονα**, *πλάγια*, `κώδικας`, 2^3^ → λίστα (κείμενο, bold, italic, code)."""
    out = []
    for part in INLINE.split(s):
        if not part: continue
        if part.startswith("**"): out.append((sup(part[2:-2]), True, False, False))
        elif part.startswith("`"): out.append((part[1:-1], False, False, True))
        elif part.startswith("*"): out.append((sup(part[1:-1]), False, True, False))
        else: out.append((sup(part), False, False, False))
    return out

def sup(t):
    return re.sub(r"\^([^^]+)\^", lambda m: m.group(1).translate(str.maketrans("0123456789n", "⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ")), t)

def plain(s): return sup(re.sub(r"\*\*|`|(?<!\*)\*(?!\*)", "", s))

def parse(body, src):
    """Σώμα → λίστα διαφανειών {title, kind, blocks, notes}. Μπλοκ: ('p'|'ul'|'ol', [γραμμές]), ('img', alt, path),
    ('table', γραμμές, βάρη στηλών), ('code', κείμενο)."""
    slides, errors = [], []
    for chunk in re.split(r"(?m)^## ", body)[1:]:
        head, _, rest = chunk.partition("\n")
        m = re.match(r"^(.*?)\s*(?:\{\.(\w+)\})?\s*$", head)
        title, kind = m.group(1).strip(), (m.group(2) or "")
        if kind not in KINDS: errors.append(f"«{title}»: άγνωστος τύπος {{.{kind}}} (επιτρέπονται: {', '.join('.' + k for k in KINDS if k)})")
        notes = []
        def take_notes(mm): notes.append(mm.group(1).strip()); return ""
        rest = re.sub(r"(?ms)^::: ?notes\s*\n(.*?)\n:::\s*$", take_notes, rest)
        if FORBIDDEN.search(rest): errors.append(f"«{title}»: λύσεις/κωδικοί ({{.ans}}, {{.ok}}, {{q=}}) δεν επιτρέπονται σε διαφάνεια")
        blocks, lines, i = [], rest.split("\n"), 0
        while i < len(lines):
            ln = lines[i].rstrip()
            if not ln.strip() or ln.strip() == ":::": i += 1; continue
            if ln.startswith("```"):
                j = i + 1; code = []
                while j < len(lines) and not lines[j].startswith("```"): code.append(lines[j]); j += 1
                blocks.append(("code", "\n".join(code))); i = j + 1; continue
            im = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)", ln.strip())
            if im:
                p = (src.parent / im.group(2)).resolve()
                if not p.exists(): errors.append(f"«{title}»: λείπει η εικόνα {im.group(2)}")
                blocks.append(("img", im.group(1), p)); i += 1; continue
            if ln.startswith("|"):
                rows = []
                while i < len(lines) and lines[i].startswith("|"):
                    rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
                weights = [1] * len(rows[0])
                if len(rows) > 1 and all(re.fullmatch(r":?-+:?", c) for c in rows[1] if c):
                    weights = [max(c.count("-"), 1) for c in rows[1]]     # ίδιος κανόνας με τα έντυπα: πλάτος = παύλες
                    aligns = ["c" if c.startswith(":") and c.endswith(":") else "l" for c in rows[1]]
                    rows = [rows[0]] + rows[2:]
                else: aligns = ["l"] * len(rows[0])
                blocks.append(("table", rows, weights, aligns)); continue
            for kind_, pat in (("ul", r"^[-*] "), ("ol", r"^\d+[.)] ")):
                if re.match(pat, ln):
                    items = []
                    while i < len(lines) and re.match(pat, lines[i]):
                        items.append(re.sub(pat, "", lines[i]).strip()); i += 1
                    blocks.append((kind_, items)); break
            else:
                para = []
                while i < len(lines) and lines[i].strip() and not re.match(r"^([-*] |\d+[.)] |\||!\[|```|:::)", lines[i]):
                    para.append(lines[i].strip()); i += 1
                blocks.append(("p", [" ".join(para)]))
        nb = sum(len(b[1]) for b in blocks if b[0] in ("ul", "ol"))
        if nb > MAX_BULLETS: errors.append(f"«{title}»: {nb} κουκκίδες (μέγιστο {MAX_BULLETS}): χώρισε σε δύο διαφάνειες")
        slides.append({"title": title, "kind": kind, "blocks": blocks, "notes": "\n\n".join(notes)})
    if not slides: errors.append("καμία διαφάνεια (κάθε διαφάνεια ξεκινά με «## Τίτλος»)")
    return slides, errors

# ---------------------------------------------------------------- σχεδίαση
def shape_box(slide, x, y, w, h, fill=None, line=None, width=1.0, dash=None):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.shadow.inherit = False
    if fill: s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    else: s.fill.background()
    if line:
        s.line.color.rgb = rgb(line); s.line.width = Pt(width)
        if dash: s.line.dash_style = dash
    else: s.line.fill.background()
    s.text_frame.text = ""
    return s

def textbox(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP, inset=0.08):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(inset); tf.margin_top = tf.margin_bottom = Inches(0.04)
    tf.auto_size = None
    return tf

def add_runs(p, runs, size, color=DARK, bold=None):
    for t, b, it, code in runs:
        r = p.add_run(); r.text = t
        f = r.font; f.size = Pt(size); f.bold = b if bold is None else bold; f.italic = it
        f.name = MONO if code else FONT; f.color.rgb = rgb(color)

def bullet(p, kind, size, level_indent=0.45):
    """Κουκκίδα ή αρίθμηση με κρεμαστή εσοχή."""
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(Inches(level_indent))); pPr.set("indent", str(-Inches(level_indent)))
    for tag in ("a:buNone", "a:buChar", "a:buAutoNum"):
        for e in pPr.findall(qn(tag)): pPr.remove(e)
    clr = OxmlElement("a:buClr"); sc = OxmlElement("a:srgbClr"); sc.set("val", COL["title"]); clr.append(sc); pPr.append(clr)
    if kind == "ul":
        bf = OxmlElement("a:buFont"); bf.set("typeface", "Arial"); pPr.append(bf)
        b = OxmlElement("a:buChar"); b.set("char", "•")
    else:
        b = OxmlElement("a:buAutoNum"); b.set("type", "arabicPeriod")
    pPr.append(b)

def text_height(blocks, size, width_in):
    """Ύψος (ίντσες) ομάδας μπλοκ κειμένου σε μέγεθος size."""
    h = 0.0
    for b in blocks:
        if b[0] == "code":
            n = len(b[1].split("\n")); cs = size - 6
            h += n * cs * 1.2 / 72 + 0.25 + 0.1
            continue
        ind = 0.45 if b[0] in ("ul", "ol") else 0
        for it in b[1]:
            n = wrap_lines(runs_of(it), size, (width_in - 0.16 - ind) * 72)
            h += n * size * 1.2 / 72 + size * 0.35 / 72
    return h + 0.1

def draw_text(slide, blocks, x, y, w, h, size, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    """Παράγραφοι/λίστες σε ένα πλαίσιο κειμένου· ο κώδικας σε ξεχωριστό γκρι πλαίσιο."""
    cur_y, groups, g = y, [], []
    for b in blocks:
        if b[0] == "code":
            if g: groups.append(("t", g)); g = []
            groups.append(("c", b))
        else: g.append(b)
    if g: groups.append(("t", g))
    if len(groups) == 1 and groups[0][0] == "t":
        _text_group(slide, groups[0][1], x, y, w, h, size, align, anchor); return
    for kind, gb in groups:
        if kind == "t":
            hh = text_height(gb, size, w)
            _text_group(slide, gb, x, cur_y, w, hh, size, align, MSO_ANCHOR.TOP); cur_y += hh
        else:
            cs = size - 6; n = len(gb[1].split("\n")); hh = n * cs * 1.2 / 72 + 0.25
            shape_box(slide, x, cur_y, w, hh, "F2F2F2", "7F7F7F", 1)
            tf = textbox(slide, x, cur_y, w, hh, MSO_ANCHOR.MIDDLE, inset=0.2)
            for k, line in enumerate(gb[1].split("\n")):
                p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                add_runs(p, [(line, False, False, True)], cs)
            cur_y += hh + 0.1

def _text_group(slide, blocks, x, y, w, h, size, align, anchor):
    tf = textbox(slide, x, y, w, h, anchor)
    first = True
    for b in blocks:
        for it in b[1]:
            p = tf.paragraphs[0] if first else tf.add_paragraph(); first = False
            p.alignment = align; p.space_before = Pt(size * 0.35); p.line_spacing = 1.0
            if b[0] in ("ul", "ol"): bullet(p, b[0], size)
            add_runs(p, runs_of(it), size)

def cell_border(cell, color, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        ln = OxmlElement(tag); ln.set("w", str(Pt(1.25))); ln.set("cap", "flat"); ln.set("cmpd", "sng"); ln.set("algn", "ctr")
        sf = OxmlElement("a:solidFill"); c = OxmlElement("a:srgbClr"); c.set("val", color); sf.append(c); ln.append(sf)
        d = OxmlElement("a:prstDash"); d.set("val", "solid"); ln.append(d)
        tcPr.append(ln)
    sf = OxmlElement("a:solidFill"); c = OxmlElement("a:srgbClr"); c.set("val", fill); sf.append(c); tcPr.append(sf)

def table_layout(rows, weights, w, size):
    cw = [w * x / sum(weights) for x in weights]
    hs = []
    for r in rows:
        n = max(wrap_lines(runs_of(c), size, (cw[j] - 0.2) * 72) for j, c in enumerate(r))
        hs.append(n * size * 1.2 / 72 + 0.16)
    return cw, hs

def draw_table(slide, b, x, y, w, size):
    rows, weights, aligns = b[1], b[2], b[3]
    cw, hs = table_layout(rows, weights, w, size)
    gt = slide.shapes.add_table(len(rows), len(cw), Inches(x), Inches(y), Inches(w), Inches(sum(hs)))
    tbl = gt.table
    tblPr = tbl._tbl.tblPr
    for a in ("firstRow", "bandRow"): tblPr.set(a, "0")
    st = tblPr.find(qn("a:tableStyleId"))
    if st is not None: tblPr.remove(st)
    for j, cwj in enumerate(cw): tbl.columns[j].width = Inches(cwj)
    for i, r in enumerate(rows):
        tbl.rows[i].height = Inches(hs[i])
        for j in range(len(cw)):
            c = tbl.cell(i, j); txt = r[j] if j < len(r) else ""
            c.margin_left = c.margin_right = Inches(0.1); c.margin_top = c.margin_bottom = Inches(0.05)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = c.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER if aligns[j] == "c" else PP_ALIGN.LEFT
            add_runs(p, runs_of(txt), size, bold=True if i == 0 else None)
            cell_border(c, COL["table_line"], COL["table_head"] if i == 0 else "FFFFFF")
    return sum(hs)

def draw_image(slide, path, x, y, w, h):
    """Εικόνα χωρίς παραμόρφωση: χωρά στο πλαίσιο και κεντράρεται."""
    with Image.open(path) as im: iw, ih = im.size
    s = min(w / iw, h / ih); pw, ph = iw * s, ih * s
    slide.shapes.add_picture(str(path), Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))

def fit(sizes, need):
    """Το μεγαλύτερο μέγεθος για το οποίο need(size) == True· αλλιώς το μικρότερο και False."""
    for s in sizes:
        if need(s): return s, True
    return sizes[-1], False

def layout_body(slide, sd, x, y, w, h, warn):
    blocks = sd["blocks"]
    texts = [b for b in blocks if b[0] in ("p", "ul", "ol", "code")]
    imgs = [b for b in blocks if b[0] == "img"]
    tabs = [b for b in blocks if b[0] == "table"]
    big = sd["kind"] == "question"
    if big and not imgs and not tabs:                      # αφόρμηση: μεγάλη κεντραρισμένη ερώτηση
        size, ok = fit(BIG_SIZES, lambda s: text_height(texts, s, w) <= h)
        if not ok: warn(f"«{sd['title']}»: το κείμενο δεν χωρά ούτε σε {size}pt")
        draw_text(slide, texts, x, y, w, h, size, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE); return
    if imgs and not tabs:
        with Image.open(imgs[0][2]) as im: ratio = im.size[0] / im.size[1]
        if texts and ratio < 1.6:                           # ψηλή εικόνα: κείμενο αριστερά, εικόνα δεξιά
            tw = w * 0.55
            size, ok = fit(BODY_SIZES, lambda s: text_height(texts, s, tw) <= h)
            if not ok: warn(f"«{sd['title']}»: το κείμενο δεν χωρά ούτε σε {size}pt")
            draw_text(slide, texts, x, y, tw, h, size, anchor=MSO_ANCHOR.MIDDLE)
            for k, b in enumerate(imgs):
                ih = h / len(imgs); draw_image(slide, b[2], x + tw + 0.3, y + k * ih, w - tw - 0.3, ih - 0.1)
            return
        # φαρδιά εικόνα: κείμενο πάνω, εικόνα από κάτω στο υπόλοιπο ύψος (τουλάχιστον το 45%)
        th = 0.0; size = BODY_SIZES[0]
        if texts:
            size, ok = fit(BODY_SIZES, lambda s: text_height(texts, s, w) <= h * 0.55)
            if not ok: warn(f"«{sd['title']}»: πολύ κείμενο για διαφάνεια με εικόνα")
            th = min(text_height(texts, size, w), h * 0.55)
            draw_text(slide, texts, x, y, w, th, size)
        ih = (h - th - 0.1) / len(imgs)
        for k, b in enumerate(imgs): draw_image(slide, b[2], x, y + th + 0.1 + k * ih, w, ih - 0.05)
        return
    if tabs:                                                # κείμενο (πριν/μετά) + πίνακες, στοιβαγμένα
        order = [b for b in blocks if b[0] != "img"]
        def total(ts, s):
            t = 0.0
            for b in order:
                t += (sum(table_layout(b[1], b[2], w, ts)[1]) + 0.2) if b[0] == "table" else text_height([b], s, w)
            return t
        combos = [(ts, s) for ts in TABLE_SIZES for s in BODY_SIZES if s >= ts]
        best = next(((ts, s) for ts, s in combos if total(ts, s) <= h), None)
        if best is None:
            best = (TABLE_SIZES[-1], BODY_SIZES[-1]); warn(f"«{sd['title']}»: ο πίνακας/κείμενο δεν χωρά ούτε σε {best[0]}pt")
        ts, s = best; cy = y
        for b in order:
            if b[0] == "table": cy += draw_table(slide, b, x, cy, w, ts) + 0.2
            else:
                hh = text_height([b], s, w); draw_text(slide, [b], x, cy, w, hh, s); cy += hh
        if imgs: warn(f"«{sd['title']}»: εικόνα μαζί με πίνακα δεν υποστηρίζεται· η εικόνα παραλείπεται")
        return
    size, ok = fit(BODY_SIZES, lambda s: text_height(texts, s, w) <= h)
    if not ok: warn(f"«{sd['title']}»: το κείμενο δεν χωρά ούτε σε {size}pt")
    draw_text(slide, texts, x, y, w, h, size)

def hour_label(fm):
    h = str(fm["hour"])
    return f"Ώρα {h}" if h.isdigit() else f"Ώρα ασφαλείας {h.upper().replace('E', 'Ε')}"

def chrome(slide, fm, kind, n, total):
    """Κεφαλίδα (σχολείο + είδος διαφάνειας), υποσέλιδο (ώρα, τίτλος, σελίδες βιβλίου, αριθμός)."""
    label, fill, line, _, _ = KINDS[kind]
    shape_box(slide, 0, 0, W, 0.42, fill)
    shape_box(slide, 0, 0, 0.14, 0.42, line)                       # παχιά αριστερή γραμμή, όπως στη λωρίδα εντύπων
    tf = textbox(slide, 0.3, 0.02, 9.6, 0.38, MSO_ANCHOR.MIDDLE)
    add_runs(tf.paragraphs[0], [(CFG["print"]["header"], False, False, False)], 13, GREY)
    if label:
        tf = textbox(slide, W - 3.3, 0.02, 3.0, 0.38, MSO_ANCHOR.MIDDLE)
        tf.paragraphs[0].alignment = PP_ALIGN.RIGHT
        add_runs(tf.paragraphs[0], [(label, True, False, False)], 15, line)
    ln = slide.shapes.add_connector(1, Inches(MX), Inches(H - 0.5), Inches(W - MX), Inches(H - 0.5))
    ln.line.color.rgb = rgb("BFBFBF"); ln.line.width = Pt(0.75)
    pages = f"  ·  {CFG['course']['pages_label']} {fm['book_pages']}" if fm.get("book_pages") else ""
    tf = textbox(slide, MX, H - 0.47, 10.5, 0.4, MSO_ANCHOR.MIDDLE, inset=0)
    add_runs(tf.paragraphs[0], [(f"{hour_label(fm)}  ·  {fm['title']}{pages}", False, False, False)], 13, GREY)
    tf = textbox(slide, W - MX - 1.6, H - 0.47, 1.6, 0.4, MSO_ANCHOR.MIDDLE, inset=0)
    tf.paragraphs[0].alignment = PP_ALIGN.RIGHT
    add_runs(tf.paragraphs[0], [(f"{n} / {total}", True, False, False)], 14, GREY)

def title_slide(slide, fm, sd, warn):
    fill, line = KINDS["title"][1], KINDS["title"][2]
    shape_box(slide, 0, 1.25, W, 3.6, fill)
    shape_box(slide, 0, 1.25, 0.3, 3.6, line)
    tf = textbox(slide, 0.5, 0.55, W - 1, 0.6, MSO_ANCHOR.MIDDLE)
    u = fm.get("unit"); ut = unit_title(u)
    un = "-".join(map(str, u)) if isinstance(u, list) else u
    add_runs(tf.paragraphs[0], [(f"{hour_label(fm)}  ·  Ενότητα {un}: {ut}", True, False, False)], 24, line)
    title = sd["title"] or fm["title"]
    size, ok = fit([48, 44, 40, 36], lambda s: wrap_lines([(title, True, False, False)], s, (W - 1.6) * 72) <= 2)
    tf = textbox(slide, 0.8, 1.45, W - 1.6, 2.2, MSO_ANCHOR.MIDDLE)
    add_runs(tf.paragraphs[0], [(title, True, False, False)], size, COL["title"])
    sub = [b for b in sd["blocks"] if b[0] in ("p", "ul", "ol")]
    if sub:
        tf = textbox(slide, 0.8, 3.65, W - 1.6, 1.15, MSO_ANCHOR.TOP)
        first = True
        for b in sub:
            for it in b[1]:
                p = tf.paragraphs[0] if first else tf.add_paragraph(); first = False
                add_runs(p, runs_of(it), 28, DARK)
        if text_height(sub, 28, W - 1.6) > 1.25: warn(f"«{title}»: υπότιτλος πάνω από 2 γραμμές")
    imgs = [b for b in sd["blocks"] if b[0] == "img"]
    if imgs: draw_image(slide, imgs[0][2], 0.8, 5.0, W - 1.6, 1.75)
    else:
        tf = textbox(slide, 0.8, 5.2, W - 1.6, 1.4, MSO_ANCHOR.MIDDLE)
        add_runs(tf.paragraphs[0], [(CFG["course"]["school"], True, False, False)], 24, GREY)
        p = tf.add_paragraph()
        bp = f"  ·  {CFG['course']['pages_label']} {fm['book_pages']}" if fm.get("book_pages") else ""
        add_runs(p, [(f"{CFG['course']['title']}  ·  {CFG['course']['year']}{bp}", False, False, False)], 20, GREY)

def content_slide(slide, sd, warn):
    label, fill, line, tcol, border = KINDS[sd["kind"]]
    size, ok = fit([36, 32, 30], lambda s: wrap_lines(runs_of(sd["title"]), s, (W - 2 * MX) * 72) <= 1)
    if not ok: warn(f"«{sd['title']}»: ο τίτλος πιάνει 2 γραμμές· συντόμευσέ τον")
    tf = textbox(slide, MX, 0.55, W - 2 * MX, 0.85, MSO_ANCHOR.BOTTOM, inset=0)
    add_runs(tf.paragraphs[0], runs_of(sd["title"]), size, tcol, bold=True)
    ln = slide.shapes.add_connector(1, Inches(MX), Inches(1.44), Inches(W - MX), Inches(1.44))
    ln.line.color.rgb = rgb(line); ln.line.width = Pt(2.25)
    x, y, w, h = MX, BODY_TOP, W - 2 * MX, BODY_BOTTOM - BODY_TOP
    if border:                                            # πλαίσιο με το χρώμα και το περίγραμμα του εντύπου
        width, dash = {"thick": (3.0, None), "solid": (1.5, None), "dot": (2.25, MSO_LINE_DASH_STYLE.ROUND_DOT)}[border]
        shape_box(slide, x, y, w, h, fill, line, width, dash)
        shape_box(slide, x, y, 0.12, h, line)              # αριστερή παχιά γραμμή (όπως στα πλαίσια εντύπων)
        x, y, w, h = x + 0.35, y + 0.15, w - 0.6, h - 0.3
    layout_body(slide, sd, x, y, w, h, warn)

def set_notes(slide, text):
    if not text: return
    tf = slide.notes_slide.notes_text_frame
    paras = [p for p in text.split("\n") if p.strip()]
    for k, para in enumerate(paras):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        r = p.add_run(); r.text = plain(re.sub(r"^[-*] ", "• ", para.strip())); r.font.size = Pt(14); r.font.name = FONT

def build_pptx(src, out):
    fm, body = split_fm(src.read_text(encoding="utf-8"))
    if fm.get("type") != "pres": raise SystemExit(f"{src.name}: type ≠ pres")
    slides, errors = parse(body, src)
    if errors:
        for e in errors: print("  ✗", src.name, e)
        raise SystemExit(1)
    warns = []
    prs = Presentation(); prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    prs.core_properties.title = f"{hour_label(fm)} · {fm['title']}"
    prs.core_properties.author = CFG["course"]["school"]
    blank = prs.slide_layouts[6]
    for n, sd in enumerate(slides, 1):
        s = prs.slides.add_slide(blank)
        warn = lambda m, n=n: warns.append(f"διαφάνεια {n}: {m}")
        if sd["kind"] == "title": title_slide(s, fm, sd, warn)
        else: content_slide(s, sd, warn)
        chrome(s, fm, sd["kind"], n, len(slides))
        set_notes(s, sd["notes"])
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    for w in warns: print("  ⚠", w)
    return fm, len(slides)

def build_hour(folder, pdf=True):
    folder = pathlib.Path(folder).resolve()
    made = []
    for src in sorted(folder.glob("*-pres.md")):
        tag = hour_tag(split_fm(src.read_text(encoding="utf-8"))[0]["hour"])
        slug = CFG["doc_types"]["pres"]["slug"]
        dk, dm = ROOT / "dist" / tag / "kathigitis", ROOT / "dist" / tag / "mathitis"
        pptx = dk / f"{tag}-k-pres-{slug}.pptx"
        fm, n = build_pptx(src, pptx); made.append(pptx)
        if pdf:
            dm.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory() as t:      # LibreOffice: εξάγει μόνο τις διαφάνειες (όχι σημειώσεις)
                subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", t, str(pptx)],
                               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                o = dm / f"{tag}-m-pres-{slug}.pdf"
                shutil.move(pathlib.Path(t) / f"{pptx.stem}.pdf", o); made.append(o)
        for m in made[-2 if pdf else -1:]: print("  ", m.relative_to(ROOT), f"({n} διαφάνειες)")
    return made

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folders", nargs="*"); ap.add_argument("--all", action="store_true"); ap.add_argument("--no-pdf", action="store_true")
    a = ap.parse_args()
    folders = sorted({p.parent for p in (ROOT / "content").glob("*/h*/*-pres.md")}) if a.all else a.folders
    for f in folders:
        print(f"[slides] {f}"); build_hour(f, pdf=not a.no_pdf)
