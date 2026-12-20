#!/usr/bin/env bash
# Όλη η αλυσίδα: στυλ Word → έλεγχος → έντυπα + παρουσιάσεις (build.py → slides.py) → quiz → zip e-book → αρχεία Calc (sheets.py) → αρχεία Impress (decks.py)
# → ενότητες eClass → έλεγχος διαρροών στα zip Εγγράφων (check.py --dist) → zip μαθήματος.
# Χρήση (από οπουδήποτε): bash build/all.sh            (--no-pdf: μόνο Word, πιο γρήγορα)
set -euo pipefail
shopt -s nullglob
cd "$(dirname "$0")/.."
PDF=""; [ "${1:-}" = "--no-pdf" ] && PDF="--no-pdf"
python3 build/requirements_check.py $PDF
# reference.docx: ξαναφτιάχνεται αν λείπει ή αν άλλαξε το course.yaml (κεφαλίδα, χρώματα)
if [ ! -f templates/reference.docx ] || [ course.yaml -nt templates/reference.docx ]; then python3 build/make_reference.py; fi
hours=(content/*/h*/)
[ ${#hours[@]} -eq 0 ] && echo "  (καμία ώρα στο content/)"
for d in "${hours[@]}"; do python3 build/check.py "$d"; done
python3 build/build.py --all $PDF
python3 build/quiz.py
python3 build/h5p_prep.py                     # hNN-h5p.yaml που λείπουν + dist/h5p/ (μοντέλα, προεπισκόπηση), μόνο FT
python3 build/scorm.py                        # πακέτα SCORM 1.2 → dist/eclass/scorm/ (μόνο FT/FS)
python3 build/vivlio.py                      # Ηλεκτρονικό Βιβλίο: ebook-src/ → interactives/vivlio/ (zip στον επόμενο βρόχο)
python3 build/syllogi.py                     # ενιαία PDF μαθητή: όλα τα φύλλα τάξης / σπιτιού (μάθημα + ενότητες), με περιεχόμενα → dist/eclass/syllogi/
python3 build/odigos.py                      # Ηλεκτρονικό Βιβλίο «Οδηγός ωρών»: σύντομη περιγραφή ώρας + σύνδεσμοι Εγγράφων/online → interactives/odigos-oron/
for d in interactives/*/; do n=$(basename "$d"); python3 build/ebook.py "$d" "$n-ebook"; done
python3 build/sheets.py                       # αρχεία Calc (.ods/.xlsx) από τα hNN-calc.yaml, με επαλήθευση τιμών μέσω LibreOffice
python3 build/h5p_auto.py                    # hNN-h5p.yaml εξάσκησης (μόνο FT) όπου λείπουν· τα χειροκίνητα δεν αλλάζουν
python3 build/h5p.py --all                    # H5P (hNN-h5p.yaml με slides: → dist/h5p/hNN-h5p-<όνομα>.h5p· χωρίς αρχεία: παραλείπεται)
python3 build/writer.py                      # αρχεία Writer μαθητή (.odt) από τα hNN-wr.yaml
python3 build/decks.py                        # αρχεία Impress (.odp/.pptx) από τα hNN-imp.yaml, με επαλήθευση round-trip μέσω LibreOffice
python3 build/make_desc.py                      # Περιγραφή και Περίγραμμα eClass από το course.yaml
if [ -z "$PDF" ]; then python3 build/eclass_units.py; else echo "  (eclass_units.py παραλείπεται χωρίς PDF)"; fi
python3 build/check.py --dist                 # αρχεία Calc/Impress στο dist + ΚΑΜΙΑ διαρροή (-k-, ΦΑ, τεστ…) στα zip Εγγράφων
python3 build/trapeza_eclass.py              # Aiken + QTI (ΦΤ/ΦΣ) για την τράπεζα ερωτήσεων eClass → dist/eclass/trapeza/ (μόνο καθηγητής)
python3 build/syndesmoi.py                   # σύνδεσμοι e-book αναφοράς → TXT/CSV/HTML για τους Συνδέσμους του eClass
python3 build/package.py
python3 build/paradosi.py                     # δύο zip παράδοσης: eclass-… (ό,τι ανεβαίνει) και kathigitis-… (υλικό καθηγητή), με έλεγχο διαρροών
