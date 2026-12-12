/* eng-pyshell.js · μηχανή «pyshell»: μίνι «κέλυφος» τύπου Thonny για ΕΚΦΡΑΣΕΙΣ (Ώρα 5, Βιβλίο σελ. 16–18). Όχι προγράμματα.
   Υποστηρίζει: ακέραιοι, 0b/0o/0x, + - * // % ** / και παρενθέσεις, "κείμενο", bin() oct() hex() int(x) int("101", 2) abs().
   Καρτέλες (opt tab = shell | apostoles): ελεύθερο κέλυφος· αποστολές (6 εκφράσεις, με υπόδειξη).
   Δεν εκτελεί JavaScript από τον μαθητή (δικός μας αναλυτής εκφράσεων). Δεν χρειάζεται δεδομένα. Τίποτα δεν αποθηκεύεται. */
BG.engine("pyshell", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, LIM = 9007199254740991;

  /* ---------- αναλυτής ---------- */
  function fail(m) { var e = new Error(m); e.py = true; throw e; }
  function tokenize(s) {
    var t = [], i = 0, m;
    while (i < s.length) {
      var c = s.charAt(i);
      if (/\s/.test(c)) { i++; continue; }
      if ((m = /^0[bB][01]+|^0[oO][0-7]+|^0[xX][0-9a-fA-F]+/.exec(s.slice(i)))) { var q = m[0], b = q.charAt(1).toLowerCase(); t.push({ k: "n", v: parseInt(q.slice(2), b === "b" ? 2 : b === "o" ? 8 : 16) }); i += q.length; continue; }
      if ((m = /^\d+(\.\d+)?/.exec(s.slice(i)))) { t.push({ k: "n", v: parseFloat(m[0]), f: !!m[1] }); i += m[0].length; continue; }
      if ((m = /^[A-Za-z_][A-Za-z_0-9]*/.exec(s.slice(i)))) { t.push({ k: "id", v: m[0] }); i += m[0].length; continue; }
      if (c === '"' || c === "'") { var j = s.indexOf(c, i + 1); if (j < 0) fail("SyntaxError: λείπει το κλείσιμο των εισαγωγικών"); t.push({ k: "s", v: s.slice(i + 1, j) }); i = j + 1; continue; }
      if (s.substr(i, 2) === "**" || s.substr(i, 2) === "//") { t.push({ k: "o", v: s.substr(i, 2) }); i += 2; continue; }
      if ("+-*/%(),".indexOf(c) >= 0) { t.push({ k: "o", v: c }); i++; continue; }
      fail("SyntaxError: ο χαρακτήρας «" + c + "» δεν επιτρέπεται εδώ");
    }
    return t;
  }
  function chk(v) { if (v.t !== "str" && Math.abs(v.v) > LIM) fail("Ο αριθμός είναι πολύ μεγάλος για αυτό το μικρό κέλυφος."); return v; }
  function num(v, nm) { if (v.t === "str") fail("TypeError: το «" + nm + "» θέλει αριθμό, όχι κείμενο"); return v; }
  function conv(v, pre, base, nm) {
    if (v.t !== "int") fail("TypeError: η " + nm + "() θέλει ακέραιο αριθμό");
    var s = Math.abs(v.v).toString(base); return { t: "str", v: (v.v < 0 ? "-" : "") + pre + s };
  }
  function evaluate(src) {
    var toks = tokenize(src), p = 0;
    if (!toks.length) return null;
    function peek() { return toks[p]; }
    function eat(v) { var x = toks[p]; if (x && x.k === "o" && x.v === v) { p++; return true; } return false; }
    function expr() {
      var a = term();
      while (peek() && peek().k === "o" && (peek().v === "+" || peek().v === "-")) {
        var op = toks[p++].v, b = term();
        if (a.t === "str" || b.t === "str") { if (op === "+" && a.t === "str" && b.t === "str") a = { t: "str", v: a.v + b.v }; else fail("TypeError: δεν γίνεται πράξη με κείμενο"); }
        else a = chk({ t: (a.t === "float" || b.t === "float") ? "float" : "int", v: op === "+" ? a.v + b.v : a.v - b.v });
      }
      return a;
    }
    function term() {
      var a = unary();
      while (peek() && peek().k === "o" && /^(\*|\/|\/\/|%)$/.test(peek().v)) {
        var op = toks[p++].v, b = unary(); num(a, op); num(b, op);
        if (op !== "*" && b.v === 0) fail("ZeroDivisionError: διαίρεση με το μηδέν");
        if (op === "*") a = chk({ t: (a.t === "float" || b.t === "float") ? "float" : "int", v: a.v * b.v });
        else if (op === "/") a = { t: "float", v: a.v / b.v };
        else if (op === "//") a = { t: (a.t === "float" || b.t === "float") ? "float" : "int", v: Math.floor(a.v / b.v) };
        else a = { t: (a.t === "float" || b.t === "float") ? "float" : "int", v: a.v - Math.floor(a.v / b.v) * b.v };
      }
      return a;
    }
    function unary() {
      if (eat("-")) { var a = unary(); num(a, "-"); return { t: a.t, v: -a.v }; }
      if (eat("+")) { return num(unary(), "+"); }
      return power();
    }
    function power() {
      var a = atom();
      if (eat("**")) { var b = unary(); num(a, "**"); num(b, "**"); if (Math.abs(b.v) > 64) fail("Ο εκθέτης είναι πολύ μεγάλος για αυτό το μικρό κέλυφος."); return chk({ t: (a.t === "float" || b.t === "float" || b.v < 0) ? "float" : "int", v: Math.pow(a.v, b.v) }); }
      return a;
    }
    function atom() {
      var x = toks[p++];
      if (!x) fail("SyntaxError: η έκφραση δεν είναι πλήρης");
      if (x.k === "n") return { t: x.f ? "float" : "int", v: x.v };
      if (x.k === "s") return { t: "str", v: x.v };
      if (x.k === "o" && x.v === "(") { var e = expr(); if (!eat(")")) fail("SyntaxError: λείπει η παρένθεση )"); return e; }
      if (x.k === "id") {
        if (!eat("(")) fail("NameError: το όνομα «" + x.v + "» δεν είναι γνωστό (δοκίμασε bin, hex, oct ή int)");
        var args = [];
        if (!eat(")")) { do { args.push(expr()); } while (eat(",")); if (!eat(")")) fail("SyntaxError: λείπει η παρένθεση )"); }
        return call(x.v, args);
      }
      fail("SyntaxError: δεν καταλαβαίνω το «" + x.v + "»");
    }
    function call(nm, a) {
      if (nm === "bin" && a.length === 1) return conv(a[0], "0b", 2, nm);
      if (nm === "oct" && a.length === 1) return conv(a[0], "0o", 8, nm);
      if (nm === "hex" && a.length === 1) return conv(a[0], "0x", 16, nm);
      if (nm === "abs" && a.length === 1) return { t: a[0].t, v: Math.abs(num(a[0], nm).v) };
      if (nm === "int" && a.length === 1) { if (a[0].t === "str") { if (!/^\s*-?\d+\s*$/.test(a[0].v)) fail("ValueError: το «" + a[0].v + "» δεν είναι δεκαδικός αριθμός"); return { t: "int", v: parseInt(a[0].v, 10) }; } return { t: "int", v: a[0].v < 0 ? Math.ceil(a[0].v) : Math.floor(a[0].v) }; }
      if (nm === "int" && a.length === 2) {
        var base = a[1].v, s = a[0].v;
        if (a[0].t !== "str") fail("TypeError: με δεύτερο όρισμα το int() θέλει κείμενο, π.χ. int(\"101\", 2)");
        if ([2, 8, 16].indexOf(base) < 0) fail("ValueError: δοκίμασε βάση 2, 8 ή 16");
        var re = base === 2 ? /^[01]+$/ : base === 8 ? /^[0-7]+$/ : /^[0-9a-fA-F]+$/;
        if (!re.test(s)) fail("ValueError: το «" + s + "» δεν είναι έγκυρος αριθμός στη βάση " + base);
        return chk({ t: "int", v: parseInt(s, base) });
      }
      fail("TypeError: η " + nm + "() δεν υπάρχει ή θέλει άλλα ορίσματα");
    }
    var r = expr();
    if (p < toks.length) fail("SyntaxError: περισσεύει κάτι: «" + toks[p].v + "»");
    return r;
  }
  function repr(v) {
    if (v.t === "str") return "'" + v.v + "'";
    if (v.t === "float") return (Math.floor(v.v) === v.v && Math.abs(v.v) < 1e15) ? v.v + ".0" : String(v.v);
    return String(v.v);
  }
  function run(src) {
    try { var v = evaluate(src); return v === null ? { ok: true, out: "" } : { ok: true, out: repr(v) }; }
    catch (e) { if (e && e.py) return { ok: false, out: e.message }; return { ok: false, out: "Σφάλμα: η έκφραση δεν μπόρεσε να εκτελεστεί." }; }
  }

  /* ---------- κέλυφος ---------- */
  function shell(host, onrun) {
    var log = h("div", { "class": "bg-pyshell-log", "aria-live": "polite" }), inp = h("input", { type: "text", "class": "bg-pyshell-in", autocomplete: "off", spellcheck: "false", "aria-label": "έκφραση Python" });
    var hist = [], hp = 0;
    function exec() {
      var src = inp.value; if (!src.replace(/\s/g, "")) return;
      var r = run(src);
      log.appendChild(h("div", { "class": "bg-pyshell-line" }, [h("span", { "class": "bg-pyshell-p" }, ">>> "), src]));
      if (r.out) log.appendChild(h("div", { "class": r.ok ? "bg-pyshell-out" : "bg-pyshell-err" }, r.out));
      log.scrollTop = log.scrollHeight; hist.push(src); hp = hist.length; inp.value = "";
      if (onrun) onrun(src, r);
    }
    inp.addEventListener("keydown", function (e) {
      if (e.key === "Enter") { exec(); e.preventDefault(); }
      else if (e.key === "ArrowUp" && hist.length) { hp = Math.max(0, hp - 1); inp.value = hist[hp]; e.preventDefault(); }
      else if (e.key === "ArrowDown" && hist.length) { hp = Math.min(hist.length, hp + 1); inp.value = hist[hp] || ""; e.preventDefault(); }
    });
    var box = h("div", { "class": "bg-pyshell" }, [h("div", { "class": "bg-pyshell-bar" }, "Κέλυφος (Shell)"), log, h("div", { "class": "bg-pyshell-row" }, [h("span", { "class": "bg-pyshell-p" }, ">>> "), inp, h("button", { type: "button", "class": "bg-b", onclick: exec }, "Εκτέλεση")])]);
    host.appendChild(box);
    return { clear: function () { log.innerHTML = ""; }, focus: function () { inp.focus(); } };
  }

  function freeTab(p) {
    p.appendChild(h("p", { "class": "bg-src" }, "Γράψε μια έκφραση και πάτησε Enter, όπως στο κέλυφος του Thonny. Δοκίμασε: 2 + 3 · 2 ** 5 · bin(12) · hex(255) · 0b1100 · 0xff · int(\"101\", 2)"));
    shell(p);
    p.appendChild(h("p", { "class": "bg-src" }, "Συμβουλή: το βελάκι ↑ φέρνει την προηγούμενη έκφραση. Εδώ δουλεύουν μόνο εκφράσεις (όχι προγράμματα)."));
  }

  var MISSIONS = [
    { t: "Υπολόγισε το 2 στην 5η δύναμη.", need: /\*\*/, out: "32", hint: "Η δύναμη γράφεται με διπλό αστεράκι: 2 ** 5" },
    { t: "Βρες τη δυαδική μορφή του αριθμού 12 με την εντολή bin.", need: /bin/, out: "'0b1100'", hint: "bin(12)" },
    { t: "Βρες τη δεκαεξαδική μορφή του αριθμού 255 με την εντολή hex.", need: /hex/, out: "'0xff'", hint: "hex(255)" },
    { t: "Βρες πόσο είναι ο δυαδικός 101101 στο δεκαδικό (με το πρόθεμα 0b).", need: /0b|int/, out: "45", hint: "Βάλε 0b μπροστά: 0b101101" },
    { t: "Βρες πόσο είναι ο δεκαεξαδικός 2F στο δεκαδικό (με το πρόθεμα 0x).", need: /0x|int/, out: "47", hint: "Βάλε 0x μπροστά: 0x2F" },
    { t: "Βρες τη δυαδική μορφή του 2 ** 8.", need: /bin/, out: "'0b100000000'", hint: "bin(2 ** 8)" }
  ];
  function missionsTab(p) {
    var i = 0, done = 0, title = h("p", { "class": "bg-quiz-text" }), prog = h("div", { "class": "bg-progress" }), fb = h("div", { "class": "bg-fb" }), nextBtn = h("button", { type: "button", "class": "bg-b2", onclick: function () { i++; show(); } }, "Επόμενη αποστολή ➜");
    var hintBtn = h("button", { type: "button", "class": "bg-b2", onclick: function () { fb.className = "bg-fb"; fb.textContent = "💡 " + MISSIONS[i].hint; } }, "Υπόδειξη");
    p.appendChild(prog); p.appendChild(title);
    var sh = shell(p, function (src, r) {
      if (i >= MISSIONS.length) return; var m = MISSIONS[i];
      if (!r.ok) { BG.fb(fb, false, "Η έκφραση έχει σφάλμα. Διάβασε το μήνυμα και ξαναδοκίμασε."); return; }
      if (r.out === m.out && m.need.test(src)) { done++; BG.fb(fb, true, "Η έκφραση «" + src + "» δίνει " + r.out + "."); nextBtn.style.display = ""; hintBtn.style.display = "none"; }
      else if (r.out === m.out) BG.fb(fb, false, "Το αποτέλεσμα είναι σωστό, αλλά ζητείται να το βρεις με τον τρόπο της εκφώνησης.");
      else BG.fb(fb, false, "Η έκφραση δίνει " + r.out + ". Δοκίμασε ξανά.");
    });
    p.appendChild(h("div", { "class": "bg-row" }, [hintBtn, nextBtn])); p.appendChild(fb);
    function show() {
      fb.className = "bg-fb"; fb.innerHTML = ""; nextBtn.style.display = "none"; hintBtn.style.display = "";
      if (i >= MISSIONS.length) {
        title.textContent = "Τέλος! Ολοκλήρωσες " + done + " από " + MISSIONS.length + " αποστολές."; prog.textContent = ""; hintBtn.style.display = "none";
        if (api && api.done) api.done(done, MISSIONS.length); return;
      }
      prog.textContent = "Αποστολή " + (i + 1) + " από " + MISSIONS.length; title.textContent = MISSIONS[i].t; sh.focus();
    }
    show();
  }

  var tabs = { shell: ["Κέλυφος", freeTab], apostoles: ["Αποστολές", missionsTab] };
  var want = opt.tab ? String(opt.tab).split(",") : ["shell", "apostoles"];
  if (want.length === 1 && tabs[want[0]]) { tabs[want[0]][1](root); return {}; }
  BG.tabs(root, want.filter(function (k) { return tabs[k]; }).map(function (k) { return { title: tabs[k][0], build: tabs[k][1] }; }));
  return {};
});
