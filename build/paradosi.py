"""Δύο ταξινομημένα zip παράδοσης από το dist/ (τρέχει ΜΕΤΑ το all.sh):
  dist/paradosi/eclass-<code>-<year>.zip      ΟΛΑ όσα ανεβαίνουν στο eClass (μόνο υλικό μαθητή)
  dist/paradosi/kathigitis-<code>-<year>.zip  ΟΛΑ όσα κρατά ο καθηγητής (τεστ, διαγωνίσματα, ανακεφαλαιωτικά, λύσεις, σχέδια, τράπεζα)
Χρήση: python3 build/paradosi.py
Το zip του eClass ελέγχεται για διαρροές (-k-, ΦΑ, τεστ, διαγνωστικό, λύσεις, σχέδια μαθήματος), και μέσα στα εσωτερικά zip.
"""
import io, pathlib, re, shutil, sys, zipfile
from course import ROOT, CFG

DIST = ROOT / "dist"
OUT = DIST / "paradosi"
C = CFG["course"]
TAG = f"{C['code']}-{C['year']}"
NAME = re.compile(r"^h(\w+?)-(m|k)-([a-z0-9]+)-")
BAD = re.compile(r"(-k-|-fa-|-diag-|-test-|-sm-|lyseis|-lysi|test-omada|diagnostiko|schedio-mathimatos)")
SKIP = lambda p: p.is_dir() or p.name.startswith(".") or "__pycache__" in p.parts or p.suffix == ".pyc"


def add(z, src, arc, seen):
    if arc in seen: return 0
    seen.add(arc); z.write(src, arc); return 1


def check_zip_bytes(label, data, errors):
    with zipfile.ZipFile(io.BytesIO(data)) as zz:
        for n in zz.namelist():
            if BAD.search(pathlib.Path(n).name): errors.append(f"{label} → {n}")


def eclass():
    out = OUT / f"eclass-{TAG}.zip"; seen = set(); errors = []; n = 0
    top = f"eclass-{TAG}"
    parts = [  # (φάκελος, πηγή, φίλτρο)
        ("01-selides-enotiton", DIST / "eclass", lambda p: p.suffix == ".html" and p.parent.name == "eclass"),
        ("02-eggrafa", DIST / "eclass" / "eggrafa", lambda p: p.name == "eggrafa-ola.zip"),
        ("02-eggrafa/ana-ora", DIST / "eclass" / "eggrafa", lambda p: p.name.endswith("-eggrafa.zip") and p.name != "eggrafa-ola.zip"),
        ("03-ilektroniko-vivlio", DIST / "eclass", lambda p: p.parent.name == "eclass" and (p.suffix == ".zip" or p.name.endswith("-enotites.txt"))),
        ("04-scorm", DIST / "eclass" / "scorm", lambda p: p.suffix == ".zip"),
        ("05-h5p", DIST / "h5p", lambda p: p.suffix == ".h5p"),
        ("06-quiz-gift", DIST / "quiz", lambda p: p.name.endswith(".gift.txt") and "diag" not in p.name),
        ("07-syndesmoi", DIST / "eclass" / "syndesmoi", lambda p: p.suffix in (".txt", ".csv", ".html")),
        ("08-enaia-pdf", DIST / "eclass" / "syllogi", lambda p: p.name == "syllogi-eggrafa.zip"),
    ]
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for fol, src, flt in parts:
            if not src.exists(): continue
            for p in sorted(src.iterdir()):
                if SKIP(p) or not p.is_file() or not flt(p): continue
                if BAD.search(p.name): errors.append(p.name)
                if p.suffix == ".zip": check_zip_bytes(p.name, p.read_bytes(), errors)
                n += add(z, p, f"{top}/{fol}/{p.name}", seen)
        for p in sorted((DIST / "eclass" / "media").glob("*/*.gif")):      # GIF βασικών εννοιών ανά ώρα
            n += add(z, p, f"{top}/07-gif/{p.name}", seen)
        z.writestr(f"{top}/DIAVASE-ME.md", README_ECLASS.format(n=n + 1, **C))
    if errors:
        out.unlink(); sys.exit("✗ ΔΙΑΡΡΟΗ υλικού καθηγητή στο zip eClass:\n  " + "\n  ".join(errors))
    return out, n + 1


def kathigitis():
    out = OUT / f"kathigitis-{TAG}.zip"; seen = set(); n = 0; top = f"kathigitis-{TAG}"
    docs = [p for p in sorted(DIST.glob("h*/*/*")) if p.is_file() and NAME.match(p.name)
            and p.suffix in (".docx", ".pdf", ".pptx", ".ods", ".xlsx", ".odp")]
    def kind(p): return NAME.match(p.name).group(3)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in docs:                                                    # 03: πλήρες πακέτο κάθε ώρας
            hour = p.parts[-3]; who = p.parts[-2]
            n += add(z, p, f"{top}/03-ores/{hour}/{who}/{p.name}", seen)
        for p in docs:                                                    # 01, 02: γρήγορη πρόσβαση (αντίγραφα)
            hour = p.parts[-3]; k = kind(p)
            if k == "test": n += add(z, p, f"{top}/01-tests-diagonismata/{hour}/{p.name}", seen)
            if k in ("ana", "th"): n += add(z, p, f"{top}/02-anakefalaiosi-theoria/{hour}/{p.name}", seen)
            if k == "diag": n += add(z, p, f"{top}/04-diagnostiko/{p.name}", seen)
        for src, fol in ((DIST / "quiz", "04-diagnostiko"),):
            for p in sorted(src.glob("*diag*")): n += add(z, p, f"{top}/{fol}/{p.name}", seen)
        for rel, fol in (("bank/questions.yaml", "05-trapeza-schedia"), ("course.yaml", "05-trapeza-schedia")):
            if (ROOT / rel).exists(): n += add(z, ROOT / rel, f"{top}/{fol}/{pathlib.Path(rel).name}", seen)
        for p in sorted((ROOT / "plan").glob("*")):
            if p.is_file(): n += add(z, p, f"{top}/05-trapeza-schedia/plan/{p.name}", seen)
        tr = DIST / "eclass" / "trapeza"                                  # 07: Aiken/QTI για την τράπεζα ερωτήσεων eClass (έχουν τις σωστές απαντήσεις)
        if tr.exists():
            for p in sorted(tr.iterdir()):
                if p.is_file(): n += add(z, p, f"{top}/07-trapeza-eclass-aiken-qti/{p.name}", seen)
        z.writestr(f"{top}/DIAVASE-ME.md", README_KATH.format(n=n + 1, **C))
    return out, n + 1


README_ECLASS = """# {title} · {year} · ΜΟΝΟ ό,τι ανεβαίνει στο eClass ({n} αρχεία)

Περιέχει μόνο υλικό μαθητή. Δεν περιέχει ΦΑ, τεστ, διαγωνίσματα, διαγνωστικό, λύσεις ή σχέδια μαθήματος (ελέγχθηκε αυτόματα, και μέσα στα εσωτερικά zip).

| Φάκελος | Τι είναι | Πού μπαίνει στο eClass |
|---|---|---|
| 01-selides-enotiton | `enotites-eclass.html` (σελίδα ενοτήτων) και `gennitria-prompts.html` (δημιουργός prompts). Ανοίγουν μαζί, από τον ίδιο φάκελο | Βοηθητικά για σένα: από εδώ παίρνεις έτοιμη την περιγραφή κάθε ενότητας |
| 02-eggrafa | `eggrafa-ola.zip` = όλα τα PDF μαθητή· `ana-ora/` = ένα zip ανά ώρα | Έγγραφα → μεταφόρτωση με «αποσυμπίεση» (μία φορά το ολικό ή ανά ώρα) |
| 03-ilektroniko-vivlio | zip Ηλεκτρονικού Βιβλίου + διαδραστικά + `vivlio-enotites.txt` | Ηλεκτρονικό Βιβλίο, ανά ενότητα |
| 04-scorm | πακέτα SCORM αυτοαξιολόγησης | Ενότητα → SCORM |
| 05-h5p | ελαφριά πακέτα H5P εξάσκησης (ένα ανά ώρα, χωρίς βιβλιοθήκες: υπάρχουν ήδη στο eClass) | H5P → Εισαγωγή → `.h5p`, μετά προσθήκη στην ενότητα |
| 07-syndesmoi | Σύνδεσμοι των e-book αναφοράς σε TXT, CSV και HTML με κουμπιά αντιγραφής | Σύνδεσμοι → Προσθήκη συνδέσμου (όνομα, URL, περιγραφή) |
| 08-enaia-pdf | Ενιαία PDF μαθητή: όλα τα φύλλα τάξης και όλα τα φύλλα σπιτιού (μάθημα και ανά ενότητα), με περιεχόμενα· `syllogi-eggrafa.zip` για αποσυμπίεση | Έγγραφα → μεταφόρτωση `syllogi-eggrafa.zip` με «αποσυμπίεση» (φάκελος `syllogi/`, τον χρησιμοποιεί ο Οδηγός ωρών) |
| 07-gif | GIF βασικών εννοιών ανά ώρα (hNN-ennoies.gif) | Ενσωμάτωση στην ενότητα της ώρας |
| 06-quiz-gift | quiz σε GIFT (Moodle εργαστηρίου) | Μόνο στο Moodle· το eClass δεν διαβάζει GIFT |

## Σειρά ανεβάσματος (ανά ενότητα)
1. Έγγραφα → ανέβασε το zip με «αποσυμπίεση».
2. Σελίδα ενοτήτων → Προσθήκη ενότητας → τίτλος → κουμπί `<>` → επικόλληση περιγραφής από το `enotites-eclass.html`.
3. Ηλεκτρονικό Βιβλίο / SCORM / H5P όταν ο κανόνας της ενότητας το ορίζει.
Λεπτομέρειες: skill manolis-eclass-course-kit, `references/eclass-kanones.md`.
"""

README_KATH = """# {title} · {year} · Υλικό καθηγητή ({n} αρχεία)

Ό,τι έχεις εσύ και δεν ανεβαίνει στους μαθητές ή χρειάζεται για εκτύπωση.

| Φάκελος | Τι έχει |
|---|---|
| 01-tests-diagonismata | Τεστ 20΄ και διαγωνίσματα 45΄ (Ομάδες Α/Β): εκτύπωση μαθητή (`-m-`) και λύσεις (`-k-`), ανά ώρα επανάληψης `he1`–`he4`. ΜΟΝΟ σε χαρτί |
| 02-anakefalaiosi-theoria | Ανακεφαλαιωτικά (προπαρασκευαστικά φυλλάδια) και θεωρίες κάθε ώρας |
| 03-ores | ΟΛΟ το πακέτο κάθε ώρας (`hNN/mathitis`, `hNN/kathigitis`): θεωρία, φύλλα, ΦΑ, λύσεις, σχέδιο μαθήματος, παρουσίαση PDF (μαθητής) και PowerPoint με σημειώσεις (καθηγητής), αρχεία Calc/Impress |
| 04-diagnostiko | Διαγνωστικό (έντυπο, λύσεις, GIFT) |
| 05-trapeza-schedia | Τράπεζα ερωτήσεων (`questions.yaml`), `course.yaml`, ετήσιος προγραμματισμός και σχέδια ενοτήτων |
| 07-trapeza-eclass-aiken-qti | Ερωτήσεις ΦΤ/ΦΣ για την **τράπεζα ερωτήσεων eClass**: `trapeza-eclass.html` (οδηγίες + αντιγραφή Aiken ανά ώρα), `aiken-*.txt`, `qti-*.xml` (eClass: Ασκήσεις → Τράπεζα ερωτήσεων → Εισαγωγή) |

## Κανόνες
- Τεστ, διαγωνίσματα, ΦΑ και λύσεις δεν δίνονται ποτέ ηλεκτρονικά στους μαθητές.
- Αν θέλεις κάτι ξανά με άλλους αριθμούς: αλλάζεις την τράπεζα και τρέχεις `bash build/fast.sh <ώρα>` στο αποθετήριο, όχι τα αρχεία εδώ.
- Για το eClass δες το άλλο zip (`eclass-…`).
"""

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for f in (eclass, kathigitis):
        p, n = f()
        print(f"  {p.relative_to(ROOT)}  ({n} αρχεία, {p.stat().st_size / 1e6:.1f} MB)")
    print("  ✓ zip eClass χωρίς διαρροές")
