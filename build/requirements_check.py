"""Έλεγχος απαιτήσεων πριν από το all.sh. Σταματά μόνο αν λείπει κάτι απαραίτητο.
Απαραίτητα: Python 3.8+, pyyaml, python-docx, python-pptx (παρουσιάσεις), Pillow, openpyxl (αρχεία Calc), pandoc ≥ 2.11 (προτείνεται 3),
            LibreOffice (soffice, με Impress) για PDF, αρχεία Calc (build/sheets.py) και Impress (build/decks.py), και με --no-pdf αν υπάρχει hNN-calc.yaml/hNN-imp.yaml.
Προαιρετικά: ffmpeg (δοκιμαστικά MP4), fc-match + Carlito (fonts-crosextra-carlito), rsvg-convert (SVG → PNG).
Εγκατάσταση (Debian/Ubuntu): sudo apt install pandoc libreoffice-writer libreoffice-calc libreoffice-impress fonts-crosextra-carlito ffmpeg librsvg2-bin
                             pip install pyyaml python-docx python-pptx pillow openpyxl
                             (Debian 12+/Ubuntu 23.04+: pip install --break-system-packages …)
"""
import importlib, shutil, subprocess, sys

missing, warn = [], []
for mod, pip in (("yaml", "pyyaml"), ("docx", "python-docx"), ("pptx", "python-pptx"), ("PIL", "pillow"), ("openpyxl", "openpyxl")):
    try: importlib.import_module(mod)
    except ImportError: missing.append(f"python: pip install {pip}")
if not shutil.which("pandoc"): missing.append("pandoc")
import pathlib
calc = any((pathlib.Path(__file__).resolve().parents[1] / "content").glob("*/h*/h*-calc.yaml")) or \
       any((pathlib.Path(__file__).resolve().parents[1] / "content").glob("*/h*/h*-imp.yaml"))   # decks.py: LibreOffice Impress
if ("--no-pdf" not in sys.argv or calc) and not shutil.which("soffice"): missing.append("LibreOffice (soffice) για τα PDF και τα αρχεία Calc")
if not shutil.which("ffmpeg"): warn.append("ffmpeg: χωρίς αυτό δεν φτιάχνονται τα δοκιμαστικά MP4")
if not shutil.which("rsvg-convert"): warn.append("rsvg-convert: για SVG → PNG (rsvg-convert -z 2.5 x.svg -o x.png)")
if shutil.which("fc-match"):
    f = subprocess.run(["fc-match", "Carlito"], capture_output=True, text=True).stdout
    if "Carlito" not in f: warn.append(f"Carlito δεν βρέθηκε (fc-match → {f.strip()}): εγκατέστησε fonts-crosextra-carlito")
else:
    warn.append("fc-match: τα GIF θα βγουν με την ενσωματωμένη γραμματοσειρά του Pillow")
for w in warn: print("  ⚠", w)
if missing:
    print("  ✗ λείπουν:", "; ".join(missing)); sys.exit(1)
