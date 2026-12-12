"""Δοκιμή πακέτου SCORM 1.2 χωρίς οθόνη, με ψεύτικο LMS (window.API στο γονικό πλαίσιο, όπως η Γραμμή Μάθησης).
Χρήση: python3 ebook-src/scorm/test_scorm.py dist/eclass/scorm/scorm-e1-aftoaxiologisi.zip [άλλα.zip …]
Για κάθε zip: αποσυμπίεση σε προσωρινό φάκελο, τοπικός HTTP server (το file:// δεν επιτρέπει πρόσβαση στο parent.API),
δύο ανοίγματα: (1) όλες σωστές → score.raw 100, passed · (2) όλες λάθος → score.raw 0, failed.
Ελέγχει: LMSInitialize/LMSFinish μία φορά, lesson_status incomplete στην αρχή, score.min/max, session_time HH:MM:SS,
καμία δεύτερη καταγραφή, κανένα σφάλμα JS/κονσόλας, κανένα αρχείο που δεν φορτώθηκε, imsmanifest.xml με masteryscore.
"""
import functools, http.server, pathlib, re, sys, tempfile, threading, zipfile

WRAP = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>Ψεύτικο LMS</title><script>
window.bgLog = []; window.bgData = {"cmi.core.lesson_status": "not attempted", "cmi.student_data.mastery_score": "50"};
function L(fn, a, b) { window.bgLog.push([fn, a === undefined ? null : String(a), b === undefined ? null : String(b)]); }
window.API = {
  LMSInitialize: function (s) { L("LMSInitialize", s); return "true"; },
  LMSFinish: function (s) { L("LMSFinish", s); return "true"; },
  LMSGetValue: function (k) { L("LMSGetValue", k); return bgData[k] || ""; },
  LMSSetValue: function (k, v) { L("LMSSetValue", k, v); bgData[k] = String(v); return "true"; },
  LMSCommit: function (s) { L("LMSCommit", s); return "true"; },
  LMSGetLastError: function () { return "0"; }, LMSGetErrorString: function () { return ""; }, LMSGetDiagnostic: function () { return ""; }
};
</script></head><body><iframe id="sco" src="pkg/index.html" style="width:1000px;height:900px"></iframe></body></html>"""


def answer(frame, it, right):
    """Απαντά στην τρέχουσα ερώτηση (σωστά ή λάθος) και πατά «Επόμενη/Τέλος»."""
    q = frame.locator(".bg-quiz-q")
    t = it["t"]
    if t in ("tf", "mc"):
        if t == "tf": idx = (0 if it["a"] else 1) if right else (1 if it["a"] else 0)
        else: idx = it["a"] if right else (it["a"] + 1) % len(it["opts"])
        q.locator(".bg-quiz-opt").nth(idx).click()
    elif t in ("fill", "num"):
        a = it["a"][0] if isinstance(it["a"], list) else it["a"]
        if isinstance(a, float) and a.is_integer(): a = int(a)
        val = str(a).replace(".", ",") if isinstance(a, float) else str(a)
        q.locator("input").fill(val if right else "λάθος-απάντηση-999")
        q.locator("button.bg-b").click()
    elif t == "match":
        sels = q.locator("select")
        rights = [p[1] for p in it["pairs"]]
        for i in range(sels.count()):
            if right: sels.nth(i).select_option(value=rights[i])
            else:
                opts = [o for o in sels.nth(i).locator("option").all_inner_texts() if o != "…"]
                vals = sels.nth(i).locator("option").evaluate_all("os => os.map(o => o.value).filter(v => v)")
                wrong = next((v for v in vals if v != rights[i]), vals[0])
                sels.nth(i).select_option(value=wrong)
        q.locator("button.bg-b").click()
    else:
        raise SystemExit(f"τύπος {t} δεν υποστηρίζεται στη δοκιμή")
    frame.locator(".bg-quiz-next").click()


def run_once(br, url, right):
    errs = []
    pg = br.new_page()
    pg.on("console", lambda m: errs.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(f"JS: {e}"))
    pg.on("requestfailed", lambda r: errs.append(f"δεν φορτώθηκε: {r.url}"))
    pg.goto(url); pg.wait_for_load_state("load")
    frame = pg.frame_locator("#sco")
    frame.locator(".bg-quiz-q").first.wait_for(timeout=5000)
    fr = next(f for f in pg.frames if f.url.endswith("pkg/index.html"))
    items = fr.evaluate("BG.get('scorm-items').items")
    n = int(re.search(r"n=(\d+)", fr.evaluate("document.querySelector('[data-bg-eng]').getAttribute('data-bg-opt')")).group(1))
    status0 = fr.evaluate("document.querySelector('.bg-scorm-status').textContent")
    for k in range(n): answer(frame, items[k], right)
    frame.locator(".bg-score").wait_for(timeout=3000)
    shown = fr.evaluate("document.querySelector('.bg-score').textContent")
    retry_visible = fr.evaluate("[].some.call(document.querySelectorAll('.bg-score ~ button'), function (b) { return b.offsetParent !== null; })")
    status1 = fr.evaluate("document.querySelector('.bg-scorm-status').textContent")
    pg.evaluate("document.getElementById('sco').src = 'about:blank'"); pg.wait_for_timeout(200)   # κλείσιμο SCO (unload)
    log = pg.evaluate("window.bgLog")
    pg.close()
    return {"log": log, "errs": errs, "shown": shown, "items": items[:n], "retry": retry_visible, "status0": status0, "status1": status1}


def verify(r, right):
    bad, log = list(r["errs"]), r["log"]
    calls = [x[0] for x in log]
    sets = [(x[1], x[2]) for x in log if x[0] == "LMSSetValue"]
    sv = dict(sets)
    if calls.count("LMSInitialize") != 1: bad.append(f"LMSInitialize ×{calls.count('LMSInitialize')}")
    if calls.count("LMSFinish") != 1: bad.append(f"LMSFinish ×{calls.count('LMSFinish')}")
    if not sets or sets[0] != ("cmi.core.lesson_status", "incomplete"): bad.append(f"πρώτη τιμή ≠ lesson_status incomplete: {sets[:1]}")
    want_raw, want_st = ("100", "passed") if right else ("0", "failed")
    if sv.get("cmi.core.score.raw") != want_raw: bad.append(f"score.raw {sv.get('cmi.core.score.raw')} ≠ {want_raw}")
    if sv.get("cmi.core.lesson_status") != want_st: bad.append(f"lesson_status {sv.get('cmi.core.lesson_status')} ≠ {want_st}")
    if sv.get("cmi.core.score.min") != "0" or sv.get("cmi.core.score.max") != "100": bad.append("score.min/max ≠ 0/100")
    if not re.fullmatch(r"\d{2,4}:\d\d:\d\d", sv.get("cmi.core.session_time", "")): bad.append(f"session_time «{sv.get('cmi.core.session_time')}»")
    if sum(1 for k, _ in sets if k == "cmi.core.score.raw") != 1: bad.append("score.raw γράφτηκε πάνω από μία φορά")
    if calls.index("LMSFinish") < max(i for i, x in enumerate(log) if x[0] == "LMSSetValue"): bad.append("LMSSetValue μετά το LMSFinish")
    if r["retry"]: bad.append("φαίνεται κουμπί «Ξανά» (μία προσπάθεια ανά άνοιγμα)")
    if "συνδεδεμένη" not in r["status0"] or "καταγράφηκε" not in r["status1"]: bad.append(f"μήνυμα κατάστασης: «{r['status0']}» / «{r['status1']}»")
    ids = [it["id"] for it in r["items"]]
    if len(set(ids)) != len(ids): bad.append("διπλή ερώτηση στο ίδιο άνοιγμα")
    if any(it["src"] not in ("FT", "FS", "GEN") for it in r["items"]): bad.append("ερώτηση εκτός FT/FS/GEN")
    return bad, sv


def main(argv):
    zips = [pathlib.Path(a).resolve() for a in argv if a.endswith(".zip")]
    if not zips: sys.exit(__doc__)
    from playwright.sync_api import sync_playwright
    fails = 0
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for z in zips:
            tmp = pathlib.Path(tempfile.mkdtemp(prefix="bg-scorm-test-"))
            with zipfile.ZipFile(z) as f: f.extractall(tmp / "pkg")
            man = (tmp / "pkg" / "imsmanifest.xml").read_text(encoding="utf-8")
            pre = []
            if "<schemaversion>1.2</schemaversion>" not in man or 'adlcp:scormtype="sco"' not in man or "<adlcp:masteryscore>" not in man:
                pre.append("imsmanifest.xml: λείπει SCORM 1.2 / sco / masteryscore")
            (tmp / "wrap.html").write_text(WRAP, encoding="utf-8")
            h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(tmp))
            http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
            srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            url = f"http://127.0.0.1:{srv.server_address[1]}/wrap.html"
            for right in (True, False):
                r = run_once(br, url, right)
                bad, sv = verify(r, right)
                bad = pre + bad
                tag = "όλες σωστές" if right else "όλες λάθος"
                print(f"{'✘' if bad else '✔'} {z.name} · {tag}: {r['shown']} → score.raw={sv.get('cmi.core.score.raw')}, "
                      f"lesson_status={sv.get('cmi.core.lesson_status')}, session_time={sv.get('cmi.core.session_time')}, "
                      f"τύποι {sorted({it['t'] for it in r['items']})}")
                for b in bad: print("   ", b)
                fails += bool(bad)
            srv.shutdown()
        br.close()
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
