"""Εργαλείο συγγραφής (Ενότητα 9): ένα δέντρο εντολών Scratch → (α) εικόνα SVG/PNG, (β) JSON για το διαδραστικό, (γ) αρχείο .sb3.
Χρήση από τα gen_*.py. Οι εικόνες είναι ΔΙΚΕΣ ΜΑΣ (όχι του βιβλίου)· τα ονόματα εντολών ακολουθούν το ελληνικό Scratch 3."""
import hashlib, json, math, pathlib, zipfile
from PIL import ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
try: _F = ImageFont.truetype(FONT, 14)
except Exception: _F = ImageFont.load_default()
COL = {"motion": ("#4C97FF", "#3373CC"), "looks": ("#9966FF", "#774DCB"), "sound": ("#CF63CF", "#BD42BD"),
       "events": ("#FFBF00", "#CC9900"), "control": ("#FFAB19", "#CF8B17"), "sensing": ("#5CB1D6", "#2E8EB8"),
       "operators": ("#59C059", "#389438"), "data": ("#FF8C1A", "#DB6E00"), "pen": ("#0FBD8C", "#0B8E69")}

# op: (κατηγορία, είδος, πρότυπο κειμένου, sb3 opcode)   είδος: hat | stack | c | cap | rep | bool
T = {
 "move":      ("motion", "stack", "κινήσου {0} βήματα", "motion_movesteps"),
 "right":     ("motion", "stack", "στρίψε ↻ {0} μοίρες", "motion_turnright"),
 "left":      ("motion", "stack", "στρίψε ↺ {0} μοίρες", "motion_turnleft"),
 "goto":      ("motion", "stack", "πήγαινε στη θέση x: {0} y: {1}", "motion_gotoxy"),
 "gorandom":  ("motion", "stack", "πήγαινε σε τυχαία θέση", "motion_goto"),
 "point":     ("motion", "stack", "κατευθύνσου προς {0}", "motion_pointindirection"),
 "changex":   ("motion", "stack", "άλλαξε το x κατά {0}", "motion_changexby"),
 "changey":   ("motion", "stack", "άλλαξε το y κατά {0}", "motion_changeyby"),
 "setx":      ("motion", "stack", "όρισε το x σε {0}", "motion_setx"),
 "sety":      ("motion", "stack", "όρισε το y σε {0}", "motion_sety"),
 "bounce":    ("motion", "stack", "αναπήδησε αν βρεθείς στην άκρη", "motion_ifonedgebounce"),
 "say":       ("looks", "stack", "πες {0}", "looks_say"),
 "sayfor":    ("looks", "stack", "πες {0} για {1} δευτερόλεπτα", "looks_sayforsecs"),
 "show":      ("looks", "stack", "δείξου", "looks_show"),
 "hide":      ("looks", "stack", "κρύψου", "looks_hide"),
 "flag":      ("events", "hat", "όταν γίνει κλικ στην {0}", "event_whenflagclicked"),
 "key":       ("events", "hat", "όταν πατηθεί το πλήκτρο {0}", "event_whenkeypressed"),
 "clicked":   ("events", "hat", "όταν γίνει κλικ σε αυτό το αντικείμενο", "event_whenthisspriteclicked"),
 "recv":      ("events", "hat", "όταν λάβω {0}", "event_whenbroadcastreceived"),
 "send":      ("events", "stack", "μετάδωσε {0}", "event_broadcast"),
 "wait":      ("control", "stack", "περίμενε {0} δευτερόλεπτα", "control_wait"),
 "repeat":    ("control", "c", "επανάλαβε {0}", "control_repeat"),
 "forever":   ("control", "c", "για πάντα", "control_forever"),
 "until":     ("control", "c", "επανάλαβε ώσπου {0}", "control_repeat_until"),
 "if":        ("control", "c", "εάν {0} τότε", "control_if"),
 "ask":       ("sensing", "stack", "ρώτησε {0} και περίμενε", "sensing_askandwait"),
 "answer":    ("sensing", "rep", "απάντηση", "sensing_answer"),
 "touchedge": ("sensing", "bool", "αγγίζει όριο;", "sensing_touchingobject"),
 "keydown":   ("sensing", "bool", "πατήθηκε το πλήκτρο {0};", "sensing_keypressed"),
 "join":      ("operators", "rep", "ένωσε {0} {1}", "operator_join"),
 "add":       ("operators", "rep", "{0} + {1}", "operator_add"),
 "sub":       ("operators", "rep", "{0} - {1}", "operator_subtract"),
 "mul":       ("operators", "rep", "{0} * {1}", "operator_multiply"),
 "div":       ("operators", "rep", "{0} / {1}", "operator_divide"),
 "mod":       ("operators", "rep", "{0} mod {1}", "operator_mod"),
 "random":    ("operators", "rep", "επίλεξε τυχαία από {0} έως {1}", "operator_random"),
 "gt":        ("operators", "bool", "{0} > {1}", "operator_gt"),
 "lt":        ("operators", "bool", "{0} < {1}", "operator_lt"),
 "eq":        ("operators", "bool", "{0} = {1}", "operator_equals"),
 "set":       ("data", "stack", "όρισε {0} σε {1}", "data_setvariableto"),
 "change":    ("data", "stack", "άλλαξε {0} κατά {1}", "data_changevariableby"),
 "var":       ("data", "rep", "{0}", "data_variable"),
 "clear":     ("pen", "stack", "καθάρισε", "pen_clear"),
 "pendown":   ("pen", "stack", "κατέβασε την πένα", "pen_penDown"),
 "penup":     ("pen", "stack", "ανέβασε την πένα", "pen_penUp"),
 "pencolor":  ("pen", "stack", "όρισε το χρώμα της πένας σε {0}", "pen_setPenColorToColor"),
}

class N:
    def __init__(s, op, *args, body=None):
        if op not in T: raise KeyError(op)
        s.op, s.args, s.body = op, list(args), list(body or [])
    def j(s):   # JSON για το διαδραστικό
        f = lambda a: a.j() if isinstance(a, N) else a
        d = {"op": s.op, "a": [f(a) for a in s.args]}
        if T[s.op][1] == "c": d["body"] = [b.j() for b in s.body]
        return d
def blk(op, *a, body=None): return N(op, *a, body=body)
# συντομογραφίες
def move(n): return N("move", n)
def right(n): return N("right", n)
def left(n): return N("left", n)
def goto(x, y): return N("goto", x, y)
def say(t, secs=None): return N("say", t) if secs is None else N("sayfor", t, secs)
def wait(n): return N("wait", n)
def repeat(n, *body): return N("repeat", n, body=body)
KEYS = {"δεξί βέλος": "right arrow", "αριστερό βέλος": "left arrow", "πάνω βέλος": "up arrow", "κάτω βέλος": "down arrow", "κενό": "space"}
def forever(*body): return N("forever", body=body)
def until(c, *body): return N("until", c, body=body)
def when(c, *body): return N("if", c, body=body)
def setv(v, x): return N("set", v, x)
def chg(v, x): return N("change", v, x)
def var(n): return N("var", n)
def flag(): return N("flag", "🏴")
def pen_on(): return N("pendown")

# ───────────────────────── εικόνα SVG ─────────────────────────
def vis(t):
    t = str(t)
    if t.endswith(" "): t = t.rstrip(" ") + "␣" * (len(t) - len(t.rstrip(" ")))
    if t.startswith(" "): t = "␣" * (len(t) - len(t.lstrip(" "))) + t.lstrip(" ")
    return t
def tw(t): return _F.getlength(vis(t)) * 0.97 + 1
H, PAD, GAP = 34, 10, 6

class Seg:
    pass

def measure(x):
    """→ (πλάτος, ύψος) ενός ορίσματος (αριθμός, κείμενο ή reporter)."""
    if isinstance(x, N): return rep_size(x)
    if x == "🏴": return (18, 24)
    return (max(24, tw(x) + 14), 24)

def rep_size(n):
    cat, kind, tpl, _ = T[n.op]
    ps = split_tpl(tpl, n.args)
    return (24 + sum(part_w(p) for p in ps) + GAP * max(0, len(ps) - 1), 26)

def split_tpl(tpl, args):
    """Λίστα από κείμενα (str) και ορίσματα (marked as tuples)."""
    out, i = [], 0
    while i < len(tpl):
        if tpl[i] == "{":
            j = tpl.index("}", i); out.append(("arg", args[int(tpl[i+1:j])] if int(tpl[i+1:j]) < len(args) else "")); i = j + 1
        else:
            j = i
            while j < len(tpl) and tpl[j] != "{": j += 1
            seg = tpl[i:j].strip()
            if seg: out.append(seg)
            i = j
    return out

def part_w(p):
    return measure(p[1])[0] if isinstance(p, tuple) else tw(p)

def row_w(n):
    cat, kind, tpl, _ = T[n.op]
    ps = split_tpl(tpl, n.args)
    return 2 * PAD + sum(part_w(p) for p in ps) + GAP * max(0, len(ps) - 1)

def esc(t): return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def draw_rep(n, x, y, out):
    """Reporter/Boolean μέσα σε μια γραμμή: επιστρέφει πλάτος."""
    cat, kind, tpl, _ = T[n.op]; fill, line = COL[cat]
    w = rep_size(n)[0]; h = 26
    if kind == "bool":
        out.append(f'<polygon points="{x+h/2},{y} {x+w-h/2},{y} {x+w},{y+h/2} {x+w-h/2},{y+h} {x+h/2},{y+h} {x},{y+h/2}" fill="{fill}" stroke="{line}" stroke-width="1.5"/>')
    else:
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="13" fill="{fill}" stroke="{line}" stroke-width="1.5"/>')
    cx = x + 12
    for p in split_tpl(tpl, n.args):
        cx += draw_part(p, cx, y, out, h, "#fff") + GAP
    return w

def draw_part(p, x, y, out, h, textcol):
    if isinstance(p, tuple):
        a = p[1]
        if isinstance(a, N): return draw_rep(a, x, y + (h - 26) / 2, out)
        if a == "🏴":
            out.append(f'<g transform="translate({x},{y+h/2-11})"><rect x="2" y="1" width="2.4" height="22" fill="#fff"/><path d="M4.4,2 Q10,-2 14,3 T18,3 V13 Q14,16 10,12 T4.4,13 Z" fill="#4CBF56" stroke="#2f8a3a"/></g>')
            return 18
        w = max(24, tw(a) + 14)
        out.append(f'<rect x="{x}" y="{y+(h-24)/2}" width="{w}" height="24" rx="12" fill="#fff" stroke="#00000033"/>')
        out.append(f'<text x="{x+w/2}" y="{y+h/2+5}" text-anchor="middle" fill="#575E75" font-size="14" font-weight="bold">{esc(vis(a))}</text>')
        return w
    w = tw(p)
    out.append(f'<text x="{x}" y="{y+h/2+5}" fill="{textcol}" font-size="14" font-weight="bold">{esc(p)}</text>')
    return w

def draw_stack(nodes, x, y, out):
    """Σχεδιάζει μια στοίβα εντολών· επιστρέφει (πλάτος, ύψος)."""
    maxw, cy = 0, y
    for n in nodes:
        cat, kind, tpl, _ = T[n.op]; fill, line = COL[cat]
        if kind == "c":
            bw, bh = stack_size(n.body)
            w = max(row_w(n), 16 + (bw or 60) + 8, 120)
            ih = bh if n.body else 24
            top = f'<path d="M{x},{cy+H} V{cy+4} Q{x},{cy} {x+4},{cy} H{x+w-4} Q{x+w},{cy} {x+w},{cy+4} V{cy+H} Z" fill="{fill}" stroke="{line}"/>'
            out.append(top)
            cx = x + PAD
            for p in split_tpl(tpl, n.args): cx += draw_part(p, cx, cy, out, H, "#fff") + GAP
            out.append(f'<rect x="{x}" y="{cy+H}" width="16" height="{ih}" fill="{fill}" stroke="{line}"/>')
            if n.body: draw_stack(n.body, x + 16, cy + H, out)
            by = cy + H + ih
            out.append(f'<path d="M{x},{by} H{x+w} V{by+22-4} Q{x+w},{by+22} {x+w-4},{by+22} H{x+4} Q{x},{by+22} {x},{by+18} Z" fill="{fill}" stroke="{line}"/>')
            cy = by + 22; maxw = max(maxw, w)
        else:
            w = row_w(n)
            if kind == "hat":
                out.append(f'<path d="M{x},{cy+H} V{cy+4} Q{x+w*0.15},{cy-22} {x+w*0.5},{cy-8} Q{x+w*0.75},{cy+2} {x+w},{cy+2} V{cy+H} Z" fill="{fill}" stroke="{line}"/>')
            else:
                out.append(f'<rect x="{x}" y="{cy}" width="{w}" height="{H}" rx="4" fill="{fill}" stroke="{line}"/>')
            cx = x + PAD
            for p in split_tpl(tpl, n.args): cx += draw_part(p, cx, cy, out, H, "#fff") + GAP
            cy += H; maxw = max(maxw, w)
    return maxw, cy - y

def stack_size(nodes):
    out = []; w, h = draw_stack(nodes, 0, 0, out); return w, h

def svg_script(scripts, out_path, gap=24, cols=1, note=None):
    """scripts: λίστα στοιβών (κάθε στοίβα = λίστα N) → ένα SVG, σε στήλες."""
    items = []
    for s in scripts:
        ttl = None
        if isinstance(s, tuple): ttl, s = s
        w, h = stack_size(s); items.append((s, w, h, ttl))
    cw = max(w for _, w, _, _ in items) + 30
    colh = [0] * cols; place = []
    for i, (s, w, h, ttl) in enumerate(items):
        c = i % cols if cols > 1 else 0
        y = colh[c] + (30 if s[0] and T[s[0].op][1] == "hat" else 10) + (26 if ttl else 0)
        place.append((s, c * cw + 10, y, ttl)); colh[c] = y + h + gap
    W = cols * cw + 10; Hh = max(colh) + 6
    out = []
    for s, x, y, ttl in place:
        if ttl: out.append(f'<text x="{x}" y="{y-34 if T[s[0].op][1] == "hat" else y-8}" font-size="15" font-weight="bold" fill="#1F4E79">{esc(ttl)}</text>')
        draw_stack(s, x, y, out)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{Hh:.0f}" viewBox="0 0 {W:.0f} {Hh:.0f}" font-family="DejaVu Sans, Arial, sans-serif">'
           f'<rect width="100%" height="100%" fill="#ffffff"/>' + "".join(out) + "</svg>")
    pathlib.Path(out_path).write_text(svg, encoding="utf-8")
    return out_path

# ───────────────────────── σκηνή και σχέδιο πένας ─────────────────────────
def turtle_path(nodes, x=0, y=0, d=90, env=None, pen=True, out=None, cap=2000):
    """Προσομοίωση (μόνο κίνηση/πένα/επανάληψη/μεταβλητές) → λίστα ευθειών ((x1,y1),(x2,y2)) και τελική κατάσταση."""
    env = {} if env is None else env; segs = [] if out is None else out
    st = {"x": x, "y": y, "d": d, "pen": pen}
    def val(a):
        if isinstance(a, N):
            if a.op == "var": return env[a.args[0]]
            v = [val(z) for z in a.args]
            return {"add": lambda: v[0]+v[1], "sub": lambda: v[0]-v[1], "mul": lambda: v[0]*v[1], "div": lambda: v[0]/v[1]}[a.op]()
        return a
    def run(ns):
        for n in ns:
            o = n.op; a = [val(z) for z in n.args]
            if o == "move":
                nx = st["x"] + a[0]*math.sin(math.radians(st["d"])); ny = st["y"] + a[0]*math.cos(math.radians(st["d"]))
                if st["pen"]: segs.append(((st["x"], st["y"]), (nx, ny)))
                st["x"], st["y"] = nx, ny
            elif o == "right": st["d"] = (st["d"] + a[0]) % 360
            elif o == "left": st["d"] = (st["d"] - a[0]) % 360
            elif o == "goto": st["x"], st["y"] = a[0], a[1]
            elif o == "point": st["d"] = a[0] % 360
            elif o == "pendown": st["pen"] = True
            elif o == "penup": st["pen"] = False
            elif o == "set": env[n.args[0]] = a[1]
            elif o == "change": env[n.args[0]] = env.get(n.args[0], 0) + a[1]
            elif o == "repeat":
                for _ in range(int(a[0])): run(n.body)
            elif o in ("clear", "flag", "wait", "say", "sayfor", "pencolor", "show", "hide"): pass
            else: raise ValueError(o)
    run(nodes)
    return segs, st

def svg_stage(path, segs=(), points=(), sprite=None, grid=True, labels=True, W=480, Hh=360, scale=0.72, trail_color="#d9534f", extra=""):
    """Σκηνή 480×360 με άξονες. points: [(x,y,όνομα,χρώμα)], segs: ευθείες πένας, sprite: (x,y,dir)."""
    s = scale; w, h = W*s, Hh*s; ox, oy = 40 + w/2, 18 + h/2
    X = lambda x: ox + x*s; Y = lambda y: oy - y*s
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w+68:.0f}" height="{h+44:.0f}" font-family="DejaVu Sans, Arial, sans-serif">',
         '<rect width="100%" height="100%" fill="#fff"/>',
         f'<rect x="{X(-W/2)}" y="{Y(Hh/2)}" width="{w}" height="{h}" fill="#f4f8ff" stroke="#3373CC" stroke-width="2"/>']
    if grid:
        for gx in range(-200, 201, 100):
            o.append(f'<line x1="{X(gx)}" y1="{Y(-Hh/2)}" x2="{X(gx)}" y2="{Y(Hh/2)}" stroke="#c9d6ee" stroke-dasharray="3 3"/>')
            if labels: o.append(f'<text x="{X(gx)}" y="{Y(-Hh/2)+14}" font-size="11" text-anchor="middle" fill="#555">{gx}</text>')
        for gy in range(-100, 101, 100):
            o.append(f'<line x1="{X(-W/2)}" y1="{Y(gy)}" x2="{X(W/2)}" y2="{Y(gy)}" stroke="#c9d6ee" stroke-dasharray="3 3"/>')
            if labels: o.append(f'<text x="{X(-W/2)-4}" y="{Y(gy)+4}" font-size="11" text-anchor="end" fill="#555">{gy}</text>')
        o.append(f'<line x1="{X(0)}" y1="{Y(-Hh/2)}" x2="{X(0)}" y2="{Y(Hh/2)}" stroke="#3373CC" stroke-width="1.5"/>')
        o.append(f'<line x1="{X(-W/2)}" y1="{Y(0)}" x2="{X(W/2)}" y2="{Y(0)}" stroke="#3373CC" stroke-width="1.5"/>')
        o.append(f'<text x="{X(W/2)-4}" y="{Y(0)-5}" font-size="12" text-anchor="end" fill="#3373CC">x</text><text x="{X(0)+5}" y="{Y(Hh/2)+13}" font-size="12" fill="#3373CC">y</text>')
    for (a, b) in segs:
        o.append(f'<line x1="{X(a[0]):.1f}" y1="{Y(a[1]):.1f}" x2="{X(b[0]):.1f}" y2="{Y(b[1]):.1f}" stroke="{trail_color}" stroke-width="2.5" stroke-linecap="round"/>')
    for (x, y, name, col) in points:
        o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="9" fill="{col}" stroke="#222" stroke-width="1.5"/><text x="{X(x):.1f}" y="{Y(y)+4:.1f}" font-size="11" font-weight="bold" text-anchor="middle" fill="#fff">{esc(name)}</text>')
    if sprite:
        x, y, d = sprite
        o.append(f'<g transform="translate({X(x):.1f},{Y(y):.1f}) rotate({d-90})"><polygon points="-9,-8 11,0 -9,8" fill="#2E75B6" stroke="#fff" stroke-width="1.5"/></g>')
    o.append(extra); o.append("</svg>")
    pathlib.Path(path).write_text("\n".join(o), encoding="utf-8")
    return path

# ───────────────────────── .sb3 ─────────────────────────
CAT_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64"><polygon points="12,26 12,6 26,16" fill="#F29F3A"/><polygon points="52,26 52,6 38,16" fill="#F29F3A"/>'
           '<ellipse cx="32" cy="36" rx="22" ry="20" fill="#F29F3A"/><circle cx="24" cy="32" r="3.5" fill="#222"/><circle cx="40" cy="32" r="3.5" fill="#222"/>'
           '<polygon points="29,39 35,39 32,43" fill="#E0577A"/><path d="M26,46 Q32,51 38,46" stroke="#222" fill="none" stroke-width="2"/></svg>')
BALL_SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 40 40"><circle cx="20" cy="20" r="18" fill="#fff" stroke="#222" stroke-width="2"/><polygon points="20,10 28,16 25,26 15,26 12,16" fill="#222"/></svg>'
HEDGE_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" width="60" height="44" viewBox="0 0 60 44"><ellipse cx="28" cy="24" rx="24" ry="17" fill="#8B5A2B"/><ellipse cx="50" cy="28" rx="9" ry="8" fill="#E8C9A0"/>'
             '<circle cx="53" cy="26" r="2" fill="#222"/><circle cx="58" cy="30" r="2.2" fill="#222"/></svg>')
BG_SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360" viewBox="0 0 480 360"><rect width="480" height="360" fill="#ffffff"/></svg>'
BG2_SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360" viewBox="0 0 480 360"><rect width="480" height="230" fill="#BDE3FF"/><rect y="230" width="480" height="130" fill="#7BC96F"/><circle cx="400" cy="60" r="32" fill="#FFD93B"/></svg>'
ASSETS = {"cat": (CAT_SVG, 32, 32), "ball": (BALL_SVG, 20, 20), "hedge": (HEDGE_SVG, 30, 22)}

class SB3:
    def __init__(s): s.blocks, s.n, s.vars, s.bcast, s.sprites, s.assets = {}, 0, {}, {}, [], {}
    def asset(s, svg):
        data = svg.encode("utf-8"); md5 = hashlib.md5(data).hexdigest(); s.assets[md5 + ".svg"] = data; return md5
    def new(s):
        s.n += 1; return f"b{s.n}"
    def varid(s, name): return s.vars.setdefault(name, "v_" + hashlib.md5(name.encode()).hexdigest()[:10])
    def bid(s, name): return s.bcast.setdefault(name, "m_" + hashlib.md5(name.encode()).hexdigest()[:10])
    def inp(s, a, parent, blocks, kind=4):
        if isinstance(a, N):
            i = s.emit(a, parent, blocks, None); return [3, i, [10 if kind == 10 else 4, ""]]
        if isinstance(a, (int, float)): return [1, [4, str(a)]]
        return [1, [10, str(a)]]
    def emit(s, n, parent, blocks, prev):
        """Δημιουργεί το block (και τα παιδιά του)· επιστρέφει id."""
        i = s.new(); op = T[n.op][3]; b = {"opcode": op, "next": None, "parent": parent, "inputs": {}, "fields": {}, "shadow": False, "topLevel": False}
        blocks[i] = b; o = n.op; a = n.args
        def menu(opc, field, val, inname):
            m = s.new(); blocks[m] = {"opcode": opc, "next": None, "parent": i, "inputs": {}, "fields": {field: [val, None]}, "shadow": True, "topLevel": False}
            b["inputs"][inname] = [1, m]
        names = {"move": ["STEPS"], "right": ["DEGREES"], "left": ["DEGREES"], "goto": ["X", "Y"], "point": ["DIRECTION"], "changex": ["DX"], "changey": ["DY"],
                 "setx": ["X"], "sety": ["Y"], "say": ["MESSAGE"], "sayfor": ["MESSAGE", "SECS"], "wait": ["DURATION"], "repeat": ["TIMES"],
                 "ask": ["QUESTION"], "join": ["STRING1", "STRING2"], "add": ["NUM1", "NUM2"], "sub": ["NUM1", "NUM2"], "mul": ["NUM1", "NUM2"],
                 "div": ["NUM1", "NUM2"], "mod": ["NUM1", "NUM2"], "random": ["FROM", "TO"], "gt": ["OPERAND1", "OPERAND2"], "lt": ["OPERAND1", "OPERAND2"],
                 "eq": ["OPERAND1", "OPERAND2"], "pencolor": ["COLOR"]}
        if o in names:
            for nm, v in zip(names[o], a):
                b["inputs"][nm] = s.inp(v, i, blocks, 10 if o in ("say", "sayfor", "ask", "join") else 4)
        if o == "gorandom": menu("motion_goto_menu", "TO", "_random_", "TO")
        if o == "touchedge": menu("sensing_touchingobjectmenu", "TOUCHINGOBJECTMENU", "_edge_", "TOUCHINGOBJECTMENU")
        if o == "keydown": menu("sensing_keyoptions", "KEY_OPTION", KEYS.get(a[0], a[0]), "KEY_OPTION")
        if o == "key": b["fields"]["KEY_OPTION"] = [KEYS.get(a[0], a[0]), None]
        if o == "recv": b["fields"]["BROADCAST_OPTION"] = [a[0], s.bid(a[0])]
        if o == "send":
            m = s.new(); blocks[m] = {"opcode": "event_broadcast_menu", "next": None, "parent": i, "inputs": {}, "fields": {"BROADCAST_OPTION": [a[0], s.bid(a[0])]}, "shadow": True, "topLevel": False}
            b["inputs"]["BROADCAST_INPUT"] = [1, m]
        if o in ("set", "change"):
            b["fields"]["VARIABLE"] = [a[0], s.varid(a[0])]; b["inputs"]["VALUE"] = s.inp(a[1], i, blocks)
        if o == "var": b["fields"]["VARIABLE"] = [a[0], s.varid(a[0])]
        if o in ("if", "until"): b["inputs"]["CONDITION"] = [2, s.emit(a[0], i, blocks, None)]
        if o in ("repeat", "forever", "until", "if") and n.body:
            first = s.chain(n.body, i, blocks); b["inputs"]["SUBSTACK"] = [2, first]
        return i
    def chain(s, nodes, parent, blocks):
        ids, prev, first = [], None, None
        for n in nodes:
            i = s.emit(n, prev or parent, blocks, prev)
            if prev: blocks[prev]["next"] = i; blocks[i]["parent"] = prev
            else: first = i
            prev = i
        return first
    def sprite(s, name, scripts, x=0, y=0, direction=90, asset="cat", visible=True, size=100):
        blocks = {}; yy = 20
        for sc in scripts:
            first = s.chain(sc, None, blocks); blocks[first].update({"topLevel": True, "x": 20, "y": yy, "parent": None}); yy += 60 + 50 * len(sc)
        svg, rx, ry = ASSETS[asset]
        s.sprites.append({"name": name, "blocks": blocks, "x": x, "y": y, "direction": direction, "visible": visible, "size": size, "svg": svg, "rx": rx, "ry": ry, "asset": asset})
    def write(s, path, ask_vars=(), monitors=()):
        targets = [{"isStage": True, "name": "Stage", "variables": {s.varid(v): [v, 0] for v in s.vars}, "lists": {}, "broadcasts": {s.bcast[b]: b for b in s.bcast},
                    "blocks": {}, "comments": {}, "currentCostume": 0, "costumes": [{"assetId": s.asset(BG_SVG), "name": "backdrop1", "md5ext": s.asset(BG_SVG) + ".svg", "dataFormat": "svg", "rotationCenterX": 240, "rotationCenterY": 180}],
                    "sounds": [], "volume": 100, "layerOrder": 0, "tempo": 60, "videoTransparency": 50, "videoState": "on", "textToSpeechLanguage": None}]
        for k, sp in enumerate(s.sprites, 1):
            md5 = s.asset(sp["svg"])
            targets.append({"isStage": False, "name": sp["name"], "variables": {}, "lists": {}, "broadcasts": {}, "blocks": sp["blocks"], "comments": {}, "currentCostume": 0,
                            "costumes": [{"assetId": md5, "name": "ενδυμασία1", "md5ext": md5 + ".svg", "dataFormat": "svg", "rotationCenterX": sp["rx"], "rotationCenterY": sp["ry"]}],
                            "sounds": [], "volume": 100, "layerOrder": k, "visible": sp["visible"], "x": sp["x"], "y": sp["y"], "size": sp["size"], "direction": sp["direction"],
                            "draggable": False, "rotationStyle": "all around"})
        proj = {"targets": targets, "monitors": [], "extensionData": {}, "extensions": ["pen"] if s.uses_pen() else [], "meta": {"semver": "3.0.0", "vm": "0.2.0", "agent": "a-plhr"}}
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("project.json", json.dumps(proj, ensure_ascii=False))
            for n, d in s.assets.items(): z.writestr(n, d)
        return path
    def uses_pen(s): return any(b["opcode"].startswith("pen_") for sp in s.sprites for b in sp["blocks"].values())
