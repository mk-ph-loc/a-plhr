"""Έλεγχος πακέτου ώρας πριν την παράδοση.
Χρήση: python3 build/check.py content/e1-<ενότητα>/h01
Γενικοί έλεγχοι (ισχύουν σε κάθε μάθημα):
 1. κάθε {q=…} στα .md υπάρχει στην τράπεζα και κάθε ερώτηση της ώρας εμφανίζεται σε έντυπο·
 2. οι κωδικοί της τράπεζας έχουν τη μορφή {qid_prefix}-E{ενότητα}-H{ώρα}-{Q|D}{αα} και δεν επαναλαμβάνονται·
 3. «ό,τι αξιολογείται έχει εξασκηθεί»: κάθε ερώτηση ΦΑ έχει practice από ΦΤ, κάθε ερώτηση τεστ από ΦΤ/ΦΣ, ίδιου τύπου·
 4. τα *quiz.yaml της ώρας αναφέρονται μόνο σε υπαρκτές ερωτήσεις·
 5. η παρουσίαση (hNN-pres.md) ακολουθεί τη σύμβαση (templates/slides-konvensia.md): γνωστοί τύποι διαφανειών,
    ≤ 6 κουκκίδες, υπαρκτές εικόνες, ΧΩΡΙΣ {q=…}/{.ans}/{.ok} (οι λύσεις δεν μπαίνουν σε διαφάνειες).
    Οι πίνακές της περνούν κι αυτοί από τα check_table/check_md, ώστε οι αριθμοί στις διαφάνειες να ελέγχονται.
Ώρες ασφαλείας (he1…) [διαγώνισμα 45΄: + Q71–Q80 ↔ Q81–Q90, --long]: Ομάδα Α Q31–Q40 ↔ Ομάδα Β Q41–Q50 (ζεύγος +10) με ίδια υπογραφή (τύπος, δυσκολία, βαθμοί,
πλήθος, practice), διαφορετικό περιεχόμενο και διαφορετικό μοτίβο Σ/Λ ή γραμμάτων· quiz: false· TEST μόνο σε έγγραφα
type: test, ANA μόνο σε ana· άθροισμα pts = score· student_docs χωρίς fa/diag/sm/test· σύνοψη χωρίς λύσεις.
Έλεγχοι αριθμών ΑΝΑ ΜΑΘΗΜΑ (προαιρετικοί, φορτώνονται αν υπάρχουν):
 - checks/*.py                         → για όλο το μάθημα (π.χ. μία ανά ενότητα)
 - content/<ενότητα>/hNN/hNN-checks.py → μόνο όταν ελέγχεται η ώρα hNN
Κάθε τέτοιο αρχείο ορίζει όποιες από τις συναρτήσεις θέλει:
   check_table(t, fname, h)   t = πίνακας (λίστα γραμμών, κάθε γραμμή λίστα κελιών)
   check_md(md, fname, h)     όλο το κείμενο ενός .md
   check_bank(q, h)           κάθε εγγραφή της τράπεζας (φίλτραρε με q["id"])
όπου h = βοηθητικά: h.err(μήνυμα), h.val(κελί) (απάντηση ή τιμή), h.num(κείμενο) (ακέραιος ή None),
h.tag (π.χ. "h01"), h.prefix (π.χ. "X").
Αρχεία Calc/Impress και Έγγραφα eClass (και στον έλεγχο ώρας και με «python3 build/check.py --dist» μετά το eclass_units.py):
 - κάθε hNN-[m|k]-calc-*.ods/.xlsx που αναφέρει .md της ώρας δηλώνεται στο hNN-calc.yaml, κάθε hNN-[m|k]-imp-*.odp/.pptx/.pdf
   στο hNN-imp.yaml (με --dist: υπάρχει στο dist/)·
 - ΑΠΟΤΥΓΧΑΝΕΙ αν αρχείο -k- (π.χ. -k-calc-, -k-imp-), λύσεις, ΦΑ, διαγνωστικό, σχέδιο, τεστ, pptx/docx ή φάκελος kathigitis
   βρεθεί σε hNN-eggrafa.zip ή eggrafa-ola.zip· ΕΞΑΙΡΕΣΗ: το .pptx αρχείου εκκίνησης Impress μαθητή (hNN-m-imp-*.pptx)
   επιτρέπεται (η παρουσίαση ώρας -pres.pptx ΟΧΙ)· στο eggrafa-ola.zip ούτε δοκιμαστικά μέσα· κάθε αρχείο Calc/Impress
   μαθητή είναι στο zip της ώρας του.
"""
import sys, re, pathlib, yaml, itertools, importlib.util, types, zipfile
from course import ROOT, PREFIX, CFG, hour_code

errors, notes = [], []
def err(m): errors.append(m)

ANS = re.compile(r"\[([^\]]*)\]\{\.ans[^}]*\}")
def val(cell):                                   # τιμή κελιού: απάντηση ή δοσμένη τιμή
    m = ANS.search(cell); s = (m.group(1) if m else cell).strip()
    return s.replace("**", "")
def num(s):
    s = s.replace(".", "").replace(" ", "")
    return int(s) if re.fullmatch(r"\d+", s) else None

def tables(md):
    rows, cur = [], []
    for line in md.splitlines():
        if line.startswith("|") and not line.startswith("| ☐"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", c) for c in cells if c): cur.append(cells)
        elif cur:
            rows.append(cur); cur = []
    if cur: rows.append(cur)
    return rows

def load_plugins(folder):
    files = sorted((ROOT / "checks").glob("*.py")) if (ROOT / "checks").exists() else []
    files += sorted(folder.glob("*-checks.py"))
    mods = []
    for f in files:
        spec = importlib.util.spec_from_file_location(f"chk_{f.stem.replace('-', '_')}", f)
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); mods.append((f, m))
    return mods

def front(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    return (yaml.safe_load(m.group(1)), m.group(2)) if m else ({}, text)

def sig(q):
    """Υπογραφή ισοδυναμίας Α/Β: τύπος, δυσκολία, βαθμοί, πλήθος υποερωτημάτων, σύνολο practice."""
    n = len(q.get("items") or q.get("pairs") or [])
    return (q["type"], q.get("difficulty"), q.get("points"), n, tuple(sorted(q.get("practice") or [])))

def answer_pattern(q):
    """Μοτίβο θέσεων: Σ/Λ (tf), γράμματα (mc), γράμμα ανά ζεύγος (match με πεδίο options)."""
    if q["type"] == "tf": return "".join("Σ" if i.get("answer") else "Λ" for i in q.get("items", []))
    if q["type"] == "mc": return "".join(str(i.get("answer")) for i in q.get("items", []))
    if q["type"] == "match" and q.get("options"):          # χωρίς options τα γράμματα μπαίνουν με τη σειρά εμφάνισης
        opts = q["options"]
        return "".join("ΑΒΓΔΕΖΗΘ"[opts.index(r)] if r in opts else "?" for _, r in q.get("pairs", []))
    return None

def hour_checks(folder, tag, bank_list, bank):
    """Έλεγχοι ώρας ασφαλείας (he1…): ισοδυναμία Α/Β, άθροισμα βαθμών, διαρροές προς μαθητές."""
    code = hour_code(tag)
    tests = [q for q in bank_list if f"-{code}-" in q["id"] and q.get("source") == "TEST"]
    byid = {q["id"]: q for q in tests}
    for q in tests:
        if q.get("quiz") is not False: err(f'{q["id"]}: ερώτηση τεστ χωρίς quiz: false (ΠΟΤΕ σε quiz/eClass)')
        n = int(q["id"][-2:])                       # Ομάδα Α = Q31-Q40, Ομάδα Β = Q41-Q50 (ζεύγος = +10)
        if 31 <= n <= 40 or 71 <= n <= 80:
            b = byid.get(q["id"][:-2] + f"{n + 10}")
            if not b: err(f'{q["id"]}: δεν υπάρχει ζεύγος Ομάδας Β (Q{n + 10})'); continue
            if sig(q) != sig(b): err(f'{q["id"]} ≠ {b["id"]}: διαφορετική υπογραφή (τύπος/δυσκολία/βαθμοί/πλήθος/practice) {sig(q)} / {sig(b)}')
            ta = [(i.get("text"), i.get("answer")) for i in q.get("items", [])] + [tuple(x) for x in q.get("pairs", [])] + [(q["stem"], q.get("answer"))]
            tb = [(i.get("text"), i.get("answer")) for i in b.get("items", [])] + [tuple(x) for x in b.get("pairs", [])] + [(b["stem"], b.get("answer"))]
            if ta == tb: err(f'{q["id"]} και {b["id"]} είναι πανομοιότυπες')
            pa, pb = answer_pattern(q), answer_pattern(b)       # Σ/Λ, γράμματα mc/αντιστοίχισης: όχι ίδιες θέσεις
            if pa and pa == pb and len(pa) > 1: err(f'{q["id"]}/{b["id"]}: ίδιο μοτίβο απαντήσεων {pa} (η Ομάδα Β αντιγράφει θέσεις της Α)')
        elif (41 <= n <= 50 or 81 <= n <= 90) and q["id"][:-2] + f"{n - 10}" not in byid:
            err(f'{q["id"]}: δεν υπάρχει ζεύγος Ομάδας Α (Q{n - 10})')
    docs = {}
    for md in sorted(folder.glob("*.md")):
        fm, body = front(md.read_text(encoding="utf-8"))
        ids = re.findall(r"\{q=([A-Z0-9-]+)(?: pts=([\d.,]+))?", body)
        docs[md.name] = (fm, ids)
        for qid, _ in ids:
            src = bank.get(qid, {}).get("source")
            if src == "TEST" and fm.get("type") != "test": err(f"{md.name}: ερώτηση τεστ {qid} σε έντυπο τύπου {fm.get('type')} (διαρροή)")
            if fm.get("type") == "test" and src != "TEST": err(f"{md.name}: {qid} δεν είναι source TEST")
            if fm.get("type") == "ana" and src != "ANA": err(f"{md.name}: {qid} δεν είναι source ANA")
        if fm.get("type") == "syn" and re.search(r"\{\.ans|\{\.ok\}", body): err(f"{md.name}: λύσεις μέσα στη σύνοψη (βγαίνει στη σελίδα eClass)")
    grp = {"a": range(31, 41), "b": range(41, 51),
           "a45": list(range(31, 41)) + list(range(71, 81)), "b45": list(range(41, 51)) + list(range(81, 91))}   # a45/b45 = διαγώνισμα 45΄ /100
    for name, (fm, ids) in docs.items():
        if fm.get("type") == "test":
            g = str(fm.get("variant", "")).lower()
            want = {q["id"] for q in tests if int(q["id"][-2:]) in grp.get(g, ())}
            if {i for i, _ in ids} != want: err(f"{name}: οι ερωτήσεις του εγγράφου ≠ ερωτήσεις της ομάδας {g.upper()} στην τράπεζα")
            for qid, pts in ids:
                if g.endswith("45"):
                    if str(pts) != "5": err(f"{name}: {qid} pts={pts} (στο διαγώνισμα 45΄ κάθε ερώτηση 5 μ.)")
                elif qid in bank and str(bank[qid].get("points")) != str(pts).replace(",", "."): err(f"{name}: {qid} pts={pts} ≠ τράπεζα {bank[qid].get('points')}")
        if fm.get("type") in ("test", "fa") and "score" in fm:
            tot = sum(float(str(p).replace(",", ".")) for _, p in ids if p)
            if abs(tot - float(fm["score"])) > 1e-9: err(f"{name}: άθροισμα pts={tot} ≠ score {fm['score']}")
    forb = {k for k, _ in CFG["eclass"]["student_docs"]} & {"fa", "diag", "sm", "test"}
    if forb: err(f"course.yaml → eclass.student_docs περιέχει {sorted(forb)}")

ID = re.compile(rf"^{re.escape(PREFIX)}-E\d+-H(\d\d|E\d+)-[QD]\d\d[a-z]?$")

# ---------------------------------------------------------------- αρχεία Calc/Impress και zip των Εγγράφων eClass (διαρροές)
# είδος → (δηλωτικό hNN-<είδος>.yaml, καταλήξεις που αναγνωρίζονται στα .md, προεπιλογή formats μαθητή / καθηγητή, script)
ASSETS = {"calc": ("calc", "ods|xlsx", ["ods", "xlsx"], ["ods"], "build/sheets.py"),
          "imp":  ("imp", "odp|pptx|pdf", ["odp", "pptx"], ["odp"], "build/decks.py")}
def asset_ref(kind): return re.compile(rf"\b(h(?:\d\d|e\d)-[mk]-{kind}-[a-z0-9-]+)\.({ASSETS[kind][1]})\b")
CALC_REF = asset_ref("calc")
LEAK = re.compile(r"-k-|-(fa|diag|sm|test)-|-lys[ei]")       # λύσεις/καθηγητής, ΦΑ, διαγνωστικό, σχέδιο, τεστ
STUDENT_PPTX = re.compile(r"^h(?:\d\d|e\d)-m-imp-[a-z0-9-]+\.pptx$")   # η ΜΟΝΗ εξαίρεση στο «pptx μόνο καθηγητής»
TEST_MEDIA = re.compile(r"-(infographic|voithitiki|video|prosomoiosi)\.(png|mp4)$")

def asset_declared(folder, kind):
    """{(όνομα, κατάληξη)} που δηλώνει το hNN-<είδος>.yaml της ώρας (calc: build/sheets.py, imp: build/decks.py)."""
    y = folder / f"{folder.name}-{ASSETS[kind][0]}.yaml"
    if not y.exists(): return set()
    out = set()
    for f in (yaml.safe_load(y.read_text(encoding="utf-8")) or {}).get("files", []):
        who = "m" if f"-m-{kind}-" in f["name"] else "k"
        for ext in f.get("formats") or (ASSETS[kind][2] if who == "m" else ASSETS[kind][3]): out.add((f["name"], ext))
    return out

def calc_declared(folder): return asset_declared(folder, "calc")

def asset_checks(folder, kind, dist=False):
    """Κάθε αρχείο του είδους που αναφέρουν τα .md της ώρας (ΦΤ, σχέδιο…) δηλώνεται στο hNN-<είδος>.yaml· με dist=True υπάρχει και στο dist/."""
    decl = asset_declared(folder, kind)
    yname, script = f"{folder.name}-{ASSETS[kind][0]}.yaml", ASSETS[kind][4]
    for md in sorted(folder.glob("*.md")):
        text = md.read_text(encoding="utf-8")
        for name, ext in sorted(set(asset_ref(kind).findall(text))):
            if not name.startswith(folder.name + "-"): err(f"{md.name}: αναφέρει το {name}.{ext} άλλης ώρας")
            if (name, ext) not in decl: err(f"{md.name}: αναφέρει το {name}.{ext}, που δεν δηλώνεται στο {yname} ({script})")
            if f"-k-{kind}-" in name and md.name.rsplit("-", 1)[-1] in ("ft.md", "fs.md", "fa.md", "th.md", "syn.md"):
                err(f"{md.name}: αρχείο καθηγητή {name}.{ext} σε έντυπο μαθητή")
    for name, _ in decl:
        if f"-m-{kind}-" in name and LEAK.search(name): err(f"{yname}: αρχείο μαθητή {name} με όνομα λύσης/καθηγητή")
    if dist:
        for name, ext in sorted(decl):
            p = ROOT / "dist" / folder.name / ("mathitis" if f"-m-{kind}-" in name else "kathigitis") / f"{name}.{ext}"
            if not p.exists(): err(f"λείπει το {p.relative_to(ROOT)} (τρέξε {script})")
    return decl

def calc_checks(folder, dist=False): return asset_checks(folder, "calc", dist)
def imp_checks(folder, dist=False): return asset_checks(folder, "imp", dist)

def zip_checks(tags=None):
    """Τα zip των Εγγράφων (dist/eclass/eggrafa) ΔΕΝ έχουν αρχεία καθηγητή, λύσεις, ΦΑ, διαγνωστικό, σχέδιο, τεστ, pptx/docx
    (εξαίρεση: hNN-m-imp-*.pptx)· το eggrafa-ola.zip ούτε τα δοκιμαστικά μέσα της test_hour· κάθε αρχείο Calc/Impress
    μαθητή του dist είναι στο zip της ώρας του."""
    egg = ROOT / "dist" / "eclass" / "eggrafa"
    zips = sorted(egg.glob("*.zip")) if egg.exists() else []
    if tags is not None: zips = [z for z in zips if z.name == "eggrafa-ola.zip" or z.name.split("-eggrafa")[0] in tags]
    for z in zips:
        with zipfile.ZipFile(z) as zf: names = zf.namelist()
        for n in names:
            base = n.rsplit("/", 1)[-1]
            if LEAK.search(base) or "kathigitis" in n or base.endswith(".docx") or (base.endswith(".pptx") and not STUDENT_PPTX.match(base)):
                err(f"{z.name}: ΔΙΑΡΡΟΗ προς τους μαθητές: {n}")
            if z.name == "eggrafa-ola.zip" and TEST_MEDIA.search(base): err(f"{z.name}: δοκιμαστικό αρχείο μέσων {n}")
        if z.name != "eggrafa-ola.zip":
            tag = z.name.split("-eggrafa")[0]
            for kind, lab in (("calc", "Calc"), ("imp", "Impress")):
                for p in sorted((ROOT / "dist" / tag / "mathitis").glob(f"{tag}-m-{kind}-*")):
                    if not any(n.endswith("/" + p.name) for n in names): err(f"{z.name}: λείπει το αρχείο {lab} {p.name}")
    return zips

def dist_main():
    """python3 build/check.py --dist : μετά τα sheets.py + eclass_units.py (το καλεί το all.sh)."""
    n = k = 0
    for folder in sorted((ROOT / "content").glob("*/h*/")):
        n += len(calc_checks(folder, dist=True)); k += len(imp_checks(folder, dist=True))
    zips = zip_checks()
    print(f"[check] dist: {n} αρχεία Calc και {k} αρχεία Impress δηλωμένα, {len(zips)} zip Εγγράφων")
    for e in errors: print("  ✗", e)
    print("  ✓ όλα σωστά" if not errors else f"  {len(errors)} σφάλματα")
    return 1 if errors else 0

def main(folder):
    folder = pathlib.Path(folder).resolve()
    bank_path = ROOT / "bank" / "questions.yaml"
    bank_list = yaml.safe_load(bank_path.read_text(encoding="utf-8")) if bank_path.exists() else []
    bank_list = bank_list or []
    bank = {q["id"]: q for q in bank_list}
    if len(bank) != len(bank_list): err("διπλός κωδικός στην τράπεζα")
    for q in bank_list:
        if not ID.match(q["id"]): err(f'{q["id"]}: μορφή κωδικού ≠ {PREFIX}-E<ενότητα>-H<ώρα>-Q<αα> (πρόθεμα από course.yaml → qid_prefix)')
        for k in ("type", "difficulty", "source", "sheet", "stem"):
            if k not in q: err(f'{q["id"]}: λείπει το πεδίο {k}')
    tag = folder.name
    h = types.SimpleNamespace(err=err, val=val, num=num, tag=tag, prefix=PREFIX, notes=notes)
    plugins = load_plugins(folder)
    used = set()
    for md in sorted(folder.glob("*.md")):
        s = md.read_text(encoding="utf-8")
        if md.name.endswith("-pres.md"):             # παρουσίαση: έλεγχος σύμβασης (build/slides.py)
            try:
                import slides
                fm_, body_ = slides.split_fm(s)
                for e in slides.parse(body_, md)[1]: err(f"{md.name}: {e}")
            except ImportError as e:
                err(f"{md.name}: δεν ελέγχθηκε ({e}): pip install python-pptx")
        for q in re.findall(r"\{q=([A-Z0-9-]+)", s):
            used.add(q)
            if q not in bank: err(f"{md.name}: {q} δεν υπάρχει στην τράπεζα")
        for t in tables(s):
            for _, m in plugins:
                if hasattr(m, "check_table"): m.check_table(t, md.name, h)
        for _, m in plugins:
            if hasattr(m, "check_md"): m.check_md(s, md.name, h)
    infix = f"-{hour_code(tag)}-" if re.fullmatch(r"h(\d+|e\d+)", tag) else None
    if infix:
        for q in bank_list:
            if infix in q["id"] and q["id"] not in used and not str(q.get("sheet", "")).endswith("γρήγορους"):
                err(f"{q['id']} στην τράπεζα αλλά σε κανένα έντυπο")
    for q in bank_list:
        for _, m in plugins:
            if hasattr(m, "check_bank"): m.check_bank(q, h)
        if q.get("source") in ("FA", "TEST", "ANA"):
            pr = q.get("practice") or []
            if not pr: err(f'{q["id"]}: αξιολόγηση χωρίς practice')
            ok_src = ("FT",) if q["source"] == "FA" else ("FT", "FS")
            for p in pr:
                if p not in bank: err(f'{q["id"]}: practice {p} δεν υπάρχει'); continue
                if bank[p]["source"] not in ok_src: err(f'{q["id"]}: practice {p} από {bank[p]["source"]} (επιτρέπεται {ok_src})')
                if bank[p]["type"] != q["type"]: err(f'{q["id"]} ({q["type"]}) ≠ τύπος {p} ({bank[p]["type"]})')
    for qy in folder.glob("*quiz.yaml"):
        qz = yaml.safe_load(qy.read_text(encoding="utf-8"))
        for i in itertools.chain(*qz["items"].values()):
            if i not in bank: err(f"{qy.name}: {i} δεν υπάρχει")
            elif bank[i].get("source") == "TEST": err(f"{qy.name}: {i} είναι ερώτηση τεστ (ΠΟΤΕ σε quiz)")
    if re.fullmatch(r"he\d+", tag): hour_checks(folder, tag, bank_list, bank)
    calc_checks(folder)                              # αρχεία Calc που αναφέρουν τα έντυπα → δηλωμένα στο hNN-calc.yaml
    imp_checks(folder)                               # αρχεία Impress → δηλωμένα στο hNN-imp.yaml
    zip_checks({tag})                                # αν υπάρχουν ήδη zip Εγγράφων: καμία διαρροή (πλήρης έλεγχος: --dist)
    extra = f", έλεγχοι μαθήματος: {', '.join(f.name for f, _ in plugins)}" if plugins else ""
    print(f"[check] {folder.relative_to(ROOT)}: {len(used)} ερωτήσεις σε έντυπα, {len(bank_list)} στην τράπεζα{extra}")
    for e in errors: print("  ✗", e)
    print("  ✓ όλα σωστά" if not errors else f"  {len(errors)} σφάλματα")
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(dist_main() if sys.argv[1] == "--dist" else main(sys.argv[1]))
