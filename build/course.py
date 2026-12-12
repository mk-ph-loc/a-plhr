"""Κοινή φόρτωση του course.yaml με προεπιλογές, για όλα τα build scripts.
   from course import ROOT, CFG, hour_tag, hour_key, unit_title
"""
import pathlib, re, yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "course.yaml").read_text(encoding="utf-8"))

_c = CFG.setdefault("course", {})
_c.setdefault("book", "")
_c.setdefault("pages_label", "Βιβλίο σελ.")
_c["qid_prefix"] = str(_c.get("qid_prefix") or "X").strip()
if not re.fullmatch(r"[A-Z0-9]+", _c["qid_prefix"]):
    raise SystemExit(f"course.yaml: qid_prefix «{_c['qid_prefix']}»: μόνο ΚΕΦΑΛΑΙΑ λατινικά και ψηφία")
_p = CFG.setdefault("print", {})
if not _p.get("header"):
    _p["header"] = "  ·  ".join(str(x) for x in (_c.get("school"), _c.get("title"), _c.get("year")) if x)
CFG.setdefault("units", {}); CFG.setdefault("hours", {})
_e = CFG.setdefault("eclass", {})
_e.setdefault("folder", _c.get("code", "mathima"))
_e.setdefault("audience", "μαθητές")
_e["youtube"] = _e.get("youtube") or ""
_e.setdefault("test_hour", "")
_e.setdefault("terminology", "ορολογία του σχολικού βιβλίου")
_e.setdefault("sim_tools", ["Επεξεργαστής κειμένου"])
_e.setdefault("student_docs", [["kan", "Κανονισμός εργαστηρίου"], ["th", "Θεωρία"],
                               ["ft", "Φύλλο εργασίας τάξης"], ["fs", "Φύλλο εργασίας σπιτιού"]])
PREFIX = _c["qid_prefix"]


def hour_tag(h):
    """1 → h01, 'E1' → he1."""
    h = str(h)
    return f"h{int(h):02d}" if h.isdigit() else f"h{h.lower()}"


def hour_key(tag):
    """h01 → 1, he1 → 'E1' (κλειδί στο course.yaml → hours)."""
    s = tag[1:]
    return int(s) if s.isdigit() else s.upper()


def hour_code(tag):
    """h01 → H01, he1 → HE1 (μέρος του κωδικού ερώτησης)."""
    s = tag[1:]
    return f"H{int(s):02d}" if s.isdigit() else "H" + s.upper()


def unit_title(u):
    if isinstance(u, list):
        return " – ".join(unit_title(x) for x in u)
    return CFG["units"].get(u, {}).get("title", "")
