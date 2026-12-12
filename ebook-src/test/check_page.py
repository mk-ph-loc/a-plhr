"""Δοκιμή σελίδας βιβλίου/μηχανής χωρίς οθόνη: φόρτωση σε file://, κλικ σε όλες τις καρτέλες και (με --klik)
σε κάθε κουμπί κάθε καρτέλας. Αποτυγχάνει σε σφάλμα κονσόλας/JS, αρχείο που δεν φορτώθηκε, μήνυμα «η JavaScript
δεν εκτελέστηκε» ή «δεν μπόρεσε να ξεκινήσει». Χωρίς playwright/chromium: node --check στα .js της σελίδας.
Χρήση: python3 ebook-src/test/check_page.py <σελίδα.html> [άλλες…] [--klik]
"""
import pathlib, re, shutil, subprocess, sys

BAD_TEXT = ("η JavaScript δεν εκτελέστηκε", "δεν μπόρεσε να ξεκινήσει")


def fallback(pages):
    node = shutil.which("node")
    if not node: sys.exit("ούτε playwright ούτε node: δεν γίνεται δοκιμή")
    ok = True
    for p in pages:
        root = p.parent
        js = set(re.findall(r'"(assets/js/[^"]+\.js)"', p.read_text(encoding="utf-8")))
        js |= {str((root / s).resolve()) for s in re.findall(r'<script src="([^"]+)"', p.read_text(encoding="utf-8"))}
        for s in sorted(js):
            f = pathlib.Path(s) if s.startswith("/") else root / s
            r = subprocess.run([node, "--check", str(f)], capture_output=True, text=True)
            if r.returncode: ok = False; print(f"✘ {f}: {r.stderr.strip()}")
        print(f"{'✔' if ok else '✘'} {p.name} (μόνο node --check)")
    sys.exit(0 if ok else 1)


def main(argv):
    klik = "--klik" in argv
    pages = [pathlib.Path(a).resolve() for a in argv if not a.startswith("--")]
    if not pages: sys.exit(__doc__)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return fallback(pages)
    fails = 0
    with sync_playwright() as pw:
        try: br = pw.chromium.launch()
        except Exception: return fallback(pages)
        for p in pages:
            errs = []
            pg = br.new_page()
            pg.on("console", lambda m: errs.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
            pg.on("pageerror", lambda e: errs.append(f"JS: {e}"))
            pg.on("requestfailed", lambda r: errs.append(f"δεν φορτώθηκε: {r.url}"))
            pg.goto(p.as_uri()); pg.wait_for_load_state("load"); pg.wait_for_timeout(300)
            tabs = pg.locator(".bg-tab")
            for i in range(max(tabs.count(), 1)):
                if tabs.count(): tabs.nth(i).click(); pg.wait_for_timeout(100)
                if klik:
                    pane = pg.locator(".bg-pane").nth(i) if tabs.count() else pg.locator(".bg-lab")
                    for j in range(min(pane.locator("button:visible").count(), 40)):
                        b = pane.locator("button:visible").nth(j)
                        try:
                            if b.is_enabled() and "bg-bigbtn" not in (b.get_attribute("class") or ""): b.click(timeout=500)
                        except Exception: pass
                    pg.wait_for_timeout(100)
            txt = pg.inner_text("body")
            errs += [f"κείμενο: «{t}»" for t in BAD_TEXT if t in txt]
            print(f"{'✘' if errs else '✔'} {p.name}" + ("".join(f"\n   {e}" for e in errs)))
            fails += bool(errs)
            pg.close()
        br.close()
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
