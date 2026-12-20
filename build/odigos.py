"""Ηλεκτρονικό Βιβλίο «Οδηγός ωρών»: μία σελίδα με πολύ σύντομη περιγραφή κάθε ώρας και συνδέσμους
στα αρχεία μαθητή των Εγγράφων του eClass, στα ενιαία PDF (syllogi), σε εργαλεία του μαθήματος και σε online περιβάλλοντα.

Χρήση: python3 build/odigos.py   (το all.sh το τρέχει μετά το syllogi.py και πριν από το ebook.py)
Πηγές: course.yaml (ώρες, ενότητες, eclass.folder, eclass.online), content/*/hNN/hNN-eclass.yaml (στόχοι, εργαστήριο),
       dist/hNN/mathitis/ (ΜΟΝΟ αρχεία μαθητή, ίδιο φίλτρο με τα Έγγραφα), dist/eclass/syllogi/.
Έξοδος: interactives/odigos-oron/ (01-odigos.html με τον κλειδωμένο bg-loader, assets/) → zip από το ebook.py.
Οι σύνδεσμοι Εγγράφων χτίζονται στον φυλλομετρητή: μέσα στο eClass ο κωδικός μαθήματος βρίσκεται αυτόματα από τη διεύθυνση·
εκτός eClass (LAN, file://) ο μαθητής/καθηγητής γράφει μία φορά τη διεύθυνση του μαθήματος (μένει στον φυλλομετρητή).
online (course.yaml → eclass.online): [{h: "1-8,15", t: όνομα, u: URL, d: περιγραφή}] (ή match: "regex σε τίτλο/εργαστήριο/ετικέτες" αντί για h).
Οι online σύνδεσμοι γράφονται ως {t,u,h,d} στο od-data.js, άρα το syndesmoi.py τους βγάζει και σε TXT/CSV για το eClass.
"""
import json, re, shutil, pathlib, yaml

from course import ROOT, CFG, hour_tag

C = CFG["course"]; E = CFG.get("eclass", {}); FOLDER = E.get("folder", C["code"])
OUT = ROOT / "interactives" / "odigos-oron"
LEAK = re.compile(r"-k-|-(fa|diag|sm|test)-|-lys[ei]")
KINDS = dict((k, v) for k, v in E.get("student_docs", []))
EXT = {"pdf", "ods", "xlsx", "odp", "pptx", "zip"}
TPL = ROOT / "templates" / "interactive" / "01-paradeigma.html"

CSS = """.od-top{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;margin:.4rem 0 1rem}
.od-top input{flex:1 1 260px;padding:.4rem .6rem;font-size:1rem;border:1px solid #9ca3af;border-radius:6px}
.od-msg{font-size:.85rem;color:#6b7280;width:100%}
.od-unit{margin:1.4rem 0 .4rem;color:#7a2e4f;font-size:1.25rem;border-bottom:2px solid #e5c7d4}
.od-pack{display:flex;flex-wrap:wrap;gap:.35rem;margin:.3rem 0 .6rem}
.od-h{border:1px solid #e5e7eb;border-left:5px solid #7a2e4f;border-radius:8px;padding:.55rem .8rem;margin:.5rem 0;background:#fff}
.od-h.od-he{border-left-color:#e0a23a;background:#fffaf1}
.od-h h3{margin:0 0 .2rem;font-size:1.05rem;color:#1f2937}
.od-h h3 small{color:#6b7280;font-weight:400;margin-left:.4rem}
.od-d{margin:.1rem 0 .35rem;color:#374151;font-size:.95rem}
.od-l{display:flex;flex-wrap:wrap;gap:.3rem}
.od-l a{display:inline-block;padding:.18rem .55rem;border-radius:14px;font-size:.88rem;text-decoration:none;border:1px solid #c7d2fe;background:#eef2ff;color:#1e3a8a}
.od-l a.od-on{border-color:#a7f3d0;background:#ecfdf5;color:#065f46}
.od-l a.od-tl{border-color:#fde68a;background:#fffbeb;color:#92400e}
.od-l a.od-off{opacity:.55;pointer-events:none}
.od-hide{display:none}
"""

JS = r"""(function () {
  function init() {
    var app = document.getElementById("od-app");
    if (!app || app.getAttribute("data-ready") || !window.OD) return;
    app.setAttribute("data-ready", "1");
    var D = window.OD, KEY = "bg:" + D.code + ":course", course = null;
    function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]; }); }
    function parse(v) {
      v = (v || "").trim();
      var m = v.match(/^(https?:\/\/.+?)\/(?:courses\/|modules\/[a-z_]+\/[a-z_]+\.php[\/?](?:course=)?|(?:modules\/.*|index\.php)?\?(?:.*&)?course=)([A-Za-z0-9_-]+)/);
      if (m) return {root: m[1], code: m[2]};
      return /^[A-Za-z0-9_-]{4,}$/.test(v) ? {root: "https://eclass.sch.gr", code: v} : null;
    }
    var here = location.href.match(/^(https?:\/\/.+?)\/modules\/ebook\/show\.php[\/?]([A-Za-z0-9_-]+)\//);
    if (here) course = {root: here[1], code: here[2]};
    else { try { course = parse(localStorage.getItem(KEY) || ""); } catch (e) {} }
    function doc(path) { return course ? course.root + "/modules/document/file.php/" + course.code + "/" + path.split("/").map(encodeURIComponent).join("/") : ""; }
    function tool(mod) { return course ? course.root + "/modules/" + mod + "/index.php?course=" + course.code : ""; }
    function a(url, label, cls) {
      return url ? '<a href="' + esc(url) + '" target="_blank" rel="noopener" class="' + (cls || "") + '">' + esc(label) + "</a>"
                 : '<a class="od-off ' + (cls || "") + '" title="Γράψε πρώτα τη διεύθυνση του μαθήματος">' + esc(label) + "</a>";
    }
    function draw() {
      var h = "";
      if (!here) h += '<div class="od-top"><input id="od-c" placeholder="Διεύθυνση του μαθήματος στο eClass (π.χ. https://eclass.sch.gr/courses/…)" value="' +
        esc(course ? course.root + "/courses/" + course.code + "/" : "") + '"><button type="button" class="bg-act" id="od-s">Αποθήκευση</button>' +
        '<div class="od-msg">' + (course ? "Οι σύνδεσμοι δείχνουν στο μάθημα " + esc(course.code) + "." : "Γράψε μία φορά τη διεύθυνση του μαθήματος για να ανοίγουν τα αρχεία των Εγγράφων.") + "</div></div>";
      h += '<div class="od-top"><input id="od-q" placeholder="Αναζήτηση ώρας (λέξη ή αριθμός)"></div>';
      h += '<div class="od-l">' + D.tools.map(function (t) { return a(tool(t[0]), t[1], "od-tl"); }).join("") + "</div>";
      if (D.pack.length) h += '<h2 class="od-unit">📚 Όλα τα φύλλα σε ένα αρχείο</h2><div class="od-l">' +
        D.pack.filter(function (p) { return !p.e; }).map(function (p) { return a(doc(p.f), p.t); }).join("") + "</div>";
      D.units.forEach(function (u) {
        h += '<h2 class="od-unit">Ενότητα ' + esc(u.n) + ": " + esc(u.t) + "</h2>";
        var pk = D.pack.filter(function (p) { return p.e === u.n; });
        if (pk.length) h += '<div class="od-l od-pack">' + pk.map(function (p) { return a(doc(p.f), p.t); }).join("") + "</div>";
        D.hours.filter(function (x) { return x.e === u.n; }).forEach(function (x) {
          var on = D.links.filter(function (l) { return l.h.indexOf(x.tag) > -1; });
          h += '<div class="od-h' + (x.he ? " od-he" : "") + '" data-q="' + esc((x.num + " " + x.t + " " + x.d).toLowerCase()) + '"><h3>' + esc(x.num) + ". " + esc(x.t) +
            (x.p ? "<small>" + esc(D.pagesLabel + " " + x.p) + "</small>" : "") + "</h3>" +
            (x.d ? '<p class="od-d">' + esc(x.d) + "</p>" : "") +
            '<div class="od-l">' + x.docs.map(function (d) { return a(doc(d[0]), d[1]); }).join("") +
            on.map(function (l) { return a(l.u, "🌐 " + l.t, "od-on"); }).join("") + "</div></div>";
        });
      });
      app.innerHTML = h;
      var s = document.getElementById("od-s");
      if (s) s.onclick = function () {
        var v = document.getElementById("od-c").value, c = parse(v);
        if (!c) { alertBox(); return; }
        course = c; try { localStorage.setItem(KEY, v); } catch (e) {} draw();
      };
      document.getElementById("od-q").oninput = function () {
        var q = this.value.trim().toLowerCase();
        [].forEach.call(app.querySelectorAll(".od-h"), function (el) { el.classList.toggle("od-hide", !!q && el.getAttribute("data-q").indexOf(q) < 0); });
      };
    }
    function alertBox() { var m = app.querySelector(".od-msg"); if (m) m.textContent = "Δεν αναγνωρίστηκε η διεύθυνση. Αντέγραψε τη διεύθυνση της αρχικής σελίδας του μαθήματος."; }
    draw();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
"""


def short(s, n=140):
    s = re.sub(r"[*`]", "", str(s)).strip()
    return s if len(s) <= n else s[:n - 1].rsplit(" ", 1)[0] + "…"


def hset(spec):
    """«1-8,15» → {1..8, 15}"""
    out = set()
    for part in str(spec).replace(" ", "").split(","):
        if "-" in part: a, b = part.split("-"); out |= set(range(int(a), int(b) + 1))
        elif part: out.add(int(part))
    return out


def docs(tag):
    d = ROOT / "dist" / tag / "mathitis"; out = []
    if not d.exists(): return out
    order = list(KINDS)
    files = [p for p in d.iterdir() if p.suffix.lstrip(".") in EXT and not LEAK.search(p.name)
             and re.match(rf"^{tag}-m-([a-z]+)-", p.name) and re.match(rf"^{tag}-m-([a-z]+)-", p.name).group(1) in KINDS]
    for p in sorted(files, key=lambda p: (order.index(p.name.split("-")[2]), p.name)):
        k = p.name.split("-")[2]; lab = KINDS[k]
        if p.suffix != ".pdf": lab += f" ({p.suffix})"
        out.append([f"{FOLDER}/{tag}/{p.name}", "📄 " + lab])
    return out


def main():
    units = CFG["units"]; online = E.get("online", [])
    hours, links = [], []
    for n, h in CFG["hours"].items():
        tag = hour_tag(n); he = not isinstance(n, int)
        ey = next(iter((ROOT / "content").glob(f"*/{tag}/{tag}-eclass.yaml")), None)
        meta = yaml.safe_load(ey.read_text(encoding="utf-8")) if ey else {}
        u = h.get("unit"); u = u[-1] if isinstance(u, list) else u
        title = meta.get("title") or h.get("title", tag)
        desc = short(meta["goals"][0]) if meta.get("goals") else ""
        if meta.get("lab"): desc = (desc + " " if desc else "") + "Εργαστήριο: " + short(meta["lab"], 120)
        num = f"{n:02d}" if not he else "Επανάληψη " + str(n)[1:]
        dl = docs(tag)
        if not dl and not meta: continue
        hours.append({"tag": tag, "num": num, "e": u, "t": title, "p": str(h.get("pages") or meta.get("pages") or ""),
                      "d": desc, "docs": dl, "he": he})
        hay = " ".join([title, h.get("title", ""), str(meta.get("lab", "")), " ".join(map(str, meta.get("tags", [])))])
        for o in ([] if he else online):
            if (n in hset(o["h"])) if "h" in o else re.search(o["match"], hay, re.I):
                l = next((x for x in links if x["u"] == o["u"]), None)
                if l: l["h"].append(tag)
                else: links.append({"t": o["t"], "u": o["u"], "d": o.get("d", ""), "h": [tag]})
    pack = []
    sy = ROOT / "dist" / "eclass" / "syllogi"
    for p in sorted(sy.glob("*-m-*.pdf")) if sy.exists() else []:
        m = re.search(r"-m-(ft|fs)-.*?(?:-e(\d+))?\.pdf$", p.name)
        if not m: continue
        lab = ("📘 Φύλλα τάξης" if m.group(1) == "ft" else "🏠 Φύλλα σπιτιού") + (f" Ενότητας {m.group(2)}" if m.group(2) else " (όλο το μάθημα)")
        pack.append({"f": f"{FOLDER}/syllogi/{p.name}", "t": lab, "e": int(m.group(2)) if m.group(2) else None, "k": m.group(1)})
    pack.sort(key=lambda x: (x["e"] or 0, x["k"] != "ft"))
    data = {"code": C["code"], "title": C["title"], "pagesLabel": C.get("pages_label", ""),
            "units": [{"n": k, "t": v.get("title", "")} for k, v in units.items()],
            "hours": hours, "links": links, "pack": pack,
            "tools": [["document", "📁 Έγγραφα"], ["ebook", "📖 Ηλεκτρονικά βιβλία"], ["h5p", "🧩 H5P εξάσκησης"],
                      ["exercise", "📝 Ασκήσεις"], ["link", "🔗 Σύνδεσμοι"]]}
    if OUT.exists(): shutil.rmtree(OUT)
    (OUT / "assets" / "js").mkdir(parents=True); (OUT / "assets" / "css").mkdir(parents=True)
    shutil.copy(ROOT / "templates" / "interactive" / "assets" / "css" / "bg-ebook.css", OUT / "assets" / "css")
    (OUT / "assets" / "css" / "od.css").write_text(CSS, encoding="utf-8")
    js = json.dumps(data, ensure_ascii=False, indent=0).replace("</", "<\\/")
    (OUT / "assets" / "js" / "od-data.js").write_text(
        "/* Οδηγός ωρών · παράγεται από build/odigos.py (μην το διορθώνεις με το χέρι). */\nwindow.OD = " + js + ";\n", encoding="utf-8")
    (OUT / "assets" / "js" / "od-app.js").write_text(JS, encoding="utf-8")
    h = TPL.read_text(encoding="utf-8")
    title = f"Οδηγός ωρών · {C['title']}"
    h = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", h, count=1)
    h = re.sub(r"window\.bgAssets = \{.*?\};", 'window.bgAssets = { css: ["assets/css/bg-ebook.css", "assets/css/od.css"], js: ["assets/js/od-data.js", "assets/js/od-app.js"] };', h, count=1)
    body = (f'<body>\n<div class="bg-lab">\n  <h1>🗺️ {title}</h1>\n'
            f'  <p class="bg-note">Κάθε ώρα με λίγα λόγια και τα αρχεία της. Τα φύλλα αξιολόγησης και τα τεστ δίνονται στην τάξη.</p>\n'
            f'  <div class="bg-app"><div id="od-app">Αν βλέπετε αυτό το μήνυμα, η JavaScript δεν εκτελέστηκε.</div></div>\n</div>\n</body>\n</html>\n')
    h = h[:h.index("<body>")] + body
    (OUT / "01-odigos.html").write_text(h, encoding="utf-8")
    nd = sum(len(x["docs"]) for x in hours)
    print(f"  interactives/odigos-oron/  ({len(hours)} ώρες, {nd} αρχεία Εγγράφων, {len(pack)} ενιαία PDF, {len(links)} online σύνδεσμοι)")


if __name__ == "__main__":
    main()
