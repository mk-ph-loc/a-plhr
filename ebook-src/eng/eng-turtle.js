/* eng-turtle.js · μηχανή «turtle»: χελώνα με πένα για την Ενότητα 5 (υποπρογράμματα στο Scratch).
   mode=gonia  (Ώρα 15): επανάλαβε N · κινήσου L · στρίψε αριστερά Γ — ο μαθητής βρίσκει τη γωνία ώστε να κλείσει το σχήμα
   mode=ypo    (Ώρα 16): ορισμός Σχεδίασε_Πολύγωνο (μήκος_πλευράς) (αριθμός_πλευρών) + κλήσεις, μεταβλητή μήκος_πλευράς, «δέκα πολύγωνα»
   mode=kinisi (Ώρα 17): Προχώρησε (απόσταση) με βήμα 10, «περίμενε», ενδυμασίες και πίνακα εκτέλεσης
   mode=debug  (Ώρα 18): έτοιμα σενάρια με σφάλμα — τρέχω, βρίσκω, αλλάζω ένα πράγμα, ξαναδοκιμάζω
   opt: speed (ms ανά πλευρά, 120). Δεν χρειάζεται δεδομένα. */
BG.engine("turtle", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, NS = "http://www.w3.org/2000/svg", timers = [];
  var SPEED = opt.speed === undefined ? 120 : opt.speed;
  var COLORS = ["#2E75B6", "#C55A11", "#548235", "#7030A0", "#BF9000", "#7a2e4f", "#1F4E79", "#a16207", "#059669", "#dc2626"];

  function later(fn, ms) { timers.push(setTimeout(fn, ms)); }
  function stop() { while (timers.length) clearTimeout(timers.pop()); }
  function svg(tag, attrs) {
    var el = document.createElementNS(NS, tag), k;
    for (k in attrs) if (attrs.hasOwnProperty(k)) el.setAttribute(k, attrs[k]);
    return el;
  }
  function intIn(el, lo, hi) {
    var v = BG.num(el.value);
    return (isNaN(v) || v !== Math.round(v) || v < lo || v > hi) ? null : v;
  }
  function field(val, w) { return h("input", { type: "text", inputmode: "numeric", "class": "bg-field bg-turtle-in", value: String(val), size: w || 4 }); }
  function code(lines) {   /* lines: [[εσοχή, κείμενο ή [κομμάτια]]] → «κώδικας» σε μορφή μπλοκ */
    var box = h("div", { "class": "bg-turtle-code", "aria-label": "κώδικας" });
    lines.forEach(function (l) {
      box.appendChild(h("div", { "class": "bg-turtle-blk bg-turtle-l" + l[0] + (l[2] ? " " + l[2] : "") }, l[1]));
    });
    return box;
  }

  /* ---------- καμβάς με χελώνα ---------- */
  function Canvas(parent) {
    var el = svg("svg", { "class": "bg-turtle-svg", role: "img", "aria-label": "σχέδιο της χελώνας", preserveAspectRatio: "xMidYMid meet" });
    parent.appendChild(h("div", { "class": "bg-turtle-stage" }, el));
    var grid = svg("g", {}), ink = svg("g", {}), tur = svg("polygon", { points: "0,-7 14,0 0,7", fill: "#7a2e4f", stroke: "#fff", "stroke-width": "1.5" });
    el.appendChild(grid); el.appendChild(ink); el.appendChild(tur);
    var box = { x0: -170, y0: -290, x1: 230, y1: 30 };
    function view() {
      el.setAttribute("viewBox", box.x0 + " " + box.y0 + " " + (box.x1 - box.x0) + " " + (box.y1 - box.y0));
      while (grid.firstChild) grid.removeChild(grid.firstChild);
      var s = 50, x, y;
      for (x = Math.ceil(box.x0 / s) * s; x <= box.x1; x += s) grid.appendChild(svg("line", { x1: x, y1: box.y0, x2: x, y2: box.y1, stroke: "#eef2f7", "stroke-width": 1 }));
      for (y = Math.ceil(box.y0 / s) * s; y <= box.y1; y += s) grid.appendChild(svg("line", { x1: box.x0, y1: y, x2: box.x1, y2: y, stroke: "#eef2f7", "stroke-width": 1 }));
    }
    function fit(pts) {   /* μόνο ξεσκέπασμα: μεγαλώνει το πλαίσιο αν το σχήμα βγαίνει έξω */
      box = { x0: -170, y0: -290, x1: 230, y1: 30 };
      pts.forEach(function (p) {
        box.x0 = Math.min(box.x0, p[0] - 20); box.x1 = Math.max(box.x1, p[0] + 20);
        box.y0 = Math.min(box.y0, p[1] - 20); box.y1 = Math.max(box.y1, p[1] + 20);
      });
      view();
    }
    function place(x, y, hd) { tur.setAttribute("transform", "translate(" + x + "," + y + ") rotate(" + (-hd) + ")"); }
    function clear() { stop(); while (ink.firstChild) ink.removeChild(ink.firstChild); box = { x0: -170, y0: -290, x1: 230, y1: 30 }; view(); place(0, 0, 0); }
    /* segs: [{x1,y1,x2,y2,c,pen,hd}] → σχεδιάζει μία μία· done() στο τέλος */
    function play(segs, done) {
      var pts = [[0, 0]];
      segs.forEach(function (s) { pts.push([s.x2, s.y2]); });
      fit(pts);
      var i = 0, w = Math.max(4, Math.min(SPEED, 2400 / Math.max(segs.length, 1)));
      function step() {
        if (i >= segs.length) { if (done) done(); return; }
        var s = segs[i++];
        if (s.pen) ink.appendChild(svg("line", { x1: s.x1, y1: s.y1, x2: s.x2, y2: s.y2, stroke: s.c || "#2E75B6", "stroke-width": 3, "stroke-linecap": "round" }));
        place(s.x2, s.y2, s.hd);
        later(step, w);
      }
      step();
    }
    clear();
    return { clear: clear, play: play };
  }
  /* πρόγραμμα → τμήματα: ops [{t:"move", n}, {t:"turn", a}, {t:"pen", on}, {t:"color", c}] από (0,0), κατεύθυνση 0 (δεξιά) */
  function trace(ops) {
    var x = 0, y = 0, hd = 0, pen = true, c = COLORS[0], out = [];
    ops.forEach(function (o) {
      if (o.t === "move") {
        var nx = x + o.n * Math.cos(hd * Math.PI / 180), ny = y - o.n * Math.sin(hd * Math.PI / 180);
        out.push({ x1: x, y1: y, x2: nx, y2: ny, c: c, pen: pen, hd: hd }); x = nx; y = ny;
      } else if (o.t === "turn") hd = (hd + o.a) % 360;
      else if (o.t === "pen") pen = o.on;
      else if (o.t === "color") c = o.c;
    });
    return { segs: out, closed: Math.abs(x) < 0.5 && Math.abs(y) < 0.5 };
  }
  function polygon(ops, L, N, A) { for (var i = 0; i < N; i++) { ops.push({ t: "move", n: L }); ops.push({ t: "turn", a: A }); } return ops; }

  /* ================= Ώρα 15: βρες τη γωνία ================= */
  function gonia() {
    root.innerHTML = "";
    var SHAPES = { 3: "Τρίγωνο", 4: "Τετράγωνο", 5: "Πεντάγωνο", 6: "Εξάγωνο", 8: "Οκτάγωνο", 10: "Δεκάγωνο", 12: "Δωδεκάγωνο" };
    var fN = field(4, 3), fL = field(80, 4), fA = field("", 4), fails = 0, done = {};
    root.appendChild(h("p", { "class": "bg-quiz-text" }, "Διάλεξε πόσες πλευρές θέλεις. Γράψε τη γωνία στροφής και πάτησε «Τρέξε». Θα κλείσει το σχήμα;"));
    var pick = root.appendChild(h("div", { "class": "bg-row" }, "Γρήγορη επιλογή: "));
    [3, 4, 5, 6, 8, 10].forEach(function (n) {
      pick.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { fN.value = n; fA.value = ""; fb.className = "bg-fb"; fb.innerHTML = ""; } }, SHAPES[n]));
    });
    var cols = root.appendChild(h("div", { "class": "bg-turtle-cols" }));
    var left = cols.appendChild(h("div", { "class": "bg-turtle-left" }));
    left.appendChild(code([
      [0, "κατέβασε πένα"],
      [0, ["επανάλαβε ", fN]],
      [1, ["κινήσου ", fL, " βήματα"]],
      [1, ["στρίψε αριστερά ", fA, " μοίρες"]]
    ]));
    var fb = left.appendChild(h("div", { "class": "bg-fb" }));
    left.appendChild(h("button", { type: "button", "class": "bg-b", onclick: run }, "▶ Τρέξε"));
    left.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { cv.clear(); fb.className = "bg-fb"; fb.innerHTML = ""; } }, "Καθάρισε"));
    var tbl = h("table", { "class": "bg-tbl" }, h("thead", null, h("tr", null, [h("th", null, "Σχήμα"), h("th", null, "Πλευρές"), h("th", null, "Γωνία στροφής")])));
    var tb = tbl.appendChild(h("tbody"));
    left.appendChild(h("p", { "class": "bg-src" }, "Τα σχήματα που έκλεισαν μπαίνουν στον πίνακα:"));
    left.appendChild(tbl);
    var cv = Canvas(cols);
    function run() {
      var N = intIn(fN, 3, 36), L = intIn(fL, 5, 200), A = BG.num(fA.value);
      if (N === null) return BG.fb(fb, false, "Οι πλευρές πρέπει να είναι ακέραιος από 3 έως 36.");
      if (L === null) return BG.fb(fb, false, "Το μήκος πρέπει να είναι ακέραιος από 5 έως 200.");
      if (isNaN(A) || A <= 0 || A >= 360) return BG.fb(fb, false, "Γράψε τη γωνία στροφής σε μοίρες (π.χ. 90).");
      cv.clear(); fb.className = "bg-fb"; fb.innerHTML = "";
      var t = trace(polygon([], L, N, A));
      cv.play(t.segs, function () {
        if (Math.abs(N * A - 360) < 1e-6) {
          BG.fb(fb, true, "Το σχήμα έκλεισε! " + N + " × " + BG.fmt(A) + " = 360 μοίρες, ένας ολόκληρος γύρος.");
          if (!done[N]) {
            done[N] = 1;
            tb.appendChild(h("tr", null, [h("td", null, SHAPES[N] || "Πολύγωνο"), h("td", null, String(N)), h("td", null, BG.fmt(A))]));
            if (tb.children.length === 3) api.done(3, 3);
          }
        } else {
          fails++;
          BG.fb(fb, false, "Δεν έκλεισε: " + N + " × " + BG.fmt(A) + " = " + BG.fmt(N * A) + " μοίρες, όχι 360." +
            (fails > 1 ? " Βοήθεια: γωνία στροφής = 360 : αριθμός πλευρών." : " Δοκίμασε άλλη γωνία."));
        }
      });
    }
  }

  /* ================= Ώρα 16: Σχεδίασε_Πολύγωνο ================= */
  function ypo() {
    root.innerHTML = "";
    var calls = [[100, 3], [100, 4], [100, 6]], useVar = false;
    root.appendChild(h("p", { "class": "bg-quiz-text" }, "Ο ορισμός γράφεται μία φορά. Πρόσθεσε κλήσεις με δικές σου τιμές και πάτησε «Τρέξε»."));
    var cols = root.appendChild(h("div", { "class": "bg-turtle-cols" }));
    var left = cols.appendChild(h("div", { "class": "bg-turtle-left" }));
    left.appendChild(h("p", { "class": "bg-turtle-cap" }, "Ορισμός (υποπρόγραμμα)"));
    left.appendChild(code([
      [0, "ορισμός Σχεδίασε_Πολύγωνο (μήκος_πλευράς) (αριθμός_πλευρών)", "bg-turtle-def"],
      [1, "επανάλαβε (αριθμός_πλευρών)"],
      [2, "κινήσου (μήκος_πλευράς) βήματα"],
      [2, "στρίψε αριστερά (360 / αριθμός_πλευρών) μοίρες"]
    ]));
    left.appendChild(h("p", { "class": "bg-turtle-cap" }, "Πρόγραμμα (κλήσεις)"));
    var vrow = left.appendChild(h("div", { "class": "bg-row" }));
    var chk = h("input", { type: "checkbox", id: "bg-turtle-var-" + Math.floor(Math.random() * 1e6) });
    var fV = field(100, 4);
    vrow.appendChild(chk);
    vrow.appendChild(h("label", { "for": chk.id }, " Χρησιμοποιώ μεταβλητή: όρισε μήκος_πλευράς σε "));
    vrow.appendChild(fV);
    chk.onchange = function () { useVar = chk.checked; draw(); };
    var prog = left.appendChild(h("div", { "class": "bg-turtle-code" }));
    var info = left.appendChild(h("p", { "class": "bg-src", "aria-live": "polite" }));
    var add = left.appendChild(h("div", { "class": "bg-row" }));
    var fL = field(60, 4), fN = field(5, 3);
    add.appendChild(h("span", null, "Νέα κλήση: Σχεδίασε_Πολύγωνο "));
    add.appendChild(fL); add.appendChild(fN);
    add.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () {
      var L = intIn(fL, 5, 200), N = intIn(fN, 3, 36);
      if (L === null || N === null) return BG.fb(fb, false, "Μήκος από 5 έως 200 και πλευρές από 3 έως 36 (πρώτα το μήκος, μετά οι πλευρές).");
      if (calls.length >= 12) return BG.fb(fb, false, "Φτάνουν 12 κλήσεις.");
      calls.push([L, N]); fb.className = "bg-fb"; fb.innerHTML = ""; draw();
    } }, "+ Πρόσθεσε"));
    var fb = left.appendChild(h("div", { "class": "bg-fb" }));
    left.appendChild(h("button", { type: "button", "class": "bg-b", onclick: run }, "▶ Τρέξε"));
    left.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: ten }, "Δέκα πολύγωνα, το ένα μέσα στο άλλο"));
    left.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { calls = []; cv.clear(); draw(); } }, "Άδειασμα"));
    var cv = Canvas(cols);
    function draw() {
      prog.innerHTML = "";
      if (useVar) prog.appendChild(h("div", { "class": "bg-turtle-blk bg-turtle-l0" }, ["όρισε μήκος_πλευράς σε ", h("b", null, fV.value)]));
      calls.forEach(function (c, i) {
        prog.appendChild(h("div", { "class": "bg-turtle-blk bg-turtle-l0 bg-turtle-call", style: "border-left-color:" + COLORS[i % COLORS.length] }, [
          "Σχεδίασε_Πολύγωνο ", h("b", null, useVar ? "(μήκος_πλευράς)" : String(c[0])), " ", h("b", null, String(c[1])), " ",
          h("button", { type: "button", "class": "bg-turtle-x", "aria-label": "σβήσε την κλήση " + (i + 1), onclick: function () { calls.splice(i, 1); draw(); } }, "✕")]));
      });
      if (!calls.length) prog.appendChild(h("div", { "class": "bg-src" }, "(καμία κλήση)"));
      info.textContent = "Γραμμές κώδικα στο πρόγραμμα: " + (calls.length + (useVar ? 1 : 0)) +
        " · για νέο μήκος πλευράς αλλάζω: " + (useVar ? "1 γραμμή" : calls.length + (calls.length === 1 ? " γραμμή" : " γραμμές"));
    }
    fV.onchange = draw; fV.onkeyup = draw;
    function run(extra) {
      var V = intIn(fV, 5, 200), ops = [];
      if (useVar && V === null) return BG.fb(fb, false, "Το μήκος_πλευράς πρέπει να είναι ακέραιος από 5 έως 200.");
      if (!calls.length) return BG.fb(fb, false, "Πρόσθεσε πρώτα μία κλήση.");
      calls.forEach(function (c, i) { ops.push({ t: "color", c: COLORS[i % COLORS.length] }); polygon(ops, useVar ? V : c[0], c[1], 360 / c[1]); });
      cv.clear(); fb.className = "bg-fb"; fb.innerHTML = "";
      cv.play(trace(ops).segs, function () {
        BG.fb(fb, true, calls.length + (calls.length === 1 ? " κλήση" : " κλήσεις") + " του ίδιου υποπρογράμματος: " +
          calls.map(function (c) { return (c[1]) + " πλευρές"; }).join(", ") + "." + (typeof extra === "string" ? " " + extra : ""));
        api.done(1, 1);
      });
    }
    function ten() {
      chk.checked = useVar = true; fV.value = 80; calls = [];
      for (var n = 3; n <= 12; n++) calls.push([80, n]);
      draw();
      run("Στο Scratch: επανάλαβε 10 · Σχεδίασε_Πολύγωνο μήκος_πλευράς αριθμός_πλευρών · άλλαξε αριθμός_πλευρών κατά 1 · άλλαξε χρώμα πένας κατά 10.");
    }
    draw();
  }

  /* ================= Ώρα 17: Προχώρησε ================= */
  var PARROT = [
    '<svg viewBox="0 0 60 50" width="60" height="50" aria-hidden="true"><ellipse cx="30" cy="30" rx="16" ry="11" fill="#16a34a" stroke="#14532d" stroke-width="2"/><circle cx="46" cy="22" r="8" fill="#22c55e" stroke="#14532d" stroke-width="2"/><path d="M53 21 l7 3 l-7 3z" fill="#f59e0b"/><circle cx="48" cy="20" r="1.8"/><path d="M24 26 l-6 -22 l16 18z" fill="#dc2626" stroke="#7f1d1d" stroke-width="2"/><path d="M14 32 l-12 4 l12 2z" fill="#2563eb"/></svg>',
    '<svg viewBox="0 0 60 50" width="60" height="50" aria-hidden="true"><ellipse cx="30" cy="22" rx="16" ry="11" fill="#16a34a" stroke="#14532d" stroke-width="2"/><circle cx="46" cy="14" r="8" fill="#22c55e" stroke="#14532d" stroke-width="2"/><path d="M53 13 l7 3 l-7 3z" fill="#f59e0b"/><circle cx="48" cy="12" r="1.8"/><path d="M24 26 l-6 22 l16 -18z" fill="#dc2626" stroke="#7f1d1d" stroke-width="2"/><path d="M14 24 l-12 4 l12 2z" fill="#2563eb"/></svg>'
  ];
  function kinisi() {
    root.innerHTML = "";
    var DIST = [20, 50, 80, 150, 200], WAIT = [0, 0.1, 0.2, 0.3], STEP = 10;
    var sD = h("select", { "class": "bg-field", "aria-label": "απόσταση" }), sW = h("select", { "class": "bg-field", "aria-label": "περίμενε" });
    DIST.forEach(function (d) { sD.appendChild(h("option", { value: d }, String(d))); });
    WAIT.forEach(function (w) { sW.appendChild(h("option", { value: w }, BG.fmt(w))); });
    sD.value = "50"; sW.value = "0.2";
    root.appendChild(h("p", { "class": "bg-quiz-text" }, "Διάλεξε απόσταση και «περίμενε». Πρόβλεψε πόσες επαναλήψεις θα γίνουν και πάτησε «Πράσινη σημαία»."));
    var cols = root.appendChild(h("div", { "class": "bg-turtle-cols" }));
    var left = cols.appendChild(h("div", { "class": "bg-turtle-left" }));
    left.appendChild(code([
      [0, ["Προχώρησε ", sD], "bg-turtle-call"],
      [0, "ορισμός Προχώρησε (απόσταση)", "bg-turtle-def"],
      [1, "όρισε βήματα σε 0"],
      [1, "επανάλαβε ώσπου ‹βήματα > απόσταση›"],
      [2, "κινήσου 10 βήματα"],
      [2, "άλλαξε βήματα κατά 10"],
      [2, ["περίμενε ", sW, " δευτερόλεπτα"]],
      [2, "επόμενη ενδυμασία"]
    ]));
    var fP = field("", 3);
    left.appendChild(h("div", { "class": "bg-row" }, ["Η πρόβλεψή μου: ", fP, " επαναλήψεις"]));
    var go = left.appendChild(h("button", { type: "button", "class": "bg-b", onclick: run }, "🏁 Πράσινη σημαία"));
    left.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { stop(); reset(); } }, "■ Σταμάτα"));
    var fb = left.appendChild(h("div", { "class": "bg-fb" }));
    var right = cols.appendChild(h("div", { "class": "bg-turtle-right" }));
    var sky = right.appendChild(h("div", { "class": "bg-turtle-sky" }));
    var track = sky.appendChild(h("div", { "class": "bg-turtle-track" }));
    var bird = track.appendChild(h("div", { "class": "bg-turtle-bird", html: PARROT[0] }));
    var ruler = track.appendChild(h("div", { "class": "bg-turtle-ruler" }));
    var stat = right.appendChild(h("div", { "class": "bg-turtle-stat", "aria-live": "polite" }));
    var tbl = right.appendChild(h("table", { "class": "bg-tbl bg-turtle-tbl" }, h("thead", null, h("tr", null,
      [h("th", null, "Έλεγχος"), h("th", null, "βήματα"), h("th", null, "βήματα > απόσταση;"), h("th", null, "Τι γίνεται")]))));
    var tb = tbl.appendChild(h("tbody"));
    var costume = 0;
    function reset() {
      go.disabled = false; tb.innerHTML = ""; costume = 0; bird.innerHTML = PARROT[0];
      var D = Number(sD.value), max = D + 2 * STEP;
      ruler.innerHTML = "";
      for (var x = 0; x <= max; x += (max > 100 ? 50 : 10)) ruler.appendChild(h("span", { style: "left:" + (x / max * 100) + "%" }, String(x)));
      ruler.appendChild(h("i", { style: "left:" + (D / max * 100) + "%", title: "απόσταση" }));
      bird.style.left = "0%"; stat.textContent = "Επαναλήψεις: 0 · χρόνος: 0 δευτ.";
      fb.className = "bg-fb"; fb.innerHTML = "";
    }
    sD.onchange = sW.onchange = function () { stop(); reset(); };
    function row(n, b, cond, what, cls) {
      tb.appendChild(h("tr", { "class": cls || "" }, [h("td", null, String(n)), h("td", null, String(b)), h("td", null, cond ? "ναι" : "όχι"), h("td", null, what)]));
    }
    function run() {
      stop(); reset(); go.disabled = true;
      var D = Number(sD.value), W = Number(sW.value), max = D + 2 * STEP, steps = 0, reps = 0, check = 0;
      function loop() {
        check++;
        if (steps > D) {
          row(check, steps, true, "τέλος (σταματά)", "bg-yes");
          var t = Math.round(reps * W * 100) / 100, P = BG.num(fP.value);
          stat.textContent = "Επαναλήψεις: " + reps + " · χρόνος ≈ " + reps + " × " + BG.fmt(W) + " = " + BG.fmt(t) + " δευτ.";
          if (!isNaN(P)) BG.fb(fb, P === reps, P === reps ? "Η πρόβλεψή σου ήταν σωστή: " + reps + " επαναλήψεις." :
            "Έγιναν " + reps + " επαναλήψεις. Η συνθήκη ελέγχεται πριν από κάθε επανάληψη: " + D + " : 10 + 1 = " + reps + ".");
          else BG.fb(fb, true, "Έγιναν " + reps + " επαναλήψεις (" + D + " : 10 + 1).");
          go.disabled = false; api.done(1, 1);
          return;
        }
        row(check, steps, false, "κινήσου 10 · βήματα = " + (steps + STEP) + (W ? " · περίμενε " + BG.fmt(W) : "") + " · ενδυμασία");
        steps += STEP; reps++;
        costume = 1 - costume; bird.innerHTML = PARROT[costume];
        bird.style.left = Math.min(steps / max * 100, 100) + "%";
        stat.textContent = "Επαναλήψεις: " + reps + " · χρόνος: " + BG.fmt(Math.round(reps * W * 100) / 100) + " δευτ.";
        later(loop, Math.max(W * 1000, 40));
      }
      loop();
    }
    reset();
  }

  /* ================= Ώρα 18: εκσφαλμάτωση ================= */
  var BUGS = [
    { title: "Οκτάγωνο που δεν κλείνει", goal: "Θέλω οκτάγωνο (8 πλευρές).",
      code: [[0, "κατέβασε πένα"], [0, "επανάλαβε 8"], [1, "κινήσου 40 βήματα"], [1, "στρίψε αριστερά 60 μοίρες"]], bad: 3,
      run: function (fix) { return polygon([], 40, 8, fix ? 45 : 60); },
      opts: ["Αλλάζω το 60 σε 45", "Αλλάζω το 8 σε 6", "Αλλάζω το 40 σε 60"], ok: 0,
      why: ["Σωστά: 360 : 8 = 45.", "Τότε βγαίνει εξάγωνο, όχι οκτάγωνο.", "Το μήκος αλλάζει μόνο το μέγεθος· το σχήμα πάλι δεν κλείνει."],
      fixed: [3, "στρίψε αριστερά 45 μοίρες"] },
    { title: "Δεν μένει γραμμή", goal: "Θέλω τετράγωνο με πλευρά 80.",
      code: [[0, "σήκωσε πένα"], [0, "επανάλαβε 4"], [1, "κινήσου 80 βήματα"], [1, "στρίψε αριστερά 90 μοίρες"]], bad: 0,
      run: function (fix) { return polygon([{ t: "pen", on: !!fix }], 80, 4, 90); },
      opts: ["Αλλάζω το 90 σε 45", "Βάζω «κατέβασε πένα» στη θέση του «σήκωσε πένα»", "Αλλάζω το 4 σε 8"], ok: 1,
      why: ["Η γωνία είναι ήδη σωστή (360 : 4 = 90).", "Σωστά: με την πένα κάτω ο χαρακτήρας αφήνει γραμμή.", "Τότε θα ήταν οκτάγωνο· και πάλι χωρίς γραμμή."],
      fixed: [0, "κατέβασε πένα"] },
    { title: "Λάθος σειρά στην κλήση", goal: "Θέλω τρίγωνο με πλευρά 90.",
      code: [[0, "Σχεδίασε_Πολύγωνο 3 90"]], bad: 0,
      run: function (fix) { return fix ? polygon([], 90, 3, 120) : polygon([], 3, 90, 4); },
      opts: ["Σχεδίασε_Πολύγωνο 90 90", "Σχεδίασε_Πολύγωνο 3 3", "Σχεδίασε_Πολύγωνο 90 3"], ok: 2,
      why: ["Τότε βγαίνουν 90 πλευρές.", "Τότε το τρίγωνο έχει πλευρά μόνο 3 βήματα.", "Σωστά: πρώτα το μήκος_πλευράς, μετά ο αριθμός_πλευρών."],
      fixed: [0, "Σχεδίασε_Πολύγωνο 90 3"] },
    { title: "Σφάλμα μέσα στο υποπρόγραμμα", goal: "Θέλω τρίγωνο και πεντάγωνο με πλευρά 70.",
      code: [[0, "ορισμός Σχεδίασε_Πολύγωνο (μήκος_πλευράς) (αριθμός_πλευρών)", "bg-turtle-def"], [1, "επανάλαβε (αριθμός_πλευρών)"], [2, "κινήσου (μήκος_πλευράς) βήματα"],
        [2, "στρίψε αριστερά 90 μοίρες"], [0, "Σχεδίασε_Πολύγωνο 70 3"], [0, "Σχεδίασε_Πολύγωνο 70 5"]], bad: 3,
      run: function (fix) {
        var o = [{ t: "color", c: COLORS[0] }]; polygon(o, 70, 3, fix ? 120 : 90);
        o.push({ t: "color", c: COLORS[1] }); return polygon(o, 70, 5, fix ? 72 : 90);
      },
      opts: ["Αλλάζω το 90 σε 360 / αριθμός_πλευρών, μία φορά στον ορισμό", "Αλλάζω τους αριθμούς σε κάθε κλήση", "Σβήνω τη δεύτερη κλήση"], ok: 0,
      why: ["Σωστά: μία διόρθωση στο υποπρόγραμμα διορθώνει όλες τις κλήσεις.", "Οι κλήσεις είναι σωστές· το σφάλμα είναι στον ορισμό.", "Τότε χάνεται το πεντάγωνο και το τρίγωνο μένει λάθος."],
      fixed: [3, "στρίψε αριστερά (360 / αριθμός_πλευρών) μοίρες"] }
  ];
  function debug() {
    var k = 0, solved = 0;
    function show() {
      root.innerHTML = "";
      var B = BUGS[k], stage = 0, fixed = false;
      root.appendChild(h("div", { "class": "bg-progress" }, "Σενάριο " + (k + 1) + " από " + BUGS.length + " · διορθωμένα: " + solved));
      var steps = root.appendChild(h("ol", { "class": "bg-turtle-4" }));
      ["Τρέχω", "Βρίσκω το σφάλμα", "Αλλάζω ΕΝΑ πράγμα", "Ξαναδοκιμάζω"].forEach(function (s) { steps.appendChild(h("li", null, s)); });
      function mark(n) { for (var i = 0; i < 4; i++) steps.children[i].className = i < n ? "bg-turtle-past" : i === n ? "bg-turtle-cur" : ""; }
      root.appendChild(h("p", { "class": "bg-quiz-text" }, [h("b", null, B.title + ". "), B.goal]));
      var cols = root.appendChild(h("div", { "class": "bg-turtle-cols" }));
      var left = cols.appendChild(h("div", { "class": "bg-turtle-left" }));
      var lines = B.code.map(function (l) { return [l[0], l[1], l[2]]; });
      var box = left.appendChild(code(lines));
      var act = left.appendChild(h("div"));
      var fb = left.appendChild(h("div", { "class": "bg-fb" }));
      var cv = Canvas(cols);
      function runIt(after) {
        cv.clear();
        cv.play(trace(B.run(fixed)).segs, after);
      }
      function step0() {
        mark(0); act.innerHTML = "";
        act.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () { runIt(step1); } }, "▶ Τρέξε τον κώδικα"));
      }
      function step1() {
        mark(1); act.innerHTML = "";
        act.appendChild(h("p", null, "Τι βλέπεις; Πάτησε τη γραμμή του κώδικα που έχει το σφάλμα."));
        [].forEach.call(box.children, function (el, i) {
          el.setAttribute("role", "button"); el.setAttribute("tabindex", "0"); el.className += " bg-turtle-pick";
          function pickLine() {
            if (stage !== 1) return;
            if (i === B.bad) { el.className += " bg-turtle-bug"; BG.fb(fb, true, "Εδώ είναι το σφάλμα."); stage = 2; step2(); }
            else BG.fb(fb, false, "Αυτή η γραμμή είναι σωστή. Κοίτα ξανά τον στόχο: " + B.goal);
          }
          el.onclick = pickLine;
          el.onkeydown = function (e) { if (e.keyCode === 13 || e.keyCode === 32) { e.preventDefault(); pickLine(); } };
        });
        stage = 1;
      }
      function step2() {
        mark(2); act.innerHTML = "";
        act.appendChild(h("p", null, "Ποια ΜΙΑ αλλαγή διορθώνει το σφάλμα;"));
        B.opts.forEach(function (o, i) {
          act.appendChild(h("button", { type: "button", "class": "bg-b2 bg-turtle-opt", onclick: function () {
            if (i !== B.ok) { BG.fb(fb, false, B.why[i]); return; }
            BG.fb(fb, true, B.why[i]);
            var el = box.children[B.fixed[0]];
            el.textContent = B.fixed[1]; el.className = el.className.replace(" bg-turtle-bug", "") + " bg-turtle-fix";
            fixed = true; step3();
          } }, o));
        });
      }
      function step3() {
        mark(3); act.innerHTML = "";
        act.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () {
          runIt(function () {
            mark(4); solved++;
            BG.fb(fb, true, "Ξαναδοκίμασα: τώρα δουλεύει!");
            act.innerHTML = "";
            if (k + 1 < BUGS.length) act.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () { k++; show(); } }, "Επόμενο σενάριο ▶"));
            else { act.appendChild(h("div", { "class": "bg-score" }, "Διόρθωσες και τα " + BUGS.length + " σενάρια!")); api.done(BUGS.length, BUGS.length); }
            act.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { k = 0; solved = 0; show(); } }, "Από την αρχή"));
          });
        } }, "▶ Ξαναδοκίμασε"));
      }
      step0();
    }
    show();
  }

  var MODES = { gonia: gonia, ypo: ypo, kinisi: kinisi, debug: debug };
  var run = MODES[opt.mode] || gonia;
  run();
  return { reset: function () { stop(); run(); } };
});
