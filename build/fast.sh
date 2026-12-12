#!/usr/bin/env bash
# Ελαφριά παραγωγή ΜΙΑΣ ώρας (στη διάρκεια της δουλειάς): έλεγχος + έντυπα + quiz + H5P μόνο της ώρας.
# Χρήση: bash build/fast.sh content/e2-xxx/h09 [--pdf]   (χωρίς --pdf: μόνο Word, πολύ πιο γρήγορα)
# Το πλήρες bash build/all.sh τρέχει ΜΟΝΟ στο τέλος ενότητας/παράδοσης.
set -euo pipefail
cd "$(dirname "$0")/.."
d="${1:?δώσε φάκελο ώρας, π.χ. content/e2-xxx/h09}"; d="${d%/}"
PDF="--no-pdf"; [ "${2:-}" = "--pdf" ] && PDF=""
python3 build/check.py "$d"
python3 build/build.py "$d" $PDF
h=$(basename "$d")
[ -f "$d/$h-quiz.yaml" ] && python3 build/quiz.py "$d/$h-quiz.yaml"
[ -f "$d/$h-h5p.yaml" ] && python3 build/h5p.py "$d/$h-h5p.yaml" || true
echo "✓ fast: $h"
