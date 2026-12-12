"""Αρχεία Impress (.odp/.pptx) από το δηλωτικό content/<ενότητα>/hNN/hNN-imp.yaml και ΜΙΑ πηγή δεδομένων
(το checks/<ενότητα>.py του yaml → model.module: πίνακες, γραφήματα και αριθμοί στα κείμενα έρχονται από εκεί).
Χρήση: python3 build/decks.py                    (όλες οι ώρες που έχουν hNN-imp.yaml)
       python3 build/decks.py content/<ενότητα>/hNN (μόνο αυτές)
Έξοδος: dist/hNN/mathitis/hNN-m-imp-<όνομα>.odp + .pptx  (αρχεία εκκίνησης· ανεβαίνουν στα Έγγραφα eClass, ΚΑΙ το .pptx:
                                                          εξαίρεση από τον κανόνα «pptx μόνο καθηγητής», που αφορά την παρουσίαση pres)
        dist/hNN/kathigitis/hNN-k-imp-<όνομα>-lysi.odp    (λύσεις· ΠΟΤΕ στα Έγγραφα· formats: [odp, pdf] για να βγει και PDF)
Ροή: python-pptx → .pptx (16:9, Calibri, μία Κύρια διαφάνεια, μεγέθη/χρώματα στην Κύρια, ελληνικά κείμενα)
     → soffice --convert-to odp → διόρθωση .odp: μία Κύρια διαφάνεια για όλες (το LibreOffice φτιάχνει μία ανά διάταξη
       του pptx), στυλ Κύριας = μεγέθη/χρώματα της πηγής, αφαίρεση άμεσης μορφοποίησης ίδιας με την Κύρια (αλλιώς η
       αλλαγή στην «Προβολή → Κύρια διαφάνεια» της Ώρας 13 δεν θα άλλαζε τις διαφάνειες)· η σκόπιμη μορφοποίηση των
       «κακών» διαφανειών μένει.
Επαλήθευση (σταματά με σφάλμα), στο .pptx (python-pptx), στο .odp (XML) και στο .odp → .pptx του LibreOffice (round-trip):
πλήθος/σειρά διαφανειών, διατάξεις, κείμενα, τιμές πινάκων και γραφημάτων = μοντέλο, τύπος γραφήματος, σημειώσεις,
κινήσεις (πλήθος, εφέ, έναρξη), εναλλαγές (τύπος, «Μετά: Χ δευτερόλεπτα»), υποσέλιδο/αρίθμηση, μία Κύρια διαφάνεια και
χρώμα τίτλου της· κανόνες βιβλίου (σελ. 55-58): στα «καλά» αρχεία γράμματα ≥ 24pt τίτλοι / ≥ 18pt κείμενο (font_ok του
μοντέλου), ≤ 5 γραμμές, όχι κόκκινα σε μπλε / πράσινα σε κόκκινο, ≤ 1 κίνηση ανά διαφάνεια, όχι «τυχαία» εναλλαγή·
στα «κακά» (rules: bad) κάθε διαφάνεια έχει ΑΚΡΙΒΩΣ το λάθος που δηλώνει (flaw: font | contrast | lines | effects).
Το .odp ανοίγει στο LibreOffice: μετατρέπεται σε PDF με σελίδες = ορατές διαφάνειες.
Σύμβαση δηλωτικού: templates/README.md § 11. Το LibreOffice τρέχει με δικό του προφίλ.
"""
import copy, importlib.util, io, pathlib, re, shutil, subprocess, sys, tempfile, zipfile
import yaml
from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt
from course import ROOT

NAME = re.compile(r"^(h(?:\d\d|e\d))-(m|k)-imp-([a-z0-9-]+)$")
errors = []
def err(m): errors.append(m); print("  ✗", m)

# ---------------------------------------------------------------- σταθερές (βιβλίο σελ. 55-58)
MAX_LINES = 5                       # «πάνω από 5 γραμμές κουράζει» (4.5.2)
FONT = "Calibri"                    # σελ. 56: Arial/Calibri (στο LTSP: Carlito, ίδιες διαστάσεις)
MASTER = {"title": 40, "subtitle": 28, "outline1": 28, "outline2": 24, "outline3": 20}   # pt, όλα ≥ 24/18
MASTER_DISPLAY, MASTER_NAME = "Κύρια διαφάνεια", "Κύρια_20_διαφάνεια"
W, H = 12192000, 6858000            # 16:9 (33,867 × 19,05 cm)
CM = 360000
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS = {"draw": "urn:oasis:names:tc:opendocument:xmlns:drawing:1.0", "presentation": "urn:oasis:names:tc:opendocument:xmlns:presentation:1.0",
      "style": "urn:oasis:names:tc:opendocument:xmlns:style:1.0", "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
      "fo": "urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0", "table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
      "office": "urn:oasis:names:tc:opendocument:xmlns:office:1.0", "anim": "urn:oasis:names:tc:opendocument:xmlns:animation:1.0",
      "smil": "urn:oasis:names:tc:opendocument:xmlns:smil-compatible:1.0", "chart": "urn:oasis:names:tc:opendocument:xmlns:chart:1.0",
      "xlink": "http://www.w3.org/1999/xlink", "svg": "urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0"}
def A(pfx, name): return f"{{{NS[pfx]}}}{name}"

# εφέ εισόδου: όνομα στο yaml → (presetID, presetSubtype, φίλτρο PowerPoint, preset-id LibreOffice)
EFFECTS = {"appear": (1, 0, None, "ooo-entrance-appear"), "fade": (10, 0, "fade", "ooo-entrance-fade-in"),
           "wipe": (22, 4, "wipe(down)", "ooo-entrance-wipe"), "dissolve": (9, 0, "dissolve", "ooo-entrance-dissolve-in"),
           "wheel": (21, 1, "wheel(1)", "ooo-entrance-wheel"), "checkerboard": (5, 10, "checkerboard(across)", "ooo-entrance-checkerboard"),
           "blinds": (3, 10, "blinds(horizontal)", "ooo-entrance-venetian-blinds"), "box": (4, 16, "box(in)", "ooo-entrance-box")}
START = {"click": ("clickEffect", "on-click"), "with": ("withEffect", "with-previous"), "after": ("afterEffect", "after-previous")}
# εναλλαγές: όνομα στο yaml → (στοιχείο PowerPoint, smil:type που γράφει το LibreOffice)
TRANSITIONS = {"fade": ('<p:fade/>', "fade"), "wipe": ('<p:wipe dir="d"/>', "barWipe"), "dissolve": ('<p:dissolve/>', "dissolve"),
               "checker": ('<p:checker dir="horz"/>', "checkerBoardWipe"), "wheel": ('<p:wheel spokes="4"/>', "pinWheelWipe"),
               "random": ('<p:random/>', "random"), "cover": ('<p:cover dir="l"/>', "slideWipe"), "push": ('<p:push dir="l"/>', "pushWipe")}

# ---------------------------------------------------------------- μοντέλο (μία πηγή)
_mods = {}
def model(spec):
    path = ROOT / spec["module"]
    if path not in _mods:
        sys.path.insert(0, str(ROOT / "build"))
        s = importlib.util.spec_from_file_location("deck_model_" + re.sub(r"\W", "_", path.stem), path)
        m = importlib.util.module_from_spec(s); s.loader.exec_module(m); _mods[path] = m
    return _mods[path]

def context(mod):
    """Ό,τι μπορούν να γράφουν τα κείμενα του yaml ως {ΟΝΟΜΑ} / {ΟΝΟΜΑ[κλειδί]}: όλα τα ΚΕΦΑΛΑΙΑ του μοντέλου
    + PCT = ποσοστά πίτας (pie_percent, στρογγυλά) αν υπάρχουν TAXI και pie_percent."""
    ctx = {k: v for k, v in vars(mod).items() if k.isupper()}
    if hasattr(mod, "TAXI") and hasattr(mod, "pie_percent"):
        ctx["PCT"] = {t: round(mod.pie_percent(n)) for t, n in mod.TAXI.items()}
        assert all(abs(mod.pie_percent(n) - ctx["PCT"][t]) < 1e-9 for t, n in mod.TAXI.items()), "μη στρογγυλά ποσοστά"
    return ctx

def fmt(s, ctx):
    return str(s).format(**ctx) if isinstance(s, str) else s

def table_rows(t, ctx):
    data = ctx[t["data"]]
    suf = t.get("suffix", "")
    rows = [list(t["head"])] + [[str(k), f"{v}{suf}"] for k, v in data.items()]
    if t.get("total"): rows.append(["Σύνολο", f"{sum(data.values())}{suf}"])
    return rows

# ---------------------------------------------------------------- δηλωτικό: βάση + αλλαγές
def load_all():
    """{όνομα: (spec αρχείου, spec ώρας, yaml)} από ΟΛΑ τα hNN-imp.yaml (για «base» από άλλη ώρα)."""
    idx = {}
    for y in sorted((ROOT / "content").glob("*/h*/h*-imp.yaml")):
        spec = yaml.safe_load(y.read_text(encoding="utf-8")) or {}
        for f in spec.get("files", []):
            if f["name"] in idx: raise SystemExit(f"{y.name}: το {f['name']} δηλώνεται δύο φορές")
            idx[f["name"]] = (f, spec, y)
    return idx

DECK_KEYS = ("rules", "master", "footer")
def resolve(name, idx, seen=()):
    """Το τελικό deck ενός αρχείου: διαφάνειες της βάσης (αναδρομικά) + set / move / add, και ρυθμίσεις deck."""
    if name in seen: raise SystemExit(f"κυκλική αναφορά base: {' → '.join(seen + (name,))}")
    if name not in idx: raise SystemExit(f"base «{name}» δεν δηλώνεται σε κανένα hNN-imp.yaml")
    f, spec, y = idx[name]
    if "base" in f:
        deck = resolve(f["base"], idx, seen + (name,))
        deck = {**deck, "slides": copy.deepcopy(deck["slides"])}
    else:
        deck = {"slides": [], "rules": "good", "master": {}, "footer": None}
    for k in DECK_KEYS:
        if k in f: deck[k] = {**(deck.get(k) or {}), **f[k]} if isinstance(f[k], dict) else f[k]
    deck["slides"] += copy.deepcopy(f.get("slides", []))
    for n, upd in (f.get("set") or {}).items():                    # set: {αριθμός διαφάνειας: {κλειδιά}}
        if not 1 <= int(n) <= len(deck["slides"]): raise SystemExit(f"{name}: set {n}: δεν υπάρχει διαφάνεια {n}")
        deck["slides"][int(n) - 1].update(copy.deepcopy(upd))
    for mv in f.get("move") or []:                                  # move: [{from: 4, to: 3}]
        s = deck["slides"].pop(int(mv["from"]) - 1); deck["slides"].insert(int(mv["to"]) - 1, s)
    for a in copy.deepcopy(f.get("add", [])):                      # add: νέες διαφάνειες ή {copy: N, …} = Διπλασιασμός διαφάνειας N
        if "copy" in a:
            n = int(a.pop("copy"))
            if not 1 <= n <= len(deck["slides"]): raise SystemExit(f"{name}: copy {n}: δεν υπάρχει διαφάνεια {n}")
            a = {**copy.deepcopy(deck["slides"][n - 1]), **a}
        deck["slides"].append(a)
    deck["model"] = spec["model"]
    return deck

# ---------------------------------------------------------------- python-pptx
def set_runs(tf, size=None, color=None, explicit=False):
    """Κάθε run: γλώσσα el-GR, Calibri· μέγεθος/χρώμα ΜΟΝΟ αν δίνονται (αλλιώς από την Κύρια διαφάνεια)."""
    for p in tf.paragraphs:
        for r in p.runs:
            r._r.get_or_add_rPr().set("lang", "el-GR")
            r.font.name = FONT
            if size: r.font.size = Pt(size)
            if color: r.font.color.rgb = RGBColor.from_string(color)

def scale_x(el, k):
    for xfrm in el.iter(qn("a:xfrm")):
        off, ext = xfrm.find(qn("a:off")), xfrm.find(qn("a:ext"))
        if off is not None: off.set("x", str(round(int(off.get("x")) * k)))
        if ext is not None: ext.set("cx", str(round(int(ext.get("cx")) * k)))

GREEK = {"Click to edit Master title style": "Κάντε κλικ για να αλλάξετε τη μορφή του τίτλου",
         "Click to edit Master subtitle style": "Κάντε κλικ για να αλλάξετε τη μορφή του υπότιτλου",
         "Click to edit Master text styles": "Κάντε κλικ για να αλλάξετε τη μορφή του κειμένου",
         "Second level": "Δεύτερο επίπεδο", "Third level": "Τρίτο επίπεδο", "Fourth level": "Τέταρτο επίπεδο", "Fifth level": "Πέμπτο επίπεδο"}

def set_defrpr(el, sz=None, color=None):
    d = el.find(qn("a:defRPr"))
    if d is None: d = etree.SubElement(el, qn("a:defRPr"))
    if sz: d.set("sz", str(sz * 100))
    d.set("lang", "el-GR")
    for f in d.findall(qn("a:solidFill")): d.remove(f)
    if color:
        sf = etree.Element(qn("a:solidFill")); etree.SubElement(sf, qn("a:srgbClr")).set("val", color); d.insert(0, sf)
    for tag in ("a:latin",):
        for x in d.findall(qn(tag)): d.remove(x)
    lat = etree.SubElement(d, qn("a:latin")); lat.set("typeface", FONT)
    # σειρά παιδιών του defRPr: ln, fill, effect, highlight, uLnTx…, latin, ea, cs, sym…: το latin μετά το solidFill
    kids = list(d); d[:] = sorted(kids, key=lambda e: 0 if e.tag == qn("a:ln") else 1 if e.tag == qn("a:solidFill") else 2)

def new_presentation(deck):
    prs = Presentation()
    k = W / prs.slide_width
    prs.slide_width, prs.slide_height = Emu(W), Emu(H)
    keep = {"Title Slide", "Title and Content"}
    for l in list(prs.slide_layouts):
        if l.name not in keep: prs.slide_layouts.remove(l)
    m = prs.slide_master
    scale_x(m._element, k)
    for l in prs.slide_layouts: scale_x(l._element, k)
    tx = m._element.find(qn("p:txStyles"))
    tcol = (deck.get("master") or {}).get("title_color", "000000")
    set_defrpr(tx.find(qn("p:titleStyle")).find(qn("a:lvl1pPr")), MASTER["title"], tcol)
    body = tx.find(qn("p:bodyStyle"))
    for i in range(1, 10):
        lv = body.find(qn(f"a:lvl{i}pPr"))
        if lv is not None: set_defrpr(lv, MASTER.get(f"outline{i}", MASTER["outline3"]), "000000")
    for part in [m] + list(prs.slide_layouts):                      # ελληνικά κείμενα, χωρίς χρώματα/μεγέθη στις διατάξεις
        for t in part._element.iter(qn("a:t")):
            if t.text in GREEK: t.text = GREEK[t.text]
        for r in part._element.iter(qn("a:rPr")): r.set("lang", "el-GR")
        if part is not m:
            for ls in part._element.iter(qn("a:lstStyle")):
                for d in ls.iter(qn("a:defRPr")):
                    d.attrib.pop("sz", None)
                    for f in d.findall(qn("a:solidFill")): d.remove(f)
    return prs

def into_placeholder(slide, gf):
    """Πίνακας/γράφημα ΣΤΗ θέση του περιεχομένου (όπως όταν πατάς το εικονίδιο της διάταξης «Τίτλος και περιεχόμενο»)."""
    ph = slide.placeholders[1]
    phel = ph._element.find(qn("p:nvSpPr")).find(qn("p:nvPr")).find(qn("p:ph"))
    gf._element.find(qn("p:nvGraphicFramePr")).find(qn("p:nvPr")).append(copy.deepcopy(phel))
    ph._element.getparent().remove(ph._element)

def content_box(slide):
    ph = slide.placeholders[1]
    return ph.left, ph.top, ph.width, ph.height

def add_footer(slide, footer):
    for ph in slide.slide_layout.placeholders:
        t = ph.placeholder_format.type
        if (t == 13 and footer.get("number")) or (t == 15 and footer.get("text")):      # 13 αρίθμηση, 15 υποσέλιδο
            el = copy.deepcopy(ph._element); slide.shapes._spTree.append(el)
            if t == 15:
                txb = el.find(qn("p:txBody"))
                for p in txb.findall(qn("a:p")): txb.remove(p)
                p = etree.SubElement(txb, qn("a:p")); r = etree.SubElement(p, qn("a:r"))
                rp = etree.SubElement(r, qn("a:rPr")); rp.set("lang", "el-GR"); etree.SubElement(r, qn("a:t")).text = footer["text"]

def timing_xml(anims):
    """Κινήσεις διαφάνειας (σειρά: πρώτη «click»). Κάθε click = νέα ομάδα· with = μαζί με την προηγούμενη·
    after = μετά την προηγούμενη. delay = Καθυστέρηση (δευτ.). Διάρκεια εφέ 0,5 δευτ."""
    ids = iter(range(3, 10000))
    clicks = []
    for a in anims:
        if a["start"] == "click" or not clicks: clicks.append([[a]])
        elif a["start"] == "with": clicks[-1][-1].append(a)
        else: clicks[-1].append([a])
    out = []
    for grp in clicks:
        inner, t0 = [], 0
        for g in grp:
            effs = []
            for a in g:
                pid, sub, flt, _ = EFFECTS[a["effect"]]
                node = START[a["start"]][0]
                d = int(float(a.get("delay", 0)) * 1000)
                beh = (f'<p:set><p:cBhvr><p:cTn id="{next(ids)}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
                       f'<p:tgtEl><p:spTgt spid="{a["spid"]}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>'
                       f'</p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>')
                if flt:
                    beh += (f'<p:animEffect transition="in" filter="{flt}"><p:cBhvr><p:cTn id="{next(ids)}" dur="500"/>'
                            f'<p:tgtEl><p:spTgt spid="{a["spid"]}"/></p:tgtEl></p:cBhvr></p:animEffect>')
                effs.append(f'<p:par><p:cTn id="{next(ids)}" presetID="{pid}" presetClass="entr" presetSubtype="{sub}" fill="hold" '
                            f'nodeType="{node}"><p:stCondLst><p:cond delay="{d}"/></p:stCondLst><p:childTnLst>{beh}</p:childTnLst></p:cTn></p:par>')
                a["_end"] = d + (500 if flt else 1)
            inner.append(f'<p:par><p:cTn id="{next(ids)}" fill="hold"><p:stCondLst><p:cond delay="{t0}"/></p:stCondLst>'
                         f'<p:childTnLst>{"".join(effs)}</p:childTnLst></p:cTn></p:par>')
            t0 += max(a["_end"] for a in g)
        out.append(f'<p:par><p:cTn id="{next(ids)}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>'
                   f'<p:childTnLst>{"".join(inner)}</p:childTnLst></p:cTn></p:par>')
    return (f'<p:timing xmlns:p="{P_NS}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
            f'<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>{"".join(out)}'
            f'</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
            f'<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>'
            f'</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>')

def renumber_timing_ids(xml):
    n = iter(range(1, 100000))
    return re.sub(r'(<p:cTn id=")\d+', lambda m: m.group(1) + str(next(n)), xml)

def build_pptx(deck, ctx, path):
    prs = new_presentation(deck)
    L = {"title": prs.slide_layouts[0], "content": prs.slide_layouts[1]}
    for n, sd in enumerate(deck["slides"], 1):
        st = sd.get("style") or {}
        s = prs.slides.add_slide(L[sd["layout"]])
        targets = {}
        s.shapes.title.text = fmt(sd["title"], ctx); set_runs(s.shapes.title.text_frame, st.get("title_pt"), st.get("color"))
        targets["title"] = s.shapes.title.shape_id
        if sd["layout"] == "title":
            s.placeholders[1].text = fmt(sd.get("subtitle", ""), ctx); set_runs(s.placeholders[1].text_frame, st.get("body_pt"), st.get("color"))
            targets["body"] = s.placeholders[1].shape_id
        elif "bullets" in sd:
            tf = s.placeholders[1].text_frame
            for i, b in enumerate(sd["bullets"]):
                p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.text = fmt(b, ctx)
            set_runs(tf, st.get("body_pt"), st.get("color"))
            targets["body"] = s.placeholders[1].shape_id
        elif "table" in sd:
            rows = table_rows(sd["table"], ctx)
            x, y, w, _ = content_box(s)
            gf = s.shapes.add_table(len(rows), len(rows[0]), x, y, w, Emu(int(1.6 * CM) * len(rows)))
            for i, row in enumerate(rows):
                for j, v in enumerate(row):
                    c = gf.table.cell(i, j); c.text = v; set_runs(c.text_frame, sd["table"].get("pt", 28))
            into_placeholder(s, gf); targets["table"] = gf.shape_id
        elif "chart" in sd:
            ch = sd["chart"]; data = ctx[ch["data"]]
            cd = CategoryChartData(); cd.categories = list(data); cd.add_series(ch.get("series", ""), list(data.values()))
            x, y, w, h = content_box(s)
            w = int(w * ch.get("width", 1))
            gf = s.shapes.add_chart({"pie": XL_CHART_TYPE.PIE, "col": XL_CHART_TYPE.COLUMN_CLUSTERED}[ch["type"]], x, y, w, h, cd)
            c = gf.chart; c.has_legend = True; c.legend.include_in_layout = False
            c.legend.font.size = Pt(ch.get("pt", 20))
            if ch["type"] == "pie":
                pl = c.plots[0]; pl.has_data_labels = True; pl.data_labels.font.size = Pt(ch.get("pt", 20))
            into_placeholder(s, gf); targets["chart"] = gf.shape_id
        for i, sh in enumerate(sd.get("shapes", []), 1):
            shp = s.shapes.add_shape(MSO_SHAPE.RECTANGULAR_CALLOUT if sh.get("kind") == "callout" else MSO_SHAPE.ROUNDED_RECTANGLE,
                                     Emu(int(sh["x"] * CM)), Emu(int(sh["y"] * CM)), Emu(int(sh["w"] * CM)), Emu(int(sh["h"] * CM)))
            shp.fill.solid(); shp.fill.fore_color.rgb = RGBColor.from_string(sh.get("fill", "DEEBF7"))
            shp.line.color.rgb = RGBColor.from_string(sh.get("line", "2E75B6"))
            shp.text_frame.text = fmt(sh["text"], ctx); shp.text_frame.word_wrap = True
            set_runs(shp.text_frame, sh.get("pt", 24), sh.get("color", "000000"))
            targets[f"shape{i}"] = shp.shape_id
        if st.get("bg"):
            s.background.fill.solid(); s.background.fill.fore_color.rgb = RGBColor.from_string(st["bg"])
        if deck.get("footer"): add_footer(s, deck["footer"])
        if sd.get("notes"):
            s.notes_slide.notes_text_frame.text = fmt(sd["notes"], ctx); set_runs(s.notes_slide.notes_text_frame)
        if sd.get("hidden"): s._element.set("show", "0")
        tr = sd.get("transition")
        if tr:
            adv = f' advTm="{int(float(tr["advance"]) * 1000)}"' if tr.get("advance") else ""
            s._element.append(etree.fromstring(f'<p:transition xmlns:p="{P_NS}" spd="{tr.get("speed", "med")}"{adv}>'
                                               f'{TRANSITIONS[tr["type"]][0]}</p:transition>'))
        anims = sd.get("anims") or []
        if anims:
            if anims[0]["start"] != "click": raise SystemExit(f"διαφάνεια {n}: η πρώτη κίνηση πρέπει να είναι «click» (Με το Πάτημα)")
            for a in anims:
                if a["target"] not in targets: raise SystemExit(f"διαφάνεια {n}: άγνωστος στόχος κίνησης «{a['target']}» ({sorted(targets)})")
                a["spid"] = targets[a["target"]]
            s._element.append(etree.fromstring(renumber_timing_ids(timing_xml(anims))))
    prs.save(path)

# ---------------------------------------------------------------- LibreOffice
PROFILE = pathlib.Path(tempfile.gettempdir()) / "bg-decks-lo-profile"
def lo(src, fmt_, outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    flt = {"odp": "odp", "pptx": "pptx:Impress MS PowerPoint 2007 XML", "pdf": "pdf:impress_pdf_Export", "fodp": "fodp"}[fmt_]
    r = subprocess.run(["soffice", f"-env:UserInstallation={PROFILE.as_uri()}", "--headless", "--convert-to", flt,
                        "--outdir", str(outdir), str(src)], capture_output=True, text=True, timeout=240)
    out = outdir / (pathlib.Path(src).stem + "." + fmt_)
    if r.returncode or not out.exists(): raise SystemExit(f"soffice: αποτυχία μετατροπής {src} → {fmt_}\n{r.stderr}")
    return out

# ---------------------------------------------------------------- διόρθωση .odp
def style_index(*roots):
    idx = {}
    for root in roots:
        for st in root.iter(A("style", "style")):
            idx[(st.get(A("style", "family")), st.get(A("style", "name")))] = st
    return idx

def tprop(st, prop):
    tp = st.find(A("style", "text-properties")) if st is not None else None
    return tp.get(A("fo", prop)) if tp is not None else None

def norm_color(c): return (c or "").lower().lstrip("#")

def frame_class(el):
    """presentation:class του πλαισίου στο οποίο ανήκει ένα στοιχείο κειμένου."""
    for anc in el.iterancestors():
        if anc.tag == A("draw", "frame"): return anc.get(A("presentation", "class")), anc
        if anc.tag in (A("draw", "custom-shape"),): return "shape", anc
    return None, None

def list_level(span):
    return max(1, sum(1 for a in span.iterancestors() if a.tag == A("text", "list")))

def master_want(cls, level, tcol):
    if cls == "title": return MASTER["title"], tcol
    if cls == "subtitle": return MASTER["subtitle"], "000000"
    if cls == "outline": return MASTER.get(f"outline{level}", MASTER["outline3"]), "000000"
    return None, None

def fix_odp(odp, deck):
    """Μία Κύρια διαφάνεια, στυλ Κύριας = πηγή, χωρίς άμεση μορφοποίηση ίδια με την Κύρια (ώστε να ισχύει η αλλαγή της)."""
    tcol = norm_color((deck.get("master") or {}).get("title_color", "000000"))
    with zipfile.ZipFile(odp) as z:
        items = [(i, z.read(i.filename)) for i in z.infolist()]
    data = {i.filename: b for i, b in items}
    content, styles = etree.fromstring(data["content.xml"]), etree.fromstring(data["styles.xml"])
    pages = content.findall(f".//{A('draw', 'page')}")
    used = [p.get(A("draw", "master-page-name")) for p in pages]
    keep = max(set(used), key=lambda m: (used.count(m), "Content" in m))     # η Κύρια των διαφανειών «Τίτλος και περιεχόμενο»
    ms = styles.find(A("office", "master-styles"))
    for mp in list(ms.findall(A("style", "master-page"))):
        if mp.get(A("style", "name")) != keep: ms.remove(mp)
        else: old_display = mp.get(A("style", "display-name"), keep)
    for p in pages: p.set(A("draw", "master-page-name"), keep)
    for st in content.iter(A("style", "style")):                     # pr…: γονικό στυλ από την Κύρια που κρατάμε
        par = st.get(A("style", "parent-style-name")) or ""
        for old in set(used) - {keep}:
            if par.startswith(old + "-"): st.set(A("style", "parent-style-name"), keep + par[len(old):])
    # στυλ της Κύριας (Μορφή → Στυλ παρουσίασης): μέγεθος, χρώμα, Calibri, ελληνικά
    want = {"title": (MASTER["title"], tcol), "subtitle": (MASTER["subtitle"], "000000"),
            **{f"outline{i}": (MASTER.get(f"outline{i}", MASTER["outline3"]), "000000") for i in range(1, 10)}}
    sidx = style_index(styles)
    for suffix, (pt, col) in want.items():
        st = sidx.get(("presentation", f"{keep}-{suffix}"))
        if st is None: continue
        tp = st.find(A("style", "text-properties"))
        if tp is None: tp = etree.SubElement(st, A("style", "text-properties"))
        for k, v in ((A("fo", "font-size"), f"{pt}pt"), (A("style", "font-size-asian"), f"{pt}pt"), (A("style", "font-size-complex"), f"{pt}pt"),
                     (A("fo", "color"), f"#{col}"), (A("style", "font-name"), FONT), (A("fo", "font-family"), FONT),
                     (A("fo", "language"), "el"), (A("fo", "country"), "GR")):
            tp.set(k, v)
        for x in tp.findall("{urn:org:documentfoundation:names:experimental:office:xmlns:loext:1.0}char-complex-color"): tp.remove(x)
    # άμεση μορφοποίηση ίδια με την Κύρια → αφαιρείται (διαφάνειες ΚΑΙ πλαίσια της Κύριας)
    cidx, sidx = style_index(content), style_index(styles)
    stripped = kept = 0
    for root, idx in ((content, cidx), (styles, sidx)):
        for span in root.iter(A("text", "span")):
            cls, fr = frame_class(span)
            if cls not in ("title", "subtitle", "outline"): continue
            if any(a.tag == A("presentation", "notes") for a in span.iterancestors()): continue
            sname = span.get(A("text", "style-name"))
            st = idx.get(("text", sname)); st = cidx.get(("text", sname)) if st is None else st
            pt, col = master_want(cls, list_level(span), tcol)
            size, color = tprop(st, "font-size"), norm_color(tprop(st, "color"))
            if st is None or ((size in (None, f"{pt}pt")) and color in ("", col)):
                if sname: del span.attrib[A("text", "style-name")]; stripped += 1
            else:
                kept += 1
    # μετονομασία της Κύριας σε «Κύρια διαφάνεια» (όχι «Title and Content»): όνομα ΚΑΙ στυλ της (<όνομα>-title κ.λπ.),
    # γιατί το LibreOffice βρίσκει τα στυλ παρουσίασης της Κύριας από το όνομά της
    ren = lambda b: b.replace(f'"{keep}'.encode(), f'"{MASTER_NAME}'.encode()).replace(f'"{old_display}'.encode(), f'"{MASTER_DISPLAY}'.encode())
    data["content.xml"] = ren(etree.tostring(content, xml_declaration=True, encoding="UTF-8"))
    data["styles.xml"] = ren(etree.tostring(styles, xml_declaration=True, encoding="UTF-8"))
    tmp = odp.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w") as z:
        for i, _ in items:                                           # mimetype πρώτο και χωρίς συμπίεση
            z.writestr(i, data[i.filename], compress_type=zipfile.ZIP_STORED if i.filename == "mimetype" else zipfile.ZIP_DEFLATED)
    tmp.replace(odp)
    return stripped, kept

# ---------------------------------------------------------------- αναμενόμενα (από το deck)
def expected(deck, ctx):
    out = []
    for sd in deck["slides"]:
        e = {"layout": sd["layout"], "title": fmt(sd["title"], ctx), "notes": fmt(sd.get("notes", ""), ctx),
             "hidden": bool(sd.get("hidden")), "flaw": sd.get("flaw"),
             "anims": [(a["effect"], a["start"]) for a in sd.get("anims") or []],
             "transition": sd.get("transition"), "shapes": [fmt(s["text"], ctx) for s in sd.get("shapes", [])]}
        if sd["layout"] == "title": e["body"] = [fmt(sd.get("subtitle", ""), ctx)]
        elif "bullets" in sd: e["body"] = [fmt(b, ctx) for b in sd["bullets"]]
        if "table" in sd: e["table"] = table_rows(sd["table"], ctx)
        if "chart" in sd:
            d = ctx[sd["chart"]["data"]]; e["chart"] = (sd["chart"]["type"], [str(k) for k in d], [float(v) for v in d.values()])
        out.append(e)
    return out

# ---------------------------------------------------------------- ανάγνωση .pptx (python-pptx)
def eff_size_pptx(run, para, shape, slide):
    """Μέγεθος (pt) που βλέπει ο θεατής: run → λίστα στυλ πλαισίου → διάταξη → Κύρια (txStyles)."""
    if run.font.size: return run.font.size.pt
    lvl = para.level + 1
    def from_lst(el):
        if el is None: return None
        ls = el.find(f".//{qn('a:lstStyle')}")
        lv = ls.find(qn(f"a:lvl{lvl}pPr")) if ls is not None else None
        d = lv.find(qn("a:defRPr")) if lv is not None else None
        return int(d.get("sz")) / 100 if d is not None and d.get("sz") else None
    if not shape.is_placeholder: return None
    v = from_lst(shape._element)
    if v: return v
    pf = shape.placeholder_format
    lay = next((p for p in slide.slide_layout.placeholders if p.placeholder_format.idx == pf.idx), None)
    v = from_lst(lay._element if lay is not None else None)
    if v: return v
    tx = slide.part.package.presentation_part.presentation.slide_master._element.find(qn("p:txStyles"))
    stname = "p:titleStyle" if pf.type in (1, 3) else "p:bodyStyle"
    d = tx.find(qn(stname)).find(qn(f"a:lvl{lvl}pPr")).find(qn("a:defRPr"))
    return int(d.get("sz")) / 100 if d is not None and d.get("sz") else None

def eff_color_pptx(run, shape, prs):
    try:
        if run.font.color and run.font.color.type is not None: return str(run.font.color.rgb).lower()
    except AttributeError: pass
    if shape.is_placeholder:
        tx = prs.slide_master._element.find(qn("p:txStyles"))
        stname = "p:titleStyle" if shape.placeholder_format.type in (1, 3) else "p:bodyStyle"
        c = tx.find(qn(stname)).find(f".//{qn('a:srgbClr')}")
        return c.get("val").lower() if c is not None else "000000"
    return None

def read_pptx(path, fonts=True):
    prs = Presentation(path)
    out = []
    for s in prs.slides:
        e = {"layout": {"Title Slide": "title", "Title and Content": "content"}.get(s.slide_layout.name, s.slide_layout.name),
             "title": s.shapes.title.text if s.shapes.title is not None else None, "hidden": s._element.get("show") == "0",
             "notes": s.notes_slide.notes_text_frame.text if s.has_notes_slide else "", "texts": [], "shapes": []}
        bg = s._element.find(f"{qn('p:cSld')}/{qn('p:bg')}")
        c = bg.find(f".//{qn('a:srgbClr')}") if bg is not None else None
        e["bg"] = c.get("val").lower() if c is not None else "ffffff"
        for sh in s.shapes:
            if sh.has_text_frame and sh.is_placeholder and sh.placeholder_format.type in (13, 15, 16): continue   # υποσέλιδο/αρίθμηση
            if sh.is_placeholder and sh.placeholder_format.type in (2, 4, 7) and sh.has_text_frame:
                e["body"] = [p.text for p in sh.text_frame.paragraphs if p.text]
            if sh.has_text_frame and not sh.is_placeholder: e["shapes"].append(sh.text_frame.text)
            if getattr(sh, "has_table", False) and sh.has_table:
                e["table"] = [[sh.table.cell(i, j).text for j in range(len(sh.table.columns))] for i in range(len(sh.table.rows))]
                for row in sh.table.rows:
                    for cell in row.cells:
                        for p in cell.text_frame.paragraphs:
                            for r in p.runs: e["texts"].append((r.text, r.font.size.pt if r.font.size else None, False, "000000"))
            if getattr(sh, "has_chart", False) and sh.has_chart:
                ch = sh.chart
                typ = {XL_CHART_TYPE.PIE: "pie", XL_CHART_TYPE.PIE_EXPLODED: "pie", XL_CHART_TYPE.COLUMN_CLUSTERED: "col"}   # το LO γράφει την πίτα ως «exploded» με απόσταση 0
                typ = typ.get(ch.chart_type, str(ch.chart_type))
                e["chart"] = (typ, [str(c) for c in ch.plots[0].categories], [float(v) for v in ch.plots[0].series[0].values])
            if sh.has_text_frame and fonts:
                head = sh.is_placeholder and sh.placeholder_format.type in (1, 3)
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        if r.text.strip():
                            e["texts"].append((r.text, eff_size_pptx(r, p, sh, s), head, eff_color_pptx(r, sh, prs)))
        tr = s._element.find(qn("p:transition"))
        e["transition"] = None
        if tr is not None:
            kind = next((k for k, (x, _) in TRANSITIONS.items() if len(tr) and etree.QName(tr[0]).localname == re.match(r"<p:(\w+)", x).group(1)), "?")
            e["transition"] = {"type": kind, "advance": int(tr.get("advTm")) / 1000 if tr.get("advTm") else None}
        e["anims"] = []
        for ctn in s._element.iter(qn("p:cTn")):
            if ctn.get("presetClass") == "entr":
                eff = next((k for k, v in EFFECTS.items() if v[0] == int(ctn.get("presetID"))), "?")
                st = next((k for k, v in START.items() if v[0] == ctn.get("nodeType")), "?")
                e["anims"].append((eff, st))
        out.append(e)
    return out, prs

# ---------------------------------------------------------------- ανάγνωση .odp (XML)
def odp_text(el):
    return "".join(el.itertext())

def read_odp(path):
    with zipfile.ZipFile(path) as z:
        content, styles = etree.fromstring(z.read("content.xml")), etree.fromstring(z.read("styles.xml"))
        objects = {n.split("/")[0]: z.read(n) for n in z.namelist() if re.fullmatch(r"Object \d+/content\.xml", n)}
    cidx, sidx = style_index(content), style_index(styles)
    allidx = {**sidx, **cidx}
    def eff(prop, span):
        """Ιδιότητα κειμένου όπως φαίνεται: span → παράγραφος → πλαίσιο (στυλ παρουσίασης/γραφικού) → γονικά."""
        chain = []
        if span.get(A("text", "style-name")): chain.append(allidx.get(("text", span.get(A("text", "style-name")))))
        p = next((a for a in span.iterancestors() if a.tag == A("text", "p")), None)
        if p is not None and p.get(A("text", "style-name")): chain.append(allidx.get(("paragraph", p.get(A("text", "style-name")))))
        _, fr = frame_class(span)
        if fr is not None:
            name = fr.get(A("presentation", "style-name")) or fr.get(A("draw", "style-name"))
            fam = "presentation" if fr.get(A("presentation", "style-name")) else "graphic"
            st = allidx.get((fam, name))
            while st is not None:
                chain.append(st)
                par = st.get(A("style", "parent-style-name"))
                st = allidx.get((st.get(A("style", "family")), par)) if par else None
        for st in chain:
            v = tprop(st, prop)
            if v: return v
        return None
    masters = styles.findall(f".//{A('style', 'master-page')}")
    master_names = [m.get(A("style", "name")) for m in masters]
    out = []
    for pg in content.findall(f".//{A('draw', 'page')}"):
        dp = allidx.get(("drawing-page", pg.get(A("draw", "style-name"))))
        dpp = dp.find(A("style", "drawing-page-properties")) if dp is not None else None
        g = lambda k: dpp.get(k) if dpp is not None else None
        e = {"master": pg.get(A("draw", "master-page-name")), "layout_name": pg.get(A("presentation", "presentation-page-layout-name")),
             "hidden": g(A("presentation", "visibility")) == "hidden", "texts": [], "shapes": [],
             "footer": g(A("presentation", "display-footer")) == "true", "number": g(A("presentation", "display-page-number")) == "true",
             "bg": norm_color(g(A("draw", "fill-color"))) if g(A("draw", "fill")) == "solid" else "ffffff",
             "transition": None, "anims": []}
        if g(A("smil", "type")):
            dur = g(A("presentation", "duration"))
            adv = float(re.match(r"PT(?:(\d+)M)?([\d.]+)S", dur).group(2)) + 60 * float(re.match(r"PT(?:(\d+)M)?", dur).group(1) or 0) \
                if dur and g(A("presentation", "transition-type")) == "automatic" else None
            e["transition"] = {"smil": g(A("smil", "type")), "advance": adv}
        classes = []
        for fr in pg:
            if fr.tag == A("presentation", "notes"):
                e["notes"] = "\n".join(odp_text(n) for n in fr.iter(A("draw", "frame")) if n.get(A("presentation", "class")) == "notes")
                continue
            cls = fr.get(A("presentation", "class"))
            if fr.tag == A("draw", "frame"):
                if cls: classes.append(cls)
                if cls == "title": e["title"] = odp_text(fr)
                if cls in ("subtitle", "outline"): e["body"] = [odp_text(p) for p in fr.iter(A("text", "p")) if odp_text(p)]
                tb = fr.find(A("table", "table"))
                if tb is not None:
                    classes.append("table")
                    e["table"] = [[odp_text(c) for c in row.findall(A("table", "table-cell"))] for row in tb.iter(A("table", "table-row"))]
                ob = fr.find(A("draw", "object"))
                if ob is not None:
                    classes.append("chart")
                    obj = etree.fromstring(objects[ob.get(A("xlink", "href")).lstrip("./")])
                    ch = obj.find(f".//{A('chart', 'chart')}")
                    rows = [[odp_text(c) for c in r.findall(A("table", "table-cell"))] for r in obj.iter(A("table", "table-row"))]
                    cells = [[c for c in r.findall(A("table", "table-cell"))] for r in obj.iter(A("table", "table-row"))][1:]
                    vals = []
                    for r in cells:
                        v = r[1].get(A("office", "value")) if len(r) > 1 else None
                        vals.append(float(v) if v is not None else None)
                    e["chart"] = ({"chart:circle": "pie", "chart:bar": "col"}.get(ch.get(A("chart", "class")), ch.get(A("chart", "class"))),
                                  [r[0] for r in rows[1:]], vals)
            if fr.tag == A("draw", "custom-shape"): e["shapes"].append(odp_text(fr).strip())
            for span in fr.iter(A("text", "span")):
                if not span.text or not span.text.strip(): continue
                c = frame_class(span)[0]
                size = eff("font-size", span)
                e["texts"].append((span.text, float(size[:-2]) if size and size.endswith("pt") else None, c == "title",
                                   norm_color(eff("color", span)) or "000000"))
            if fr.tag == A("anim", "par"):
                for par in fr.iter(A("anim", "par")):
                    pc, pid = par.get(A("presentation", "preset-class")), par.get(A("presentation", "preset-id"))
                    if pc == "entrance":
                        eff_ = next((k for k, v in EFFECTS.items() if v[3] == pid), pid)
                        st = next((k for k, v in START.items() if v[1] == par.get(A("presentation", "node-type"))), "?")
                        e["anims"].append((eff_, st))
        e["layout"] = "title" if "subtitle" in classes else "content" if "title" in classes else "?"
        out.append(e)
    tstyle = sidx.get(("presentation", f"{master_names[0]}-title")) if master_names else None
    info = {"masters": master_names, "title_color": norm_color(tprop(tstyle, "color")),
            "footer_decl": [odp_text(f) for f in content.iter(A("presentation", "footer-decl"))]}
    return out, info

# ---------------------------------------------------------------- κανόνες βιβλίου
def red(c): r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4)); return r > 150 and g < 100 and b < 100
def blue(c): r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4)); return b > 150 and r < 100 and g < 130
def green(c): r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4)); return g > 150 and r < 100 and b < 100

def flaws_of(sl, mod):
    """Ποια λάθη του βιβλίου έχει μια διαφάνεια (όπως διαβάστηκε από το αρχείο)."""
    f = set()
    if any(sz is None for _, sz, _, _ in sl["texts"]): f.add("font?")
    if any(sz is not None and not mod.font_ok(sz, head) for _, sz, head, _ in sl["texts"]): f.add("font")
    bg = sl.get("bg") or "ffffff"
    if any((red(c) and blue(bg)) or (green(c) and red(bg)) for _, _, _, c in sl["texts"]): f.add("contrast")
    if len(sl.get("body") or []) > MAX_LINES: f.add("lines")
    tr = sl.get("transition") or {}
    if len(sl["anims"]) > 1 or tr.get("type") == "random" or tr.get("smil") == "random": f.add("effects")
    return f

# ---------------------------------------------------------------- σύγκριση
def compare(got, exp, label, mod, deck, odp=False, fonts=True):
    if len(got) != len(exp):
        err(f"{label}: {len(got)} διαφάνειες, αναμενόταν {len(exp)}"); return
    for n, (g, e) in enumerate(zip(got, exp), 1):
        w = f"{label} διαφάνεια {n}"
        if g["layout"] != e["layout"]: err(f"{w}: διάταξη {g['layout']}, αναμενόταν {e['layout']}")
        if (g.get("title") or "").strip() != e["title"]: err(f"{w}: τίτλος «{g.get('title')}», αναμενόταν «{e['title']}»")
        if "body" in e and [x.strip() for x in g.get("body", [])] != e["body"]: err(f"{w}: κείμενο {g.get('body')}, αναμενόταν {e['body']}")
        if "table" in e and g.get("table") != e["table"]: err(f"{w}: πίνακας {g.get('table')}, αναμενόταν {e['table']} (μοντέλο)")
        if "table" not in e and g.get("table"): err(f"{w}: πίνακας που δεν δηλώνεται")
        if "chart" in e and g.get("chart") != e["chart"]: err(f"{w}: γράφημα {g.get('chart')}, αναμενόταν {e['chart']} (μοντέλο)")
        if "chart" not in e and g.get("chart"): err(f"{w}: γράφημα που δεν δηλώνεται")
        if [s.strip() for s in g["shapes"]] != e["shapes"]: err(f"{w}: σχήματα {g['shapes']}, αναμενόταν {e['shapes']}")
        if (g.get("notes") or "").strip() != e["notes"]: err(f"{w}: σημειώσεις «{g.get('notes')}», αναμενόταν «{e['notes']}»")
        if g["hidden"] != e["hidden"]: err(f"{w}: απόκρυψη {g['hidden']}, αναμενόταν {e['hidden']}")
        if g["anims"] != e["anims"]: err(f"{w}: κινήσεις {g['anims']}, αναμενόταν {e['anims']}")
        et, gt = e["transition"], g["transition"]
        if bool(et) != bool(gt): err(f"{w}: εναλλαγή {gt}, αναμενόταν {et}")
        elif et:
            if odp and gt["smil"] != TRANSITIONS[et["type"]][1]: err(f"{w}: εναλλαγή {gt['smil']}, αναμενόταν {TRANSITIONS[et['type']][1]}")
            if not odp and gt["type"] != et["type"]: err(f"{w}: εναλλαγή {gt['type']}, αναμενόταν {et['type']}")
            if (gt["advance"] or None) != (float(et["advance"]) if et.get("advance") else None):
                err(f"{w}: «Μετά: {gt['advance']} δευτερόλεπτα», αναμενόταν {et.get('advance')}")
        if odp and deck.get("footer"):
            if deck["footer"].get("number") and not g["number"]: err(f"{w}: χωρίς αρίθμηση διαφάνειας")
            if deck["footer"].get("text") and not g["footer"]: err(f"{w}: χωρίς υποσέλιδο")
        if not fonts: continue
        fl = flaws_of(g, mod)
        if "font?" in fl: err(f"{w}: κείμενο χωρίς μέγεθος γραμματοσειράς που να μπορεί να ελεγχθεί")
        fl.discard("font?")
        want = {e["flaw"]} if e["flaw"] else set()
        if deck["rules"] == "bad" and not e["flaw"]: err(f"{w}: αρχείο «κακών» διαφανειών χωρίς flaw")
        if fl != want:
            err(f"{w}: λάθη βιβλίου {sorted(fl) or 'κανένα'}, αναμενόταν {sorted(want) or 'κανένα'} "
                f"(γράμματα {sorted({sz for _, sz, _, _ in g['texts'] if sz})}, γραμμές {len(g.get('body') or [])}, κινήσεις {len(g['anims'])})")

def pdf_pages(pdf):
    out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
    m = re.search(r"Pages:\s+(\d+)", out)
    return int(m.group(1)) if m else None

# ---------------------------------------------------------------- ώρα
def build_hour(y, tmp, idx):
    tag = y.parent.name
    spec = yaml.safe_load(y.read_text(encoding="utf-8"))
    made, stats = [], {"slides": 0, "checks": 0}
    for f in spec["files"]:
        m = NAME.match(f["name"])
        if not m or m.group(1) != tag: raise SystemExit(f"{y.name}: όνομα «{f['name']}» ≠ {tag}-<m|k>-imp-<όνομα> (λατινικά πεζά)")
        who = m.group(2)
        if who == "k" and not f["name"].endswith("-lysi"): raise SystemExit(f"{y.name}: αρχείο καθηγητή «{f['name']}» χωρίς -lysi")
        if who == "m" and re.search(r"-lys[ei]", f["name"]): raise SystemExit(f"{y.name}: αρχείο μαθητή «{f['name']}» με -lysi")
        formats = f.get("formats") or (["odp", "pptx"] if who == "m" else ["odp"])
        deck = resolve(f["name"], idx)
        mod = model(deck["model"]); ctx = context(mod)
        exp = expected(deck, ctx)
        outdir = ROOT / "dist" / tag / ("mathitis" if who == "m" else "kathigitis"); outdir.mkdir(parents=True, exist_ok=True)
        w = tmp / tag / f["name"]; w.mkdir(parents=True, exist_ok=True)
        src = w / f"{f['name']}.pptx"; build_pptx(copy.deepcopy(deck), ctx, src)
        odp = lo(src, "odp", w / "odp")
        stripped, kept = fix_odp(odp, deck)
        outs = {"odp": outdir / odp.name}; shutil.copyfile(odp, outs["odp"])
        if "pptx" in formats: outs["pptx"] = outdir / src.name; shutil.copyfile(src, outs["pptx"])
        # επαλήθευση
        g, _ = read_pptx(src); compare(g, exp, src.name, mod, deck)
        g, info = read_odp(outs["odp"]); compare(g, exp, outs["odp"].name, mod, deck, odp=True)
        if len(info["masters"]) != 1: err(f"{odp.name}: Κύριες διαφάνειες {info['masters']}, αναμενόταν μία")
        if any(p["master"] != info["masters"][0] for p in g): err(f"{odp.name}: διαφάνειες με άλλη Κύρια")
        tcol = norm_color((deck.get("master") or {}).get("title_color", "000000"))
        if info["title_color"] != tcol: err(f"{odp.name}: χρώμα τίτλου Κύριας #{info['title_color']}, αναμενόταν #{tcol}")
        if deck.get("footer", {}) and deck["footer"].get("text") and info["footer_decl"] != [deck["footer"]["text"]]:
            err(f"{odp.name}: υποσέλιδο {info['footer_decl']}, αναμενόταν «{deck['footer']['text']}»")
        fl = etree.parse(str(lo(outs["odp"], "fodp", w / "fodp")))    # όπως το διαβάζει το LibreOffice: στυλ τίτλου της Κύριας
        lm = [m.get(A("style", "name")) for m in fl.iter(A("style", "master-page"))]
        lt = next((st for st in fl.iter(A("style", "style")) if lm and st.get(A("style", "name")) == f"{lm[0]}-title"), None)
        lo_info = (lm, norm_color(tprop(lt, "color")), tprop(lt, "font-size"))
        if lo_info != ([MASTER_NAME], tcol, f"{MASTER['title']}pt"):
            err(f"{odp.name}: το LibreOffice διαβάζει Κύριες {lm}, τίτλο #{lo_info[1]} {lo_info[2]}· αναμενόταν [{MASTER_NAME}], #{tcol} {MASTER['title']}pt")
        rt = lo(outs["odp"], "pptx", w / "roundtrip")                 # round-trip: .odp → .pptx (LibreOffice) → python-pptx
        g, _ = read_pptx(rt, fonts=False)
        for e_, g_ in zip(exp, g): g_["layout"] = e_["layout"] if g_["layout"] not in ("title", "content") else g_["layout"]
        compare(g, exp, f"{odp.name} → pptx", mod, deck, fonts=False)
        pdf = lo(outs["odp"], "pdf", w / "pdf")                        # ανοίγει στο LibreOffice: PDF με σελίδες = ορατές διαφάνειες
        visible = sum(1 for e_ in exp if not e_["hidden"])
        if pdf_pages(pdf) != visible: err(f"{odp.name}: PDF {pdf_pages(pdf)} σελίδες, αναμενόταν {visible}")
        if "pdf" in formats: outs["pdf"] = outdir / f"{f['name']}.pdf"; shutil.copyfile(pdf, outs["pdf"])
        stats["slides"] += len(exp); stats["checks"] += 3
        print(f"   {f['name']}: {len(exp)} διαφάνειες · Κύρια: {stripped} κείμενα χωρίς άμεση μορφοποίηση, {kept} με σκόπιμη")
        for p in outs.values():
            made.append(p); print(f"   {p.relative_to(ROOT)}  ({p.stat().st_size:,} B)".replace(",", "."))
    keep = set(made)
    for p in (ROOT / "dist" / tag).glob(f"*/{tag}-[mk]-imp-*"):
        if p not in keep: p.unlink(); print(f"   (διαγράφηκε το παλιό {p.relative_to(ROOT)})")
    return made, stats

def main(args):
    ys = [pathlib.Path(a).resolve() / f"{pathlib.Path(a).resolve().name}-imp.yaml" for a in args] if args else \
         sorted((ROOT / "content").glob("*/h*/h*-imp.yaml"))
    ys = [y for y in ys if y.exists()]
    if not ys: print("  (καμία ώρα με hNN-imp.yaml)"); return 0
    if not shutil.which("soffice"): raise SystemExit("χρειάζεται LibreOffice (soffice) με Impress")
    idx = load_all()
    files = slides = 0
    with tempfile.TemporaryDirectory() as t:
        for y in ys:
            print(f"[decks] {y.parent.relative_to(ROOT)}")
            made, st = build_hour(y, pathlib.Path(t), idx); files += len(made); slides += st["slides"]
    print(f"[decks] {files} αρχεία · επαλήθευση {slides} διαφανειών σε .pptx, .odp και round-trip .odp → .pptx")
    print("  ✓ όλα ίδια με το μοντέλο και τους κανόνες του βιβλίου" if not errors else f"  {len(errors)} αποκλίσεις")
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
