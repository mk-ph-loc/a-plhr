# Πρότυπα εντύπων και κανόνες αποθετηρίου

Κατάσταση: πρότυπα από το manolis-eclass-course-kit (δοκιμασμένα σε πραγματικό μάθημα, eClass 8/12/2026).
Στο νέο μάθημα: δείγμα (πιλοτική ώρα) για έγκριση· μετά την έγκριση κλειδώνουν και αλλάζουν μόνο με ρητή εντολή.

## 1. Ροή παραγωγής

```
content/<ενότητα>/hNN/*.md  ──build/build.py──►  dist/hNN/mathitis/*.docx+pdf  και  dist/hNN/kathigitis/*.docx+pdf
bank/questions.yaml + *quiz.yaml ──build/quiz.py──►  dist/quiz/*.gift.txt (Moodle/eClass) + *.data.js (διαδραστικό quiz)
interactives/<όνομα>/  (bg-loader)  ─────────────►  e-book eClass, site LAN, Moodle
hNN-calc.yaml + checks/…py (μοντέλο) ──build/sheets.py──►  dist/hNN/mathitis/hNN-m-calc-*.ods+.xlsx · dist/hNN/kathigitis/hNN-k-calc-*-lysi.ods
bank (TEST) ──build/gen_test.py──►  content/<ενότητα>/heN/heN-test-a.md + -b.md
build/check.py  →  έλεγχος πριν την παράδοση (αντιστοίχιση ΦΑ↔ΦΤ, αριθμοί με κώδικα)· --dist: διαρροές στα zip Εγγράφων
hNN-eclass.yaml + PDF ──build/eclass_units.py──► dist/eclass/ (σελίδα ενοτήτων, γεννήτρια prompts, zip Εγγράφων, GIF)
build/package.py →  dist/<code>-<year>.zip (όλο το υλικό + manifest.json)
```

Εντολές (από τη ρίζα του αποθετηρίου):

```bash
python3 build/make_reference.py                         # μία φορά ή όταν αλλάξει το course.yaml (print:)
python3 build/check.py  content/e1-<ενότητα>/h01
python3 build/build.py  content/e1-<ενότητα>/h01        # ή --all, --no-pdf
python3 build/quiz.py                                   # όλα τα *quiz.yaml
python3 build/gen_test.py content/<ενότητα>/he1 --force  # τεστ Α/Β ώρας ασφαλείας από την τράπεζα
python3 build/sheets.py                                 # αρχεία Calc (όλα τα hNN-calc.yaml), επαλήθευση μέσω LibreOffice
python3 build/eclass_units.py                           # ΜΕΤΑ το build.py και το sheets.py
python3 build/check.py --dist                           # αρχεία Calc στο dist + καμία διαρροή στα zip Εγγράφων
python3 build/package.py                                # zip όλου του μαθήματος
bash build/all.sh                                       # όλα τα παραπάνω με τη σειρά
```

Απαιτήσεις (ελέγχονται από `build/requirements_check.py`): pandoc ≥ 3, LibreOffice (headless), Python 3.8+ με `pyyaml`, `python-docx`, `python-pptx`, `pillow`, `openpyxl` (Calc)· προαιρετικά ffmpeg, rsvg-convert, γραμματοσειρά Carlito (`fonts-crosextra-carlito`).

## 2. Αρχεία ανά ώρα

### Πηγή (`content/<ενότητα>/hNN/`)

| Αρχείο | Τι είναι |
|---|---|
| `hNN-syn.md` | **Σύνοψη θεωρίας** (Θυμάμαι + σχήμα + λυμένο παράδειγμα). Δεν βγαίνει μόνη της: μπαίνει αυτόματα στην αρχή κάθε φύλλου με `synopsi: true` (ΦΤ, ΦΣ). Όχι στο ΦΑ, γιατί θα έδινε τις απαντήσεις. |
| `hNN-th.md` | Σημειώσεις θεωρίας (πλήρεις, με σχήματα) |
| `hNN-ft.md`, `hNN-fs.md`, `hNN-fa.md` | Φύλλα τάξης, σπιτιού, αξιολόγησης, με τις απαντήσεις γραμμένες μέσα (`[8]{.ans}`) |
| `hNN-sm.md` | Σχέδιο μαθήματος |
| `hNN-kan.md`, `hNN-diag.md` | Ειδικά έντυπα (μόνο Ώρα 1) |
| `hNN-pres.md` | Παρουσίαση (`build/slides.py` → pptx καθηγητή με σημειώσεις + PDF μαθητή). Σύμβαση: `templates/slides-konvensia.md` |
| `hNN-quiz.yaml` | Quiz (ΦΑ + 5 από την τράπεζα) |
| `hNN-eclass.yaml` | Ενότητα eClass (title, tags, goals, schema, lab, gif· προαιρετικά pages, youtube) |
| `hNN-checks.py` | Προαιρετικοί έλεγχοι αριθμών της ώρας (βλ. `checks/README.md`) |
| `hNN-calc.yaml` | Δηλωτικό αρχείων Calc (§ 10) |
| `heN-ana-e1.md`, `heN-ana-e2.md` | **Ανακεφαλαιωτικά** (`type: ana`, `variant: e1|e2`, 2–4 σελ.): Μέρος Α «Διαβάζω» (Θυμάμαι, πίνακες, λυμένα παραδείγματα), Μέρος Β «Ελέγχω τον εαυτό μου» (ερωτήσεις ANA, μόνο εξασκημένοι τύποι). Σκελετός: `templates/md/ana.md` |
| `heN-test-a.md`, `heN-test-b.md` | **Τεστ** ομάδες Α/Β (`type: test`, `variant: a|b`, `duration: 20`, `score: 20`), από `build/gen_test.py`. Μόνο σε χαρτί: ΠΟΤΕ eClass/quiz/zip. Πλαίσιο `::: teacher` με βαθμολόγηση. Σκελετός: `templates/md/test.md` |
| `fig/hNN-<όνομα>.svg/.png` | Σχήματα (SVG πηγή, PNG 2,5× για το Word: `rsvg-convert -z 2.5`) |

### Έξοδος: κάθε έγγραφο ξεχωριστό αρχείο Word (+ PDF)

Μορφή ονόματος: **`hNN-<για ποιον>-<είδος>-<όνομα>`** · `m` = μαθητής, `k` = καθηγητής · είδος: `th`, `ft`, `fs`, `fa`, `sm`, `kan`, `diag`.

| Φάκελος | Αρχεία (Ώρα 1) | Μέγεθος |
|---|---|---|
| `dist/h01/mathitis/` | `h01-m-kan-kanonismos` · `h01-m-diag-diagnostiko` · `h01-m-th-theoria` · `h01-m-ft-fyllo-taxis` · `h01-m-fs-fyllo-spitiou` · `h01-m-fa-fyllo-axiologisis` (kan/diag μόνο στην 1η ώρα, αν υπάρχουν) | θεωρία 1–2 σελ., ΦΤ 2, ΦΣ 1–2 (με τη σύνοψη), ΦΑ ½–1 |
| `dist/h01/kathigitis/` | `h01-k-sm-schedio-mathimatos` · `h01-k-diag-lyseis` · `h01-k-ft-lyseis` · `h01-k-fs-lyseis` · `h01-k-fa-lyseis` | σχέδιο 1 σελ. (`compact: 10.5`) |

Οι λύσεις **δεν γράφονται χωριστά**: το ίδιο .md βγαίνει μία φορά για τον μαθητή (κενά) και μία για τον καθηγητή (απαντήσεις με κόκκινο, κωδικοί τράπεζας, σημειώσεις καθηγητή). Οι ώρες ασφαλείας γράφονται `he1`, `he2`, `he3` και ζουν στον φάκελο της **τελευταίας** ενότητας που καλύπτουν (π.χ. `content/e2-…/he1/`, ώστε να ταξινομούνται μετά τις ώρες της).

**Πολλά έγγραφα ίδιου τύπου στην ίδια ώρα:** πεδίο front matter `variant` (στο τέλος του ονόματος): `he1-m-ana-anakefalaiosi-e1`, `he1-k-ana-lyseis-e1`, `he1-m-test-omada-a`, `he1-k-test-lyseis-a`. Δύο έγγραφα με ίδιο όνομα εξόδου ή τύπος εκτός `ORDER` σταματούν το build. Τα `ana`/`test` δανείζονται χρώμα λωρίδας μέσω `stripe` (`course.yaml → doc_types`: ana → th, test → fa), χωρίς νέα στυλ στο `reference.docx`.

Σκελετοί: `templates/md/{syn,sm,th,ft,fs,fa}.md`.

## 3. Front matter (YAML)

```yaml
code: h01-ft             # = όνομα πηγής χωρίς .md (στο υποσέλιδο τυπώνεται το όνομα του αρχείου εξόδου)
type: ft                 # syn | sm | th | ft | fs | fa | diag | kan
synopsi: true            # ΦΤ/ΦΣ: βάζει τη σύνοψη θεωρίας (hNN-syn.md) στην αρχή
unit: 1                  # ο τίτλος ενότητας μπαίνει αυτόματα από το course.yaml
hour: 1
title: <τίτλος>
book_pages: "7-8"        # προαιρετικό· η ετικέτα («Βιβλίο σελ.») από course.yaml → pages_label
duration: 12             # λεπτά (προαιρετικό)
intro: …                 # προαιρετική οδηγία κάτω από τον τίτλο (πλάγια)
always_teacher: true     # μόνο στο sm: δείχνει τα πλαίσια «Σημείωση εκπαιδευτικού»
compact: 10.5            # προαιρετικό: μικρότερη γραμματοσειρά
```

Κεφαλίδα (από `course.yaml`), γραμμή «Ονοματεπώνυμο / Τμήμα / Ημερομηνία», «Βαθμός … / 10» και υποσέλιδο «κωδικός · σελ. Χ/Υ» μπαίνουν αυτόματα.

## 4. Σύμβαση Markdown (ό,τι υποστηρίζει το `templates/sheet.lua`)

| Γράφω | Μαθητής | Λύσεις |
|---|---|---|
| `## Δραστηριότητα 1 · Γράφω… {q=X-E1-H01-Q01}` | τίτλος | τίτλος + `[X-E1-H01-Q01]` |
| `## 1. Σωστό ή Λάθος; {q=… pts=2}` | τίτλος + «(2 μ.)» | ίδιο + κωδικός |
| `[8]{.ans w=4}` (μέσα σε κείμενο ή κελί) | `…………` | **<u>8</u>** |
| `\| ☐ [Β) 0 ή 1]{.ok}` (line block, μία επιλογή ανά γραμμή) | ☐ Β) 0 ή 1 (2 στήλες αν χωράνε) | **Β) 0 ή 1 ✔** |
| `::: {.answer lines=3}` λύση `:::` | 3 γραμμές με κουκκίδες | πλαίσιο «Απάντηση» |
| `::: {.lines n=2}` `:::` | 2 γραμμές γραφής | — |
| `::: thymamai` / `paradeigma` / `forfast` / `info` | πλαίσιο | πλαίσιο |
| `::: teacher` | — | πλαίσιο «Σημείωση εκπαιδευτικού» |
| `::: pagebreak` `:::` | αλλαγή σελίδας | αλλαγή σελίδας |
| `::: figure` + `![alt](fig/h01-x.png){width=10cm}` + `*Σχήμα 1. …*` `:::` | κεντραρισμένο σχήμα με λεζάντα | ίδιο |
| `[κείμενο]{.key-thymamai}` (και `key-paradeigma`, `key-info`, `key-forfast`) | λέξη με το χρώμα του πλαισίου (υπόμνημα) | ίδιο |
| `### Σύνοψη θεωρίας`, `### Δραστηριότητες` | διαχωριστικοί τίτλοι (μπλε) | ίδιο |
| κενή γραμμή πίνακα `\|  \|  \|` | ψηλή γραμμή για γραφή/υπογραφή | ίδιο |

Πίνακες: pipe tables. **Το πλάτος των στηλών ορίζεται από το πλήθος των παυλών** στη γραμμή `|:----|:--:|` (π.χ. πρόταση 44 παύλες, Σ/Λ 5). Η πρώτη γραμμή βγαίνει με ανοιχτό γαλάζιο φόντο και έντονα.
Εκθέτες: `2^3^`. Μέσα σε κενό απάντησης: `[2^3^]{.ans w=4}` (ολόκληρη η δύναμη είναι η απάντηση).
Λίστες μέσα σε πλαίσια γίνονται αυτόματα παράγραφοι με «•» (για να μη σπάει το πλαίσιο).

## 5. Στυλ και χρωματικός κώδικας (`templates/reference.docx`, από `build/make_reference.py`)

A4, περιθώρια 1,8 cm, Calibri 12 pt (Carlito στο Linux). Χρώματα στο `course.yaml → colors` (αλλάζεις εκεί και ξανατρέχεις το script).

| Μέρος | Χρώμα | Περίγραμμα (για ασπρόμαυρη εκτύπωση) |
|---|---|---|
| Θυμάμαι / θεωρία | ανοιχτό μπλε | συνεχές, παχύ |
| Λυμένο παράδειγμα | ανοιχτό πράσινο | συνεχές, λεπτό |
| Για τους γρήγορους | ανοιχτό μωβ | διακεκομμένο |
| Ξέρεις ότι… | ανοιχτό κίτρινο | τελείες |
| Σημείωση καθηγητή | ανοιχτό γκρι | διπλό |
| Απαντήσεις (καθηγητής) | κόκκινο κείμενο, ροζ πλαίσιο | υπογράμμιση |
| Τίτλοι θεωρίας / δραστηριοτήτων | σκούρο μπλε / σκούρο πορτοκαλί | γραμμή κάτω από τις δραστηριότητες |
| Λωρίδα στην κορυφή (είδος εγγράφου) | θεωρία μπλε · ΦΤ πορτοκαλί · ΦΣ πράσινο · ΦΑ κόκκινο · διαγνωστικό κίτρινο · κανονισμός γκρι · σχέδιο μωβ · λύσεις γκρι | παχιά αριστερή γραμμή |
| 1η γραμμή πινάκων | ανοιχτό γαλάζιο | — |

Τα πλαίσια δεν σπάνε ανάμεσα σε σελίδες. Τα έγγραφα Word χρησιμοποιούν **στυλ** (π.χ. «Box Thymamai», «Answer Line», «MC Line»): για να αλλάξεις μορφή σε όλο ένα έγγραφο, αλλάζεις το στυλ στο Word.

## 6. Τράπεζα ερωτήσεων (`bank/questions.yaml`)

Μία εγγραφή ανά δραστηριότητα/ερώτηση εντύπου:

```yaml
- id: X-E1-H01-Q21          # {qid_prefix}-E{ενότητα}-H{ώρα 2 ψηφία}-Q{αα}  (D αα διαγνωστικό, HE1 ώρα ασφαλείας)
  type: tf                  # tf | mc | match | fill | short | numeric | steps | practical
  difficulty: 1             # 1–3, κυρίως 1–2
  source: FA                # FT | FS | FA | TEST | DIAG
  sheet: "h01-fa 1"           # πού εμφανίζεται
  points: 2                 # μόνο ΦΑ/τεστ
  practice: [X-E1-H01-Q03]  # ΦΑ → μόνο ΦΤ· τεστ → ΦΤ ή ΦΣ· ίδιος type (ελέγχεται)
  stem: "Σωστό ή Λάθος;"
  items:                    # υποερωτήσεις (κάθε μία = ξεχωριστή ερώτηση quiz: Q21a, Q21b…)
    - {text: "…", answer: true}
  answer: …                 # για ερωτήσεις χωρίς items
  rubric: "…"               # steps / practical
  clone: {vars: {n: [2,3,4]}, text: "{n} λεπτά = ___ δευτερόλεπτα.", answer: "n*60"}
  quiz: false               # δεν μπαίνει σε αυτόματο quiz (π.χ. γράφω στο χαρτί)
```

Αρίθμηση ανά ώρα: Q01–Q09 ΦΤ, Q11–Q19 ΦΣ, Q21–Q25 ΦΑ, D01+ διαγνωστικό. Ώρες ασφαλείας: **Q31–Q40 τεστ Ομάδα Α, Q41–Q50 Ομάδα Β** (ζεύγος +10, `source: TEST`, `quiz: false`, `points`), **Q51+ αυτοέλεγχος ανακεφαλαιωτικών** (`source: ANA`). Πρόθεμα ενότητας από την προέλευση της ύλης (`X-E1-HE1-…`, `X-E2-HE1-…`). Στο `match` του τεστ δώσε `options` (σειρά γραμμάτων), ώστε η Ομάδα Β να έχει άλλο μοτίβο.
Το `clone` είναι μόνο τεκμηρίωση: κανένα script δεν φτιάχνει κλώνους· οι κλώνοι τεστ γράφονται ως ρητές εγγραφές TEST.

## 7. Quiz (`*-quiz.yaml`)

```yaml
code: h01-quiz
title: "Ώρα 1 · …"
category: "<Τάξη>/Ενότητα 1/Ώρα 1"         # κατηγορία στην τράπεζα του Moodle
items:
  fa:    [X-E1-H01-Q21, …]                  # οι αυτόματα διορθώσιμες του ΦΑ
  extra: [X-E1-H01-Q11, …]                  # 5 από την τράπεζα
```

## 8. Διαδραστικά

Πρότυπο: `templates/bg-ebook-page-template.html` (bg-loader v2, **δεν τροποποιείται**) και έτοιμος φάκελος-αφετηρία `templates/interactive/` (σελίδα + `assets/css/bg-ebook.css` + παράδειγμα JS). Zip για eClass: `python3 build/ebook.py interactives/<όνομα> <όνομα>-ebook` (το κάνει το all.sh). Δομή φακέλου: `interactives/<όνομα>/NN-titlos.html` + `assets/{css,js,img}/`. Το CSS είναι κοινό (`bg-ebook.css`, όλα κάτω από `.bg-lab`, κλάσεις `.bg-`).

Κανόνες: vanilla HTML/CSS/JS, χωρίς CDN, χωρίς fetch/JSON (δεδομένα μέσα στο JS), λειτουργεί και offline (file://, LAN). Όλα τα `<script>` στο `<head>`, `<meta http-equiv="Content-Type" content="text/html; charset=utf-8">`, χωρίς `../`. Assets, εικόνες και σύνδεσμοι ΜΟΝΟ μέσω bg-loader (`window.bgAssets`, `data-bg-src`, `data-bg-href` + `data-bg-title`). Τα εξωτερικά JS ξεκινούν με έλεγχο `document.readyState`.

## 9. Ελέγχοι πριν την παράδοση (`build/check.py`)

1. Κάθε `{q=…}` υπάρχει στην τράπεζα και κάθε ερώτηση της ώρας εμφανίζεται σε έντυπο.
2. Κάθε ερώτηση ΦΑ/τεστ έχει `practice` ίδιου τύπου από ΦΤ (ΦΑ) ή ΦΤ/ΦΣ (τεστ).
3. Αριθμοί πινάκων και απαντήσεων τράπεζας υπολογίζονται με κώδικα: έλεγχοι ανά μάθημα στο `checks/*.py` ή ανά ώρα στο `hNN-checks.py` (βλ. `checks/README.md`).
4. Οι κωδικοί της τράπεζας έχουν το πρόθεμα του `course.yaml → qid_prefix`.
5. Τα quiz αναφέρονται μόνο σε υπαρκτές ερωτήσεις, ποτέ σε TEST.
6. Ώρες ασφαλείας (`he*`): κάθε TEST Ομάδας Α έχει ζεύγος Β (+10) με ίδιο τύπο, δυσκολία, βαθμούς, πλήθος υποερωτημάτων και `practice`, άλλο περιεχόμενο και άλλο μοτίβο Σ/Λ ή γραμμάτων· άθροισμα `pts=` = `score`· TEST μόνο σε έγγραφα `test`, ANA μόνο σε `ana`· `eclass.student_docs` χωρίς fa/diag/sm/test· η σύνοψη χωρίς λύσεις.
   Προσοχή: το `check_bank` τρέχει σε ΟΛΗ την τράπεζα σε κάθε έλεγχο ώρας· ένα λάθος σε εγγραφή HE1 αποτυγχάνει και στις άλλες ώρες. Πρώτα `python3 build/check.py content/<ενότητα>/he1`.
7. Αρχεία Calc: κάθε `hNN-[m|k]-calc-*.ods/.xlsx` που αναφέρει .md της ώρας δηλώνεται στο `hNN-calc.yaml`. Με `--dist` (μετά το `eclass_units.py`): τα δηλωμένα υπάρχουν στο `dist/` και ο έλεγχος **αποτυγχάνει** αν `-k-`, λύσεις, ΦΑ, διαγνωστικό, σχέδιο, τεστ, `.pptx`/`.docx` ή `kathigitis` βρεθεί σε zip Εγγράφων.
Μετά: οπτικός έλεγχος των PDF (σελίδες, χώρος γραφής).

## 10. Αρχεία Calc (είδος `calc`, `build/sheets.py`)

| | |
|---|---|
| Δηλωτικό | `content/<ενότητα>/hNN/hNN-calc.yaml`: `model` (`module`: αρχείο ελέγχων, π.χ. `checks/<ενότητα>.py`, `function`: συνάρτηση `f(stage, **args)` → `{κελί: τιμή ή "=τύπος"}`· το ίδιο αρχείο ορίζει `evaluate(τύπος, κελιά)`), `sheet`, `files`: `name` (`hNN-m-calc-<όνομα>` ή `hNN-k-calc-<όνομα>-lysi`), `stage`, προαιρετικά `args`, `formulas`, `style` (`none` ή `merge`/`bold`/`fill`/`wrap`/`borders`/`widths`), `charts` (`col`/`pie`), `what_if`, `formats`. **Καμία τιμή εδώ**: δεδομένα και τύποι μόνο από το μοντέλο που ελέγχει και τα φύλλα. |
| Έξοδος | μαθητής: `hNN-m-calc-<όνομα>.ods` + `.xlsx` (το .xlsx από το .ods μέσω LibreOffice, με τιμές υπολογισμένες)· καθηγητής: `hNN-k-calc-<όνομα>-lysi.ods`. Ονόματα ακριβώς όπως στα ΦΤ. |
| Τύποι | στο αρχείο: αγγλικά ονόματα και `,` (OOXML)· στα φύλλα γράφουμε όπως το βιβλίο (π.χ. `=SUM(B2:B5)`, `;` στα ορίσματα). Έλεγχος εμφάνισης στο Calc του LTSP. |
| Επαλήθευση | round-trip LibreOffice: κάθε κελί με τύπο = `evaluate()`, ο τύπος υπάρχει, σωστοί τύποι δεδομένων, κανένα κελί εκτός μοντέλου, μορφοποίηση, γραφήματα, `what_if`. Μία απόκλιση → σφάλμα. |
| Πού πάνε | `-m-calc-` στα zip Εγγράφων και ως σύνδεσμοι στην περιγραφή. **Όχι** στο Ηλεκτρονικό Βιβλίο (δεν δέχεται .ods/.xlsx, ούτε .h5p/.json). `-k-calc-` μόνο `kathigitis/` και zip μαθήματος. |

## 11. Αρχεία Impress (είδος `imp`, `build/decks.py`)

Για ώρες με εργασία στο Impress (Ενότητα 4). Είδος `imp` στο `course.yaml → doc_types` (`who: m`, `formats: [odp, pptx]`) και στο `eclass.student_docs`. **Εξαίρεση (απόφαση 9/12/2026):** το `.pptx` μαθητή (`hNN-m-imp-*.pptx`) ανεβαίνει στα Έγγραφα· ο κανόνας «pptx μόνο καθηγητής» αφορά την παρουσίαση ώρας (`pres`).

| | |
|---|---|
| Δηλωτικό | `content/<ενότητα>/hNN/hNN-imp.yaml`: `model.module` (π.χ. `checks/e4-parousiaseis.py`)· `files`: `name` (`hNN-m-imp-<όνομα>` ή `hNN-k-imp-<όνομα>-lysi`), προαιρετικά `label` (ετικέτα στα Έγγραφα), `formats`, `rules` (`good`/`bad`), `master` (`title_color`), `footer` (`text`, `number`), και **ή** `slides` **ή** `base` (όνομα αρχείου οποιασδήποτε ώρας) με `set` ({αρ. διαφάνειας: κλειδιά}), `move`, `add` (νέες διαφάνειες ή `{copy: N, hidden: true}`). Διαφάνεια: `layout` (`title`/`content`), `title`, `subtitle` ή `bullets` ή `table` (`head`, `data`: όνομα του μοντέλου, π.χ. `TAXI`) ή `chart` (`pie`/`col`, `data`), `shapes`, `anims` (`target`, `effect`, `start`: click/with/after, `delay`), `transition` (`type`, `advance`), `notes`, `hidden`, `style` (μόνο σε «κακές»: `title_pt`, `body_pt`, `color`, `bg`), `flaw` (font/contrast/lines/effects). Αριθμοί στα κείμενα μόνο ως `{TAXI[Α]}`, `{PCT[Α]}`, `{COST}`… από το μοντέλο. |
| Έξοδος | μαθητής `dist/hNN/mathitis/hNN-m-imp-<όνομα>.odp` + `.pptx`· καθηγητής `dist/hNN/kathigitis/hNN-k-imp-<όνομα>-lysi.odp` (+ `.pdf` αν `formats: [odp, pdf]`). |
| Ροή | python-pptx → .pptx (16:9, Calibri, μία Κύρια με μεγέθη 40/28/24pt) → `soffice --convert-to odp` → διόρθωση: μία Κύρια «Κύρια διαφάνεια», χωρίς άμεση μορφοποίηση ίδια με την Κύρια (ώστε η αλλαγή της να φαίνεται σε όλες, Ώρα 13). |
| Επαλήθευση | .pptx, .odp και round-trip .odp → .pptx: διαφάνειες, διατάξεις, κείμενα, πίνακες/γραφήματα = μοντέλο, σημειώσεις, κινήσεις, εναλλαγές, υποσέλιδο, απόκρυψη· Κύρια και χρώμα τίτλου όπως τα διαβάζει το LibreOffice· κανόνες σελ. 55–58 (≥ 24/18pt, ≤ 5 γραμμές, όχι κόκκινα σε μπλε, ≤ 1 κίνηση, όχι τυχαία εναλλαγή) στα `good`, ακριβώς το `flaw` σε κάθε διαφάνεια των `bad`· PDF με σελίδες = ορατές διαφάνειες. |
| Πού πάνε | τα `-m-imp-` (odp ΚΑΙ pptx) στα Έγγραφα (zip ώρας + `eggrafa-ola.zip`), **όχι** στο Ηλεκτρονικό Βιβλίο· τα `-k-imp-` ποτέ (το `check.py --dist` αποτυγχάνει· επιτρέπει μόνο `hNN-m-imp-*.pptx`, όχι `-pres.pptx`). |
