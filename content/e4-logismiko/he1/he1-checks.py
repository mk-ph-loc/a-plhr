"""Έλεγχοι αριθμών της ώρας ασφαλείας Ε1 (Ενότητες 1-4): δυαδικοί, δεκαεξαδικοί, ASCII και bytes υπολογίζονται με κώδικα.
Ξαναχρησιμοποιεί τους ελέγχους των ωρών 4, 5 και 6 (φιλτράρουν με το id της ώρας HE1)."""
import importlib.util, pathlib
_base = pathlib.Path(__file__).resolve().parents[2] / "e1-psifiakos-kosmos"
_mods = []
for hh in ("h04", "h05", "h06"):
    _p = _base / hh / f"{hh}-checks.py"
    _s = importlib.util.spec_from_file_location(f"{hh}_checks", _p); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
    _mods.append(_m)

import re
def check_md(md, fname, h):
    # «A = 10 … F = 15» είναι δεκαεξαδικά ψηφία, όχι κωδικοί ASCII: δεν τα ελέγχει ο έλεγχος της Ώρας 6
    md = re.sub(r"\b[A-F] = 1[0-5]\b", "·", md)
    for m in _mods:
        if hasattr(m, "check_md"): m.check_md(md, fname, h)

def check_table(*a, **k):
    for m in _mods:
        if hasattr(m, "check_table"): m.check_table(*a, **k)

def check_bank(q, h):
    for m in _mods:
        if hasattr(m, "check_bank"): m.check_bank(q, h)
