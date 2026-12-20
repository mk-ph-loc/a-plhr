"""Ενότητες eClass: hNN-eclass.yaml + hNN-syn.md → dist/eclass/enotites-eclass.html
(τίτλος, ετικέτες, περιγραφή HTML με κουμπιά αντιγραφής),
dist/eclass/media/ (GIF εννοιών) και dist/eclass/eggrafa/*.zip (για τα Έγγραφα του eClass, με «αποσυμπίεση»).
Στα Έγγραφα: τα PDF μαθητή των student_docs, τα αρχεία Calc μαθητή (hNN-m-calc-*.ods/.xlsx, είδος calc με formats) και
τα αρχεία Impress μαθητή (hNN-m-imp-*.odp/.pptx, είδος imp: το .pptx μαθητή είναι η ΜΟΝΗ εξαίρεση στο «pptx μόνο καθηγητής»),
που φαίνονται ως σύνδεσμοι στη λίστα «Φυλλάδια και αρχεία» της περιγραφής. ΠΟΤΕ αρχεία -k- (λύσεις), ΦΑ, διαγνωστικό, τεστ.
Τρέχει ΜΕΤΑ το build.py (χρειάζεται τα PDF), το sheets.py (αρχεία Calc) και το decks.py (αρχεία Impress).  Χρήση: python3 build/eclass_units.py
Η περιγραφή χρησιμοποιεί μόνο ό,τι περνά το φίλτρο του eClass (HTMLPurifier): πίνακες, χρώματα,
περιγράμματα. ΟΧΙ svg, εικόνες data:, border-radius, flex.
Ρυθμίσεις: course.yaml → eclass (folder, audience, youtube, test_hour, student_docs, sim_tools, terminology).
Απαιτήσεις: Pillow, γραμματοσειρά Carlito (fc-match, αλλιώς ό,τι δώσει το fc-match / η ενσωματωμένη του Pillow),
ffmpeg μόνο για τα δοκιμαστικά MP4 της test_hour (χωρίς ffmpeg παραλείπονται).
"""
import functools, html, json, pathlib, re, shutil, subprocess, tempfile, zipfile, yaml
from PIL import Image, ImageDraw, ImageFont
from course import ROOT, CFG, hour_key
C = {k: ("#" + v["fill"], "#" + v["line"]) for k, v in CFG["colors"]["boxes"].items()}
CELL = {"b": "#DEEBF7", "g": "#E2F0D9", "y": "#FFF2CC", "o": "#FCE4D6", "p": "#EDE4F5", "r": "#FBE5E5"}

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"\^(.+?)\^", r"<sup>\1</sup>", s)

def box(title, body, fill, line, style="solid"):
    return (f'<div style="background-color:{fill};border:1px {style} {line};border-left:8px solid {line};'
            f'padding:10px 14px;margin:0 0 12px 0;color:#1f1f1f;">'
            f'<p style="margin:0 0 6px 0;color:{line};font-size:18px;"><strong>{title}</strong></p>{body}</div>\n')

def ul(items): return '<ul style="margin:0;">' + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>"

def schema(sc):
    out = '<table style="border-collapse:collapse;margin:0 auto 4px auto;text-align:center;"><tbody>'
    for row in sc["rows"]:
        out += "<tr>"
        for cell in row:
            k, t = cell.split(":", 1)
            st = "padding:8px 14px;border:2px solid #ffffff;"
            if k == "h": st += f"background-color:{HEAD};color:#ffffff;font-weight:bold;"
            elif k.startswith("#"):
                fg = "#000000" if k.upper() in ("#00FF00", "#FFFF00", "#FFFFFF") else "#ffffff"
                st += f"background-color:{k};color:{fg};font-weight:bold;"
            elif k in CELL: st += f"background-color:{CELL[k]};font-weight:bold;font-size:18px;"
            out += f'<td style="{st}">{html.escape(t)}</td>'
        out += "</tr>"
    return out + f'</tbody></table><p style="text-align:center;margin:0;"><em>{html.escape(sc["caption"])}</em></p>'

def fenced(md, name):
    m = re.search(rf"^::: {name}\n(.*?)\n:::", md, re.S | re.M)
    return m.group(1).strip() if m else ""

E = CFG["eclass"]
FOLDER = E["folder"]                          # φάκελος στα Έγγραφα του eClass
HEAD = "#" + CFG["colors"].get("title", "1F4E79")
LAB = ("#" + CFG["colors"]["doc_types"]["ft"]["fill"], "#" + CFG["colors"]["doc_types"]["ft"]["line"])
FORBIDDEN = {"fa", "diag", "sm", "test"}      # ΠΟΤΕ στους μαθητές: ΦΑ/διαγνωστικό/τεστ γράφονται στην τάξη, sm είναι καθηγητή
DOCS = [(k, l) for k, l in E["student_docs"]]
# Καταλήξεις ανά είδος: PDF, εκτός αν το course.yaml → doc_types δίνει formats (π.χ. calc: [ods, xlsx]).
FORMATS = {k: v.get("formats", ["pdf"]) for k, v in CFG["doc_types"].items()}
FMT_LABEL = {"ods": "LibreOffice, .ods", "xlsx": "για Excel, .xlsx", "odp": "LibreOffice, .odp", "pptx": "για PowerPoint, .pptx"}   # ετικέτα συνδέσμου όταν ένα είδος έχει πολλές μορφές
LEAK = re.compile(r"-k-|-(fa|diag|sm|test)-|-lys[ei]")                  # ό,τι ταιριάζει ΔΕΝ μπαίνει ποτέ στα Έγγραφα (και το check.py το ελέγχει)
if FORBIDDEN & {k for k, _ in DOCS}:
    raise SystemExit(f"course.yaml → eclass.student_docs: απαγορεύονται τα {sorted(FORBIDDEN & {k for k, _ in DOCS})}")
TEST_HOUR = E.get("test_hour")                # στο zip της μπαίνουν δοκιμαστικά μέσα
WEB = ROOT / "templates" / "web"

@functools.lru_cache(maxsize=None)
def font(size, bold=False):
    path = ""
    if shutil.which("fc-match"):
        path = subprocess.run(["fc-match", "-f", "%{file}", "Carlito:bold" if bold else "Carlito"],
                              capture_output=True, text=True).stdout.strip()
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default(size)   # Pillow ≥ 10.1

def card(head, big, small, fill, line, size=(800, 450)):
    im = Image.new("RGB", size, fill); d = ImageDraw.Draw(im); w, h = size
    d.rectangle([0, 0, w - 1, h - 1], outline=line, width=10)
    for text, y, px, color, bold in ((head, 0.19, 46, line, True), (big, 0.5, 80, "#1f1f1f", True),
                                     (small, 0.80, 32, "#1f1f1f", False)):
        while d.textlength(text, font=font(px, bold)) > w - 60: px -= 2
        d.text((w / 2, h * y), text, font=font(px, bold), fill=color, anchor="mm")
    return im

def make_gif(frames, out):
    colors = {"b": C["thymamai"], "g": C["paradeigma"], "y": C["info"], "o": ("#FCE4D6", "#C55A11"), "p": C["forfast"]}
    ims = [card(a, b, c, *colors[k]) for a, b, c, k in frames]
    out.parent.mkdir(parents=True, exist_ok=True)
    ims[0].save(out, save_all=True, append_images=ims[1:], duration=2500, loop=0)

def test_media(folder, tag):
    """Δοκιμαστικά αρχεία: αντικαθίστανται από τα δικά σου, με ΙΔΙΟ όνομα."""
    out = []
    for name, head, size in (("infographic", "Infographic", (800, 1000)), ("voithitiki", "Βοηθητική εικόνα", (800, 450))):
        p = folder / f"{tag}-{name}.png"
        card("ΔΟΚΙΜΗ", head, f"Αντικατέστησέ το με το {p.name}", *C["info"], size=size).save(p); out.append(p)
    if not shutil.which("ffmpeg"):
        print("  (χωρίς ffmpeg: παραλείπονται τα δοκιμαστικά MP4)"); return out
    for name, head in (("video", "Βίντεο"), ("prosomoiosi", "Προσομοίωση")):
        p = folder / f"{tag}-{name}.mp4"
        with tempfile.TemporaryDirectory() as t:
            card("ΔΟΚΙΜΗ", head, f"Αντικατέστησέ το με το {p.name}", *C["thymamai"]).save(f"{t}/f.png")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-i", f"{t}/f.png", "-t", "5", "-r", "10",
                            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(p)], check=True)
        out.append(p)
    return out

def sup(t):
    """2^n^ → 2ⁿ για απλό κείμενο."""
    return re.sub(r"\^([^^]+)\^", lambda m: m.group(1).translate(str.maketrans("0123456789n", "⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ")), t)

def core(meta, syn):
    """Τα σταθερά πλαίσια της περιγραφής (τα προαιρετικά χτίζονται στη σελίδα)."""
    theory = [l[2:] for l in fenced(syn, "thymamai").splitlines() if l.startswith("- ")]
    example = "".join(f'<p style="margin:0;">{inline(l)}</p>' for l in fenced(syn, "paradeigma").splitlines() if l.strip())
    plain = lambda t: sup(t).replace("**", "")
    return {"goalsBox": box("🎯 Σήμερα θα μάθω", ul(meta["goals"]), *C["info"]),
            "theoryBox": box("📘 Θυμάμαι", ul(theory), *C["thymamai"]),
            "schemaBox": box("🧩 Σχήμα", schema(meta["schema"]), "#FFFFFF", "#7F7F7F"),
            "exampleBox": box("✅ Λυμένο παράδειγμα", example, *C["paradeigma"]),
            "labBox": box("💻 Στο εργαστήριο", f'<p style="margin:0;">{inline(meta["lab"])}</p>', *LAB),
            "goals": [plain(g) for g in meta["goals"]], "theory": [sup(t) for t in theory],
            "lab": plain(meta["lab"])}

def asset_label(p):
    """label αρχείου Calc/Impress από το δηλωτικό της ώρας (hNN-calc.yaml / hNN-imp.yaml), αλλιώς None."""
    m = re.match(r"^(h\w+?)-m-(calc|imp)-", p.name)
    if not m: return None
    for y in (ROOT / "content").glob(f"*/{m.group(1)}/{m.group(1)}-{m.group(2)}.yaml"):
        for f in (yaml.safe_load(y.read_text(encoding="utf-8")) or {}).get("files", []):
            if f["name"] == p.stem and f.get("label"): return f["label"]
    return None

LINKS = yaml.safe_load((ROOT / "plan" / "eclass-links.yaml").read_text(encoding="utf-8"))   # H5P και Γραμμές μάθησης ανά ώρα

def synth(tag, n):
    """Ώρες επανάληψης χωρίς hNN-eclass.yaml (he3-he5): τίτλος, στόχοι και GIF από το course.yaml."""
    h = CFG["hours"][n]; units = h["unit"] if isinstance(h["unit"], list) else [h["unit"]]
    title = "Επανάληψη " + ("Ενότητας " + str(units[0]) if len(units) == 1 else f"Ενοτήτων {units[0]}-{units[-1]}")
    names = [CFG["units"][u]["title"] for u in units]
    goals = [f"Ενότητα {u}: {t}." for u, t in zip(units, names)]
    shown = names[:3]
    frames = [(title, "Ανακεφαλαίωση", "Επαναλαμβάνω τα βασικά.", "y")] + \
             [(f"Ενότητα {u}", t, "Θυμάμαι τις βασικές έννοιες.", k) for u, t, k in zip(units, shown, "bgo")]
    return {"title": title, "tags": ["Πληροφορική", "επανάληψη", "Ανακεφαλαίωση"] + [f"Ενότητα {u}" for u in units],
            "goals": goals, "gif": frames, "pages": h.get("pages", "")}

def metas():
    done = set()
    for y in sorted((ROOT / "content").glob("*/h*/h*-eclass.yaml")):
        done.add(y.parent.name); yield y.parent.name, yaml.safe_load(y.read_text(encoding="utf-8")), y.parent
    for d in sorted((ROOT / "content").glob("*/he*/")):
        if d.name not in done and (d / f"{d.name}-pres.md").exists():
            yield d.name, synth(d.name, hour_key(d.name)), d

def collect():
    out = ROOT / "dist" / "eclass"
    for tag, meta, hdir in metas():
        n = hour_key(tag)
        num = f"{n:02d}" if isinstance(n, int) else "Ε" + n[1:]      # ώρες ασφαλείας: «Ε1» με ελληνικό Ε
        syn = (hdir / f"{tag}-syn.md").read_text(encoding="utf-8") if (hdir / f"{tag}-syn.md").exists() else ""
        gif = out / "media" / tag / f"{tag}-ennoies.gif"; make_gif(meta["gif"], gif)
        pdfs = []
        for kind, label in DOCS:
            fmts = FORMATS.get(kind, ["pdf"])
            for ext in fmts:
                found = sorted(p for p in (ROOT / "dist" / tag / "mathitis").glob(f"{tag}-m-{kind}-*.{ext}") if not LEAK.search(p.name))
                for p in found:
                    lab = label if len(fmts) == 1 else f"{label} ({FMT_LABEL.get(ext, '.' + ext)})"   # calc: .ods / .xlsx
                    if len(found) > 1 and asset_label(p):   # πολλά αρχεία Calc/Impress: ετικέτα από το hNN-<είδος>.yaml (label)
                        lab = f"{lab}: {asset_label(p)}"
                    elif len(found) > 1:                    # πολλά έγγραφα ίδιου είδους (ana e1/e2): ετικέτα με το variant
                        v = p.stem.rsplit("-", 1)[-1]
                        lab = f"{lab} Ενότητας {v[1:]}" if re.fullmatch(r"e\d+", v) else f"{lab} {v.upper()}"
                    pdfs.append((p, lab))
        if not pdfs: raise SystemExit(f"{tag}: λείπουν τα PDF, τρέξε πρώτα build/build.py")
        # Παρουσίαση: ΜΟΝΟ το PDF μαθητή (hNN-m-pres-…pdf, χωρίς σημειώσεις). Το pptx (kathigitis/) δεν μπαίνει ποτέ.
        pres = next(([p.name, l] for p, l in pdfs if p.name.startswith(f"{tag}-m-pres-")), None)
        files = [p for p, _ in pdfs] + [gif]
        if tag == TEST_HOUR: files += test_media(gif.parent, tag)
        z = out / "eggrafa" / f"{tag}-eggrafa.zip"; z.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            for p in files: zf.write(p, f"{FOLDER}/{tag}/{p.name}")
        pages = meta.get("pages", CFG["hours"].get(n, {}).get("pages", ""))
        yield {"tag": tag, "n": n, "title": f"{num}. {meta['title']}", "short": meta["title"],
               "tags": ", ".join(meta["tags"]), "zip": z.name, "files": [p.name for p in files],
               "pages": str(pages or ""), "youtube": meta.get("youtube") or E["youtube"],
               "docs": [[p.name, l] for p, l in pdfs], "pres": pres, "h5p": (LINKS["units"].get(tag) or {}).get("h5p"),
               "lp": (LINKS["units"].get(tag) or {}).get("lp", []), **(core(meta, syn) if syn else {"goalsBox": box("🎯 Σήμερα θα μάθω", ul(meta["goals"]), *C["info"]), "goals": [sup(g).replace("**", "") for g in meta["goals"]]})}

def order(tag):
    """Σειρά μαθήματος: h01…, με την ώρα επανάληψης heN μετά την τελευταία ώρα της ενότητας (ή των ενοτήτων) που καλύπτει."""
    n = hour_key(tag)
    if isinstance(n, int): return (n, 0)
    last = CFG["hours"][n]["unit"]; last = last[-1] if isinstance(last, list) else last
    return (max(k for k, h in CFG["hours"].items() if isinstance(k, int) and (h["unit"] if not isinstance(h["unit"], list) else h["unit"][-1]) <= last), 1)

def page(name, data):
    """templates/web/<name>.html + common.js + <name>.js → ένα αυτόνομο αρχείο."""
    js = "".join((WEB / f).read_text(encoding="utf-8") for f in ("common.js", f"{name}.js"))
    h = (WEB / f"{name}.html").read_text(encoding="utf-8")
    h = h.replace("__CSS__", (WEB / "style.css").read_text(encoding="utf-8")).replace("__TITLE__", CFG["course"]["title"])
    return h.replace("__JS__", "var DATA=" + data + ";\n" + js)

def main():
    units = list(collect())
    # Ενιαίο zip για τα Έγγραφα: όλες οι ώρες μαζί. Χωρίς τα δοκιμαστικά μέσα, για να μη γράψουν πάνω στα κανονικά.
    egg = ROOT / "dist" / "eclass" / "eggrafa"
    if units:
        with zipfile.ZipFile(egg / "eggrafa-ola.zip", "w", zipfile.ZIP_DEFLATED) as zf:
            for u in units:
                keep = {d[0] for d in u["docs"]} | {f"{u['tag']}-ennoies.gif"}
                with zipfile.ZipFile(egg / u["zip"]) as one:
                    for i in one.infolist():
                        if i.filename.rsplit("/", 1)[-1] in keep: zf.writestr(i, one.read(i))
        print(f"  dist/eclass/eggrafa/eggrafa-ola.zip  ({len(units)} ώρες)")
    if not units: print("  (καμία ώρα με hNN-eclass.yaml)")
    data = json.dumps({"code": CFG["course"]["code"], "title": CFG["course"]["title"], "folder": FOLDER,
                       "audience": E["audience"], "simTools": E["sim_tools"], "pagesLabel": CFG["course"]["pages_label"],
                       "terms": E["terminology"], "root": LINKS["eclass"]["root"], "course": LINKS["eclass"]["course"],
                       "units": sorted(units, key=lambda u: order(u["tag"]))},
                      ensure_ascii=False).replace("</", "<\\/")
    out = ROOT / "dist" / "eclass"; out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("h*-perigrafi.html"): old.unlink()
    for name, fname in (("enotites", "enotites-eclass.html"), ("gennitria", "gennitria-prompts.html")):
        (out / fname).write_text(page(name, data), encoding="utf-8")
        print(f"  dist/eclass/{fname}  ({len(units)} ενότητες)")

if __name__ == "__main__":
    main()
