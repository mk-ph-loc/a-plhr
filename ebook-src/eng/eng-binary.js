/* eng-binary.js · μηχανή «binary»: δυαδικοί και δεκαεξαδικοί αριθμοί (Ώρες 4-5, Βιβλίο σελ. 13-18).
   Καρτέλες (opt tab = kartes | metatropi | magiko | hex· χωρίς tab: όλες):
     kartes     κάρτες 16-8-4-2-1 (και 32): γύρισε τις κάρτες, δες το δυαδικό και το άθροισμα· στόχος «φτιάξε τον αριθμό …»
     metatropi  10 γύροι: δεκαδικός → δυαδικός (με κάρτες) και δυαδικός → δεκαδικός (γράφεις αριθμό)
     magiko     «μαγικές κάρτες» (Βιβλίο σελ. 18, Δραστηριότητα 7): σκέψου έναν αριθμό 1–31, πες σε ποιες κάρτες υπάρχει
     hex        8 διακόπτες (2 τετράδες) → δυαδικό, δεκαεξαδικό, δεκαδικό· πίνακας 0–15 → 0–F· χρώμα #RRGGBB
   opt: bits (4–6, 5) · max (μέγιστος αριθμός στη μετατροπή, 31) · seed.  Δεν χρειάζεται δεδομένα. Τίποτα δεν αποθηκεύεται.
   Είσοδος μαθητή μόνο ως value/textContent. */
BG.engine("binary", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, rng = BG.rng(opt.seed);
  var NB = Math.max(4, Math.min(6, parseInt(opt.bits, 10) || 5));
  var MAX = Math.max(7, Math.min(Math.pow(2, NB) - 1, parseInt(opt.max, 10) || 31));
  function pad(s, n) { while (s.length < n) s = "0" + s; return s; }
  function bin(n, w) { return pad(n.toString(2), w || 1); }
  function weights() { var a = [], i; for (i = NB - 1; i >= 0; i--) a.push(Math.pow(2, i)); return a; }
  function pick(lo, hi) { return lo + Math.floor(rng() * (hi - lo + 1)); }
  function dots(n) { var s = "", i; for (i = 0; i < n; i++) s += "●"; return s; }
  function zeros() { var a = [], i; for (i = 0; i < NB; i++) a.push(0); return a; }
  function valueOf(state) { var w = weights(), s = 0; state.forEach(function (v, i) { if (v) s += w[i]; }); return s; }
  function sumText(state) {
    var w = weights(), parts = [];
    state.forEach(function (v, i) { if (v) parts.push(w[i]); });
    return parts.length ? parts.join(" + ") + " = " + valueOf(state) : "0";
  }
  function decomp(n) { var parts = [], rest = n; weights().forEach(function (x) { if (rest >= x) { parts.push(x); rest -= x; } }); return parts.join(" + "); }

  /* σειρά από κάρτες· state = πίνακας 0/1 που αλλάζει επί τόπου */
  function cardRow(state, onchange, withDots) {
    var row = h("div", { "class": "bg-binary-cards" }), btns = [];
    weights().forEach(function (w, i) {
      var b = h("button", { type: "button", "class": "bg-binary-card", "aria-label": "κάρτα " + w, onclick: function () { state[i] = state[i] ? 0 : 1; draw(); onchange(); } }, [
        h("span", { "class": "bg-binary-num" }, String(w)),
        h("span", { "class": "bg-binary-dots" }, withDots ? (w <= 16 ? dots(w) : "● × " + w) : ""),
        h("span", { "class": "bg-binary-bit" }, "0")]);
      btns.push(b); row.appendChild(b);
    });
    function draw() {
      state.forEach(function (v, i) {
        btns[i].className = "bg-binary-card" + (v ? " bg-binary-up" : "");
        btns[i].lastChild.textContent = v ? "1" : "0";
        btns[i].setAttribute("aria-pressed", v ? "true" : "false");
      });
    }
    draw();
    return { el: row, draw: draw };
  }

  /* 1. Κάρτες */
  function kartes(p) {
    var st = zeros(), target = null, streak = 0;
    var info = h("p", { "class": "bg-binary-info" }), fb = h("div", { "class": "bg-fb" }), goal = h("p", { "class": "bg-binary-goal" });
    p.appendChild(h("p", { "class": "bg-src" }, "Πάτησε μια κάρτα για να τη γυρίσεις. Κάρτα με τελίτσες = 1, κάρτα ανάποδα = 0."));
    var cr = cardRow(st, update, true);
    p.appendChild(cr.el); p.appendChild(info); p.appendChild(goal); p.appendChild(fb);
    p.appendChild(h("div", { "class": "bg-row" }, [
      h("button", { type: "button", "class": "bg-b", onclick: newTarget }, "🎯 Νέος στόχος"),
      h("button", { type: "button", "class": "bg-b2", onclick: function () {
        var i; for (i = 0; i < st.length; i++) st[i] = 0;
        target = null; goal.textContent = ""; fb.className = "bg-fb"; fb.innerHTML = ""; cr.draw(); update();
      } }, "Καθάρισε")]));
    function update() {
      info.innerHTML = "";
      BG.add(info, ["Δυαδικός: ", h("b", { "class": "bg-binary-code" }, bin(valueOf(st), NB)), "   ·   Δεκαδικός: ", h("b", null, String(valueOf(st))), "   ·   ", sumText(st)]);
      if (target !== null && valueOf(st) === target) {
        streak++; BG.fb(fb, true, "Έφτιαξες το " + target + " = " + bin(target, NB) + ". Σερί: " + streak + ".");
        target = null; goal.textContent = "";
      }
    }
    function newTarget() {
      var t, old = target; do { t = pick(1, MAX); } while (t === old);
      target = t; goal.textContent = "Στόχος: φτιάξε τον αριθμό " + target; fb.className = "bg-fb"; fb.innerHTML = "";
    }
    update();
  }

  /* 2. Μετατροπή */
  function metatropi(p) {
    var N = 10, r = 0, score = 0, stage = h("div"), head = h("div", { "class": "bg-progress" });
    p.appendChild(head); p.appendChild(stage);
    function round() {
      stage.innerHTML = "";
      if (r >= N) return end();
      head.textContent = "Ερώτηση " + (r + 1) + " από " + N + " · σωστές: " + score;
      var toBin = r % 2 === 0, n = pick(1, MAX), fb = h("div", { "class": "bg-fb" }), done = false;
      function next() {
        stage.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { r++; round(); } }, r + 1 >= N ? "Τέλος" : "Επόμενη ➜"));
      }
      if (toBin) {
        var st = zeros();
        stage.appendChild(h("p", { "class": "bg-quiz-text" }, "Γράψε τον αριθμό " + n + " στο δυαδικό: γύρισε τις κάρτες."));
        stage.appendChild(cardRow(st, function () {}, false).el); stage.appendChild(fb);
        stage.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () {
          if (done) return; var ok = valueOf(st) === n; done = true; if (ok) score++;
          BG.fb(fb, ok, ok ? n + " = " + decomp(n) + " → " + bin(n, NB) : "Οι κάρτες δείχνουν " + valueOf(st) + ". Το " + n + " = " + decomp(n) + " → " + bin(n, NB));
          next();
        } }, "Έλεγχος"));
      } else {
        var code = bin(n, NB), inp = h("input", { type: "text", "class": "bg-field", inputmode: "numeric", maxlength: "3", "aria-label": "δεκαδικός" });
        stage.appendChild(h("p", { "class": "bg-quiz-text" }, ["Ποιος δεκαδικός αριθμός είναι ο ", h("b", { "class": "bg-binary-code" }, code), " στο δυαδικό;"]));
        stage.appendChild(h("div", { "class": "bg-row" }, [inp]));
        stage.appendChild(fb);
        stage.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () {
          if (done) return; var ok = parseInt(inp.value, 10) === n; done = true; if (ok) score++;
          BG.fb(fb, ok, decomp(n) + " = " + n);
          next();
        } }, "Έλεγχος"));
      }
    }
    function end() {
      head.textContent = "";
      stage.appendChild(h("p", { "class": "bg-score" }, score + " / " + N));
      stage.appendChild(h("p", null, score >= 9 ? "Εξαιρετικά! Ξέρεις τη γλώσσα των υπολογιστών." : score >= 6 ? "Πολύ καλά! Ξαναδοκίμασε για να βελτιωθείς." : "Ξαναδές τις κάρτες 1-2-4-8-16 και δοκίμασε πάλι."));
      stage.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () { r = 0; score = 0; round(); } }, "Ξανά"));
      if (api && api.done) api.done(score, N);
    }
    round();
  }

  /* 3. Μαγικές κάρτες */
  function magiko(p) {
    var w = weights().slice().reverse(), sel = [], out = h("div", { "class": "bg-binary-magic-out" }), cards = h("div", { "class": "bg-binary-magic" });
    var lim = Math.pow(2, NB) - 1;
    p.appendChild(h("p", null, "Σκέψου έναν αριθμό από το 1 μέχρι το " + lim + ". Πάτησε τις κάρτες όπου υπάρχει ο αριθμός σου και δες πώς τον βρίσκω!"));
    p.appendChild(cards); p.appendChild(out);
    w.forEach(function (wt) {
      var nums = [], n;
      for (n = 1; n <= lim; n++) if (n & wt) nums.push(n);
      var b = h("button", { type: "button", "class": "bg-binary-mcard", "aria-pressed": "false", onclick: function () {
        var k = sel.indexOf(wt); if (k < 0) sel.push(wt); else sel.splice(k, 1);
        b.className = "bg-binary-mcard" + (sel.indexOf(wt) >= 0 ? " bg-on" : ""); b.setAttribute("aria-pressed", sel.indexOf(wt) >= 0 ? "true" : "false"); show();
      } }, [h("b", null, "Κάρτα " + wt), h("span", { "class": "bg-binary-mnums" }, nums.join(" "))]);
      cards.appendChild(b);
    });
    function show() {
      out.innerHTML = "";
      if (!sel.length) { out.textContent = "Δεν διάλεξες καμία κάρτα. Ο αριθμός σου δεν μπορεί να είναι από το 1 έως το " + lim + "."; return; }
      var s = 0; sel.sort(function (a, b) { return b - a; }); sel.forEach(function (x) { s += x; });
      BG.add(out, ["Ο αριθμός σου είναι ", h("b", null, sel.join(" + ") + " = " + s), ". ", h("br"), "Το πρώτο νούμερο κάθε κάρτας είναι μια δύναμη του 2: 1, 2, 4, 8, 16. Οι κάρτες που διάλεξες είναι τα «ψηφία 1» του δυαδικού ", h("b", { "class": "bg-binary-code" }, bin(s, NB)), "."]);
    }
    show();
  }

  /* 4. Δεκαεξαδικό */
  var HEXD = "0123456789ABCDEF";
  function hexTab(p) {
    var st = [0, 0, 0, 0, 0, 0, 0, 0], row = h("div", { "class": "bg-binary-cards bg-binary-bytes" }), btns = [];
    var info = h("p", { "class": "bg-binary-info" });
    p.appendChild(h("p", { "class": "bg-src" }, "8 διακόπτες = ένα byte. Κάθε τετράδα διακοπτών είναι ένα δεκαεξαδικό ψηφίο."));
    [128, 64, 32, 16, 8, 4, 2, 1].forEach(function (w, i) {
      var b = h("button", { type: "button", "class": "bg-binary-card" + (i === 4 ? " bg-binary-gap" : ""), "aria-label": "διακόπτης " + w, onclick: function () { st[i] = st[i] ? 0 : 1; draw(); } }, [
        h("span", { "class": "bg-binary-num" }, String(w)), h("span", { "class": "bg-binary-bit" }, "0")]);
      btns.push(b); row.appendChild(b);
    });
    p.appendChild(row); p.appendChild(info);
    function nib(a) { return a[0] * 8 + a[1] * 4 + a[2] * 2 + a[3]; }
    function draw() {
      st.forEach(function (v, i) { btns[i].className = "bg-binary-card" + (v ? " bg-binary-up" : "") + (i === 4 ? " bg-binary-gap" : ""); btns[i].lastChild.textContent = v ? "1" : "0"; });
      var hi = nib(st.slice(0, 4)), lo = nib(st.slice(4)), n = hi * 16 + lo;
      info.innerHTML = "";
      BG.add(info, ["Δυαδικός: ", h("b", { "class": "bg-binary-code" }, bin(hi, 4) + " " + bin(lo, 4)), h("br"), "Δεκαεξαδικός: ", h("b", { "class": "bg-binary-code" }, HEXD.charAt(hi) + HEXD.charAt(lo)), " (" + hi + " → " + HEXD.charAt(hi) + ", " + lo + " → " + HEXD.charAt(lo) + ")", h("br"), "Δεκαδικός: ", h("b", null, String(n)), "  (" + hi + " · 16 + " + lo + ")"]);
    }
    draw();
    var tb = h("tbody"), i;
    for (i = 0; i < 16; i++) tb.appendChild(h("tr", null, [h("td", null, String(i)), h("td", { "class": "bg-mono" }, bin(i, 4)), h("td", { "class": "bg-binary-hexd" }, HEXD.charAt(i))]));
    p.appendChild(h("details", { "class": "bg-binary-det" }, [h("summary", null, "Πίνακας 0 – 15"), h("table", { "class": "bg-tbl" }, [h("thead", null, h("tr", null, [h("th", null, "Δεκαδικός"), h("th", null, "Δυαδικός"), h("th", null, "Δεκαεξαδικός")])), tb])]));
    var rgb = [200, 80, 40], sw = h("div", { "class": "bg-binary-swatch", "aria-hidden": "true" }), code = h("p", { "class": "bg-binary-code2" });
    var sl = ["Κόκκινο (R)", "Πράσινο (G)", "Μπλε (B)"].map(function (nm, k) {
      var rg = h("input", { type: "range", min: "0", max: "255", value: String(rgb[k]), "aria-label": nm, oninput: function () { rgb[k] = parseInt(rg.value, 10); color(); } });
      return h("label", { "class": "bg-binary-sl" }, [nm + " ", rg]);
    });
    p.appendChild(h("h4", { "class": "bg-binary-h" }, "Χρώματα με δεκαεξαδικό"));
    p.appendChild(h("p", null, "Στις ιστοσελίδες τα χρώματα γράφονται με δεκαεξαδικό: #RRGGBB (δύο ψηφία για κάθε χρώμα, από 00 έως FF)."));
    p.appendChild(h("div", { "class": "bg-binary-color" }, [h("div", null, sl), sw])); p.appendChild(code);
    function hx(n) { return HEXD.charAt(Math.floor(n / 16)) + HEXD.charAt(n % 16); }
    function color() { var c = "#" + hx(rgb[0]) + hx(rgb[1]) + hx(rgb[2]); sw.style.backgroundColor = c; code.textContent = c + "   (" + rgb[0] + " → " + hx(rgb[0]) + ", " + rgb[1] + " → " + hx(rgb[1]) + ", " + rgb[2] + " → " + hx(rgb[2]) + ")"; }
    color();
  }

  var all = { kartes: ["Κάρτες", kartes], metatropi: ["Μετατροπή", metatropi], magiko: ["Μαγικές κάρτες", magiko], hex: ["Δεκαεξαδικό", hexTab] };
  var want = opt.tab ? String(opt.tab).split(",") : ["kartes", "metatropi", "magiko", "hex"];
  if (want.length === 1 && all[want[0]]) { all[want[0]][1](root); return {}; }
  BG.tabs(root, want.filter(function (k) { return all[k]; }).map(function (k) { return { title: all[k][0], build: all[k][1] }; }));
  return {};
});
