#!/usr/bin/env python3
"""Τράπεζα θεμάτων eClass (Ασκήσεις → Τράπεζα ερωτήσεων): Aiken (επικόλληση) και IMS QTI 1.2 (αρχείο .xml).

Χρήση (από τη ρίζα):  python3 build/trapeza_eclass.py
Έξοδος: dist/eclass/trapeza/
  aiken-hNN-ft.txt, aiken-hNN-fs.txt    μία άσκηση eClass ανά ώρα: «Εξάσκηση» (ΦΤ) και «Ασκήσεις σπιτιού» (ΦΣ)
  aiken-eN.txt                          όλη η θεματική ενότητα (ΦΤ + ΦΣ)
  qti-eN.xml, qti-hNN.xml               ίδιες ερωτήσεις σε IMS QTI 1.2, με ανατροφοδότηση «Σωστή απάντηση: …»
  trapeza-eclass.html                   σελίδα με οδηγίες και κουμπιά αντιγραφής ανά ώρα (μόνο για τον εκπαιδευτικό)

Το eClass εισάγει ΜΟΝΟ πολλαπλή επιλογή με μία σωστή απάντηση (Aiken) ή πολλαπλή/Σ-Λ (QTI)· όχι GIFT.
Μετατροπές: tf → «Σωστό/Λάθος», mc → όπως είναι, fill → επιλογή από τις λέξεις του ίδιου θέματος,
match → μία ερώτηση ανά γραμμή με επιλογές τη δεξιά στήλη (≤ 6 επιλογές, όριο του eClass).
Κανόνες: ΜΟΝΟ source FT/FS, quiz ≠ false. ΠΟΤΕ FA/TEST/ANA/DIAG ή clone (ελέγχεται στο τέλος).
Μορφή Aiken του eClass (modules/exercise/AikenParser): «1. ερώτηση» σε μία γραμμή, «α) …», σωστή με «*» μπροστά.
Ετικέτες HTML: στην εκφώνηση μένουν ως έχουν (το eClass τις δείχνει ως κείμενο)· στις απαντήσεις γράφονται
&amp;lt;p&amp;gt; στο Aiken (η φόρμα αποκωδικοποιεί μία φορά) και &amp;amp;lt; στο QTI, ώστε να εμφανίζεται «<p>».
"""
import html, json, pathlib, re, sys, yaml
from xml.sax.saxutils import escape as xesc

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from course import ROOT, CFG, hour_tag, hour_key
from quiz import atoms, sup

OUT = ROOT / "dist" / "eclass" / "trapeza"
ALLOWED = {"FT", "FS"}
GR = "αβγδεζ"
MAXOPT = 6
SRC_NAME = {"FT": "Εξάσκηση", "FS": "Ασκήσεις σπιτιού"}


def clean(s):
    s = sup(str(s)).replace("`", "")
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
    s = s.replace("___", "……")
    return re.sub(r"\s+", " ", s).strip()


def label(h):
    k = hour_key(h)
    return f"Ώρα {k}" if isinstance(k, int) else f"Ε{str(k)[1:]}"


def pick_opts(correct, pool, seed):
    """Σωστή + έως 5 άλλες (σταθερή επιλογή), μοναδικές· None αν < 2."""
    others = [p for p in dict.fromkeys(pool) if p != correct]
    if not others: return None
    others = others[: MAXOPT - 1]
    opts = others + [correct]
    r = seed % len(opts)                               # σταθερή «ανακατεμένη» θέση της σωστής
    opts.remove(correct); opts.insert(r, correct)
    return opts, r


def items_of(q):
    """Ερωτήσεις μίας επιλογής: [(id, εκφώνηση, [επιλογές], δείκτης σωστής)]."""
    out, stem = [], clean(q.get("stem", ""))
    t = q["type"]
    if t == "fill":
        pool = [clean(it["answer"]) for it in q.get("items", []) if not isinstance(it["answer"], list)]
    for n, (qid, kind, text, data) in enumerate(atoms(q)):
        if kind == "tf":
            out.append((qid, clean(text), ["Σωστό", "Λάθος"], 0 if data else 1))
        elif kind == "mc":
            opts, a = data
            out.append((qid, clean(text), [clean(o) for o in opts], "ABCD".index(a)))
        elif kind == "fill":
            if isinstance(data, list): continue
            r = pick_opts(clean(data), pool, n + len(qid))
            if not r: continue
            body = clean(text)
            out.append((qid, f"{stem} {body}" if stem and stem not in body else body, *r))
        elif kind == "match":
            rights = [clean(b) for _, b in data] + [clean(o) for o in q.get("options") or []]
            for i, (a, b) in enumerate(data):
                r = pick_opts(clean(b), rights, i + 1)
                if not r: continue
                out.append((f"{qid}-{i + 1}", f"{stem} «{clean(a)}» →", *r))
    return out


def collect():
    bank = yaml.safe_load((ROOT / "bank" / "questions.yaml").read_text(encoding="utf-8")) or []
    by_hour = {}
    for q in bank:
        if q.get("source") not in ALLOWED or q.get("quiz") is False or q.get("clone"): continue
        m = re.match(r"^[A-Z]+-E(\d)-H(\w+?)-Q", q["id"])
        if not m: continue
        h = hour_tag(int(m.group(2)) if m.group(2).isdigit() else m.group(2))
        for it in items_of(q):
            by_hour.setdefault(h, {"FT": [], "FS": []})[q["source"]].append((q["source"], int(m.group(1))) + it)
    return by_hour


def ans_aiken(s):   # η φόρμα του eClass κάνει html_entity_decode μία φορά πριν την αποθήκευση
    return s.replace("&", "&amp;").replace("<", "&amp;lt;").replace(">", "&amp;gt;") if "<" in s or ">" in s else s


def aiken(qs, tag=True):
    lines = []
    for n, (src, unit, qid, h, stem, opts, r) in enumerate(qs, 1):
        st = f"[{h}] {stem}" if tag else stem
        st = re.sub(r"\((?:score|μονάδες|βαθμός|points|weight):[^)]*\)\s*$", "", st, flags=re.I).strip()
        if len(st) < 12: st += " (επίλεξε)"
        lines.append(f"{n}. {st}")
        for i, o in enumerate(opts):
            o = re.sub(r"^\d+[.)]\s", lambda m: m.group(0).replace(".", "").replace(")", ""), o)  # να μη μοιάζει με νέα ερώτηση
            lines.append(f"{'*' if i == r else ''}{GR[i]}) {ans_aiken(o)}")
        lines.append("")
    return "\n".join(lines)


def qti(qs, title):
    it = []
    for src, unit, qid, h, stem, opts, r in qs:
        idq = re.sub(r"[^A-Za-z0-9_-]", "_", qid)
        labels = "".join(f'<response_label ident="{idq}_{i}"><material><mattext texttype="text/plain">{xesc(html.escape(o, quote=False))}</mattext></material></response_label>' for i, o in enumerate(opts))
        conds = "".join(f'<respcondition><conditionvar><varequal respident="r_{idq}">{idq}_{i}</varequal></conditionvar><setvar action="Set">{1 if i == r else 0}</setvar>'
                        f'<displayfeedback feedbacktype="Response" linkrefid="fb_{idq}_{i}"/></respcondition>' for i in range(len(opts)))
        fbs = "".join(f'<itemfeedback ident="fb_{idq}_{i}" view="Candidate"><material><mattext texttype="text/plain">'
                      f'{xesc(html.escape(("Σωστά!" if i == r else "Σωστή απάντηση: " + opts[r]), quote=False))}</mattext></material></itemfeedback>' for i in range(len(opts)))
        st = f"[{h}] {stem}"
        it.append(f'<item title="{xesc(qid)}" ident="{idq}"><itemmetadata><qmd_itemtype>Multiple Choice</qmd_itemtype></itemmetadata>'
                  f'<presentation><material><mattext texttype="text/plain">{xesc(st)}</mattext></material>'
                  f'<response_lid ident="r_{idq}" rcardinality="Single" rtiming="No"><render_choice>{labels}</render_choice></response_lid></presentation>'
                  f'<resprocessing>{conds}</resprocessing>{fbs}</item>\n')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<questestinterop>\n' + "".join(it) + "</questestinterop>\n")


PAGE = """<!DOCTYPE html><html lang="el"><head><meta charset="utf-8"><title>Τράπεζα θεμάτων eClass · __TITLE__</title>
<style>body{font-family:system-ui,sans-serif;max-width:1000px;margin:auto;padding:1em;color:#222}h1{color:#1f4e99}
.u{background:#eaf2ff;padding:.4em .8em;border-radius:6px;margin-top:2em}.h{border:1px solid #ccd;border-radius:6px;margin:.6em 0;padding:.5em .8em}
.h b{color:#1f4e99}button{margin:.2em .4em .2em 0;padding:.35em .8em;border:1px solid #1f4e99;background:#fff;color:#1f4e99;border-radius:4px;cursor:pointer}
button.ok{background:#1e7b34;color:#fff;border-color:#1e7b34}.note{background:#fff8d6;padding:.6em 1em;border-radius:6px}small{color:#666}
textarea{position:absolute;left:-9999px}ol li{margin:.3em 0}a{color:#1f4e99}</style></head><body>
<h1>Τράπεζα θεμάτων eClass · __TITLE__</h1>
<p class="note"><b>Μόνο για τον εκπαιδευτικό.</b> Ερωτήσεις ΜΟΝΟ από τα Φύλλα Τάξης (ΦΤ) και Σπιτιού (ΦΣ). Δεν υπάρχουν ερωτήσεις ΦΑ, τεστ ή διαγωνισμάτων.
Ερωτήσεις: __N__ (ΦΤ __NFT__, ΦΣ __NFS__).</p>
<h2>Α. Εισαγωγή με Aiken (επικόλληση)</h2>
<ol><li>eClass → <b>Ασκήσεις</b> → <b>Τράπεζα ερωτήσεων</b> → <b>Εισαγωγή από Aiken</b>.</li>
<li>Πάτα εδώ «Αντιγραφή» στην ώρα που θέλεις και επικόλλησε στο αριστερό πλαίσιο. Μονάδες: 1.</li>
<li><b>Έλεγχος</b> → δες δεξιά ότι δεν υπάρχουν μηνύματα λάθους → <b>Εισαγωγή</b>.</li></ol>
<h2>Β. Εισαγωγή με IMS QTI (αρχείο, μαζικά)</h2>
<ol><li>Τράπεζα ερωτήσεων → <b>Εισαγωγή από IMS QTI</b> → αρχείο <code>qti-eN.xml</code> (όλη η ενότητα) ή <code>qti-hNN.xml</code> (μία ώρα).</li>
<li>Το QTI έχει και ανατροφοδότηση «Σωστή απάντηση: …» σε κάθε λάθος επιλογή.</li>
<li>Εισάγεις <b>ή</b> Aiken <b>ή</b> QTI για την ίδια ώρα (αλλιώς διπλές ερωτήσεις).</li></ol>
<h2>Γ. Μαζικές ασκήσεις (μία ανά ώρα)</h2>
<ol><li>Ασκήσεις → <b>Νέα άσκηση</b>: τίτλος από το κουμπί «Τίτλος» της ώρας, τύπος «Όλες οι ερωτήσεις σε μία σελίδα», απεριόριστες επαναλήψεις, εμφάνιση απαντήσεων μετά την υποβολή.</li>
<li>Στην άσκηση → <b>Από την τράπεζα</b> → διάλεξε τις ερωτήσεις με το πρόθεμα της ώρας (π.χ. <code>[Ώρα 3]</code>) → προσθήκη.</li>
<li>Προσθήκη της άσκησης στην ενότητα της ώρας (Ενότητες → Προσθήκη → Άσκηση).</li>
<li><b>«Ασκήσεις σπιτιού» (ΦΣ):</b> ορατή μόνο αφού διορθωθεί το ΦΣ στην τάξη.</li></ol>
<p><small>Το eClass δεν εισάγει έτοιμες ασκήσεις, μόνο ερωτήσεις στην τράπεζα· γι' αυτό κάθε άσκηση στήνεται από την τράπεζα (2 λεπτά ανά ώρα).
Σε ερωτήσεις με ετικέτες HTML έλεγξε μία φορά ότι η απάντηση φαίνεται π.χ. «&lt;p&gt;».</small></p>
__BODY__
<script>
function cp(id,b){var t=document.getElementById(id);t.select();var ok=false;try{ok=document.execCommand('copy')}catch(e){}
if(navigator.clipboard){navigator.clipboard.writeText(t.value).then(function(){mark(b)},function(){if(ok)mark(b)})}else if(ok){mark(b)}}
function mark(b){b.classList.add('ok');var o=b.textContent;b.textContent='✓ Αντιγράφηκε';setTimeout(function(){b.textContent=o;b.classList.remove('ok')},1500)}
</script></body></html>"""


def main():
    by_hour = collect()
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("*"): f.unlink()
    order = [hour_tag(k) for k in CFG["hours"]]
    body, units, nft, nfs, k = [], {}, 0, 0, 0
    cur_unit = None
    for h in order:
        if h not in by_hour: continue
        d = by_hour[h]
        u = (d["FT"] or d["FS"])[0][1]
        if u != cur_unit:
            cur_unit = u
            body.append(f'<h2 class="u">Θ.Ε. {u}: {html.escape(CFG["units"][u]["title"])} '
                        f'<small><a href="aiken-e{u}.txt">aiken-e{u}.txt</a> · <a href="qti-e{u}.xml">qti-e{u}.xml</a></small></h2>')
        t = CFG["hours"][hour_key(h)]["title"]
        row = [f'<div class="h"><b>{label(h)}. {html.escape(t)}</b><br>']
        for src in ("FT", "FS"):
            qs = [(s, uu, qid, label(h), st, o, r) for s, uu, qid, st, o, r in d[src]]
            if not qs: continue
            units.setdefault(u, []).extend(qs)
            if src == "FT": nft += len(qs)
            else: nfs += len(qs)
            txt = aiken(qs)
            name = f"aiken-{h}-{src.lower()}.txt"
            (OUT / name).write_text(txt, encoding="utf-8")
            k += 1
            ttl = f"{label(h)} · {SRC_NAME[src]}: {t}"
            row.append(f'<textarea id="a{k}">{html.escape(txt)}</textarea><textarea id="t{k}">{html.escape(ttl)}</textarea>'
                       f'{SRC_NAME[src]} ({len(qs)}): <button onclick="cp(\'a{k}\',this)">Αντιγραφή Aiken</button>'
                       f'<button onclick="cp(\'t{k}\',this)">Τίτλος</button> <small><a href="{name}">{name}</a></small><br>')
        allq = [(s, uu, qid, label(h), st, o, r) for src in ("FT", "FS") for s, uu, qid, st, o, r in d[src]]
        (OUT / f"qti-{h}.xml").write_text(qti(allq, h), encoding="utf-8")
        row.append(f'<small>QTI ώρας: <a href="qti-{h}.xml">qti-{h}.xml</a></small></div>')
        body.append("".join(row))
    for u, qs in units.items():
        (OUT / f"aiken-e{u}.txt").write_text(aiken(qs), encoding="utf-8")
        (OUT / f"qti-e{u}.xml").write_text(qti(qs, f"e{u}"), encoding="utf-8")
    page = (PAGE.replace("__TITLE__", html.escape(CFG["course"]["title"])).replace("__N__", str(nft + nfs))
            .replace("__NFT__", str(nft)).replace("__NFS__", str(nfs)).replace("__BODY__", "\n".join(body)))
    (OUT / "trapeza-eclass.html").write_text(page, encoding="utf-8")
    # έλεγχος: κανένας κωδικός FA/TEST/ANA/DIAG στην έξοδο, έγκυρη μορφή Aiken και XML
    bank = yaml.safe_load((ROOT / "bank" / "questions.yaml").read_text(encoding="utf-8"))
    bad = {q["id"] for q in bank if q.get("source") not in ALLOWED}
    import xml.dom.minidom
    for f in OUT.glob("qti-*.xml"):
        xml.dom.minidom.parse(str(f))
        ids = set(re.findall(r'title="([^"]+)"', f.read_text(encoding="utf-8")))
        if {re.sub(r"[a-z](-\d+)?$", "", i) for i in ids} & bad: raise SystemExit(f"trapeza_eclass.py: διαρροή σε {f.name}")
    for f in OUT.glob("aiken-*.txt"):
        check_aiken(f.read_text(encoding="utf-8"), f.name)
    print(f"  dist/eclass/trapeza/  ({nft + nfs} ερωτήσεις: ΦΤ {nft}, ΦΣ {nfs} · {k} σετ Aiken ώρας · {len(units)} ενότητες QTI/Aiken)")


Q_RE = re.compile(r"^\s*(\d+)(?:[\)\.])\s+(.*)", re.U | re.I)
D_RE = re.compile(r"^\s*(\*)?([a-fA-Fα-ωΑ-Ω])(?:[\)\.])\s*(.*)", re.U | re.I)


def check_aiken(txt, name):
    """Ίδιοι κανόνες με το AikenParser του eClass."""
    cur = None
    def done(c):
        if c is None: return
        if len(c["d"]) < 2 or len(c["d"]) > MAXOPT or c["ok"] != 1 or len(c["stem"].encode()) < 12:
            raise SystemExit(f"trapeza_eclass.py: {name}: λάθος μορφή στην ερώτηση «{c['stem'][:60]}»")
    for line in txt.splitlines():
        if not line.strip(): continue
        if Q_RE.match(line):
            done(cur); cur = {"stem": Q_RE.match(line).group(2), "d": [], "ok": 0}
        elif D_RE.match(line) and cur is not None:
            m = D_RE.match(line); cur["d"].append(m.group(3)); cur["ok"] += bool(m.group(1))
        else:
            raise SystemExit(f"trapeza_eclass.py: {name}: γραμμή που δεν είναι ούτε ερώτηση ούτε απάντηση: {line[:80]}")
    done(cur)


if __name__ == "__main__":
    main()
