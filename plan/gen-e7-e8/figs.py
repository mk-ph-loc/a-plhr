#!/usr/bin/env python3
"""Σχήματα (δικά μας, SVG → PNG 2.5×) των ωρών 22-31. Χρήση: python3 plan/gen-e7-e8/figs.py [όνομα …]   (χωρίς όρισμα: όλα)
Το SVG→PNG γίνεται με Chromium/Playwright (δεν υπάρχει rsvg-convert). Έξοδος: content/<ενότητα>/hNN/fig/<όνομα>.svg + .png"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
SLUG = {7: "e7-keimenografos", 8: "e8-algorithmiki"}
HUNIT = lambda n: 7 if n <= 25 else 8
F = {}
FONT = "Carlito,Calibri,Arial,sans-serif"
def fig(name, w, h):
    def deco(fn): F[name] = (w, h, fn); return fn
    return deco
def T(x, y, s, size=16, fill="#1f1f1f", anchor="start", weight="normal", extra=""):
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {extra}>{s}</text>'
def R(x, y, w, h, fill="#fff", stroke="#7F7F7F", sw=1.5, rx=0, extra=""): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'
def L(x1, y1, x2, y2, stroke="#7F7F7F", sw=1.5, extra=""): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'
def C(x, y, r, fill="#fff", stroke="#7F7F7F", sw=1.5): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def LBL(px, py, s, tx, ty, anchor="start"):
    """ετικέτα με γραμμή που δείχνει το σημείο (px, py)"""
    return L(px, py, tx, ty, "#C55A11", 1.5) + C(px, py, 4, "#C55A11", "#C55A11", 0) + T(tx + (8 if anchor == "start" else -8), ty + 5, s, 16, "#C55A11", anchor, "bold")
def arrow(x1, y1, x2, y2, stroke="#1F4E79", sw=2):
    return L(x1, y1, x2, y2, stroke, sw) + f'<polygon points="{x2},{y2} {x2 - 9 * (1 if x2 >= x1 else -1) if abs(y2 - y1) < 1 else x2},{y2 - (6 if abs(y2 - y1) < 1 else 0) - (9 if y2 < y1 and abs(x2 - x1) < 1 else 0) } {x2 - 9 * (1 if x2 >= x1 else -1) if abs(y2 - y1) < 1 else x2},{y2 + 6 if abs(y2 - y1) < 1 else y2}" fill="{stroke}"/>'
def varrow(x, y1, y2, stroke="#1F4E79"):
    d = 1 if y2 > y1 else -1
    return L(x, y1, x, y2 - 8 * d, stroke, 2) + f'<polygon points="{x},{y2} {x - 6},{y2 - 10 * d} {x + 6},{y2 - 10 * d}" fill="{stroke}"/>'
def harrow(y, x1, x2, stroke="#1F4E79"):
    d = 1 if x2 > x1 else -1
    return L(x1, y, x2 - 8 * d, y, stroke, 2) + f'<polygon points="{x2},{y} {x2 - 10 * d},{y - 6} {x2 - 10 * d},{y + 6}" fill="{stroke}"/>'

@fig("h22-writer", 800, 420)
def _():
    s = R(20, 20, 560, 380, "#fff", "#555", 2)
    s += R(20, 20, 560, 28, "#DEEAF6", "#555") + T(300, 40, "Χωρίς τίτλο 1 - LibreOffice Writer", 15, "#1F4E79", "middle", "bold")
    s += R(20, 48, 560, 26, "#F2F2F2") + T(30, 66, "Αρχείο  Επεξεργασία  Προβολή  Εισαγωγή  Μορφή  Πίνακας  Εργαλεία  Βοήθεια", 13)
    s += R(20, 74, 560, 34, "#FFF2CC") + "".join(R(28 + i * 34, 80, 26, 22, "#fff", "#8EA9C1") for i in range(7)) + T(280, 96, "Liberation Serif    12    B   I   U", 13, "#1F4E79", "start", "bold")
    s += R(20, 108, 560, 18, "#EDEDED") + "".join(L(60 + i * 40, 111, 60 + i * 40, 123, "#999", 1) for i in range(13))
    s += R(20, 126, 24, 214, "#EDEDED", "#bbb") + R(556, 126, 24, 214, "#E7E7E7", "#bbb") + R(560, 150, 16, 60, "#bbb", "#999", 1, 3)
    s += T(60, 170, "Αγαπητοί φίλοι, σας καλούμε στη γιορτή μας.", 18) + T(60, 202, "Θα περάσουμε υπέροχα!", 18)
    s += L(237, 186, 237, 210, "#000", 2)
    s += R(20, 372, 560, 28, "#F2F2F2") + T(30, 391, "Σελίδα 1 από 1     7 λέξεις     Ελληνικά", 13)
    s += LBL(300, 31, "Γραμμή τίτλου", 640, 31) + LBL(420, 61, "Γραμμή μενού", 640, 80) + LBL(130, 91, "Γραμμές εργαλείων", 640, 128)
    s += LBL(250, 117, "Χάρακας", 640, 176) + LBL(237, 198, "Δρομέας", 640, 224) + LBL(568, 180, "Ράβδοι κύλισης", 640, 272) + LBL(200, 386, "Γραμμή κατάστασης", 640, 330)
    return s

@fig("h23-stoixisi", 800, 300)
def _():
    s = ""
    names = [("Αριστερά", "start"), ("Κέντρο", "mid"), ("Δεξιά", "end"), ("Πλήρης", "just")]
    for i, (nm, mode) in enumerate(names):
        x0 = 20 + i * 195
        s += R(x0, 20, 175, 190, "#fff", "#555", 2) + T(x0 + 87, 244, nm, 18, "#1F4E79", "middle", "bold")
        lens = [150, 120, 140, 90] if mode != "just" else [150, 150, 150, 90]
        for j, ln in enumerate(lens):
            y = 45 + j * 38
            if mode == "start": xs = x0 + 12
            elif mode == "mid": xs = x0 + 12 + (150 - ln) / 2
            elif mode == "end": xs = x0 + 12 + (150 - ln)
            else: xs = x0 + 12
            s += R(xs, y, ln, 14, "#9DC3E6", "#1F4E79", 1, 3)
    s += T(400, 285, "Οι τέσσερις στοιχίσεις παραγράφου", 16, "#555", "middle")
    return s

@fig("h24-wrap", 800, 520)
def _():
    s = ""
    modes = ["Χωρίς αναδίπλωση", "Πριν", "Μετά", "Παράλληλη", "Μέσα από", "Στο φόντο"]
    for i, nm in enumerate(modes):
        x0 = 20 + (i % 3) * 255; y0 = 20 + (i // 3) * 250
        s += R(x0, y0, 235, 200, "#fff", "#555", 2)
        for j in range(8):
            if nm == "Χωρίς αναδίπλωση" and 2 <= j <= 4: continue
            xs, ln = x0 + 10, 215
            if nm == "Παράλληλη" and 2 <= j <= 5: xs, ln = x0 + 10, 85
            if nm == "Πριν" and 3 <= j <= 4: continue
            s += R(xs, y0 + 12 + j * 22, ln, 9, "#D9D9D9", "#bbb", 1, 2)
        if nm == "Παράλληλη":
            for j in range(2, 6): s += R(x0 + 125, y0 + 12 + j * 22, 100, 9, "#D9D9D9", "#bbb", 1, 2)
        if nm == "Πριν":
            for j in (3, 4): s += R(x0 + 10, y0 + 12 + j * 22, 215, 9, "#D9D9D9", "#bbb", 1, 2)
        fill = "#F4B183" if nm != "Στο φόντο" else "#F8CBAD"
        if nm == "Στο φόντο": s = s  # εικόνα πίσω από το κείμενο
        s += C(x0 + 118, y0 + 100, 34, fill, "#C55A11", 2)
        s += T(x0 + 118, y0 + 224, nm, 18, "#1F4E79", "middle", "bold")
    return s

@fig("h24-klown", 300, 300)
def _():
    s = C(150, 160, 100, "#FFE0B2", "#8D6E63", 3)
    s += C(110, 130, 14, "#fff", "#333", 2) + C(190, 130, 14, "#fff", "#333", 2) + C(110, 132, 6, "#333", "#333", 0) + C(190, 132, 6, "#333", "#333", 0)
    s += C(150, 170, 18, "#E53935", "#B71C1C", 2)
    s += '<path d="M95 200 Q150 255 205 200" fill="none" stroke="#B71C1C" stroke-width="6"/>'
    s += '<polygon points="90,80 150,5 210,80" fill="#7E57C2" stroke="#4527A0" stroke-width="3"/>' + C(150, 8, 10, "#FFEB3B", "#F9A825", 2)
    return s

@fig("h24-konfeti", 800, 180)
def _():
    import random
    r = random.Random(7); cols = ["#E53935", "#1E88E5", "#43A047", "#FDD835", "#8E24AA", "#FB8C00"]
    s = ""
    for i in range(70):
        x, y = r.randint(10, 790), r.randint(10, 170)
        s += f'<rect x="{x}" y="{y}" width="14" height="7" fill="{cols[i % 6]}" transform="rotate({r.randint(0, 180)} {x} {y})"/>'
    return s

@fig("h25-pinakas", 800, 330)
def _():
    s = ""
    cw, ch, x0, y0 = 150, 50, 130, 60
    hdr = ["Ημέρα", "Δραστηριότητα", "Ώρα"]
    rows = [["Δευτέρα", "Αθλητισμός", "17:00"], ["Τετάρτη", "Μουσική", "18:00"], ["Παρασκευή", "Ζωγραφική", "16:30"]]
    for c in range(3):
        s += R(x0 + c * cw, y0, cw, ch, "#DEEAF6", "#1F4E79", 2) + T(x0 + c * cw + cw / 2, y0 + 31, hdr[c], 17, "#1F4E79", "middle", "bold")
    for r_ in range(3):
        for c in range(3):
            s += R(x0 + c * cw, y0 + ch * (r_ + 1), cw, ch, "#fff", "#555", 2) + T(x0 + c * cw + cw / 2, y0 + ch * (r_ + 1) + 31, rows[r_][c], 17, "#1F1F1F", "middle")
    s += LBL(x0 + 75, y0 + 5, "Στήλη (κάθετη)", 620, 45) + LBL(x0 + cw * 3 - 4, y0 + ch * 2 + 25, "Γραμμή (οριζόντια)", 620, 150) + LBL(x0 + cw + 75, y0 + ch * 3 + 25, "Κελί", 620, 250)
    return s

@fig("h26-vasilisses", 400, 400)
def _():
    s = ""
    sol = {0: 1, 1: 3, 2: 0, 3: 2}
    for r_ in range(4):
        for c in range(4):
            s += R(30 + c * 85, 30 + r_ * 85, 85, 85, "#F2F2F2" if (r_ + c) % 2 else "#BDD7EE", "#555", 1.5)
    for r_, c in sol.items():
        s += C(30 + c * 85 + 42, 30 + r_ * 85 + 42, 26, "#F4B183", "#C55A11", 3) + T(30 + c * 85 + 42, 30 + r_ * 85 + 51, "♛", 28, "#7F3F00", "middle", "bold")
    return s

@fig("h29-caesar", 840, 200)
def _():
    AL = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ"
    s = T(10, 40, "Κανονικό", 15, "#1F4E79", "start", "bold") + T(10, 130, "Κρυπτογραφικό", 15, "#C55A11", "start", "bold")
    for i, ch in enumerate(AL):
        x = 130 + i * 29
        s += R(x, 55, 27, 32, "#DEEAF6", "#1F4E79", 1.2) + T(x + 13.5, 78, ch, 18, "#1F4E79", "middle", "bold")
        s += R(x, 105, 27, 32, "#FBE5D6", "#C55A11", 1.2) + T(x + 13.5, 128, AL[(i + 3) % 24], 18, "#C55A11", "middle", "bold")
        s += L(x + 13.5, 87, x + 13.5, 105, "#999", 1)
    s += T(420, 175, "Κλειδί 3: το Α γίνεται Δ, το Β γίνεται Ε, …, το Ω γίνεται Γ", 16, "#555", "middle")
    return s

def _dia(x, y, w, h, txt, fill="#fff", stroke="#7F7F7F"):
    return f'<polygon points="{x},{y - h / 2} {x + w / 2},{y} {x},{y + h / 2} {x - w / 2},{y}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>' + T(x, y + 5, txt, 16, "#1F1F1F", "middle", "bold")

@fig("h30-roi", 420, 560)
def _():
    s = R(120, 15, 140, 36, "#E2EFDA", "#548235", 2, 18) + T(190, 39, "Αρχή", 16, "#375623", "middle", "bold")
    s += varrow(190, 51, 75) + R(100, 75, 180, 38, "#DEEAF6", "#1F4E79", 2) + T(190, 99, "Διάβασε x, y", 16, "#1F1F1F", "middle")
    s += varrow(190, 113, 137) + R(100, 137, 180, 38, "#DEEAF6", "#1F4E79", 2) + T(190, 161, "z ← y", 16, "#1F1F1F", "middle")
    s += varrow(190, 175, 205) + _dia(190, 235, 150, 60, "z ≠ 0 ;", "#FFF2CC", "#BF9000")
    s += harrow(235, 265, 330) + T(300, 225, "ΟΧΙ", 14, "#C00000", "start", "bold") + R(330, 210, 85, 50, "#FBE5D6", "#C55A11", 2) + T(372, 240, "Γράψε x", 15, "#1F1F1F", "middle")
    s += varrow(190, 265, 300) + T(200, 288, "ΝΑΙ", 14, "#375623", "start", "bold")
    for i, t in enumerate(["z ← x mod y", "x ← y", "y ← z"]):
        y0 = 300 + i * 55
        s += R(100, y0, 180, 38, "#DEEAF6", "#1F4E79", 2) + T(190, y0 + 24, t, 16, "#1F1F1F", "middle")
        if i < 2: s += varrow(190, y0 + 38, y0 + 55)
    s += L(100, 429, 40, 429, "#1F4E79", 2) + L(40, 429, 40, 235, "#1F4E79", 2) + harrow(235, 40, 115, "#1F4E79")
    s += R(120, 505, 140, 36, "#E2EFDA", "#548235", 2, 18) + T(190, 529, "Τέλος", 16, "#375623", "middle", "bold")
    s += L(372, 260, 372, 523, "#1F4E79", 2) + harrow(523, 372, 262, "#1F4E79")
    return s

@fig("h31-metafrasi", 860, 330)
def _():
    s = T(20, 30, "Μεταγλωττιστής: μεταφράζει ΟΛΟ το πρόγραμμα, μετά εκτελείται", 17, "#1F4E79", "start", "bold")
    box = lambda x, y, w, t, f, st: R(x, y, w, 56, f, st, 2, 8) + T(x + w / 2, y + 34, t, 16, "#1F1F1F", "middle", "bold")
    s += box(20, 45, 200, "Πηγαίος κώδικας", "#DEEAF6", "#1F4E79") + harrow(73, 220, 300) + box(300, 45, 200, "Μεταγλωττιστής", "#FFF2CC", "#BF9000") + harrow(73, 500, 580) + box(580, 45, 250, "Γλώσσα μηχανής → εκτέλεση", "#E2EFDA", "#548235")
    s += T(20, 175, "Διερμηνέας: μεταφράζει και εκτελεί ΕΝΤΟΛΗ-ΕΝΤΟΛΗ", 17, "#C55A11", "start", "bold")
    s += box(20, 190, 200, "Εντολή 1, 2, 3 …", "#DEEAF6", "#1F4E79") + harrow(218, 220, 300) + box(300, 190, 200, "Διερμηνέας", "#FFF2CC", "#BF9000") + harrow(218, 500, 580) + box(580, 190, 250, "εκτέλεση μιας εντολής", "#FBE5D6", "#C55A11")
    s += T(20, 300, "Αν βρεθεί λάθος στην εντολή 3, οι εντολές 1 και 2 μπορεί να έχουν ήδη εκτελεστεί.", 15, "#555", "start")
    return s

def render(names):
    import subprocess, os
    out = []
    for n in names:
        w, h, fn = F[n]
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="#fff"/>{fn()}</svg>'
        hr = int(n[1:3]); d = ROOT / "content" / SLUG[HUNIT(hr)] / f"h{hr:02d}" / "fig"; d.mkdir(parents=True, exist_ok=True)
        (d / f"{n}.svg").write_text(svg, encoding="utf-8"); out.append(str(d / f"{n}.svg"))
    env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
    subprocess.run(["node", str(pathlib.Path(__file__).with_name("svg2png.js")), *out], check=True, env=env)

if __name__ == "__main__":
    render(sys.argv[1:] or sorted(F))
