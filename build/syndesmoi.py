#!/usr/bin/env python3
"""Σύνδεσμοι των e-book αναφοράς σε TXT / CSV / HTML, για αντιγραφή στο εργαλείο «Σύνδεσμοι» του eClass.

Χρήση (από τη ρίζα):  python3 build/syndesmoi.py
Πηγή: κάθε interactives/<όνομα>/assets/js/*-data.js που ορίζει window.<ΟΝΟΜΑ> = {blog, hours, <λίστες>}
      με στοιχεία {t: τίτλος, u: URL, h: [ώρες], d: περιγραφή, use, r: [[είδος, url], …]} (π.χ. appinventor-synadelfos).
Έξοδος: dist/eclass/syndesmoi/<όνομα>-syndesmoi.txt  (ανά ώρα: τίτλος, URL, περιγραφή — έτοιμα για «Προσθήκη συνδέσμου»)
                               <όνομα>-syndesmoi.csv  (ώρα;τίτλος;url;περιγραφή;χρήση· UTF-8 με BOM για LibreOffice/Excel)
                               <όνομα>-syndesmoi.html (κουμπιά αντιγραφής τίτλου/URL/περιγραφής ανά σύνδεσμο)
Το eClass δεν έχει μαζική εισαγωγή συνδέσμων: κάθε σύνδεσμος μπαίνει με «Προσθήκη συνδέσμου» (URL, όνομα, περιγραφή, κατηγορία).
Χρειάζεται node (διαβάζει το .js ως έχει, μία πηγή).
"""
import csv, html, json, pathlib, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from course import ROOT, CFG, hour_tag, hour_key

OUT = ROOT / "dist" / "eclass" / "syndesmoi"
JS = """global.window={};require(process.argv[1]);const k=Object.keys(window).find(x=>window[x]&&typeof window[x]==='object');
process.stdout.write(JSON.stringify(window[k]||{}));"""


def load(f):
    r = subprocess.run(["node", "-e", JS, str(f.resolve())], capture_output=True, text=True)
    if r.returncode: return {}                       # άλλου είδους data.js (π.χ. χρειάζεται DOM): δεν είναι λίστα συνδέσμων
    try: return json.loads(r.stdout or "{}")
    except ValueError: return {}


def hour_label(h, hours):
    if h in hours: return f"Ώρα {hours[h][0]}" if hours[h][0] not in ("Φ", "—") else hours[h][1]
    try: return f"Ώρα {hour_key(h)}"
    except Exception: return h


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    n_all = 0
    for f in sorted(ROOT.glob("interactives/*/assets/js/*-data.js")):
        d = load(f)
        items = [x for k, v in d.items() if isinstance(v, list) for x in v if isinstance(x, dict) and x.get("u") and x.get("t")]
        if not items: continue
        name = f.parts[-4]
        hours = d.get("hours", {})
        order = list(hours) + [hour_tag(k) for k in CFG["hours"]]
        groups = {}
        for x in items:
            hs = x.get("h") or ["G"]
            groups.setdefault(hs[0], []).append(x)
        keys = sorted(groups, key=lambda h: order.index(h) if h in order else 999)
        blog = d.get("blog", {})
        head = f"Σύνδεσμοι · {blog.get('name', name)}" + (f" ({blog.get('author')})" if blog.get("author") else "")
        lic = f"Άδεια: {blog.get('license')} · συλλογή {blog.get('date', '')}" if blog.get("license") else ""
        txt = [head, lic, "Για το eClass: Σύνδεσμοι → Προσθήκη συνδέσμου → URL, Όνομα, Περιγραφή (μία κατηγορία ανά ώρα).", ""]
        rows, cards = [], []
        k = 0
        for h in keys:
            lab = hour_label(h, hours)
            sub = hours.get(h, ["", ""])[1] if h in hours else ""
            txt += ["=" * 70, f"{lab}" + (f" · {sub}" if sub and sub != lab else ""), "=" * 70]
            cards.append(f"<h2>{html.escape(lab)}{(' · ' + html.escape(sub)) if sub and sub != lab else ''}</h2>")
            for x in groups[h]:
                desc = x.get("d", "")
                txt += [f"Όνομα: {x['t']}", f"URL: {x['u']}", f"Περιγραφή: {desc}"]
                for kind, url in x.get("r", []) or []:
                    txt.append(f"  + {kind}: {url}")
                txt.append("")
                rows.append([lab, x["t"], x["u"], desc, x.get("use", "")])
                vals = [x["t"], x["u"], desc]
                btn = "".join(f'<textarea id="s{k}_{i}">{html.escape(v)}</textarea><button onclick="cp(\'s{k}_{i}\',this)">{b}</button>'
                              for i, (v, b) in enumerate(zip(vals, ["Όνομα", "URL", "Περιγραφή"])))
                extra = "".join(f'<li>{html.escape(kd)}: <a href="{html.escape(u)}">{html.escape(u)}</a></li>' for kd, u in x.get("r", []) or [])
                cards.append(f'<div class="c"><b>{html.escape(x["t"])}</b><br><a href="{html.escape(x["u"])}">{html.escape(x["u"])}</a>'
                             f'<p>{html.escape(desc)}</p>{btn}' + (f"<ul>{extra}</ul>" if extra else "") + "</div>")
                k += 1
        (OUT / f"{name}-syndesmoi.txt").write_text("\n".join(txt), encoding="utf-8")
        with open(OUT / f"{name}-syndesmoi.csv", "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh, delimiter=";"); w.writerow(["Ώρα", "Όνομα", "URL", "Περιγραφή", "Χρήση"]); w.writerows(rows)
        page = ('<!DOCTYPE html><html lang="el"><head><meta charset="utf-8"><title>' + html.escape(head) + '</title><style>'
                'body{font-family:system-ui,sans-serif;max-width:950px;margin:auto;padding:1em}h1,h2{color:#1f4e99}.c{border:1px solid #ccd;border-radius:6px;padding:.5em .8em;margin:.5em 0}'
                'button{margin:.2em .4em .2em 0;padding:.3em .7em;border:1px solid #1f4e99;background:#fff;color:#1f4e99;border-radius:4px;cursor:pointer}button.ok{background:#1e7b34;color:#fff}'
                'textarea{position:absolute;left:-9999px}p{margin:.3em 0}</style></head><body><h1>' + html.escape(head) + '</h1><p>' + html.escape(lic) + '</p>'
                '<p>eClass → <b>Σύνδεσμοι</b> → Προσθήκη συνδέσμου: πάτα «URL», «Όνομα», «Περιγραφή» και επικόλλησε. Ολόκληρη η λίστα: '
                f'<a href="{name}-syndesmoi.txt">TXT</a> · <a href="{name}-syndesmoi.csv">CSV</a>.</p>' + "\n".join(cards) +
                "<script>function cp(id,b){var t=document.getElementById(id);t.select();try{document.execCommand('copy')}catch(e){}"
                "if(navigator.clipboard)navigator.clipboard.writeText(t.value);b.classList.add('ok');setTimeout(function(){b.classList.remove('ok')},1200)}</script></body></html>")
        (OUT / f"{name}-syndesmoi.html").write_text(page, encoding="utf-8")
        n_all += len(items)
        print(f"  dist/eclass/syndesmoi/{name}-syndesmoi.txt/.csv/.html  ({len(items)} σύνδεσμοι)")
    if not n_all: print("  (κανένα *-data.js με συνδέσμους)")


if __name__ == "__main__":
    main()
