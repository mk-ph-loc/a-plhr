/* eng-calc.js · μηχανή «calc»: sandbox υπολογιστικού φύλλου (plan/e3-schedio.md § 5).
   Δεδομένα: ekdromi (ebook-src/data/ekdromi.py) {stages: {"7": {A1: …}}, first, last, sumrow, cost, costs, big, limits}.
   opt.mode: h07 (κελιά, περιοχές, τύποι δεδομένων, «βρες το κελί») · h08 (+ μορφοποίηση, ταξινόμηση, φίλτρο)
             h09 (+ τύποι, συναρτήσεις, λαβή συμπλήρωσης) · h10 (+ ρυθμιστικό E4, κατασκευαστής IF, γραφήματα) · free (όλα).
   Χωρίς σκορ, χωρίς αποθήκευση. Είσοδος μαθητή μόνο ως textContent/value. */
BG.engine("calc", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, MODES = { h07: 7, h08: 8, h09: 9, h10: 10, free: 11 };
  var mode = MODES[opt.mode] ? opt.mode : "free", L = MODES[mode];
  var stages = data.stages || {};
  var src = stages[String(Math.min(L, 10))] || stages["10"] || stages["9"] || stages["8"] || stages["7"];
  if (!src) { BG.msg(root, "Δεν υπάρχουν ακόμη δεδομένα για το υπολογιστικό φύλλο."); return {}; }
  var FIRST = data.first || 7, LAST = data.last || 14;
  var NCOL = L >= 10 ? 9 : 8, NROW = L >= 9 ? 24 : 16;
  var GREEK_FN = { "ΑΘΡΟΙΣΜΑ": "SUM", "ΜΕΣΟΣ": "AVERAGE", "ΜΕΣΟΣΟΡΟΣ": "AVERAGE", "ΚΑΤΑΜΕΤΡΗΣΗ": "COUNT", "ΠΛΗΘΟΣ": "COUNT",
    "ΜΕΓΙΣΤΗ": "MAX", "ΜΕΓΙΣΤΟ": "MAX", "ΕΛΑΧΙΣΤΗ": "MIN", "ΕΛΑΧΙΣΤΟ": "MIN", "ΑΝ": "IF" };
  var FN = { SUM: 1, AVERAGE: 1, COUNT: 1, MAX: 1, MIN: 1, IF: 1 };
  var COLORS = ["#2E75B6", "#C55A11", "#548235", "#7030A0", "#BF9000", "#7a2e4f"];
  var BGCOL = [["", "κανένα"], ["#FFF2CC", "κίτρινο"], ["#DEEBF7", "μπλε"], ["#E2F0D9", "πράσινο"], ["#FCE4D6", "πορτοκαλί"]];

  /* ================= μοντέλο ================= */
  function L2(n) { return String.fromCharCode(64 + n); }
  function colNum(c) { return c.charCodeAt(0) - 64; }
  function addr(c, r) { return L2(c) + r; }
  function parseAddr(s) {
    var m = /^([A-Z])(\d{1,3})$/.exec(String(s).replace(/\s/g, "").replace(/\$/g, ""));
    return m ? { c: colNum(m[1]), r: Number(m[2]) } : null;
  }
  var cells, fmt, merged, hidden, flt;
  function load() {
    cells = {}; fmt = {}; merged = {}; hidden = {}; flt = "";
    for (var k in src) if (src.hasOwnProperty(k)) cells[k] = src[k];
  }
  load();

  function err(code, msg) { return { err: code, msg: msg }; }
  function isErr(v) { return v && typeof v === "object" && !(v instanceof Array) && v.err; }

  /* ---- τύποι: tokenizer + αναδρομική κατάβαση (ίδια συμπεριφορά με τον ελεγκτή Python) ---- */
  function tokens(s) {
    var t = [], i = 0, depth = 0, m, rest;
    while (i < s.length) {
      rest = s.slice(i);
      if ((m = /^\s+/.exec(rest))) { i += m[0].length; continue; }
      if ((m = /^\d+(\.\d+)?/.exec(rest)) || (depth === 0 && (m = /^\d+(,\d+)?/.exec(rest)))) {
        t.push({ k: "n", v: Number(m[0].replace(",", ".")) }); i += m[0].length; continue;
      }
      if ((m = /^"([^"]*)"/.exec(rest))) { t.push({ k: "s", v: m[1] }); i += m[0].length; continue; }
      if ((m = /^([A-Z]{1,2}\d+):([A-Z]{1,2}\d+)/.exec(rest))) { t.push({ k: "r", a: m[1], b: m[2] }); i += m[0].length; continue; }
      if ((m = /^([A-Z]+)\s*\(/.exec(rest))) { t.push({ k: "f", v: m[1] }); depth++; i += m[0].length; continue; }
      if ((m = /^[A-Z]{1,2}\d+/.exec(rest))) { t.push({ k: "c", v: m[0] }); i += m[0].length; continue; }
      if ((m = /^(<=|>=|<>|[-+*\/();,<>=])/.exec(rest))) {
        if (m[0] === "(") depth++; if (m[0] === ")") depth--;
        t.push({ k: "o", v: m[0] }); i += m[0].length; continue;
      }
      throw err("Err:501", "Άγνωστο σύμβολο: «" + rest.charAt(0) + "».");
    }
    return t;
  }

  function Parser(text, stack) { this.t = tokens(text); this.i = 0; this.stack = stack; }
  Parser.prototype = {
    peek: function () { return this.t[this.i] || { k: "" }; },
    isOp: function (v) { var p = this.peek(); return p.k === "o" && p.v === v; },
    take: function () { return this.t[this.i++] || { k: "" }; },
    need: function (v) { if (!this.isOp(v)) throw err("Err:501", "Λείπει «" + v + "»."); this.i++; },
    all: function () { var v = this.cmp(); if (this.i < this.t.length) throw err("Err:501", "Κάτι περισσεύει στον τύπο."); return v; },
    cmp: function () {
      var a = this.expr(), p = this.peek();
      if (p.k === "o" && /^(<|>|=|<=|>=|<>)$/.test(p.v)) {
        this.i++; var b = this.expr();
        if (typeof a === "string" && typeof b === "string") { a = BG.norm(a); b = BG.norm(b); }
        if (a === null) a = typeof b === "string" ? "" : 0;
        if (b === null) b = typeof a === "string" ? "" : 0;
        return p.v === "<" ? a < b : p.v === ">" ? a > b : p.v === "=" ? a === b : p.v === "<=" ? a <= b : p.v === ">=" ? a >= b : a !== b;
      }
      return a;
    },
    expr: function () {
      var v = this.term();
      while (this.isOp("+") || this.isOp("-")) { var op = this.take().v, w = this.term(); v = op === "+" ? numv(v) + numv(w) : numv(v) - numv(w); }
      return v;
    },
    term: function () {
      var v = this.unary();
      while (this.isOp("*") || this.isOp("/")) {
        var op = this.take().v, w = this.unary();
        if (op === "/" && numv(w) === 0) throw err("#DIV/0!", "Διαίρεση με το μηδέν (το κελί του παρονομαστή είναι κενό ή 0).");
        v = op === "*" ? numv(v) * numv(w) : numv(v) / numv(w);
      }
      return v;
    },
    unary: function () { if (this.isOp("-")) { this.i++; return -numv(this.unary()); } return this.atom(); },
    atom: function () {
      var x = this.take();
      if (x.k === "n" || x.k === "s") return x.v;
      if (x.k === "c") return value(x.v, this.stack);
      if (x.k === "r") return rangeVals(x.a, x.b, this.stack);
      if (x.k === "o" && x.v === "(") { var v = this.cmp(); this.need(")"); return v; }
      if (x.k === "f") {
        var args = [];
        if (!this.isOp(")")) { args.push(this.cmp()); while (this.isOp(";") || this.isOp(",")) { this.i++; args.push(this.cmp()); } }
        this.need(")");
        return call(x.v, args);
      }
      throw err("Err:501", "Ο τύπος δεν είναι πλήρης.");
    }
  };
  function numv(v) {
    if (v === null || v === undefined || v === "") return 0;
    if (typeof v === "number") return v;
    if (typeof v === "boolean") return v ? 1 : 0;
    if (v instanceof Array) throw err("#VALUE!", "Μια περιοχή μπαίνει μέσα σε συνάρτηση, π.χ. =SUM(C7:C14).");
    throw err("#VALUE!", "Πράξη με κείμενο: «" + v + "» δεν είναι αριθμός.");
  }
  function call(fn, args) {
    if (!FN[fn]) throw err("#NAME?", "Άγνωστη συνάρτηση «" + fn + "». Στο μάθημα: SUM, AVERAGE, COUNT, MAX, MIN, IF.");
    if (fn === "IF") return args[0] ? (args.length > 1 ? args[1] : true) : (args.length > 2 ? args[2] : false);
    var nums = [], i, j, a;
    for (i = 0; i < args.length; i++) {
      a = args[i] instanceof Array ? args[i] : [args[i]];
      for (j = 0; j < a.length; j++) if (typeof a[j] === "number") nums.push(a[j]);
    }
    var s = 0; for (i = 0; i < nums.length; i++) s += nums[i];
    if (fn === "SUM") return s;
    if (fn === "COUNT") return nums.length;
    if (fn === "AVERAGE") { if (!nums.length) throw err("#DIV/0!", "Η περιοχή δεν έχει αριθμούς."); return s / nums.length; }
    if (!nums.length) return 0;
    return fn === "MAX" ? Math.max.apply(null, nums) : Math.min.apply(null, nums);
  }
  function rangeVals(a, b, stack) {
    var p = parseAddr(a), q = parseAddr(b), out = [], r, c;
    if (!p || !q) throw err("#REF!", "Η περιοχή δεν είναι σωστή.");
    for (r = Math.min(p.r, q.r); r <= Math.max(p.r, q.r); r++)
      for (c = Math.min(p.c, q.c); c <= Math.max(p.c, q.c); c++) out.push(value(addr(c, r), stack));
    return out;
  }
  var memo = {};
  function value(a, stack) {
    stack = stack || {};
    if (memo.hasOwnProperty(a)) { if (isErr(memo[a])) throw memo[a]; return memo[a]; }
    var raw = cells[a];
    if (raw === undefined || raw === "") return null;
    if (typeof raw !== "string" || raw.charAt(0) !== "=") return raw;
    if (stack[a]) throw err("Err:522", "Κυκλική αναφορά: ο τύπος χρησιμοποιεί το ίδιο του το κελί.");
    stack[a] = 1;
    var v;
    try { v = new Parser(raw.slice(1).replace(/\$/g, ""), stack).all(); if (v instanceof Array) v = err("#VALUE!", "Μια περιοχή μπαίνει μέσα σε συνάρτηση, π.χ. =SUM(C7:C14)."); }
    catch (e) { v = isErr(e) ? e : err("Err:501", "Ο τύπος δεν είναι σωστός."); }
    delete stack[a];
    memo[a] = v;
    if (isErr(v)) throw v;
    return v;
  }
  function safe(a) { try { return value(a); } catch (e) { return isErr(e) ? e : err("Err:501", ""); } }
  function show(v) {
    if (v === null || v === undefined) return "";
    if (isErr(v)) return v.err;
    if (typeof v === "number") return BG.fmt(Math.round(v * 100) / 100);
    if (typeof v === "boolean") return v ? "ΑΛΗΘΕΣ" : "ΨΕΥΔΕΣ";
    return String(v);
  }
  function kind(raw) {
    if (raw === undefined || raw === null || raw === "") return "";
    if (typeof raw === "number") return "αριθμός";
    if (raw.charAt(0) === "=") return "τύπος";
    if (/^\d{1,2}\/\d{1,2}\/\d{4}$/.test(raw)) return "ημερομηνία";
    return "κείμενο";
  }
  function refsOf(raw) {
    if (typeof raw !== "string" || raw.charAt(0) !== "=") return [];
    var out = [], m, re = /"[^"]*"|([A-Z]{1,2}\d+)(?::([A-Z]{1,2}\d+))?(?![A-Z(])/g;
    while ((m = re.exec(raw))) if (m[1]) out.push({ text: m[0], a: m[1], b: m[2] || m[1] });
    return out;
  }

  /* ---- έλεγχος εισόδου: φιλικά μηνύματα ---- */
  function outsideQuotes(s) { return s.replace(/"[^"]*"/g, '""'); }
  function analyse(text) {
    var s = String(text).replace(/^\s+|\s+$/g, ""), notes = [], m;
    if (s === "") return { raw: "", notes: notes };
    var up = /^=/.test(s) ? s.replace(/"[^"]*"|[^"]+/g, function (p) { return p.charAt(0) === '"' ? p : p.toUpperCase(); }) : s;
    if (up.charAt(0) === "=") {
      var bare = outsideQuotes(up);
      if (L < 9) notes.push({ ok: true, t: "Οι τύποι είναι μάθημα της Ώρας 9· εδώ τον δεχόμαστε για δοκιμή." });
      if ((m = /([Α-ΩΆ-Ώ][Α-ΩΆ-Ώ.]*)\s*\(/.exec(bare))) {
        var g = GREEK_FN[m[1].replace(/\./g, "")];
        return { raw: up, error: "Ελληνικό όνομα συνάρτησης «" + m[1] + "». " + (g ? "Στο Calc του εργαστηρίου γράφουμε: " + g + "." : "Γράψε το όνομα με λατινικά γράμματα, π.χ. SUM."), notes: notes };
      }
      if ((m = /[Α-ΩΆ-Ώ]{1,2}\d+/.exec(bare)))
        return { raw: up, error: "Το «" + m[0] + "» γράφτηκε με ελληνικά γράμματα. Στις διευθύνσεις κελιών γράφουμε λατινικά (A, B, C…).", notes: notes };
      if (/\(/.test(bare) && /[^\d],|,[^\d]/.test(bare))
        notes.push({ ok: true, t: "Δεκτό το «,» αλλά στο εργαστήριο γράφουμε «;» ανάμεσα στα ορίσματα." });
      return { raw: up, notes: notes };
    }
    var upper = s.toUpperCase();
    if (/^(SUM|AVERAGE|COUNT|MAX|MIN|IF)\s*\(/.test(upper) || /^[A-Z]{1,2}\d+\s*[-+*\/]\s*\S/.test(upper))
      notes.push({ ok: false, t: "Λείπει το = στην αρχή, γι’ αυτό το Calc το κρατά ως κείμενο. Γράψε: =" + s });
    if (/^[Α-ΩΆ-Ώ]{1,2}\d+$/.test(upper)) notes.push({ ok: false, t: "Το «" + s + "» μοιάζει με διεύθυνση αλλά έχει ελληνικά γράμματα." });
    var n = BG.num(s);
    if (!isNaN(n) && /^-?[\d.,\s]+$/.test(s)) return { raw: n, notes: notes };
    return { raw: s, notes: notes };
  }

  /* ================= διεπαφή ================= */
  var sel = { a: { c: 1, r: 1 }, b: { c: 1, r: 1 } }, dragging = false;
  var ui = {};
  root.innerHTML = "";
  var main = h("div", { "class": "bg-calc" });

  root.appendChild(main);
  var games = (L === 7 || L === 11) ? [{ title: "Παιχνίδι: Βρες το κελί", build: gameFind }, { title: "Παιχνίδι: Ποια είναι η διεύθυνση;", build: gameAddr }] : [];

  /* ---- γραμμή: πλαίσιο ονόματος + γραμμή εισαγωγής ---- */
  ui.name = h("input", { "class": "bg-calc-name", type: "text", "aria-label": "Πλαίσιο ονόματος", title: "Πλαίσιο ονόματος: γράψε π.χ. D6 ή B2:C5 και Enter",
    onkeydown: function (e) { if (e.keyCode === 13) { e.preventDefault(); goTo(ui.name.value); } } });
  ui.bar = h("input", { "class": "bg-calc-bar", type: "text", "aria-label": "Γραμμή εισαγωγής",
    onkeydown: function (e) { if (e.keyCode === 13) { e.preventDefault(); commit(1); } else if (e.keyCode === 27) { refresh(); } } });
  main.appendChild(h("div", { "class": "bg-calc-line" }, [ui.name, h("span", { "class": "bg-calc-fx" }, "ƒx"), ui.bar,
    h("button", { type: "button", "class": "bg-b", onclick: function () { commit(1); } }, "✔ Καταχώριση")]));
  ui.color = main.appendChild(h("div", { "class": "bg-calc-colored", "aria-live": "polite" }));

  /* ---- εργαλεία ανά ώρα ---- */
  var tools = main.appendChild(h("div", { "class": "bg-calc-tools" }));
  if (L >= 8) {
    var fbar = h("div", { "class": "bg-row" }, [h("b", null, "Μορφοποίηση:"),
      h("button", { type: "button", "class": "bg-b2", onclick: function () { toggle("b"); } }, h("b", null, "Έντονα")),
      h("button", { type: "button", "class": "bg-b2", onclick: function () { toggle("bd"); } }, "▦ Περιγράμματα"),
      h("button", { type: "button", "class": "bg-b2", onclick: function () { toggle("w"); } }, "↵ Αναδίπλωση κειμένου"),
      h("button", { type: "button", "class": "bg-b2", onclick: merge }, "⇔ Συγχώνευση κελιών")]);
    var cbar = h("span", { "class": "bg-calc-swatches" }, "Χρώμα παρασκηνίου:");
    BGCOL.forEach(function (c) {
      cbar.appendChild(h("button", { type: "button", "class": "bg-calc-sw", title: c[1], "aria-label": "χρώμα " + c[1], style: "background:" + (c[0] || "#fff"),
        onclick: function () { eachSel(function (a) { fmt[a] = fmt[a] || {}; fmt[a].bg = c[0]; }); refresh(); } }, c[0] ? "" : "✕"));
    });
    fbar.appendChild(cbar);
    tools.appendChild(fbar);
    var scol = h("select", { "class": "bg-field", "aria-label": "στήλη ταξινόμησης" });
    [["C", "C · Πλήθος συμμετεχόντων"], ["B", "B · Πλήθος μαθητών"], ["D", "D · Ταμείο τμήματος"], ["A", "A · Τμήμα"]].forEach(function (o) { scol.appendChild(h("option", { value: o[0] }, o[1])); });
    var sord = h("select", { "class": "bg-field", "aria-label": "σειρά" }, [h("option", { value: "1" }, "Αύξουσα"), h("option", { value: "-1" }, "Φθίνουσα")]);
    tools.appendChild(h("div", { "class": "bg-row" }, [h("b", null, "Ταξινόμηση:"), scol, sord,
      h("button", { type: "button", "class": "bg-b", onclick: function () { sortRows(scol.value, Number(sord.value), true); } }, "Όλος ο πίνακας"),
      h("button", { type: "button", "class": "bg-b2", onclick: function () { sortRows(scol.value, Number(sord.value), false); } }, "Μόνο η στήλη")]));
    var fsel = h("select", { "class": "bg-field", "aria-label": "φίλτρο τάξης", onchange: function () { flt = fsel.value; refresh(); } },
      [h("option", { value: "" }, "Όλες οι τάξεις"), h("option", { value: "Α" }, "Μόνο τάξη Α"), h("option", { value: "Β" }, "Μόνο τάξη Β"), h("option", { value: "Γ" }, "Μόνο τάξη Γ")]);
    ui.fsel = fsel;
    tools.appendChild(h("div", { "class": "bg-row" }, [h("b", null, "Φίλτρο:"), fsel]));
  }
  if (L >= 9) {
    var ex = h("div", { "class": "bg-row" }, h("b", null, "Δοκίμασε:"));
    ["=B7-C7", "=SUM(C7:C14)", "=AVERAGE(C7:C14)", "=COUNT(C7:C14)", "=MAX(C7:C14)", "=MIN(C7:C14)"].forEach(function (f) {
      ex.appendChild(h("button", { type: "button", "class": "bg-calc-chip", onclick: function () { ui.bar.value = f; ui.bar.focus(); } }, f));
    });
    ex.appendChild(h("button", { type: "button", "class": "bg-b2", title: "Επίλεξε το κελί με τον τύπο και τα κελιά από κάτω, π.χ. H7:H14", onclick: fillDown }, "⬇ Λαβή συμπλήρωσης"));
    tools.appendChild(ex);
  }
  if (L >= 10) {
    var costs = (data.costs && data.costs.length) ? data.costs : [data.cost || 800];
    var ci = Math.max(0, costs.indexOf(typeof cells.E4 === "number" ? cells.E4 : data.cost));
    ui.costOut = h("b", { "class": "bg-calc-cost" });
    var slider = h("input", { type: "range", min: "0", max: String(costs.length - 1), step: "1", value: String(ci), "aria-label": "κόστος εκδρομής E4",
      oninput: function () { cells.E4 = costs[Number(slider.value)]; refresh(true); } });
    tools.appendChild(h("div", { "class": "bg-row" }, [h("b", null, "Κόστος εκδρομής (E4):"), slider, ui.costOut,
      h("span", { "class": "bg-src" }, "Κοίτα τα κελιά που αλλάζουν μόνα τους.")]));
    var lims = (data.limits && data.limits.length) ? data.limits : [18];
    var iop = h("select", { "class": "bg-field", "aria-label": "σύγκριση" }, [h("option", { value: ">" }, ">"), h("option", { value: "<" }, "<")]);
    var inum = h("select", { "class": "bg-field", "aria-label": "όριο" }); lims.forEach(function (n) { inum.appendChild(h("option", { value: String(n) }, String(n))); });
    var iyes = h("select", { "class": "bg-field", "aria-label": "αν ισχύει" }, [h("option", null, "πολλοί"), h("option", null, "ναι"), h("option", null, "μεγάλο")]);
    var ino = h("select", { "class": "bg-field", "aria-label": "αν δεν ισχύει" }, [h("option", null, "λίγοι"), h("option", null, "όχι"), h("option", null, "μικρό")]);
    iyes.onchange = function () { ino.selectedIndex = iyes.selectedIndex; };
    tools.appendChild(h("div", { "class": "bg-row" }, [h("b", null, "Κατασκευαστής IF (στήλη J):"), "συνθήκη C7", iop, inum, " · αν ισχύει", iyes, " · αλλιώς", ino,
      h("button", { type: "button", "class": "bg-b", onclick: function () {
        var f = '=IF(C7' + iop.value + inum.value + ';"' + iyes.value + '";"' + ino.value + '")';
        if (NCOL < 10) NCOL = 10;
        cells.J6 = "IF " + iop.value + " " + inum.value;
        for (var r = FIRST; r <= LAST; r++) cells["J" + r] = shiftRows(f, r - FIRST);
        build(); select({ c: 10, r: FIRST }, { c: 10, r: FIRST });
        say(true, "Γράφτηκε ο τύπος " + f + " στο J7 και αντιγράφτηκε ως το J" + LAST + ".");
      } }, "Γράψε τον τύπο")]));
  }
  ui.msg = main.appendChild(h("div", { "class": "bg-fb" }));
  ui.grid = main.appendChild(h("div", { "class": "bg-calc-wrap", tabindex: "0", onkeydown: keys }));
  ui.status = main.appendChild(h("div", { "class": "bg-calc-status", "aria-live": "polite" }));
  ui.type = main.appendChild(h("div", { "class": "bg-calc-type" }));
  if (L >= 10) ui.charts = main.appendChild(h("div", { "class": "bg-calc-charts" }));
  main.appendChild(h("div", { "class": "bg-row" }, [
    h("button", { type: "button", "class": "bg-b2", onclick: function () { load(); NCOL = L >= 10 ? 9 : 8; if (ui.fsel) ui.fsel.value = ""; if (slider) slider.value = String(ci); build(); refresh(); say(true, "Το φύλλο ξεκίνησε από την αρχή."); } }, "↺ Από την αρχή"),
    h("span", { "class": "bg-src" }, "Πάτα σε κελί · σύρε ή Shift+κλικ για περιοχή · βελάκια για μετακίνηση.")]));
  document.addEventListener("mouseup", function () { dragging = false; });

  function say(ok, t) { if (!t) { ui.msg.className = "bg-fb"; ui.msg.innerHTML = ""; return; } BG.fb(ui.msg, ok, t); ui.msg.firstChild.textContent = ok ? "✔ " : "✘ "; }

  /* ---- πλέγμα ---- */
  var tds = {};
  function build() {
    ui.grid.innerHTML = ""; tds = {};
    var tbl = h("table", { "class": "bg-calc-grid", role: "grid" }), tr = h("tr"), c, r;
    tr.appendChild(h("th", { "class": "bg-calc-corner" }, ""));
    for (c = 1; c <= NCOL; c++) tr.appendChild(h("th", { "class": "bg-calc-ch", "data-c": String(c) }, L2(c)));
    tbl.appendChild(tr);
    for (r = 1; r <= NROW; r++) {
      tr = h("tr", { "data-r": String(r) });
      tr.appendChild(h("th", { "class": "bg-calc-rh" }, String(r)));
      for (c = 1; c <= NCOL; c++) (function (c, r) {
        var td = h("td", { role: "gridcell",
          onmousedown: function (e) { e.preventDefault(); if (e.shiftKey) select(sel.a, { c: c, r: r }); else select({ c: c, r: r }, { c: c, r: r }); dragging = true; ui.grid.focus(); },
          onmouseover: function () { if (dragging) select(sel.a, { c: c, r: r }); } });
        tds[addr(c, r)] = td; tr.appendChild(td);
      })(c, r);
      tbl.appendChild(tr);
    }
    ui.grid.appendChild(tbl);
  }

  function refresh(flash) {
    var old = {}, k;
    if (flash) for (k in tds) if (tds.hasOwnProperty(k)) old[k] = tds[k].textContent;
    memo = {};
    var c, r, a, td, raw, v, f, rng = range(), refs = [], i;
    var cur = cells[addr(sel.a.c, sel.a.r)];
    refs = rng.one ? refsOf(cur) : [];
    for (r = 1; r <= NROW; r++) {
      var row = tds[addr(1, r)] && tds[addr(1, r)].parentNode, hide = !!(flt && r >= FIRST && r <= LAST && String(cells["A" + r] || "").charAt(0) !== flt);
      if (row) row.style.display = hide ? "none" : "";
      for (c = 1; c <= NCOL; c++) {
        a = addr(c, r); td = tds[a]; raw = cells[a]; f = fmt[a] || {};
        v = (raw === undefined || raw === "") ? null : safe(a);
        td.textContent = show(v);
        td.title = isErr(v) ? v.msg : (td.textContent.length > 9 ? td.textContent : "");
        var cls = [];
        var k2 = typeof v === "number" || (kind(raw) === "ημερομηνία") ? "bg-calc-num" : isErr(v) ? "bg-calc-err" : "";
        if (k2) cls.push(k2);
        if (f.center) cls.push("bg-calc-center"); if (f.b) cls.push("bg-calc-bold"); if (f.bd) cls.push("bg-calc-bd"); if (f.w) cls.push("bg-calc-wrapt");
        if (c >= rng.c1 && c <= rng.c2 && r >= rng.r1 && r <= rng.r2) cls.push("bg-calc-in");
        if (c === sel.a.c && r === sel.a.r) cls.push("bg-calc-cur");
        if (f.bad) cls.push("bg-calc-bad");
        if (flash && old[a] !== undefined && old[a] !== td.textContent) cls.push("bg-calc-flash");
        td.className = cls.join(" ");
        td.style.background = f.bg || ""; td.style.boxShadow = "";
        td.style.display = merged[a] === 0 ? "none" : "";
        td.colSpan = merged[a] > 1 ? merged[a] : 1;
      }
    }
    for (i = 0; i < refs.length; i++) paintRef(refs[i], COLORS[i % COLORS.length]);
    var hs = ui.grid.querySelectorAll(".bg-calc-ch");
    for (i = 0; i < hs.length; i++) { c = Number(hs[i].getAttribute("data-c")); hs[i].className = "bg-calc-ch" + (c >= rng.c1 && c <= rng.c2 ? " bg-calc-hl" : ""); }
    status(rng, cur, refs);
    if (ui.costOut) ui.costOut.textContent = BG.fmt(cells.E4) + " €";
    if (ui.charts) charts();
  }
  function paintRef(ref, col) {
    var p = parseAddr(ref.a), q = parseAddr(ref.b), r, c, td;
    if (!p || !q) return;
    for (r = Math.min(p.r, q.r); r <= Math.max(p.r, q.r); r++) for (c = Math.min(p.c, q.c); c <= Math.max(p.c, q.c); c++) {
      td = tds[addr(c, r)]; if (td) td.style.boxShadow = "inset 0 0 0 2px " + col;
    }
  }
  function range() {
    var c1 = Math.min(sel.a.c, sel.b.c), c2 = Math.max(sel.a.c, sel.b.c), r1 = Math.min(sel.a.r, sel.b.r), r2 = Math.max(sel.a.r, sel.b.r);
    return { c1: c1, c2: c2, r1: r1, r2: r2, one: c1 === c2 && r1 === r2, text: c1 === c2 && r1 === r2 ? addr(c1, r1) : addr(c1, r1) + ":" + addr(c2, r2) };
  }
  function status(rng, cur, refs) {
    var nc = rng.c2 - rng.c1 + 1, nr = rng.r2 - rng.r1 + 1;
    ui.name.value = rng.text;
    ui.status.textContent = rng.one ? "Κελί " + rng.text + " · στήλη " + L2(rng.c1) + ", γραμμή " + rng.r1
      : "Περιοχή " + rng.text + " · " + nc + (nc === 1 ? " στήλη" : " στήλες") + " × " + nr + (nr === 1 ? " γραμμή" : " γραμμές") + " = " + (nc * nr) + " κελιά";
    if (document.activeElement !== ui.bar) ui.bar.value = cur === undefined || cur === null ? "" : (typeof cur === "number" ? BG.fmt(cur) : cur);
    var kd = rng.one ? kind(cur) : "";
    ui.type.innerHTML = "";
    if (kd) ui.type.appendChild(h("span", null, ["Τύπος δεδομένων: ", h("b", null, kd),
      kd === "κείμενο" ? " (στοίχιση αριστερά)" : kd === "τύπος" ? " (το κελί δείχνει το αποτέλεσμα: " + show(safe(rng.text)) + ")" : " (στοίχιση δεξιά)"]));
    ui.color.innerHTML = "";
    if (refs.length && typeof cur === "string") {
      var rest = cur, out = [], i, j;
      for (i = 0; i < refs.length; i++) {
        j = rest.indexOf(refs[i].text);
        if (j < 0) continue;
        out.push(rest.slice(0, j)); out.push(h("b", { style: "color:" + COLORS[i % COLORS.length] }, refs[i].text));
        rest = rest.slice(j + refs[i].text.length);
      }
      out.push(rest);
      ui.color.appendChild(h("span", { "class": "bg-src" }, "Τα κελιά του τύπου: "));
      ui.color.appendChild(h("code", null, out));
    }
  }
  function select(a, b) { sel = { a: { c: a.c, r: a.r }, b: { c: b.c, r: b.r } }; refresh(); }
  function eachSel(fn) { var g = range(), r, c; for (r = g.r1; r <= g.r2; r++) for (c = g.c1; c <= g.c2; c++) fn(addr(c, r)); }

  function keys(e) {
    var d = { 37: [-1, 0], 38: [0, -1], 39: [1, 0], 40: [0, 1] }[e.keyCode];
    if (d) {
      e.preventDefault();
      var n = { c: Math.max(1, Math.min(NCOL, (e.shiftKey ? sel.b : sel.a).c + d[0])), r: Math.max(1, Math.min(NROW, (e.shiftKey ? sel.b : sel.a).r + d[1])) };
      if (e.shiftKey) select(sel.a, n); else select(n, n);
    } else if (e.keyCode === 13 || e.keyCode === 113) { e.preventDefault(); ui.bar.focus(); }
    else if (e.keyCode === 46) { e.preventDefault(); eachSel(function (a) { delete cells[a]; }); refresh(); }
  }

  function goTo(text) {
    var s = String(text).replace(/\s/g, "").toUpperCase(), m;
    if (/[Α-ΩΆ-Ώ]/.test(s)) { say(false, "Το «" + text + "» έχει ελληνικά γράμματα. Στις διευθύνσεις γράφουμε λατινικά (A, B, C…)."); return; }
    if ((m = /^([A-Z]\d{1,3})(?::([A-Z]\d{1,3}))?$/.exec(s))) {
      var p = parseAddr(m[1]), q = parseAddr(m[2] || m[1]);
      if (p.c <= NCOL && q.c <= NCOL && p.r >= 1 && q.r >= 1 && p.r <= NROW && q.r <= NROW) { say(); select(p, q); return; }
      say(false, "Αυτό το κελί είναι έξω από τον πίνακα που βλέπεις (στήλες A–" + L2(NCOL) + ", γραμμές 1–" + NROW + ")."); return;
    }
    say(false, "Γράψε διεύθυνση (π.χ. D6) ή περιοχή (π.χ. B2:C5).");
  }

  function commit(down) {
    var g = range(), a = addr(sel.a.c, sel.a.r), res = analyse(ui.bar.value);
    if (res.error) { say(false, res.error); return; }
    if (res.raw === "") delete cells[a]; else cells[a] = res.raw;
    memo = {};
    var v = safe(a), notes = res.notes.slice();
    if (isErr(v)) notes.unshift({ ok: false, t: v.err + ": " + v.msg });
    if (notes.length) say(notes[0].ok, notes.map(function (n) { return n.t; }).join(" "));
    else if (res.raw !== "") say(true, "Στο " + a + ": " + kind(res.raw) + (kind(res.raw) === "τύπος" ? " → " + show(v) : "") + ".");
    else say();
    var n = down && g.one && sel.a.r < NROW ? { c: sel.a.c, r: sel.a.r + 1 } : sel.a;
    ui.bar.blur(); select(n, n); ui.grid.focus();
  }

  /* ---- μορφοποίηση ---- */
  function toggle(k) {
    var on = !(fmt[addr(sel.a.c, sel.a.r)] || {})[k];
    eachSel(function (a) { fmt[a] = fmt[a] || {}; fmt[a][k] = on; });
    refresh();
  }
  function merge() {
    var g = range(), c, a0 = addr(g.c1, g.r1);
    if (merged[a0] > 1) { for (c = g.c1; c < g.c1 + merged[a0]; c++) delete merged[addr(c, g.r1)]; refresh(); say(true, "Η συγχώνευση αναιρέθηκε."); return; }
    if (g.r1 !== g.r2 || g.one) { say(false, "Επίλεξε κελιά μιας γραμμής, π.χ. τον τίτλο A1:D1, και πάτα ξανά."); return; }
    for (c = g.c1; c <= g.c2; c++) { if (c > g.c1 && cells[addr(c, g.r1)] !== undefined) { say(false, "Τα κελιά δίπλα στο " + a0 + " πρέπει να είναι κενά."); return; } }
    for (c = g.c1; c <= g.c2; c++) merged[addr(c, g.r1)] = c === g.c1 ? g.c2 - g.c1 + 1 : 0;
    fmt[a0] = fmt[a0] || {}; fmt[a0].center = true;
    select({ c: g.c1, r: g.r1 }, { c: g.c1, r: g.r1 });
    say(true, "Τα κελιά " + g.text + " έγιναν ένα κελί.");
  }

  /* ---- ταξινόμηση ---- */
  function shiftRows(f, d, only) {      /* μετακινεί τις σχετικές αναφορές κατά d γραμμές (only: μόνο όσες δείχνουν τη γραμμή only) */
    return String(f).replace(/"[^"]*"|([A-Z]{1,2})(\d+)(?![A-Z(\d])/g, function (m, c, r) {
      if (!c) return m;
      r = Number(r);
      if (only !== undefined && r !== only) return m;
      return c + Math.max(1, r + d);
    });
  }
  function sortRows(col, dir, whole) {
    var rows = [], r, c, k;
    for (r = FIRST; r <= LAST; r++) rows.push(r);
    for (r = FIRST; r <= LAST; r++) for (c = 1; c <= NCOL; c++) { k = addr(c, r); if (fmt[k]) delete fmt[k].bad; }
    memo = {};
    var key = function (r) { var v = safe(col + r); return typeof v === "number" ? v : BG.norm(show(v)); };
    var sorted = rows.slice().sort(function (x, y) { var a = key(x), b = key(y); return a < b ? -dir : a > b ? dir : x - y; });
    if (whole) {
      var copy = {}, cf = {};
      for (r = FIRST; r <= LAST; r++) for (c = 1; c <= NCOL; c++) { k = addr(c, r); copy[k] = cells[k]; cf[k] = fmt[k]; }
      for (var i = 0; i < sorted.length; i++) {
        var from = sorted[i], to = FIRST + i;
        for (c = 1; c <= NCOL; c++) {
          var v = copy[addr(c, from)];
          if (typeof v === "string" && v.charAt(0) === "=") v = shiftRows(v, to - from, from);
          if (v === undefined) delete cells[addr(c, to)]; else cells[addr(c, to)] = v;
          if (cf[addr(c, from)]) fmt[addr(c, to)] = cf[addr(c, from)]; else delete fmt[addr(c, to)];
        }
      }
      say(true, "Ταξινομήθηκε όλος ο πίνακας " + (dir > 0 ? "αύξουσα" : "φθίνουσα") + " κατά τη στήλη " + col + ". Κάθε γραμμή μετακινήθηκε ολόκληρη. Η επικεφαλίδα (γραμμή 6) έμεινε στη θέση της.");
    } else {
      var vals = sorted.map(function (r) { return cells[col + r]; }), moved = 0;
      for (i = 0; i < rows.length; i++) {
        if (sorted[i] !== rows[i]) { moved++; fmt[col + rows[i]] = fmt[col + rows[i]] || {}; fmt[col + rows[i]].bad = true; }
        cells[col + rows[i]] = vals[i];
      }
      if (!moved) say(true, "Η στήλη " + col + " είναι ήδη σε αυτή τη σειρά. Δοκίμασε την άλλη σειρά ή άλλη στήλη.");
      else say(false, "Ταξινομήθηκε μόνο η στήλη " + col + ": χάλασαν τα ζευγάρια σε " + moved + " γραμμές (κόκκινα). Πάτα «Από την αρχή» και επίλεξε όλο τον πίνακα.");
    }
    refresh();
  }

  /* ---- λαβή συμπλήρωσης ---- */
  function fillDown() {
    var g = range(), top = addr(g.c1, g.r1), f = cells[top], c, r;
    if (g.r1 === g.r2) { say(false, "Επίλεξε το κελί με τον τύπο και, με σύρσιμο, τα κελιά από κάτω (π.χ. H7:H14)."); return; }
    if (f === undefined) { say(false, "Το πρώτο κελί της επιλογής (" + top + ") είναι κενό."); return; }
    for (c = g.c1; c <= g.c2; c++) {
      f = cells[addr(c, g.r1)];
      for (r = g.r1 + 1; r <= g.r2; r++) {
        if (f === undefined) delete cells[addr(c, r)];
        else cells[addr(c, r)] = typeof f === "string" && f.charAt(0) === "=" ? shiftRows(f, r - g.r1) : f;
      }
    }
    refresh();
    var t = cells[addr(g.c1, g.r1 + 1)];
    say(true, "Αντιγράφτηκε προς τα κάτω ως το " + addr(g.c2, g.r2) + "." + (typeof t === "string" && t.charAt(0) === "=" ? " Στο " + addr(g.c1, g.r1 + 1) + " έγινε " + t + ": οι διευθύνσεις άλλαξαν μόνες τους." : ""));
  }

  /* ---- γραφήματα (SVG) ---- */
  var NS = "http://www.w3.org/2000/svg";
  function svg(tag, at, txt) { var e = document.createElementNS(NS, tag), k; for (k in at) if (at.hasOwnProperty(k)) e.setAttribute(k, at[k]); if (txt !== undefined) e.textContent = txt; return e; }
  var chartCol = "C";
  function charts() {
    var box = ui.charts; box.innerHTML = "";
    var pick = h("select", { "class": "bg-field", "aria-label": "στήλη γραφήματος", onchange: function () { chartCol = pick.value; charts(); } },
      [h("option", { value: "C" }, "C · Πλήθος συμμετεχόντων"), h("option", { value: "E" }, "E · Κόστος μεταφοράς ανά τμήμα"), h("option", { value: "D" }, "D · Ταμείο τμήματος")]);
    pick.value = chartCol;
    box.appendChild(h("div", { "class": "bg-row" }, [h("b", null, "Γράφημα στηλών (σύγκριση τμημάτων):"), pick]));
    var labels = [], vals = [], r, v;
    for (r = FIRST; r <= LAST; r++) { v = safe(chartCol + r); labels.push(show(safe("A" + r))); vals.push(typeof v === "number" ? v : 0); }
    var W = 460, H = 220, max = Math.max.apply(null, vals.concat([1])), bw = (W - 50) / vals.length;
    var s = svg("svg", { viewBox: "0 0 " + W + " " + H, "class": "bg-calc-svg", role: "img", "aria-label": "Γράφημα στηλών" });
    s.appendChild(svg("line", { x1: 40, y1: H - 30, x2: W - 5, y2: H - 30, stroke: "#6b7280" }));
    vals.forEach(function (x, i) {
      var bh = (H - 60) * x / max, X = 45 + i * bw;
      s.appendChild(svg("rect", { x: X + 4, y: H - 30 - bh, width: bw - 8, height: bh, fill: "#2E75B6", stroke: "#1F4E79" }));
      s.appendChild(svg("text", { x: X + bw / 2, y: H - 34 - bh, "text-anchor": "middle", "font-size": "12" }, BG.fmt(Math.round(x * 100) / 100)));
      s.appendChild(svg("text", { x: X + bw / 2, y: H - 12, "text-anchor": "middle", "font-size": "13" }, labels[i]));
    });
    box.appendChild(s);
    var tot = { "Α": 0, "Β": 0, "Γ": 0 }, all = 0;
    for (r = FIRST; r <= LAST; r++) { var t = String(safe("A" + r) || "").charAt(0); v = safe("C" + r); if (tot.hasOwnProperty(t) && typeof v === "number") { tot[t] += v; all += v; } }
    box.appendChild(h("p", null, h("b", null, "Γράφημα πίτας (μέρη του συνόλου των συμμετεχόντων, ανά τάξη):")));
    var p = svg("svg", { viewBox: "0 0 460 200", "class": "bg-calc-svg", role: "img", "aria-label": "Γράφημα πίτας" }), a0 = -Math.PI / 2, cx = 100, cy = 100, R = 85;
    var cols = { "Α": "#2E75B6", "Β": "#C55A11", "Γ": "#548235" }, pats = { "Α": "", "Β": "4 3", "Γ": "1 3" }, y = 50;
    ["Α", "Β", "Γ"].forEach(function (k) {
      if (!all) return;
      var frac = tot[k] / all, a1 = a0 + frac * 2 * Math.PI, big = frac > 0.5 ? 1 : 0;
      var d = "M" + cx + "," + cy + " L" + (cx + R * Math.cos(a0)) + "," + (cy + R * Math.sin(a0)) + " A" + R + "," + R + " 0 " + big + " 1 " + (cx + R * Math.cos(a1)) + "," + (cy + R * Math.sin(a1)) + " Z";
      p.appendChild(svg("path", { d: d, fill: cols[k], stroke: "#fff", "stroke-width": "2" }));
      var pc = Math.round(frac * 1000) / 10;
      p.appendChild(svg("rect", { x: 220, y: y - 13, width: 16, height: 16, fill: cols[k], stroke: "#111", "stroke-dasharray": pats[k] }));
      p.appendChild(svg("text", { x: 244, y: y, "font-size": "15" }, "Τάξη " + k + ": " + tot[k] + " → " + BG.fmt(pc) + " %"));
      y += 30; a0 = a1;
    });
    p.appendChild(svg("text", { x: 220, y: y + 10, "font-size": "13", fill: "#6b7280" }, "Όλες μαζί: 100 %"));
    box.appendChild(p);
  }

  /* ---- παιχνίδια χωρίς σκορ (Ώρα 7) ---- */
  function randCell(rng) { return { c: 1 + Math.floor(rng() * 8), r: 1 + Math.floor(rng() * 12) }; }
  function miniGrid(onPick, mark) {
    var t = h("table", { "class": "bg-calc-grid bg-calc-mini" }), tr = h("tr"), c, r;
    tr.appendChild(h("th", { "class": "bg-calc-corner" }, ""));
    for (c = 1; c <= 8; c++) tr.appendChild(h("th", { "class": "bg-calc-ch" }, L2(c)));
    t.appendChild(tr);
    for (r = 1; r <= 12; r++) {
      tr = h("tr"); tr.appendChild(h("th", { "class": "bg-calc-rh" }, String(r)));
      for (c = 1; c <= 8; c++) (function (c, r) {
        var on = mark && mark.c === c && mark.r === r;
        tr.appendChild(h("td", { "class": on ? "bg-calc-target" : "", onclick: onPick ? function () { onPick(c, r, this); } : null }, on ? "★" : ""));
      })(c, r);
      t.appendChild(tr);
    }
    return t;
  }
  function gameFind(el) {
    var rng = BG.rng(opt.seed), target, fb, box, found = 0, tries = 0;
    el.appendChild(h("p", null, "Πάτησε το κελί που σου ζητάω. Πρώτα η στήλη (γράμμα), μετά η γραμμή (αριθμός)."));
    var ask = el.appendChild(h("p", { "class": "bg-calc-ask" }));
    box = el.appendChild(h("div"));
    fb = el.appendChild(h("div", { "class": "bg-fb" }));
    var cnt = el.appendChild(h("p", { "class": "bg-src" }));
    el.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: next }, "Άλλο κελί"));
    function next() {
      target = randCell(rng); fb.className = "bg-fb"; fb.innerHTML = "";
      ask.textContent = "Βρες το κελί " + addr(target.c, target.r);
      box.innerHTML = "";
      box.appendChild(miniGrid(function (c, r, td) {
        tries++;
        if (c === target.c && r === target.r) { found++; td.className = "bg-calc-ok"; td.textContent = "✔"; BG.fb(fb, true, addr(c, r) + ": στήλη " + L2(c) + ", γραμμή " + r + "."); setTimeout(next, 900); }
        else { td.className = "bg-calc-no"; BG.fb(fb, false, "Πάτησες το " + addr(c, r) + ". Ψάξε τη στήλη " + L2(target.c) + " και τη γραμμή " + target.r + "."); }
        cnt.textContent = "Βρήκες " + found + " κελιά.";
      }));
    }
    next();
  }
  function gameAddr(el) {
    var rng = BG.rng(opt.seed === undefined ? undefined : opt.seed + 1), target;
    el.appendChild(h("p", null, "Ποια είναι η διεύθυνση του κελιού με το ★; Γράψε τη με λατινικά γράμματα, π.χ. B3."));
    var box = el.appendChild(h("div"));
    var inp = h("input", { "class": "bg-field", type: "text", "aria-label": "διεύθυνση", onkeydown: function (e) { if (e.keyCode === 13) check(); } });
    el.appendChild(h("div", { "class": "bg-row" }, [inp, h("button", { type: "button", "class": "bg-b", onclick: check }, "Έλεγχος"),
      h("button", { type: "button", "class": "bg-b2", onclick: next }, "Άλλο κελί")]));
    var fb = el.appendChild(h("div", { "class": "bg-fb" }));
    function next() { target = randCell(rng); box.innerHTML = ""; box.appendChild(miniGrid(null, target)); inp.value = ""; fb.className = "bg-fb"; fb.innerHTML = ""; }
    function check() {
      var s = inp.value.replace(/\s/g, "").toUpperCase(), right = addr(target.c, target.r);
      if (!s) { BG.fb(fb, false, "Γράψε πρώτα μια διεύθυνση."); return; }
      if (/[Α-ΩΆ-Ώ]/.test(s)) { BG.fb(fb, false, "Έγραψες ελληνικά γράμματα. Στο Calc γράφουμε λατινικά: " + right.charAt(0) + " λατινικό."); return; }
      if (s === right) BG.fb(fb, true, right + ": στήλη " + right.charAt(0) + ", γραμμή " + target.r + ".");
      else if (s === target.r + L2(target.c)) BG.fb(fb, false, "Πρώτα γράφουμε τη στήλη (γράμμα) και μετά τη γραμμή (αριθμό).");
      else BG.fb(fb, false, "Κοίτα ξανά: ποιο γράμμα έχει η στήλη και ποιον αριθμό η γραμμή;");
    }
    next();
  }

  games.forEach(function (g) {               /* <details>: τίποτα δεν κρύβει το φύλλο */
    var body = h("div", { "class": "bg-calc-game" }), d = h("details", { "class": "bg-calc-details" }, [h("summary", null, g.title), body]);
    d.addEventListener("toggle", function () { if (d.open && !body.bgBuilt) { body.bgBuilt = 1; g.build(body); } });
    root.appendChild(d);
  });
  build();
  select({ c: 1, r: 1 }, { c: 1, r: 1 });
  return { reset: function () { load(); build(); refresh(); } };
});
