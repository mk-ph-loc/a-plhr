"""Μαζεύει ΟΛΟ το υλικό του μαθήματος σε ένα zip με σταθερή δομή + manifest.json.
Χρήση:  python3 build/package.py            → dist/<code>-<year>.zip (από το course.yaml)
        python3 build/package.py --no-src   (χωρίς τον πηγαίο κώδικα/πηγές)
Τρέχει ΜΕΤΑ τα build.py / quiz.py / ebook.py. Φάκελοι που δεν έχουν ακόμα περιεχόμενο παραλείπονται.
"""
import argparse, json, pathlib, re, zipfile, datetime, yaml
from course import ROOT, CFG, hour_tag
DIST = ROOT / "dist"
NAME = re.compile(r"^h(\w+?)-(m|k)-([a-z]+)-")          # h01-m-ft-fyllo-taxis, h06-k-pres-parousiasi
KINDS = {k: v["label"] for k, v in CFG["doc_types"].items()}   # είδη εντύπων (και pres = Παρουσίαση) για το manifest
UNIT_OF = {}                                             # 'h01' → slug ενότητας
for h, v in CFG["hours"].items():
    u = v["unit"][-1] if isinstance(v["unit"], list) else v["unit"]     # ώρα ασφαλείας: στην τελευταία ενότητα που καλύπτει (όπως ο φάκελος content/)
    UNIT_OF[hour_tag(h)] = CFG["units"].get(u, {}).get("slug", "alla")

SECTIONS = [  # (φάκελος στο zip, πηγή, φίλτρο)
    ("00-programmatismos", ROOT / "plan", None),
    ("01-entypa", DIST, lambda p: p.suffix in (".docx", ".pdf", ".pptx", ".ods", ".xlsx", ".odp", ".odt") and NAME.match(p.name)),   # + αρχεία Calc (sheets.py) και Impress (decks.py)
    ("02-quiz", DIST / "quiz", None),
    ("03-diadrastika", ROOT / "interactives", None),
    ("04-eclass", DIST / "eclass", None),
    ("05-moodle", DIST / "moodle", None),
    ("06-site-offline", DIST / "site", None),
    ("07-polymesa", ROOT / "media", None),
    ("08-lessonforge", DIST / "lessonforge", None),
]
SRC = ["course.yaml", "plan", "README.md", "templates", "bank", "checks", "content", "interactives", "build"]

def target(sec, src, p):
    rel = p.relative_to(src)
    if sec == "01-entypa":                               # 01-entypa/<ενότητα>/<ώρα>/<mathitis|kathigitis>/αρχείο
        m = NAME.match(p.name); tag = "h" + m.group(1)
        who = "mathitis" if m.group(2) == "m" else "kathigitis"
        return f"{sec}/{UNIT_OF.get(tag, 'alla')}/{tag}/{who}/{p.name}"
    return f"{sec}/{rel.as_posix()}"

def meta(path):
    m = NAME.match(pathlib.Path(path).name)
    if not m: return {}
    return {"hour": "h" + m.group(1), "audience": "mathitis" if m.group(2) == "m" else "kathigitis", "type": m.group(3),
            "label": KINDS.get(m.group(3), ""), "format": pathlib.Path(path).suffix[1:]}

def main(with_src=True):
    out = DIST / f"{CFG['course']['code']}-{CFG['course']['year']}.zip"
    files = []
    DIST.mkdir(parents=True, exist_ok=True)                  # νέο μάθημα χωρίς ώρες: δεν υπάρχει ακόμα dist/
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for sec, src, flt in SECTIONS:
            if not src.exists(): continue
            for p in sorted(src.rglob("*")):
                if p.is_dir() or p.name.startswith(".") or p.suffix == ".zip" and sec == "01-entypa": continue
                if flt and not flt(p): continue
                if sec == "01-entypa" and "quiz" in p.parts: continue
                arc = target(sec, src, p); z.write(p, arc)
                files.append({"path": arc, "bytes": p.stat().st_size, **meta(arc)})
        if with_src:
            for s in SRC:
                base = ROOT / s
                for p in ([base] if base.is_file() else sorted(base.rglob("*"))):
                    if p.is_dir() or "__pycache__" in p.parts or p.name.startswith("_pandoc") or p.suffix == ".pyc": continue
                    arc = f"09-pigi/{p.relative_to(ROOT).as_posix()}"; z.write(p, arc)
                    files.append({"path": arc, "bytes": p.stat().st_size})
        manifest = {"course": CFG["course"], "built": datetime.datetime.now().isoformat(timespec="seconds"),
                    "units": CFG["units"], "doc_types": CFG["doc_types"], "hours": {str(k): v for k, v in CFG["hours"].items()}, "files": files}
        z.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=1))
        z.writestr("DIAVASE-ME.md", README.format(n=len(files), **CFG["course"]))
    print(f"  {out.relative_to(ROOT)}  ({len(files)} αρχεία)")

README = """# {title} · {year} · {school}

Όλο το υλικό του μαθήματος ({n} αρχεία). Περιεχόμενα:

| Φάκελος | Τι έχει |
|---|---|
| 00-programmatismos | Ετήσιος προγραμματισμός (xlsx) |
| 01-entypa | Έντυπα Word + PDF ανά ενότητα / ώρα, χωριστά mathitis / kathigitis· παρουσιάσεις (pptx με σημειώσεις στο kathigitis, PDF στο mathitis)· αρχεία Calc (.ods/.xlsx εκκίνησης στο mathitis, λύσεις .ods στο kathigitis)· αρχεία Impress (.odp/.pptx εκκίνησης στο mathitis, λύσεις .odp στο kathigitis) |
| 02-quiz | Quiz σε GIFT (Moodle, eClass) και δεδομένα για HTML quiz |
| 03-diadrastika | Διαδραστικές σελίδες (ανοίγουν και offline με διπλό κλικ) |
| 04-eclass | Zip για το Ηλεκτρονικό Βιβλίο του eClass |
| 05-moodle | Πακέτα Moodle (Βιβλίο, SCORM, XML) |
| 06-site-offline | Offline site: άνοιξε το index.html |
| 07-polymesa | Βίντεο, ήχος, εικόνες (NotebookLM κ.ά.) |
| 08-lessonforge | YAML εισαγωγής για LessonForge/CourseHub |
| 09-pigi | Πηγές (Markdown/YAML) και scripts για να ξαναπαραχθούν όλα |

Ονόματα εντύπων: hNN-<m|k>-<είδος>-<όνομα> (m = μαθητής, k = καθηγητής).
Το manifest.json περιγράφει κάθε αρχείο (ώρα, είδος, για ποιον) για αυτόματη εισαγωγή σε πλατφόρμα.
"""

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--no-src", action="store_true")
    main(not ap.parse_args().no_src)
