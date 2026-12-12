# ebook-src · ένα Ηλεκτρονικό Βιβλίο eClass (API v1)

`python3 build/vivlio.py` → `interactives/vivlio/` (+ `dist/eclass/vivlio-enotites.txt`) · zip: `python3 build/ebook.py interactives/vivlio vivlio-ebook` · μικρό βιβλίο ώρας: `--hour h03` · πρόταση όρων: `--oroi`.
Πυρήνας (ΜΗΝ τον αλλάζεις): `core/` (bg-core.js, bg-start.js, bg-ebook.css), `eng/{quiz,match,flash,steps}`, `build/vivlio.py`. Γράφεις ΜΟΝΟ τα δικά σου αρχεία σε `eng/`, `pages/`, `data/`, `img/`, `test/`.

## Σελίδα: `pages/<όνομα>.yaml`
```yaml
file: h03-rythmos.html   # λατινικά πεζά· hNN- → τίτλος «3. …», heN- → «ΕN. …», pNN- → «ΠN. …»
section: 1               # ενότητα eClass 0–9 (προαιρετικό: ώρα → ενότητα του content/eN-…, pNN → 9)
hour: h03                # Θυμάμαι, βήμα-βήμα, lab, ερωτήσεις, «Βιβλίο σελ.». Ώρα που λείπει από content/ → σελίδα παραλείπεται
title: null              # null = title του hNN-eclass.yaml· χωρίς το πρόθεμα
intro: "κείμενο markdown πάνω από τις καρτέλες (προαιρετικό)"
tabs: [syn, steps, {title: Δοκιμάζω, eng: units, data: gen-units, opt: "mode=xronos"}, quiz, lab]
```
Καρτέλες: `syn` (Σήμερα θα μάθω + Θυμάμαι + σχήματα) · `steps` · `quiz` (= `{eng: quiz, data: bank-hNN, opt: "n=6"}`) · `lab` · λεξικό `{title, eng, data, opt, md, html}`
(`md`/`html` = κείμενο πάνω από τη μηχανή· `toc: true` = περιεχόμενα). `data`: λίστα ή `"a,b"`, `{hour}`, `bank-*` (όλες). Δεδομένα που δεν υπάρχουν → η καρτέλα παραλείπεται.
Μηχανή χωρίς `eng/eng-<όνομα>.js` → φιλικό μήνυμα στη θέση της. Μία καρτέλα = χωρίς γραμμή καρτελών. Αρχεία `eng-*.js/.css` και `data/*.js` φορτώνονται αυτόματα.

## Δεδομένα (`assets/js/data/<όνομα>.js` = `BG.data("<όνομα>", {...})`)
- `meta` (πάντα): `{course, units: {"1": {title, pages}}, hours: {h03: {label, unit, title, pages}}}`
- `bank-hNN` (από την τράπεζα, ΜΟΝΟ `source: FT`, `quiz ≠ false`): `{items: [{id, h, src:"FT", t, q, a, opts, pairs, fig, p}]}`,
  `t ∈ tf (a: bool) · mc (opts, a: δείκτης 0–3) · fill (q με ___) · num · match (pairs [[α,β]], opts = επιπλέον δεξιά) · order (a: λίστα)`. Ποτέ FS/FA/TEST/ANA/DIAG/clone.
- `syn-hNN`: `{thymamai: html, steps: [html εκφώνησης, html βημάτων…], figs: [{src, alt}], lab: html, goals: [html]}`
- `data/<όνομα>.yaml` → ίδιο όνομα, αυτούσιο λεξικό· `data/<όνομα>.py` → συνάρτηση `data()` που επιστρέφει λεξικό.
  `oroi`: `{items: [{term, def, unit, h, p}]}` · `sort-hNN`: `{title, bins: [..], cards: [[κείμενο, κάδος ή δείκτης]]}` · σειρά: `{title, order: [..]}`.
  Γεννήτριες: κλειδί `gen: {hour: h03, vars: {mb: [100, 200], mbps: [16, 24]}}` (ή λίστα). Το vivlio.py ελέγχει ΚΑΘΕ συνδυασμό και σταματά
  αν όλοι οι αριθμοί του υπάρχουν σε ερώτηση FA/TEST/ANA της ίδιας ώρας (εκφώνηση + απάντηση).
- Εικόνες: `fig/` της ώρας αντιγράφονται αυτόματα (Θυμάμαι, `fig` ερωτήσεων)· δικές σας στο `img/hNN/…` → `assets/img/hNN/…`. Στο JS: `BG.asset("assets/img/h05/x.svg")`.

## Μηχανή: `eng/eng-<όνομα>.js` (+ προαιρετικά `.css`)
```js
BG.engine("units", function (root, opt, data, api) {   // data = ένωση των data-bg-data (πίνακες ενώνονται)
  // opt από "mode=xronos;n=6" (αριθμοί → number) · api.done(score, max) → γεγονός "done" (game, SCORM)
  return { reset: function () {} };
});
```
ES5, καμία global, κανένα `fetch`/XHR/`localStorage`/`../`/CDN, CSS μόνο `.bg-lab .bg-<όνομα>-*`, `innerHTML` ποτέ με είσοδο μαθητή, δουλεύει με ελλιπή δεδομένα (`BG.msg`).
API: `BG.h(tag, {class, text, html, onclick…}, kids)` · `BG.tabs(root, [{title, build(el)}])` · `BG.rng(seed)`, `BG.shuffle(a, rng)` · `BG.norm(s)` ·
`BG.num(s)` («4.000», «2,5») · `BG.check(atom, value)` → `{ok, right, parts}` · `BG.fb(el, ok, text)` · `BG.fmt(n)` (2,5) · `BG.sup("2^3")` · `BG.msg(root, text)` ·
`BG.asset(p)` · `BG.get(name)` · `BG.on/emit` · `BG.big()`. Κοινές κλάσεις: `.bg-b`, `.bg-b2`, `.bg-field`, `.bg-row`, `.bg-fb`, `.bg-score`, `.bg-tbl`, `.bg-progress`.
Υπάρχουσες μηχανές: `quiz` (n, mix, mode=solo|pick|exam, h, unit, seed) · `match` (mode=pairs|sort|order, n, timer, h) · `flash` (unit, h, mode=pick, rev, n) · `steps`.

## Δοκιμή
Σελίδα δοκιμής μηχανής: `test/eng-<όνομα>.html` με `<script src="../core/bg-core.js">`, `../eng/eng-<όνομα>.js`, δεδομένα inline, `../core/bg-start.js` (βλ. `test/eng-quiz.html`).
```bash
python3 ebook-src/test/check_page.py ebook-src/test/eng-units.html --klik          # μία σελίδα δοκιμής
python3 build/vivlio.py && python3 ebook-src/test/check_page.py interactives/vivlio/h03-rythmos.html --klik
```
Headless Chromium (playwright): file://, κλικ σε όλες τις καρτέλες/κουμπιά· αποτυγχάνει σε σφάλμα κονσόλας/JS, αρχείο που δεν φορτώθηκε,
μήνυμα «η JavaScript δεν εκτελέστηκε»/«δεν μπόρεσε να ξεκινήσει». Χωρίς playwright: αυτόματα `node --check`. Το vivlio.py ελέγχει διαρροές και κανόνες eClass.
