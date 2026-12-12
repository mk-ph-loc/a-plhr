#!/usr/bin/env python3
"""Αρχεία Writer μαθητή (.odt) από hNN-wr.yaml + wr/<όνομα>.md (pandoc). Μόνο αρχεία εκκίνησης μαθητή (hNN-m-wr-*.odt)·
πηγή: content/<ενότητα>/hNN/hNN-wr.yaml (files: name, label, source, formats). Έξοδος: dist/hNN/mathitis/<name>.odt
Χρήση: python3 build/writer.py [content/…/hNN …]   (χωρίς όρισμα: όλες οι ώρες με hNN-wr.yaml)
Το είδος `wr` δηλώνεται στο course.yaml → doc_types (formats: [odt]) και στα eclass.student_docs. Όχι .docx στους μαθητές (το check.py το απαγορεύει)."""
import pathlib, subprocess, sys, yaml
from course import ROOT

def build(folder):
    folder = pathlib.Path(folder); tag = folder.name
    y = folder / f"{tag}-wr.yaml"
    if not y.exists(): return 0
    n = 0
    for f in (yaml.safe_load(y.read_text(encoding="utf-8")) or {}).get("files", []):
        if "-k-" in f["name"]: raise SystemExit(f"{f['name']}: αρχείο καθηγητή στα αρχεία Writer μαθητή")
        out = ROOT / "dist" / tag / "mathitis" / f"{f['name']}.odt"; out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["pandoc", "-f", "markdown", "-t", "odt", "--resource-path", str(folder), str(folder / f["source"]), "-o", str(out)], check=True)
        print(f"  {out.relative_to(ROOT)}"); n += 1
    return n

if __name__ == "__main__":
    dirs = [pathlib.Path(a) for a in sys.argv[1:]] or sorted((ROOT / "content").glob("*/h*/"))
    total = sum(build(d) for d in dirs)
    print(f"[writer] {total} αρχεία Writer")
