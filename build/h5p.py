#!/usr/bin/env python3
"""H5P Course Presentation από hNN-h5p.yaml (θεωρία σε διαφάνειες + ασκήσεις διαφόρων τύπων).

Χρήση (από τη ρίζα του αποθετηρίου):
  python3 build/h5p.py content/e3-<…>/h09/h09-h5p.yaml        # → dist/h5p/h09-h5p-<name>.h5p
  python3 build/h5p.py --all                                  # όλα τα content/*/h*/h*-h5p.yaml
  python3 build/h5p.py <yaml> -o <φάκελος>                    # αλλού (και εκτός αποθετηρίου)
  python3 build/h5p.py <yaml> --json                          # μόνο content.json στην οθόνη (έλεγχος)

Πώς δουλεύει:
  • Βάση: templates/h5p-base.tar.gz = οι βιβλιοθήκες (με τις εκδόσεις) ενός .h5p που εξήγαγε το eclass.sch.gr (Course Presentation 1.26).
    Το πακέτο που βγαίνει περιέχει ΑΚΡΙΒΩΣ αυτές τις βιβλιοθήκες· αλλάζουν μόνο h5p.json και content/content.json.
    Άρα η πλατφόρμα δεν χρειάζεται να εγκαταστήσει τίποτα (νέες βιβλιοθήκες εγκαθιστά μόνο διαχειριστής).
  • Οι παράμετροι κάθε τύπου συμπληρώνονται από τα defaults του semantics.json της βιβλιοθήκης, με ελληνικά κείμενα διεπαφής,
    και ελέγχονται απέναντι στο semantics.json (άγνωστα πεδία, τιμές select, υποχρεωτικά πεδία, επιτρεπτές βιβλιοθήκες).
  • Επιτρεπτό HTML (ό,τι δεν είναι στη λίστα κόβεται από τον server του H5P): p br strong em u del a ul ol li h2 h3 hr pre code sub sup
    + span με color/background-color/font-size. ΟΧΙ div, h1, table (εκτός H5P.Table), κλάσεις, border-radius.

Σύνταξη πηγής: δες templates/h5p/example-h09-h5p.yaml και references/h5p-kanones.md.
"""
import argparse, copy, html, json, pathlib, re, sys, uuid, zipfile
import yaml

HERE = pathlib.Path(__file__).resolve().parent
try:
    sys.path.insert(0, str(HERE))
    from course import ROOT
except Exception:                                   # εκτός αποθετηρίου
    ROOT = pathlib.Path.cwd()
BASE_ZIP = HERE.parent / "templates" / "h5p-base.tar.gz"   # βιβλιοθήκες H5P (tar.gz: το .skill δεν δέχεται εσωτερικά zip)
NS = uuid.UUID("6f1d3c52-0a5e-4b7e-9d21-3b8a5d4c7e10")

# ───────────────────────── βιβλιοθήκες της βάσης ─────────────────────────
class TarBase:
    """Ίδια διεπαφή με ZipFile (namelist/read) πάνω σε .tar.gz (το .skill δεν δέχεται zip ούτε πάνω από 200 αρχεία)."""
    def __init__(self, path):
        import tarfile
        t = tarfile.open(path, "r:gz"); self.d = {}
        for m in t.getmembers():
            if m.isfile(): self.d[m.name[2:] if m.name.startswith("./") else m.name] = t.extractfile(m).read()
    def namelist(self): return sorted(self.d)
    def read(self, n): return self.d[n]


class Base:
    def __init__(self, path=BASE_ZIP):
        self.zip = TarBase(path)
        self.libs = {}                              # machineName → dict(folder, major, minor, patch)
        for n in self.zip.namelist():
            if n.count("/") == 1 and n.endswith("/library.json"):
                j = json.loads(self.zip.read(n))
                self.libs[j["machineName"]] = dict(folder=n.split("/")[0], major=j["majorVersion"], minor=j["minorVersion"], patch=j.get("patchVersion", 0))
        self._sem = {}

    def label(self, name):                          # "H5P.Blanks 1.14"
        l = self.libs[name]
        return f"{name} {l['major']}.{l['minor']}"

    def sem(self, name):
        if name not in self._sem:
            self._sem[name] = json.loads(self.zip.read(f"{self.libs[name]['folder']}/semantics.json"))
        return self._sem[name]

    def preloaded(self):                            # ακριβώς η λίστα του εξαγόμενου του eClass (δεν βάζουμε libs που δεν ήταν εκεί, π.χ. GuidedTour)
        return json.loads((BASE_ZIP.parent / "h5p-base.json").read_text(encoding="utf-8"))["preloadedDependencies"]


# ───────────────────────── ελληνικά κείμενα διεπαφής ─────────────────────────
A11Y = {
    "a11yCheck": "Έλεγξε τις απαντήσεις. Οι απαντήσεις θα σημανθούν ως σωστές, λάθος ή αναπάντητες.",
    "a11yShowSolution": "Εμφάνισε τη λύση. Η άσκηση θα σημανθεί με τη σωστή λύση.",
    "a11yRetry": "Ξαναδοκίμασε την άσκηση. Όλες οι απαντήσεις θα μηδενιστούν.",
    "a11yCheckingModeHeader": "Λειτουργία ελέγχου", "a11ySolutionModeHeader": "Λειτουργία λύσεων", "a11yCheckingHeader": "Λειτουργία ελέγχου",
    "a11yFullTextLabel": "Πλήρες κείμενο για ανάγνωση", "a11yClickableTextLabel": "Κείμενο όπου μπορείς να σημειώσεις λέξεις",
}
GR = {
    "checkAnswer": "Έλεγχος", "checkAnswerButton": "Έλεγχος", "scoreShow": "Έλεγχος",
    "showSolution": "Λύση", "showSolutions": "Λύση", "showSolutionButton": "Λύση",
    "tryAgain": "Ξανά", "tryAgainButton": "Ξανά", "retry": "Ξανά",
    "submitAnswer": "Υποβολή", "submitAnswerButton": "Υποβολή", "submit": "Υποβολή",
    "scoreBarLabel": "Πέτυχες :num από :total βαθμούς",
    "tipLabel": "Υπόδειξη", "tipsLabel": "Υπόδειξη", "tipAvailable": "Υπάρχει υπόδειξη", "tipButtonLabel": "Υπόδειξη",
    "feedbackAvailable": "Υπάρχει σχόλιο", "readFeedback": "Διάβασε το σχόλιο",
    "wrongAnswer": "Λάθος απάντηση", "correctAnswer": "Σωστή απάντηση", "shouldCheck": "Έπρεπε να είναι επιλεγμένο",
    "shouldNotCheck": "Δεν έπρεπε να είναι επιλεγμένο", "noInput": "Απάντησε πρώτα",
    "trueText": "Σωστό", "falseText": "Λάθος", "score": "Πέτυχες @score από @total",
    "wrongAnswerMessage": "Λάθος απάντηση", "correctAnswerMessage": "Σωστή απάντηση",
    "notFilledOut": "Συμπλήρωσε όλα τα κενά", "answerIsCorrect": "Το «:ans» είναι σωστό", "answerIsWrong": "Το «:ans» είναι λάθος",
    "answeredCorrectly": "Σωστή απάντηση", "answeredIncorrectly": "Λάθος απάντηση", "solutionLabel": "Σωστή απάντηση:",
    "inputLabel": "Κενό @num από @total", "inputHasTipLabel": "Υπάρχει υπόδειξη", "tipLabel_": "",
    "dropZoneIndex": "Θέση @index.", "empty": "Η θέση @index είναι κενή.", "contains": "Η θέση @index περιέχει το «@draggable».",
    "correctText": "Σωστό!", "incorrectText": "Λάθος!", "resetDropTitle": "Αναίρεση", "resetDropDescription": "Να αδειάσει αυτή η θέση;",
    "grabbed": "Το στοιχείο πιάστηκε.", "cancelledDragging": "Η μετακίνηση ακυρώθηκε.", "feedbackHeader": "Σχόλιο",
    "ariaDraggableIndex": "@index από @count στοιχεία.", "scoreExplanation": "Κάθε σωστή απάντηση δίνει +1 βαθμό. Κάθε λάθος αφαιρεί βαθμό.",
    "scoreExplanationButtonLabel": "Εμφάνιση εξήγησης βαθμολογίας",
    "grabbablePrefix": "Στοιχείο {num} από {total}.", "grabbableSuffix": "Τοποθετήθηκε στη θέση {num}.", "dropzonePrefix": "Θέση {num} από {total}.",
    "noDropzone": "Καμία θέση.", "fullscreen": "Πλήρης οθόνη", "exitFullscreen": "Έξοδος από πλήρη οθόνη",
    "incorrectAnswer": "Λάθος!", "missedAnswer": "Δεν βρέθηκε!", "displaySolutionDescription": "Η άσκηση ενημερώθηκε με τη λύση.",
    "solvedLabel": "Πρόοδος:", "scoreLabel": "Λάθος απαντήσεις:", "resultLabel": "Το αποτέλεσμά σου", "labelCorrect": "Σωστό.",
    "labelIncorrect": "Λάθος! Δοκίμασε ξανά.", "alternativeIncorrectLabel": "Λάθος", "labelCorrectAnswers": "Σωστές απαντήσεις.",
    "progressText": "Βήμα :num από :total", "answer": "Γύρισε", "next": "Επόμενη", "prev": "Προηγούμενη",
    "round": "Γύρος @round", "cardsLeft": "Κάρτες που μένουν: @number", "nextRound": "Πάμε στον γύρο @round", "showSummary": "Επόμενο",
    "summary": "Σύνοψη", "summaryCardsRight": "Κάρτες που ήξερες:", "summaryCardsWrong": "Κάρτες που δεν ήξερες:",
    "summaryCardsNotShown": "Κάρτες που δεν εμφανίστηκαν:", "summaryOverallScore": "Συνολικό αποτέλεσμα",
    "summaryCardsCompleted": "Κάρτες που έμαθες:", "summaryCompletedRounds": "Γύροι που ολοκληρώθηκαν:",
    "summaryAllDone": "Μπράβο! Ήξερες και τις @cards κάρτες @max φορές στη σειρά!", "cardFrontLabel": "Μπροστινή όψη",
    "cardBackLabel": "Πίσω όψη", "audioNotSupported": "Ο browser δεν υποστηρίζει ήχο", "startOver": "Από την αρχή",
}
GR_PATH = {                                          # εξαρτώνται από τη θέση
    "confirmCheck.header": "Τέλος;", "confirmCheck.body": "Είσαι σίγουρος/η ότι θέλεις να τελειώσεις;",
    "confirmCheck.cancelLabel": "Άκυρο", "confirmCheck.confirmLabel": "Τέλος",
    "confirmRetry.header": "Ξανά;", "confirmRetry.body": "Είσαι σίγουρος/η ότι θέλεις να ξαναδοκιμάσεις;",
    "confirmRetry.cancelLabel": "Άκυρο", "confirmRetry.confirmLabel": "Ναι",
    "confirmStartingOver.header": "Από την αρχή;", "confirmStartingOver.body": "Θα χαθεί η πρόοδος. Είσαι σίγουρος/η;",
    "confirmStartingOver.cancelLabel": "Άκυρο", "confirmStartingOver.confirmLabel": "Από την αρχή",
}
GR_LIB = {
    "H5P.Dialogcards": {"correctAnswer": "Το ήξερα!", "incorrectAnswer": "Δεν το ήξερα", "progressText": "Κάρτα @card από @total"},
    "H5P.MarkTheWords": {"correctAnswer": "Σωστό!", "incorrectAnswer": "Λάθος!", "missedAnswer": "Δεν βρέθηκε!"},
    "H5P.DragText": {"correctAnswer": "Σωστή απάντηση:"},
}
CP_L10N = {
    "slide": "Διαφάνεια", "score": "Βαθμολογία", "yourScore": "Η βαθμολογία σου", "maxScore": "Μέγιστη", "total": "Σύνολο",
    "totalScore": "Συνολική βαθμολογία", "showSolutions": "Εμφάνιση λύσεων", "retry": "Ξανά", "exportAnswers": "Εξαγωγή κειμένου",
    "hideKeywords": "Απόκρυψη τίτλων", "showKeywords": "Εμφάνιση τίτλων", "fullscreen": "Πλήρης οθόνη", "exitFullscreen": "Έξοδος από πλήρη οθόνη",
    "prevSlide": "Προηγούμενη", "nextSlide": "Επόμενη", "currentSlide": "Τρέχουσα διαφάνεια", "lastSlide": "Τελευταία διαφάνεια",
    "solutionModeTitle": "Έξοδος από τη λειτουργία λύσεων", "solutionModeText": "Λειτουργία λύσεων", "summaryMultipleTaskText": "Πολλές ασκήσεις",
    "scoreMessage": "Πέτυχες:", "shareFacebook": "Κοινοποίηση στο Facebook", "shareTwitter": "Κοινοποίηση στο Twitter",
    "shareGoogle": "Κοινοποίηση στο Google+", "summary": "Σύνοψη", "solutionsButtonTitle": "Εμφάνιση σχολίων", "printTitle": "Εκτύπωση",
    "printIngress": "Πώς θέλεις να εκτυπώσεις την παρουσίαση;", "printAllSlides": "Εκτύπωση όλων των διαφανειών",
    "printCurrentSlide": "Εκτύπωση της τρέχουσας διαφάνειας", "noTitle": "Χωρίς τίτλο",
    "accessibilitySlideNavigationExplanation": "Χρησιμοποίησε τα βελάκια αριστερά και δεξιά για να αλλάξεις διαφάνεια.",
    "accessibilityCanvasLabel": "Παρουσίαση. Χρησιμοποίησε τα βελάκια αριστερά και δεξιά για να αλλάξεις διαφάνεια.",
    "containsNotCompleted": "@slideName: υπάρχει ημιτελής άσκηση", "containsCompleted": "@slideName: η άσκηση ολοκληρώθηκε",
    "slideCount": "Διαφάνεια @index από @total", "containsOnlyCorrect": "@slideName: όλες οι απαντήσεις σωστές",
    "containsIncorrectAnswers": "@slideName: υπάρχουν λάθος απαντήσεις", "shareResult": "Κοινοποίηση αποτελέσματος",
    "accessibilityTotalScore": "Πέτυχες @score από @maxScore βαθμούς συνολικά", "accessibilityEnteredFullscreen": "Πλήρης οθόνη",
    "accessibilityExitedFullscreen": "Έξοδος από πλήρη οθόνη", "confirmDialogHeader": "Υποβολή απαντήσεων",
    "confirmDialogText": "Θα υποβληθούν οι απαντήσεις σου. Θέλεις να συνεχίσεις;", "confirmDialogConfirmText": "Υποβολή και αποτελέσματα",
    "accessibilityProgressBarLabel": "Διάλεξε διαφάνεια", "slideshowNavigationLabel": "Πλοήγηση στις διαφάνειες",
}


def defaults(fields, lib="", path=""):
    """Τιμές από τα defaults του semantics.json, με ελληνικά κείμενα διεπαφής."""
    d = {}
    for f in fields:
        n, t = f["name"], f["type"]
        p = f"{path}.{n}" if path else n
        if t == "group":
            sub = defaults(f.get("fields", []), lib, n)
            if sub: d[n] = sub
        elif f.get("default") is not None:
            v = copy.deepcopy(f["default"])
            key2 = ".".join(p.split(".")[-2:])
            if key2 in GR_PATH: v = GR_PATH[key2]
            elif n in GR_LIB.get(lib, {}): v = GR_LIB[lib][n]
            elif n in GR: v = GR[n]
            elif n in A11Y: v = A11Y[n]
            d[n] = v
    return d


def deep_merge(a, b):
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(a.get(k), dict): deep_merge(a[k], v)
        else: a[k] = v
    return a


# ───────────────────────── έλεγχος έναντι semantics.json ─────────────────────────
class Checker:
    def __init__(self, base): self.base, self.errors, self.warns = base, [], []

    def lib(self, obj, path, allowed=None):
        if not isinstance(obj, dict) or "library" not in obj: self.errors.append(f"{path}: λείπει library"); return
        name, ver = obj["library"].split(" ")
        if name not in self.base.libs: self.errors.append(f"{path}: η βιβλιοθήκη {name} δεν υπάρχει στη βάση"); return
        if obj["library"] != self.base.label(name): self.errors.append(f"{path}: {obj['library']} ≠ έκδοση βάσης {self.base.label(name)}")
        if allowed and obj["library"] not in allowed and not any(a.split(" ")[0] == name and a.split(" ")[1] == ver for a in allowed):
            self.errors.append(f"{path}: δεν επιτρέπεται εδώ η {obj['library']}")
        self.group(self.base.sem(name), obj.get("params", {}), f"{path}[{name}]")

    def group(self, fields, params, path):
        if not isinstance(params, dict): self.errors.append(f"{path}: αναμενόταν αντικείμενο"); return
        names = {f["name"] for f in fields}
        for k in params:
            if k not in names and k != "subContentId": self.warns.append(f"{path}.{k}: άγνωστο πεδίο (θα αγνοηθεί)")
        for f in fields:
            n = f["name"]
            if n not in params:
                if not f.get("optional") and f.get("default") is None and f["type"] not in ("group", "boolean") :
                    self.errors.append(f"{path}.{n}: υποχρεωτικό πεδίο χωρίς τιμή")
                continue
            self.value(f, params[n], f"{path}.{n}")

    def value(self, f, v, path):
        t = f["type"]
        if t == "text":
            if not isinstance(v, str): self.errors.append(f"{path}: αναμενόταν κείμενο")
            elif f.get("maxLength") and len(v) > f["maxLength"]: self.errors.append(f"{path}: ξεπερνά τα {f['maxLength']} γράμματα")
        elif t == "number":
            if not isinstance(v, (int, float)) or isinstance(v, bool): self.errors.append(f"{path}: αναμενόταν αριθμός")
        elif t == "boolean":
            if not isinstance(v, bool): self.errors.append(f"{path}: αναμενόταν true/false")
        elif t == "select":
            vals = [o["value"] for o in f.get("options", [])]
            if not vals: return                       # επιλογές που γεμίζουν δυναμικά (π.χ. θέσεις στο DragQuestion)
            vs = v if isinstance(v, list) else [v]
            for x in vs:
                if x not in vals: self.errors.append(f"{path}: η τιμή {x!r} δεν είναι από {vals}")
        elif t == "group":
            fl = f.get("fields", [])
            if len(fl) == 1 and f["name"] != "extraAttributes": self.value(fl[0], v, path)   # ομάδα με ένα πεδίο: η τιμή δεν τυλίγεται (όπως στον H5P PHP)
            else: self.group(fl, v, path)
        elif t == "list":
            if not isinstance(v, list): self.errors.append(f"{path}: αναμενόταν λίστα"); return
            if f.get("min") and len(v) < f["min"]: self.errors.append(f"{path}: τουλάχιστον {f['min']} στοιχεία")
            if f.get("max") and len(v) > f["max"]: self.errors.append(f"{path}: το πολύ {f['max']} στοιχεία")
            for i, x in enumerate(v): self.value(f["field"], x, f"{path}[{i}]")
        elif t == "library":
            self.lib(v, path, f.get("options"))


# ───────────────────────── μικρο-markup → επιτρεπτό HTML ─────────────────────────
def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"==(.+?)==", r'<span style="background-color:#fff3a3;">\1</span>', s)
    s = re.sub(r"\{\{(#[0-9a-fA-F]{6}):(.+?)\}\}", r'<span style="color:\1;">\2</span>', s)
    return s

def rich(text, size=1.0):
    """Παράγραφοι (κενή γραμμή), «- » λίστες, ```pre```, **έντονα**, `κώδικας`, ==έμφαση==, {{#rrggbb:χρώμα}}.
    size ≠ 1 → κάθε παράγραφος/στοιχείο λίστας τυλίγεται σε span με font-size (επιτρέπεται στο AdvancedText)."""
    def wrap(h): return f'<span style="font-size:{size}em;">{h}</span>' if size != 1.0 else h
    out, text = [], text.strip("\n")
    for blk in re.split(r"\n\s*\n", text):
        if blk.startswith("```"):
            out.append("<pre>" + html.escape(re.sub(r"^```.*\n|\n?```$", "", blk), quote=False) + "</pre>")
        elif all(l.lstrip().startswith("- ") for l in blk.splitlines()):
            out.append("<ul>" + "".join(f"<li>{wrap(inline(l.lstrip()[2:]))}</li>" for l in blk.splitlines()) + "</ul>")
        else:
            out.append("<p>" + wrap("<br>".join(inline(l) for l in blk.splitlines())) + "</p>")
    return "".join(out)


def plain(s): return "<p>" + inline(s) + "</p>"


# ───────────────────────── Blanks / DragText / MarkTheWords: σύνταξη [[…]] ─────────────────────────
ENT = {"/": "&#47;", ":": "&#58;", "*": "&#42;"}

def ent(s):
    """Οι χαρακτήρες / : * έχουν ειδική σημασία στο Blanks (εναλλακτικές, υπόδειξη, όριο κενού) και στο DragText (υπόδειξη, όριο).
    ΔΕΝ υπάρχει escape με \\· το Blanks όμως αποκωδικοποιεί HTML entities στη λύση μετά τον διαχωρισμό, οπότε γράφουμε &#47; &#58; &#42;."""
    return "".join(ENT.get(c, c) for c in s)

def esc_blank(s):                                    # απάντηση μέσα σε *…*
    return ent(html.escape(s, quote=False))

def star_safe(html_text):                            # κείμενο ΕΞΩ από τα κενά: ένα «*» θα θεωρούνταν όριο κενού
    return html_text.replace("*", ENT["*"])

def blanks_text(line):
    """[[απάντηση]] · [[απ1|απ2]] (εναλλακτικές) · [[απάντηση::υπόδειξη]]."""
    def rep(m):
        body, tip = (m.group(1).split("::", 1) + [None])[:2]
        alts = "/".join(esc_blank(a.strip()) for a in body.split("|"))
        return "*" + alts + (":" + html.escape(tip.strip(), quote=False) if tip else "") + "*"
    parts = re.split(r"(\[\[.+?\]\])", line)
    return "".join(rep(re.match(r"\[\[(.+?)\]\]", p)) if p.startswith("[[") else star_safe(inline(p)) for p in parts)


def dragtext_line(l):
    """DragText: [[λέξη]] · [[λέξη::υπόδειξη]]. Τα / : * μέσα σε λέξη γράφονται ως entities."""
    def rep(m):
        body, tip = (m.group(1).split("::", 1) + [None])[:2]
        return "*" + ent(html.escape(body.strip(), quote=False)) + (":" + html.escape(tip.strip(), quote=False) if tip else "") + "*"
    parts = re.split(r"(\[\[.+?\]\])", l)
    return "".join(rep(re.match(r"\[\[(.+?)\]\]", p)) if p.startswith("[[") else star_safe(html.escape(p, quote=False)) for p in parts)


def inline_keep_blanks(line):
    """MarkTheWords: [[λέξη]] → *λέξη*· ένα «*» ΕΞΩ από τις λέξεις γίνεται entity."""
    parts = re.split(r"(\[\[.+?\]\])", line)
    return "".join("*" + ent(html.escape(re.match(r"\[\[(.+?)\]\]", p).group(1), quote=False)) + "*" if p.startswith("[[") else star_safe(inline(p)) for p in parts)


# ───────────────────────── ΣΤΥΛ διαφανειών ─────────────────────────
STY = {                                              # (φόντο, χρώμα τίτλου, ετικέτα)
    "cover":   ("#eaf2ff", "#1f4e99", "📘"),
    "theory":  ("#eaf2ff", "#1f4e99", "📘 Θυμάμαι"),
    "example": ("#e8f6ea", "#1e7b34", "✅ Λυμένο παράδειγμα"),
    "know":    ("#fff8d6", "#8a6d00", "💡 Ξέρεις ότι…"),
    "l1":      ("#ffffff", "#1e7b34", "⭐ Επίπεδο 1"),
    "l2":      ("#ffffff", "#b25e00", "⭐⭐ Επίπεδο 2"),
    "l3":      ("#f1e9fb", "#6b2fa3", "⭐⭐⭐ Πρόκληση"),
    "lab":     ("#fff8d6", "#8a6d00", "🖥️ Στο εργαστήριο"),
    "cards":   ("#eaf2ff", "#1f4e99", "🃏 Κάρτες"),
    "free":    ("#ffffff", "#333333", ""),
}
TEXT_SIZE = 1.3                                      # μέγεθος κειμένου θεωρίας (em)· οι διαφάνειες προβάλλονται στον προβολέα


class Builder:
    def __init__(self, base, name):
        self.base, self.name, self.n = base, name, 0

    def sid(self, tag):
        self.n += 1
        return str(uuid.uuid5(NS, f"{self.name}-{self.n}-{tag}"))

    def action(self, lib, params, ctype, title):
        """Πλήρες αντικείμενο βιβλιοθήκης: defaults (ελληνικά) + δικές μας παράμετροι."""
        p = defaults(self.base.sem(lib), lib)
        deep_merge(p, params)
        return {"library": self.base.label(lib), "params": p, "metadata": {"contentType": ctype, "license": "U", "title": title}, "subContentId": self.sid(lib)}

    def el(self, action, x, y, w, h, **kw):
        e = {"x": x, "y": y, "width": w, "height": h, "action": action, "alwaysDisplayComments": False, "backgroundOpacity": 0,
             "displayAsButton": False, "buttonSize": "big", "goToSlideType": "specified", "invisible": False, "solution": ""}
        e.update(kw)
        return e

    def text(self, htmlstr, x, y, w, h):
        return self.el(self.action("H5P.AdvancedText", {"text": htmlstr}, "Text", "Κείμενο"), x, y, w, h)

    # --- ασκήσεις
    def ex_tf(self, e):
        b = {"feedbackOnCorrect": e.get("ok", "Σωστά!"), "feedbackOnWrong": e.get("no", "Όχι ακριβώς. Ξαναδές τη θεωρία.")}
        return self.action("H5P.TrueFalse", {"question": plain(e["q"]), "correct": "true" if e["correct"] else "false", "behaviour": b}, "True/False Question", "Σωστό ή Λάθος")

    def ex_mc(self, e):
        ans = [{"text": plain(a["t"]), "correct": bool(a.get("ok")), "tipsAndFeedback": {"tip": "", "chosenFeedback": a.get("fb", ""), "notChosenFeedback": ""}} for a in e["answers"]]
        multi = e.get("multi", sum(1 for a in e["answers"] if a.get("ok")) > 1)
        return self.action("H5P.MultiChoice", {"question": plain(e["q"]), "answers": ans,
                           "behaviour": {"type": "multi" if multi else "single", "singlePoint": False, "randomAnswers": e.get("random", True)},
                           "overallFeedback": [{"from": 0, "to": 99, "feedback": "Ξαναδές τη θεωρία και δοκίμασε ξανά."}, {"from": 100, "to": 100, "feedback": "Μπράβο!"}]},
                           "Multiple Choice", "Πολλαπλή επιλογή")

    def ex_single(self, e):
        ch = [{"subContentId": self.sid("sc"), "question": plain(c["q"]), "answers": [plain(a) for a in c["a"]]} for c in e["sets"]]
        return self.action("H5P.SingleChoiceSet", {"choices": ch, "behaviour": {"timeoutCorrect": 1200, "timeoutWrong": 2500, "autoContinue": True}}, "Single Choice Set", "Γρήγορες ερωτήσεις")

    def ex_blanks(self, e):
        lines = e["lines"] if isinstance(e["lines"], list) else [e["lines"]]
        beh = {"caseSensitive": e.get("case", True), "acceptSpellingErrors": False, "separateLines": len(lines) > 1}
        return self.action("H5P.Blanks", {"text": "<p>" + inline(e["intro"]) + "</p>", "questions": ["<p>" + blanks_text(l) + "</p>" for l in lines], "behaviour": beh,
                           "overallFeedback": [{"from": 0, "to": 100, "feedback": "Πέτυχες @score από @total."}]}, "Fill in the Blanks", "Συμπλήρωση κενών")

    def ex_drag(self, e):
        lines = e["lines"] if isinstance(e["lines"], list) else [e["lines"]]
        p = {"taskDescription": "<p>" + inline(e["intro"]) + "</p>", "textField": "\n".join(dragtext_line(l) for l in lines),
             "distractors": " ".join("*" + ent(html.escape(d, quote=False)) + "*" for d in e.get("distractors", [])),
             "overallFeedback": [{"from": 0, "to": 100, "feedback": "Πέτυχες @score από @total."}]}
        return self.action("H5P.DragText", p, "Drag the Words", "Σύρε τις λέξεις")

    def ex_mark(self, e):
        lines = e["lines"] if isinstance(e["lines"], list) else [e["lines"]]
        for l in lines:
            for w in re.findall(r"\[\[(.+?)\]\]", l):
                if re.search(r"\s", w): raise SystemExit(f"h5p.py: MarkTheWords: το [[{w}]] έχει κενό· σημείωσε ΜΙΑ λέξη (π.χ. τη λάθος λέξη της πρότασης) και γράψε στο intro «κάνε κλικ στη λέξη που είναι λάθος»")
        return self.action("H5P.MarkTheWords", {"taskDescription": "<p>" + inline(e["intro"]) + "</p>", "textField": "<p>" + "<br>".join(inline_keep_blanks(l) for l in lines) + "</p>",
                           "overallFeedback": [{"from": 0, "to": 100, "feedback": "Πέτυχες @score από @total."}]}, "Mark the Words", "Σημείωσε τις λέξεις")

    def ex_cards(self, e):
        d = [{"tips": {}, "text": "<p>" + inline(f) + "</p>", "answer": "<p>" + inline(b) + "</p>"} for f, b in e["cards"]]
        return self.action("H5P.Dialogcards", {"title": "<p>" + inline(e.get("intro", "Γύρισε την κάρτα")) + "</p>", "dialogs": d, "mode": "normal"}, "Dialog Cards", "Κάρτες")

    def ex_summary(self, e):
        s = [{"subContentId": self.sid("su"), "summary": [html.escape(x, quote=False) for x in row]} for row in e["items"]]
        return self.action("H5P.Summary", {"intro": "<p>" + inline(e.get("intro", "Διάλεξε τη σωστή πρόταση.")) + "</p>", "summaries": s}, "Summary", "Σύνοψη")

    def ex_table(self, e):
        rows = e["rows"]
        th = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
        tb = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
        return self.action("H5P.Table", {"text": f'<figure class="table"><table class="h5p-table"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></figure>'}, "Static content", "Πίνακας")

    def ex_match(self, e):
        """Αντιστοίχιση με σύρσιμο (H5P.DragQuestion): pairs = [[κείμενο θέσης, στοιχείο που σέρνεται], …].
        Διαστάσεις σε em (1em = 16px στο πλάτος 620px): χωράνε στο ύψος του στοιχείου της διαφάνειας (avail_em)."""
        pairs = e["pairs"]; n = len(pairs)
        W_EM = 38.75
        avail = e.get("avail_em", 15.0)
        row_em = min(3.4, (avail - 1.0) / n)
        box_h = round(min(2.4, row_em - 0.5), 2)
        H_EM = row_em * n + 1.0
        zone_w, drag_w = e.get("zone_w", 8.0), e.get("drag_w", 9.0)
        shuf = list(range(1, n)) + [0]               # η σειρά των στοιχείων που σέρνονται διαφέρει από τη σειρά των θέσεων
        elements, zones = [], []
        for j, k in enumerate(shuf):
            elements.append({"type": self.action("H5P.AdvancedText", {"text": "<p>" + inline(pairs[k][1]) + "</p>"}, "Text", "Στοιχείο"),
                             "x": round((W_EM - drag_w - 1.0) / W_EM * 100, 2), "y": round((0.5 + j * row_em + 0.1) / H_EM * 100, 2), "width": drag_w, "height": round(box_h * 0.75, 2),
                             "dropZones": [str(i) for i in range(n)], "backgroundOpacity": 100, "multiple": False})
        lab_w = e.get("label_w", 17.0)
        for i in range(n):
            yy = round((0.5 + i * row_em) / H_EM * 100, 2)
            elements.append({"type": self.action("H5P.AdvancedText", {"text": "<p>" + inline(pairs[i][0]) + "</p>"}, "Text", "Ετικέτα"),
                             "x": round(1.0 / W_EM * 100, 2), "y": yy, "width": lab_w, "height": box_h, "dropZones": [], "backgroundOpacity": 0, "multiple": False})
            zones.append({"label": "<p>&nbsp;</p>", "showLabel": False, "x": round((1.5 + lab_w) / W_EM * 100, 2), "y": yy,
                          "width": zone_w, "height": box_h, "correctElements": [str(shuf.index(i))], "backgroundOpacity": 100,
                          "tipsAndFeedback": {"tip": "", "feedbackOnCorrect": "", "feedbackOnIncorrect": ""}, "single": True, "autoAlign": True})
        p = {"question": {"settings": {"size": {"width": 620, "height": int(H_EM * 16)}}, "task": {"elements": elements, "dropZones": zones}},
             "behaviour": {"enableRetry": True, "enableCheckButton": True, "singlePoint": False, "applyPenalties": True, "dropZoneHighlighting": "always",
                           "autoAlignSpacing": 2, "enableFullScreen": False, "showScorePoints": True, "showTitle": False},
             "overallFeedback": [{"from": 0, "to": 100, "feedback": "Πέτυχες @score από @total."}]}
        return self.action("H5P.DragQuestion", p, "Drag and Drop", "Αντιστοίχιση")

    TYPES = {"tf": "ex_tf", "mc": "ex_mc", "single": "ex_single", "blanks": "ex_blanks", "drag": "ex_drag", "mark": "ex_mark",
             "cards": "ex_cards", "summary": "ex_summary", "table": "ex_table", "match": "ex_match"}

    def slide(self, s):
        kind = s.get("kind", "free")
        bg, col, label = STY[kind]
        title = s.get("title", "")
        sep = " · " if re.search(r"[A-Za-zΑ-Ωα-ω]", label) else " "
        lt = re.sub(r"[^A-Za-zΑ-Ωα-ωά-ώ ]", "", label).strip()        # ίδια λέξη στην ετικέτα και στον τίτλο: μία φορά
        if lt and title.lower().startswith(lt.lower()): head = (label[:label.index(lt)].strip() + " " + title).strip()
        else: head = (label + (sep if label and title else "") + title).strip()
        els = []
        if head:
            els.append(self.text(f'<h2><span style="color:{col};">{html.escape(head, quote=False)}</span></h2>', 3, 1, 94, 12))
        y = 14 if head else 2
        if "body" in s:
            bh = s.get("body_h") or (84 if "ex" not in s else 30)
            els.append(self.text(rich(s["body"], s.get("size", TEXT_SIZE)), 3, y, 94, bh))
            y += bh + 1
        if "ex" in s:
            ex = s["ex"]
            els.append(self.el(getattr(self, self.TYPES[ex["type"]])(ex), 3, y, 94, 99 - y))
        sl = {"elements": els, "keywords": [{"main": title or head or "Διαφάνεια"}]}
        sl["slideBackgroundSelector"] = {"fillSlideBackground": bg} if bg != "#ffffff" else {}
        return sl



# ───────────────────────── αυτόματος χωρισμός μεγάλων ασκήσεων (το κουμπί «Έλεγχος» πρέπει να χωράει στη διαφάνεια) ─────────────────────────
def _wrap_lines(l, width=50):
    t = re.sub(r"\[\[(.+?)\]\]", lambda m: "x" * 9, l)
    return max(1, -(-len(t) // width))


def expand_slide(s):
    """Άσκηση drag/blanks με πολλές ή μακριές γραμμές → περισσότερες διαφάνειες (τίτλος «(1/2)»). Όρια από δοκιμή σε browser, πλάτος 960 px."""
    ex = s.get("ex") or {}
    t = ex.get("type")
    if t not in ("drag", "blanks") or not isinstance(ex.get("lines"), list):
        return [s]
    lines, chunks, cur, w = ex["lines"], [], [], (-(-len(ex.get("intro", "")) // 80) if t == "blanks" else 0)
    wmax, nmax = (5, 6) if t == "drag" else (7, 4)
    if "body" in s and t == "blanks": nmax = 4
    for l in lines:
        lw = _wrap_lines(l) if t == "drag" else 1 + (1 if len(l) > 70 else 0)
        if cur and (w + lw > wmax or len(cur) >= (3 if t == "drag" else nmax)):
            chunks.append(cur); cur, w = [], 0
        cur.append(l); w += lw
    if cur: chunks.append(cur)
    if len(chunks) == 1: return [s]
    out = []
    for k, ch in enumerate(chunks, 1):
        c = copy.deepcopy(s)
        c["ex"]["lines"] = ch
        if t == "drag": c["ex"]["distractors"] = (ex.get("distractors") or [])[k - 1:k]
        c["title"] = f"{s.get('title', '')} ({k}/{len(chunks)})"
        if k > 1: c.pop("body", None); c.pop("body_h", None)
        out.append(c)
    return out


# ───────────────────────── σύνθεση πακέτου ─────────────────────────
def build_content(src, base):
    b = Builder(base, src.get("name", "h5p"))
    cp = defaults(base.sem("H5P.CoursePresentation"), "H5P.CoursePresentation")
    cp["l10n"] = {**cp.get("l10n", {}), **CP_L10N}
    pres = cp.setdefault("presentation", {})
    pres["slides"] = [b.slide(x) for s in src["slides"] for x in expand_slide(s)]
    pres["keywordListEnabled"] = src.get("keywords", True)
    pres["keywordListAlwaysShow"] = False
    pres["keywordListAutoHide"] = src.get("keywords_autohide", True)
    pres["globalBackgroundSelector"] = {}
    ov = cp.setdefault("override", {})
    ov["activeSurface"] = False; ov["hideSummarySlide"] = False; ov["enablePrintButton"] = False
    ov["summarySlideSolutionButton"] = True; ov["summarySlideRetryButton"] = True
    ov.setdefault("social", {}).update({"showFacebookShare": False, "showTwitterShare": False, "showGoogleShare": False})
    return cp


def build(yaml_path, outdir, base=None, as_json=False, full=False):
    base = base or Base()
    src = yaml.safe_load(pathlib.Path(yaml_path).read_text(encoding="utf-8"))
    if "slides" not in src:
        print(f"· παραλείπεται {pathlib.Path(yaml_path).name}: παλιά μορφή (pick) χωρίς slides· δες references/h5p-kanones.md"); return None
    content = build_content(src, base)
    chk = Checker(base)
    # ο έλεγχος τρέχει στο πλήρες αντικείμενο της CP
    chk.group(base.sem("H5P.CoursePresentation"), content, "CP")
    for w in chk.warns[:40]: print("  ⚠", w)
    if chk.errors:
        for e in chk.errors[:60]: print("  ✗", e)
        raise SystemExit(f"✗ {yaml_path}: {len(chk.errors)} σφάλματα στο περιεχόμενο H5P")
    if as_json:
        print(json.dumps(content, ensure_ascii=False, indent=1)); return None
    h5pjson = {"title": src["title"], "language": src.get("lang", "el"), "mainLibrary": "H5P.CoursePresentation", "embedTypes": ["div"],
               "license": src.get("license", "CC BY-SA"), "defaultLanguage": src.get("lang", "el"), "preloadedDependencies": base.preloaded(),
               "authors": [{"name": src.get("author", "Μανώλης"), "role": "Author"}]}
    outdir = pathlib.Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    m = re.match(r"(h\d+|he\d+)", pathlib.Path(yaml_path).name)
    out = outdir / f"{m.group(1) if m else 'h'}-h5p-{src['name']}.h5p"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("h5p.json", json.dumps(h5pjson, ensure_ascii=False))
        z.writestr("content/content.json", json.dumps(content, ensure_ascii=False))
        if full:                                     # --full: και οι 62 βιβλιοθήκες της βάσης (~4,5 MB ανά πακέτο)
            for n in base.zip.namelist():
                if not n.endswith("/"): z.writestr(n, base.zip.read(n))
    n_ex = sum(1 for s in src["slides"] if "ex" in s)
    print(f"✓ {out}  ({len(src['slides'])} διαφάνειες, {n_ex} ασκήσεις, {out.stat().st_size/1e6:.1f} MB)")
    return out


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*"); ap.add_argument("--all", action="store_true"); ap.add_argument("-o", "--out"); ap.add_argument("--json", action="store_true")
    ap.add_argument("--full", action="store_true", help="με τις βιβλιοθήκες μέσα στο πακέτο (μόνο αν το eClass δεν δέχεται το ελαφρύ)")
    a = ap.parse_args(argv)
    files = a.files or (sorted(map(str, (ROOT / "content").glob("*/h*/h*-h5p.yaml"))) if a.all else [])
    if not files: ap.error("δώσε hNN-h5p.yaml ή --all")
    base = Base()
    for f in files: build(f, a.out or ROOT / "dist" / ("h5p-full" if a.full else "h5p"), base, a.json, a.full)


if __name__ == "__main__":
    main(sys.argv[1:])
