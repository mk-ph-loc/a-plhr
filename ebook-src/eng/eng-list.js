/* eng-list.js · μηχανή «list»: λίστες όπως στο Scratch (Ενότητα 6). Ο δείκτης ξεκινά από το 1.
   mode=vasika      (Ώρα 19): πρόσθεσε, στοιχείο, μήκος + «Ρώτα με» (δείκτης, στοιχείο, μήκος)
   mode=leitourgies (Ώρα 20): διάγραψε, βάλε, αντικατάστησε, περιέχει + διάσχιση/αντιστροφή βήμα-βήμα
   opt: seed. Δεδομένα (προαιρετικά): data.list = {name, items}. Προεπιλογή: «Οι φίλοι μου» (Βιβλίο σελ. 64). */
BG.engine("list", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, rng = BG.rng(opt.seed);
  var SRC = (data.list && data.list.items && data.list.items.length) ? data.list : { name: "Οι φίλοι μου", items: ["Φανή", "Εβελίνα", "Βανέσα", "Ηλέκτρα", "Οδυσσέας"] };
  var NAME = SRC.name;

  function txt(v, w) { return h("input", { type: "text", "class": "bg-field bg-list-in", value: v === undefined ? "" : String(v), size: w || 8, maxlength: 20 }); }
  function clean(s) { return String(s).replace(/^\s+|\s+$/g, "").slice(0, 20); }
  function idx(el, n) {   /* δείκτης 1…n (ακέραιος), αλλιώς null */
    var v = BG.num(el.value);
    return (isNaN(v) || v !== Math.round(v) || v < 1 || v > n) ? null : v;
  }

  /* ---------- οθόνη λίστας (όπως στο Scratch) ---------- */
  function Monitor(parent, title) {
    var box = parent.appendChild(h("div", { "class": "bg-list-mon" }));
    box.appendChild(h("div", { "class": "bg-list-title" }, title));
    var body = box.appendChild(h("ol", { "class": "bg-list-rows", "aria-live": "polite" }));
    var foot = box.appendChild(h("div", { "class": "bg-list-foot" }));
    function draw(items, marks) {
      marks = marks || {};
      body.innerHTML = "";
      if (!items.length) body.appendChild(h("li", { "class": "bg-list-empty" }, "(άδεια)"));
      items.forEach(function (it, i) {
        body.appendChild(h("li", { "class": marks[i + 1] ? "bg-list-" + marks[i + 1] : "" }, [h("span", { "class": "bg-list-i" }, String(i + 1)), h("span", { "class": "bg-list-v" }, it)]));
      });
      foot.textContent = "μήκος " + items.length;
    }
    return { draw: draw };
  }
  function block(kids, onclick) {   /* μπλοκ-κουμπί: κείμενο + πεδία, «▶» το εκτελεί */
    var row = h("div", { "class": "bg-list-blk" }, kids);
    row.appendChild(h("button", { type: "button", "class": "bg-b2 bg-list-go", onclick: onclick, "aria-label": "εκτέλεσε" }, "▶"));
    return row;
  }

  /* ================= Ώρα 19 ================= */
  function vasika() {
    root.innerHTML = "";
    var L = SRC.items.slice(), score = 0, asked = 0;
    root.appendChild(h("p", { "class": "bg-quiz-text" }, "Πάτησε «▶» σε ένα μπλοκ για να το εκτελέσεις. Η αρίθμηση των δεικτών ξεκινάει από το 1."));
    var cols = root.appendChild(h("div", { "class": "bg-list-cols" }));
    var left = cols.appendChild(h("div", { "class": "bg-list-left" }));
    var mon = Monitor(cols, NAME);
    var fAdd = txt("Αθηνά"), fGet = txt(3, 3);
    left.appendChild(block(["πρόσθεσε ", fAdd, " στη λίστα " + NAME], function () {
      var v = clean(fAdd.value);
      if (!v) return out(false, "Γράψε πρώτα ένα στοιχείο.");
      if (L.length >= 12) return out(false, "Για τη δοκιμή φτάνουν 12 στοιχεία. Πάτησε «Από την αρχή».");
      L.push(v); var m = {}; m[L.length] = "new"; mon.draw(L, m);
      out(true, "«" + v + "» μπήκε στο τέλος, στη θέση " + L.length + ". Το μήκος της λίστας έγινε " + L.length + ".");
    }));
    left.appendChild(block(["στοιχείο ", fGet, " της λίστας " + NAME], function () {
      var k = BG.num(fGet.value);
      if (isNaN(k) || k !== Math.round(k)) return out(false, "Ο δείκτης είναι ακέραιος αριθμός.");
      if (k < 1 || k > L.length) return out(false, "Δεν υπάρχει θέση " + k + ". Οι δείκτες πάνε από 1 έως " + L.length + " (το μήκος).");
      var m = {}; m[k] = "hit"; mon.draw(L, m);
      out(true, "στοιχείο " + k + " → «" + L[k - 1] + "»");
    }));
    left.appendChild(block(["μήκος της λίστας " + NAME], function () { mon.draw(L); out(true, "μήκος → " + L.length + " (τόσα στοιχεία έχει η λίστα)"); }));
    var fb = left.appendChild(h("div", { "class": "bg-fb" }));
    left.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { L = SRC.items.slice(); mon.draw(L); fb.className = "bg-fb"; fb.innerHTML = ""; } }, "Από την αρχή"));
    function out(ok, t) { if (ok) { fb.className = "bg-fb bg-list-out"; fb.textContent = t; } else BG.fb(fb, false, t); }

    /* «Ρώτα με»: ερωτήσεις πάνω στην τρέχουσα λίστα */
    var qa = root.appendChild(h("div", { "class": "bg-list-quiz" }));
    qa.appendChild(h("p", { "class": "bg-boxtitle" }, "Ρώτα με"));
    var qText = qa.appendChild(h("p", { "class": "bg-quiz-text" })), fAns = txt("", 10), qfb, cur = null;
    qa.appendChild(h("div", { "class": "bg-row" }, [fAns,
      h("button", { type: "button", "class": "bg-b", onclick: check }, "Έλεγχος"),
      h("button", { type: "button", "class": "bg-b2", onclick: ask }, "Νέα ερώτηση")]));
    qfb = qa.appendChild(h("div", { "class": "bg-fb" }));
    var qs = qa.appendChild(h("div", { "class": "bg-score" }));
    fAns.onkeydown = function (e) { if (e.keyCode === 13) check(); };
    function ask() {
      var n = L.length, k = 1 + Math.floor(rng() * n), t = Math.floor(rng() * 4);
      if (t === 0) cur = { q: "Ποιο στοιχείο έχει δείκτη " + k + ";", a: L[k - 1] };
      else if (t === 1) {
        var j = 0; while (j < 10 && L.indexOf(L[k - 1]) !== k - 1) { k = 1 + Math.floor(rng() * n); j++; }
        cur = { q: "Ποιος είναι ο δείκτης του στοιχείου «" + L[k - 1] + "»;", a: L.indexOf(L[k - 1]) + 1 };
      }
      else if (t === 2) cur = { q: "Πόσο είναι το μήκος της λίστας;", a: n };
      else cur = { q: "Προσθέτω ένα νέο στοιχείο με το «πρόσθεσε». Ποιος θα είναι ο δείκτης του;", a: n + 1 };
      qText.textContent = cur.q; fAns.value = ""; qfb.className = "bg-fb"; qfb.innerHTML = "";
      mon.draw(L);
    }
    function check() {
      if (!cur) return;
      var r = BG.check({ t: "fill", a: cur.a }, fAns.value);
      asked++; if (r.ok) score++;
      BG.fb(qfb, r.ok, r.ok ? "" : "Σωστή απάντηση: " + r.right + ". Κοίτα τη λίστα δεξιά.");
      qs.textContent = "Σωστές: " + score + " από " + asked;
      if (asked === 5) api.done(score, 5);
      cur = null;
    }
    mon.draw(L); ask();
  }

  /* ================= Ώρα 20 ================= */
  function leitourgies() {
    root.innerHTML = "";
    root.appendChild(h("h4", { "class": "bg-list-h" }, "1. Λειτουργίες σε λίστα"));
    ops(root.appendChild(h("div")));
    root.appendChild(h("h4", { "class": "bg-list-h" }, "2. Διάσχιση και αντιστροφή, βήμα-βήμα"));
    reverse(root.appendChild(h("div")));
  }
  function ops(el) {
    var L = SRC.items.slice();
    el.appendChild(h("p", { "class": "bg-quiz-text" }, "Εκτέλεσε ένα μπλοκ και δες τι αλλάζει. Πρόσεξε τους δείκτες και το μήκος."));
    var cols = el.appendChild(h("div", { "class": "bg-list-cols" }));
    var left = cols.appendChild(h("div", { "class": "bg-list-left" }));
    var mon = Monitor(cols, NAME);
    var fDel = txt(2, 3), fIns = txt("Αθηνά"), fInsK = txt(1, 3), fRepK = txt(3, 3), fRep = txt("Μυρσίνη"), fHas = txt("Βανέσα"), fAdd = txt("Ζωή");
    var before = h("p", { "class": "bg-src" });
    function snap() { before.textContent = "Πριν: " + (L.length ? L.join(", ") : "(άδεια)") + " · μήκος " + L.length; }
    left.appendChild(block(["διάγραψε ", fDel, " από λίστα " + NAME], function () {
      var k = idx(fDel, L.length);
      if (k === null) return bad("Δεν υπάρχει αυτή η θέση. Οι δείκτες πάνε από 1 έως " + L.length + ".");
      snap(); var v = L.splice(k - 1, 1)[0]; mon.draw(L);
      good("Βγήκε το «" + v + "» από τη θέση " + k + ". Τα επόμενα ανέβηκαν μία θέση. Μήκος: " + L.length + ".");
    }));
    left.appendChild(block(["βάλε ", fIns, " στη θέση ", fInsK, " της λίστας " + NAME], function () {
      var v = clean(fIns.value), k = idx(fInsK, L.length + 1);
      if (!v) return bad("Γράψε πρώτα ένα στοιχείο.");
      if (k === null) return bad("Η θέση πρέπει να είναι από 1 έως " + (L.length + 1) + ".");
      if (L.length >= 12) return bad("Για τη δοκιμή φτάνουν 12 στοιχεία.");
      snap(); L.splice(k - 1, 0, v); var m = {}; m[k] = "new"; mon.draw(L, m);
      good("Το «" + v + "» μπήκε στη θέση " + k + ". Τα επόμενα πήγαν μία θέση πιο κάτω. Μήκος: " + L.length + ".");
    }));
    left.appendChild(block(["αντικατάστησε στοιχείο ", fRepK, " της λίστας με ", fRep], function () {
      var v = clean(fRep.value), k = idx(fRepK, L.length);
      if (!v) return bad("Γράψε πρώτα ένα στοιχείο.");
      if (k === null) return bad("Δεν υπάρχει αυτή η θέση. Οι δείκτες πάνε από 1 έως " + L.length + ".");
      snap(); var old = L[k - 1]; L[k - 1] = v; var m = {}; m[k] = "rep"; mon.draw(L, m);
      good("Στη θέση " + k + " το «" + old + "» έγινε «" + v + "». Το μήκος δεν άλλαξε: " + L.length + ".");
    }));
    left.appendChild(block(["η λίστα " + NAME + " περιέχει ", fHas, ";"], function () {
      var v = clean(fHas.value), k = -1, i;
      for (i = 0; i < L.length; i++) if (BG.norm(L[i]) === BG.norm(v)) { k = i + 1; break; }
      var m = {}; if (k > 0) m[k] = "hit"; mon.draw(L, m); before.textContent = "";
      good("περιέχει «" + v + "» → " + (k > 0 ? "αληθές" : "ψευδές"));
    }));
    left.appendChild(block(["πρόσθεσε ", fAdd, " στη λίστα " + NAME], function () {
      var v = clean(fAdd.value);
      if (!v) return bad("Γράψε πρώτα ένα στοιχείο.");
      if (L.length >= 12) return bad("Για τη δοκιμή φτάνουν 12 στοιχεία.");
      snap(); L.push(v); var m = {}; m[L.length] = "new"; mon.draw(L, m);
      good("Το «" + v + "» μπήκε στο τέλος, στη θέση " + L.length + ".");
    }));
    var fb = left.appendChild(h("div", { "class": "bg-fb" }));
    left.appendChild(before);
    left.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { L = SRC.items.slice(); mon.draw(L); fb.className = "bg-fb"; fb.innerHTML = ""; before.textContent = ""; } }, "Από την αρχή"));
    function good(t) { fb.className = "bg-fb bg-list-out"; fb.textContent = t; }
    function bad(t) { BG.fb(fb, false, t); }
    mon.draw(L);
  }
  function reverse(el) {
    var A = SRC.items.slice(), R, pos, done;
    el.appendChild(h("p", { "class": "bg-quiz-text" }, "Φτιάχνουμε τη λίστα «Αντίστροφη». Πάτησε «Επόμενο βήμα» και πρόσεξε: κάθε στοιχείο μπαίνει στη θέση 1."));
    var cols = el.appendChild(h("div", { "class": "bg-list-cols" }));
    var left = cols.appendChild(h("div", { "class": "bg-list-left" }));
    var codeBox = left.appendChild(h("div", { "class": "bg-list-code" }));
    var lines = [
      [0, "διάγραψε όλα από Αντίστροφη"],
      [0, "όρισε θέση σε 1"],
      [0, "επανάλαβε (μήκος λίστας " + NAME + ")"],
      [1, "βάλε (στοιχείο (θέση) λίστας " + NAME + ") στη θέση 1 λίστας Αντίστροφη"],
      [1, "άλλαξε θέση κατά 1"]
    ].map(function (l) { return codeBox.appendChild(h("div", { "class": "bg-list-cl bg-list-ind" + l[0] }, l[1])); });
    var st = left.appendChild(h("p", { "class": "bg-list-state", "aria-live": "polite" }));
    var nextB = left.appendChild(h("button", { type: "button", "class": "bg-b", onclick: next }, "Επόμενο βήμα ▶"));
    left.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { while (!done) next(); } }, "Όλα μαζί"));
    left.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: start }, "Από την αρχή"));
    var fb = left.appendChild(h("div", { "class": "bg-fb" }));
    var mons = cols.appendChild(h("div", { "class": "bg-list-mons" }));
    var mA = Monitor(mons, NAME), mR = Monitor(mons, "Αντίστροφη");
    function hl(i) { lines.forEach(function (l, j) { l.className = l.className.replace(" bg-list-now", "") + (j === i ? " bg-list-now" : ""); }); }
    function start() {
      R = []; pos = 1; done = false; nextB.disabled = false; fb.className = "bg-fb"; fb.innerHTML = "";
      hl(1); mA.draw(A); mR.draw(R);
      st.textContent = "θέση = 1 · επαναλήψεις που θα γίνουν = μήκος = " + A.length;
    }
    function next() {
      if (done) return;
      if (pos > A.length) {
        done = true; nextB.disabled = true; hl(-1);
        BG.fb(fb, true, "Τέλος: " + A.length + " επαναλήψεις, όσο το μήκος. Η λίστα «" + NAME + "» έμεινε ίδια: έγινε αντιγραφή, όχι μεταφορά.");
        api.done(1, 1);
        return;
      }
      var v = A[pos - 1]; R.unshift(v);
      var ma = {}, mr = {}; ma[pos] = "hit"; mr[1] = "new";
      mA.draw(A, ma); mR.draw(R, mr); hl(3);
      st.textContent = pos + "η επανάληψη, θέση = " + pos + ": το «" + v + "» μπαίνει στη θέση 1 της Αντίστροφης · μετά θέση = " + (pos + 1);
      pos++;
    }
    start();
  }

  var run = opt.mode === "leitourgies" ? leitourgies : vasika;
  run();
  return { reset: run };
});
