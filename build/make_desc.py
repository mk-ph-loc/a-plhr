"""Περιγραφή και Περίγραμμα μαθήματος eClass → dist/eclass/eclass-perigrafi.html
Όλα από το course.yaml (course, units, hours, eclass.desc). Ξανατρέχει όποτε αλλάζει ο προγραμματισμός.
Χρήση: python3 build/make_desc.py
Το HTML των πλαισίων χρησιμοποιεί μόνο ό,τι περνά το φίλτρο του eClass (παράγραφοι, λίστες, strong, border/background)."""
import html
from course import ROOT, CFG

C = CFG["course"]; D = CFG["eclass"].get("desc", {})
BOOK = C["title"]

def n_hours(u):
    """(διδακτικές, επανάληψης) ώρες της ενότητας u· οι ώρες επανάληψης μετρούν στη δική τους ομάδα."""
    t = sum(1 for k, h in CFG["hours"].items() if h["unit"] == u and not str(k).startswith("E"))
    return t

def ores(n): return f"{n} ώρα" if n == 1 else f"{n} ώρες"

def ul(items): return "<ul>" + "".join(f"<li>{html.escape(i)}</li>" for i in items) + "</ul>"

def blocks():
    hours = CFG["hours"]
    teach = [k for k in hours if not str(k).startswith("E")]
    rev = [k for k in hours if str(k).startswith("E")]
    lis = "".join(f"<li>{html.escape(u['title'])} ({ores(n_hours(i))})</li>" for i, u in CFG["units"].items())
    def rng(u):
        if isinstance(u, list) and len(u) > 1: return f"τις Ενότητες {u[0]}-{u[-1]}"
        return f"την Ενότητα {u[0] if isinstance(u, list) else u}"
    G = lambda k: "Ε" + str(k)[1:]   # E1 → Ε1 (ελληνικό Ε)
    rv = ", ".join(f"{G(k)} για {rng(hours[k]['unit'])}" for k in rev[:-1])
    last = hours[rev[-1]]
    rtxt = (f"Προβλέπονται και {len(rev)} ώρες επανάληψης: {rv}. Η {G(rev[-1])} είναι η τελική επανάληψη όλης της ύλης.")
    tot = f"Σύνολο: {len(teach) + len(rev)} ώρες ({len(teach)} διδακτικές και {len(rev)} ώρες επανάληψης). Επιπλέον υπάρχουν αποθεματικές ώρες για απώλειες ή εμβάθυνση."
    warn = (f"<p style=\"border:2px solid #b26a00;background:#fff4dc;padding:10px 14px;\"><strong>Σημαντικό.</strong> "
            f"Το βασικό και το μόνο έγκυρο εγχειρίδιο του μαθήματος είναι το σχολικό βιβλίο «{BOOK}» (ΙΕΠ). "
            "Το υλικό που υπάρχει εδώ είναι βοηθητικό και ενδεικτικό. Ο πραγματικός σχεδιασμός και η υλοποίηση του μαθήματος γίνονται στην τάξη, με τις οδηγίες του καθηγητή. "
            "Λόγω του μεγάλου όγκου του υλικού και των εργαλείων που χρησιμοποιούνται, ενδέχεται να υπάρχουν ανακρίβειες. "
            "Σε περίπτωση διαφοράς ισχύουν το βιβλίο και όσα λέει ο καθηγητής στην τάξη. Αν δείτε κάποιο λάθος, ενημερώστε τον καθηγητή.</p>")
    e = html.escape
    return [
        ("Περιγραφή Μαθήματος", "Επεξεργασία περιγραφής (πεδίο «Περιγραφή»)",
         f"<p><strong>{e(BOOK)}</strong> · {e(C['school'])} · {e(str(C['year']))}</p><p>{e(D['intro'])}</p>" + warn),
        ("Περίγραμμα 1", "Τύπος: Σκοπός / Στόχοι (ό,τι πλησιάζει περισσότερο στη λίστα) · Τίτλος: «Σκοπός του μαθήματος»",
         f"<p>{e(D['purpose'])}</p>"),
        ("Περίγραμμα 2", "Τύπος: Περιεχόμενο / Θεματικές ενότητες · Τίτλος: «Ενότητες»",
         f"<ol>{lis}</ol><p>{e(rtxt)}</p><p>{e(tot)}</p>"),
        ("Περίγραμμα 3", "Τύπος: Εκπαιδευτικό υλικό · Τίτλος: «Υλικό στο eClass»",
         "<p>Στα Έγγραφα, ανά ώρα:</p>" + ul(D["material"]) + "<p>Επιπλέον, για εξάσκηση:</p>" + ul(D["practice"]) +
         f"<p>Κύριο εγχειρίδιο παραμένει το βιβλίο «{e(BOOK)}» (ΙΕΠ).</p>"),
        ("Περίγραμμα 4", "Τύπος: Τρόπος διδασκαλίας / Αξιολόγηση · Τίτλος: «Τρόπος εργασίας και αξιολόγηση»",
         f"<p>{e(D['how'])}</p>"),
    ]

HEAD = """<!DOCTYPE html><html lang="el"><head><meta http-equiv="Content-Type" content="text/html; charset=utf-8">
<title>eClass · Περιγραφή και Περίγραμμα · {t}</title>
<style>body{{font-family:Calibri,Arial,sans-serif;max-width:860px;margin:20px auto;padding:0 12px;color:#222}}
section{{border:1px solid #ccd;border-radius:8px;padding:12px 16px;margin:16px 0;background:#fafbff}}
h2{{margin:0 0 4px;font-size:18px}}.w{{margin:0 0 8px;color:#556;font-size:14px}}
.prev{{background:#fff;border:1px dashed #aab;padding:8px 14px;margin-bottom:8px}}
textarea{{width:100%;box-sizing:border-box;font:12px/1.4 Consolas,monospace}}button{{margin-top:6px;padding:6px 14px;font-size:14px;cursor:pointer}}
.how{{background:#eef6ee;border:1px solid #9c9;padding:8px 14px;border-radius:6px}}</style>
<script>function cp(i){{var t=document.getElementById("t"+i);t.select();try{{navigator.clipboard.writeText(t.value)}}catch(e){{document.execCommand("copy")}};
var b=t.nextElementSibling;b.textContent="Αντιγράφηκε ✓";setTimeout(function(){{b.textContent="Αντιγραφή HTML"}},1500)}}</script></head><body>
<h1>{t} · κείμενα για το eClass</h1>
<div class="how"><strong>Πώς:</strong> στον editor του eClass πάτησε «⋯» → «Πηγαίος κώδικας» (ή «&lt;/&gt;»), επικόλλησε τον κώδικα, «Αποθήκευση», «Υποβολή».
Το πρώτο πλαίσιο πάει στην «Περιγραφή Μαθήματος»· τα άλλα σε ξεχωριστά στοιχεία «Περίγραμμα → Δημιουργία» (Τύπος, Τίτλος, Περιεχόμενο).
Για άλλο μάθημα: άλλαξε το course.yaml και ξανατρέξε το build/make_desc.py.</div>
"""

def main():
    out = HEAD.format(t=html.escape(BOOK))
    for i, (h, w, body) in enumerate(blocks()):
        out += (f'<section><h2>{html.escape(h)}</h2><p class="w">{html.escape(w)}</p>\n<div class="prev">{body}</div>\n'
                f'<textarea id="t{i}" readonly rows="6">{html.escape(body)}</textarea>\n<button onclick="cp({i})">Αντιγραφή HTML</button></section>')
    out += "</body></html>\n"
    p = ROOT / "dist" / "eclass"; p.mkdir(parents=True, exist_ok=True)
    (p / "eclass-perigrafi.html").write_text(out, encoding="utf-8")
    print("  dist/eclass/eclass-perigrafi.html")

if __name__ == "__main__":
    main()
