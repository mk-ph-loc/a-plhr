#!/usr/bin/env python3
"""Αυτόματο hNN-h5p.yaml (H5P Course Presentation εξάσκησης) για κάθε ώρα, από ό,τι υπάρχει ήδη:
  hNN-eclass.yaml (τίτλος, «Σήμερα θα μάθω», κάρτες GIF, lab) · hNN-syn.md (Θυμάμαι, λυμένο παράδειγμα) · τράπεζα: ΜΟΝΟ source FT.

Χρήση:  python3 build/h5p_auto.py [h03 h25 …] [--force]     → content/<ενότητα>/hNN/hNN-h5p.yaml
        python3 build/h5p.py --all                           → dist/h5p/hNN-h5p-<όνομα>.h5p
Ένα yaml που ΔΕΝ ξεκινά με τη γραμμή AUTO (χειροκίνητο) δεν αλλάζει ποτέ· με --force ξαναγράφονται μόνο τα αυτόματα και τα παλιά «pick».
Ροή διαφανειών (references/h5p-kanones.md): εξώφυλλο → Θυμάμαι → λυμένο παράδειγμα → κάρτες → ⭐ Σ/Λ και πολλαπλή (SingleChoiceSet)
→ ⭐⭐ αντιστοίχιση (DragQuestion) → ⭐⭐ σύρε τις λέξεις (DragText) → 🖥️ στο εργαστήριο.
Κανόνας: ΠΟΤΕ FA/FS/TEST/ANA/DIAG στο H5P (ελέγχεται)· το H5P είναι εξάσκηση, όχι αξιολόγηση.
"""
import pathlib, re, sys, yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from course import ROOT, CFG, hour_key

AUTO = "# AUTO: build/h5p_auto.py"
MAXPAIRS = 5


def md_clean(s):
    """markdown syn → σύνταξη h5p.py (έντονα, `κώδικας`, λίστες)."""
    s = re.sub(r"\{q=[^}]*\}|\{\.[a-z]+\}", "", s)
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", s)                 # εικόνες: όχι στο H5P
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    return s.strip()


def fenced(md, name):
    m = re.search(rf"^::: {name}\s*\n(.*?)\n:::", md, re.S | re.M)
    return md_clean(m.group(1)) if m else ""


def one(s):
    return re.sub(r"\s+", " ", str(s)).strip()


def ft_items(tag):
    bank = yaml.safe_load((ROOT / "bank" / "questions.yaml").read_text(encoding="utf-8")) or []
    code = f"-H{tag[1:]}-Q"
    return [q for q in bank if code in q["id"] and q.get("source") == "FT" and not q.get("clone")]


def build_slides(tag, d):
    ecl = yaml.safe_load((d / f"{tag}-eclass.yaml").read_text(encoding="utf-8")) or {}
    syn = (d / f"{tag}-syn.md").read_text(encoding="utf-8")
    k = hour_key(tag)
    hcfg = CFG["hours"][k]
    title = ecl.get("title") or hcfg["title"]
    pages = str(ecl.get("pages") or hcfg.get("pages") or "").replace("-", "–")
    goals = "\n".join(f"- {one(g)}" for g in ecl.get("goals", []))
    cover = f"**Εξάσκηση της Ώρας {k}**\n\n**Σήμερα έμαθα:**\n\n{goals}\n\n" + (f"Βιβλίο σελ. {pages} · " if pages else "") + "Πάτησε «Επόμενη» ➜"
    slides = [{"kind": "cover", "title": title, "body": cover}]
    th = fenced(syn, "thymamai")
    if th:
        slides.append({"kind": "theory", "title": "Τα βασικά", "body": th})
    ex = fenced(syn, "paradeigma")
    if ex:
        slides.append({"kind": "example", "title": "Λυμένο παράδειγμα", "body": ex})
    cards = [[one(c[0]), one(f"{c[1]}: {c[2]}")] for c in ecl.get("gif", []) if len(c) >= 3]
    if cards:
        slides.append({"kind": "cards", "title": "Κάρτες επανάληψης", "ex": {"type": "cards", "intro": "Γύρισε την κάρτα και δες αν το ήξερες", "cards": cards}})
    qs = ft_items(tag)
    sets = []
    for q in qs:
        if q["type"] == "tf":
            for it in q["items"]:
                a = ["Σωστό", "Λάθος"] if it["answer"] else ["Λάθος", "Σωστό"]
                sets.append({"q": f"Σωστό ή Λάθος; {one(it['text'])}", "a": a})
        elif q["type"] == "mc":
            for it in q["items"]:
                i = "ABCD".index(it["answer"])
                sets.append({"q": one(it["text"]), "a": [one(it["options"][i])] + [one(o) for j, o in enumerate(it["options"]) if j != i]})
    for n in range(0, len(sets), 6):
        part = sets[n:n + 6]
        sfx = f" ({n // 6 + 1}/{-(-len(sets) // 6)})" if len(sets) > 6 else ""
        slides.append({"kind": "l1", "title": "Γρήγορες ερωτήσεις" + sfx, "ex": {"type": "single", "sets": part}})
    for q in qs:
        if q["type"] != "match": continue
        pairs = [[one(a), one(b)] for a, b in q["pairs"]]
        rights = [b for _, b in pairs]
        if len(set(rights)) != len(rights) or max(len(a) for a, _ in pairs) > 45:
            # ταξινόμηση (ίδια απάντηση σε πολλές γραμμές) ή μακριές ετικέτες → γρήγορες ερωτήσεις με επιλογές τη δεξιά στήλη
            opts = list(dict.fromkeys(rights + [one(o) for o in (q.get("options") or [])]))
            sets = [{"q": f"{a} → ;", "a": [b] + [o for o in opts if o != b][:3]} for a, b in pairs]
            for n in range(0, len(sets), 6):
                slides.append({"kind": "l2", "title": "Αντιστοίχιση", "body_h": 9, "size": 1.1, "body": one(q["stem"]) + " Διάλεξε τη σωστή απάντηση για κάθε γραμμή.",
                               "ex": {"type": "single", "sets": sets[n:n + 6]}})
            continue
        for n in range(0, len(pairs), MAXPAIRS):
            pp = pairs[n:n + MAXPAIRS]
            if len(pp) < 2: pp = pairs[-2:]
            slides.append({"kind": "l2", "title": "Αντιστοίχιση", "body_h": 9, "size": 1.1, "body": one(q["stem"]) + " Σύρε κάθε στοιχείο στη θέση του.",
                           "ex": {"type": "match", "avail_em": 10.5, "pairs": pp}})
    for q in qs:
        if q["type"] != "fill": continue
        lines, words = [], []
        for it in q["items"]:
            a = it["answer"][0] if isinstance(it["answer"], list) else it["answer"]
            a = one(a)
            if "___" not in it["text"] or not a or "[" in a or "]" in a: continue
            lines.append(one(it["text"]).replace("___", f"[[{a}]]", 1))
            words.append(a)
        if not lines: continue
        intro = "Σύρε τις σωστές λέξεις στα κενά."
        st = one(q.get("stem", ""))
        if st and len(st) < 160: intro = f"{st} Σύρε τις σωστές λέξεις στα κενά."
        slides.append({"kind": "l2", "title": "Σύρε τις λέξεις", "ex": {"type": "drag", "intro": intro, "lines": lines}})
    labs = [one(q["stem"]) for q in qs if q["type"] == "practical"]
    lab = one(ecl.get("lab", ""))
    if labs or lab:
        body = "\n".join(f"- {l}" for l in labs) if labs else lab
        slides.append({"kind": "lab", "title": "Δοκίμασε στον υπολογιστή", "body": body.strip()})
    return title, slides


def main(argv):
    force = "--force" in argv
    want = {a for a in argv if not a.startswith("--")}
    n = 0
    for d in sorted((ROOT / "content").glob("e*/h[0-9][0-9]")):
        tag = d.name
        if want and tag not in want: continue
        if not (d / f"{tag}-syn.md").exists() or not (d / f"{tag}-eclass.yaml").exists(): continue
        f = d / f"{tag}-h5p.yaml"
        if f.exists():
            old = f.read_text(encoding="utf-8")
            manual = not old.startswith(AUTO) and "slides:" in old
            if manual or (old.startswith(AUTO) and not force): continue
        title, slides = build_slides(tag, d)
        src = {"name": "exaskisi", "title": f"Ώρα {hour_key(tag)} · {title} (εξάσκηση)", "lang": "el", "author": "Μανώλης", "slides": slides}
        head = f"{AUTO} από {tag}-eclass.yaml, {tag}-syn.md και ερωτήσεις ΦΤ της τράπεζας. Για χειροκίνητες αλλαγές σβήσε αυτή τη γραμμή.\n"
        f.write_text(head + yaml.safe_dump(src, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")
        n += 1
    print(f"  h5p_auto: {n} αρχεία hNN-h5p.yaml")


if __name__ == "__main__":
    main(sys.argv[1:])
