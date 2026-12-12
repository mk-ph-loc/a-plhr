"""Φάκελος διαδραστικού/σελίδων → zip για Ηλεκτρονικό Βιβλίο eClass (αρχεία στη ρίζα, χωρίς φάκελο-γονέα).
Χρήση: python3 build/ebook.py interactives/<όνομα> <όνομα>-ebook   (το all.sh το κάνει για κάθε φάκελο του interactives/)
Απορρίπτει καταλήξεις που δεν δέχεται το eClass (ένα μη επιτρεπόμενο αρχείο απορρίπτει όλο το zip).
"""
import sys, zipfile, pathlib

from course import ROOT
ALLOWED = {"html", "htm", "css", "js", "svg", "png", "jpg", "jpeg", "gif", "mp4", "webm", "mp3", "ogg", "wav",
           "pdf", "woff", "woff2", "sb3", "py", "txt", "xml"}

def make(src, name):
    src = pathlib.Path(src).resolve()
    out = ROOT / "dist" / "eclass"; out.mkdir(parents=True, exist_ok=True)
    z = out / f"{name}.zip"
    skipped = []
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
        for p in sorted(src.rglob("*")):
            if p.is_dir(): continue
            rel = p.relative_to(src).as_posix()
            if ".." in rel or p.suffix.lstrip(".").lower() not in ALLOWED or p.name.startswith("."):
                skipped.append(rel); continue
            f.write(p, rel)
    print(f"  {z.relative_to(ROOT)}" + (f"  (παραλείφθηκαν: {', '.join(skipped)})" if skipped else ""))

if __name__ == "__main__":
    make(sys.argv[1], sys.argv[2])
