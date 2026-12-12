"""Φτιάχνει το templates/reference.docx (στυλ εντύπων) από το προεπιλεγμένο του pandoc.
Εκτέλεση: python3 build/make_reference.py   (χρειάζεται pandoc και python-docx)
Αλλαγές κεφαλίδας/γραμματοσειράς: στο course.yaml (print:) και ξανατρέχεις το script.
"""
import subprocess, pathlib, yaml, copy
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER, WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from course import ROOT, CFG as ALL
cfg, C = ALL["print"], ALL["colors"]
base = ROOT / "templates" / "_pandoc-default.docx"
if not base.exists():
    subprocess.run(["pandoc", "-o", str(base), "--print-default-data-file", "reference.docx"], check=True)
d = docx.Document(str(base))
FONT, SIZE = cfg["font"], cfg["size"]
DARK = RGBColor(0x22, 0x22, 0x22)
TEXT_W = 21.0 - 2 * cfg["margin_cm"]          # πλάτος κειμένου σε cm (A4)

# ---- σελίδα
for s in d.sections:
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(cfg["margin_cm"])
    s.top_margin, s.bottom_margin = Cm(1.6), Cm(1.6)
    s.header_distance = s.footer_distance = Cm(0.8)

def font(st, size=None, bold=None, italic=None, color=DARK):
    st.font.name = FONT
    rpr = st.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), FONT)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    if size: st.font.size = Pt(size)
    if bold is not None: st.font.bold = bold
    if italic is not None: st.font.italic = italic
    if color is not None: st.font.color.rgb = color

def spacing(st, before=0, after=4, line=1.1):
    pf = st.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), line

def border(st_or_p, sides=("top", "left", "bottom", "right"), sz=8, val="single", color="444444", space=4):
    color = color or "444444"
    el = st_or_p.element if hasattr(st_or_p, "element") else st_or_p._p
    ppr = el.get_or_add_pPr()
    old = ppr.find(qn("w:pBdr"))
    if old is not None: ppr.remove(old)
    b = OxmlElement("w:pBdr")
    for side in ("top", "left", "bottom", "right"):
        if side in sides:
            e = OxmlElement(f"w:{side}")
            e.set(qn("w:val"), val); e.set(qn("w:sz"), str(sz)); e.set(qn("w:space"), str(space)); e.set(qn("w:color"), color)
            b.append(e)
    ppr.append(b)

def shade(st, fill):
    ppr = st.element.get_or_add_pPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), fill)
    ppr.append(sh)

class _S:
    def __init__(self, st): self.st = st
    def __getitem__(self, name):
        for x in self.st:
            if x.name == name or x.style_id == name.replace(" ", ""): return x
        raise KeyError(name)
    def __iter__(self): return iter(self.st)
    def add_style(self, *a): return self.st.add_style(*a)
S = _S(d.styles)
for name in ("Normal", "Body Text", "First Paragraph", "Compact"):
    font(S[name], SIZE); spacing(S[name], 0, 4)
spacing(S["Compact"], 0, 1)
font(S["Title"], 17, True, None, RGBColor.from_string(C["title"])); spacing(S["Title"], 0, 2); S["Title"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
font(S["Subtitle"], 11, False, True, RGBColor(0x44, 0x44, 0x44)); spacing(S["Subtitle"], 0, 6)
S["Subtitle"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
font(S["Heading 1"], 14, True, None, RGBColor.from_string(C["title"])); spacing(S["Heading 1"], 10, 4)
font(S["Heading 2"], 12.5, True, None, RGBColor.from_string(C["activity"])); spacing(S["Heading 2"], 7, 2)   # Δραστηριότητα / Ερώτηση
border(S["Heading 2"], ("bottom",), sz=8, color=C["activity_line"], space=1)
font(S["Heading 3"], SIZE, True, False, RGBColor.from_string(C["title"])); spacing(S["Heading 3"], 6, 2)
for h in ("Heading 1", "Heading 2", "Heading 3"):
    S[h].paragraph_format.keep_with_next = True
font(S["Table Caption"], 10, False, True)

def pstyle(name, base="Body Text"):
    st = S[name] if name in [s.name for s in S] else S.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    st.base_style = S[base]; st.quick_style = True
    return st

# Πλαίσια: ανοιχτό φόντο + χρωματιστό περίγραμμα (χρωματικός κώδικας, course.yaml → colors).
# Το είδος του περιγράμματος διαφέρει, ώστε να ξεχωρίζουν και σε ασπρόμαυρη εκτύπωση.
B = C["boxes"]
boxes = {
    "Box Thymamai":   dict(B["thymamai"],   val="single", sz=12),   # Θυμάμαι / θεωρία
    "Box Paradeigma": dict(B["paradeigma"], val="single", sz=8),    # Λυμένο παράδειγμα
    "Box Forfast":    dict(B["forfast"],    val="dashed", sz=8),    # Για τους γρήγορους
    "Box Info":       dict(B["info"],       val="dotted", sz=10),   # Ξέρεις ότι…
    "Box Teacher":    dict(B["teacher"],    val="double", sz=6),    # Σημείωση εκπαιδευτικού
    "Box Answer":     dict(B["answer"],     val="single", sz=6),    # Απάντηση (λύσεις)
    "Box Figure":     dict(fill="FFFFFF", line="FFFFFF", val="none", sz=0),  # σχήμα (κεντραρισμένο)
}
for name, o in boxes.items():
    st = pstyle(name); font(st, SIZE - 0.5); spacing(st, 0, 0, 1.1)
    if o["val"] != "none":
        border(st, sz=o["sz"], val=o["val"], space=5, color=o["line"]); shade(st, o["fill"])
    st.paragraph_format.left_indent = Cm(0.2); st.paragraph_format.right_indent = Cm(0.2)
    st.paragraph_format.keep_with_next = True; st.paragraph_format.keep_together = True   # το πλαίσιο δεν σπάει
S["Box Figure"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
font(S["Box Answer"], SIZE - 0.5, None, False, RGBColor.from_string(C["answer_text"]))

# Γραμμή απάντησης: tab με κουκκίδες ως το τέλος της γραμμής (δεν ενώνονται όπως τα περιγράμματα)
st = pstyle("Answer Line"); font(st, SIZE); spacing(st, 0, 0, 1.0)
st.paragraph_format.space_before = Pt(9)
st.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W - 0.05), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)

st = pstyle("Name Line"); font(st, SIZE - 0.5); spacing(st, 4, 2, 1.0)
for pos in (9.6, 13.6, TEXT_W - 0.05):
    st.paragraph_format.tab_stops.add_tab_stop(Cm(pos), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
st = pstyle("Score Line"); font(st, SIZE - 0.5, True); spacing(st, 4, 6, 1.0)
st.paragraph_format.left_indent = Cm(TEXT_W - 6.2)
st.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W - 1.6), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)

st = pstyle("MC Line"); font(st, SIZE); spacing(st, 1, 1, 1.1)
st.paragraph_format.keep_with_next = True   # οι επιλογές μένουν μαζί
st.paragraph_format.left_indent = Cm(0.4)
st.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W / 2), WD_TAB_ALIGNMENT.LEFT)

st = pstyle("Sheet Meta"); font(st, 10, True, False, RGBColor(0x22, 0x22, 0x22)); spacing(st, 0, 3)
for t_, col in C["doc_types"].items():                 # λωρίδα με το χρώμα του είδους εγγράφου
    st = pstyle(f"Meta {t_}", "Sheet Meta"); shade(st, col["fill"])
    border(st, ("left",), sz=36, color=col["line"], space=4)
    st.paragraph_format.left_indent = Cm(0.15)
# υπόμνημα χρωματικού κώδικα: [κείμενο]{.key-thymamai} κ.λπ.
for k, col in B.items():
    ks = S.add_style(f"Key {k}", WD_STYLE_TYPE.CHARACTER)
    ks.font.bold = True; ks.font.color.rgb = RGBColor.from_string(col["line"])
    rpr = ks.element.get_or_add_rPr(); sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), col["fill"]); rpr.append(sh)
# χαρακτήρας απάντησης (λύσεις καθηγητή)
cs = S.add_style("Answer Char", WD_STYLE_TYPE.CHARACTER)
cs.font.bold = True; cs.font.color.rgb = RGBColor.from_string(C["answer_text"])
st = pstyle("Small"); font(st, 9.5); spacing(st, 0, 2)

# ---- πίνακες: στυλ "Table" με πλέγμα
t = S["Table"]
tpr = t.element.find(qn("w:tblPr"))
if tpr is None:
    tpr = OxmlElement("w:tblPr"); t.element.append(tpr)
old = tpr.find(qn("w:tblBorders"))
if old is not None: tpr.remove(old)
tb = OxmlElement("w:tblBorders")
for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
    e = OxmlElement(f"w:{side}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "6"); e.set(qn("w:space"), "0"); e.set(qn("w:color"), C["table_line"])
    tb.append(e)
tpr.append(tb)
font(t, SIZE - 0.5)

# ---- κεφαλίδα (υποσέλιδο μπαίνει ανά έγγραφο από το build.py)
sec = d.sections[0]
hp = sec.header.paragraphs[0]
hp.text = ""
r = hp.add_run(cfg["header"]); r.font.size = Pt(9); r.font.name = FONT; r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
border(hp, ("bottom",), sz=4, color="999999", space=1)

out = ROOT / "templates" / "reference.docx"
d.save(str(out))
print("OK", out)
