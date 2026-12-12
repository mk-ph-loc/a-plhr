/* eng-ai.js · μηχανή «ai»: εκπαιδεύω και δοκιμάζω ένα μικρό μοντέλο αναγνώρισης εικόνων (Ενότητα 7).
   mode=ekpaidefsi (Ώρα 23): 4 στάδια — εικόνες σε κατηγορίες (σύνολο δεδομένων εκπαίδευσης), Train Model, εξαγωγή, δοκιμή
   mode=elegxos    (Ώρα 24): σύνολο δεδομένων δοκιμής 10 εικόνων, ποσοστό επιτυχίας, «με ποικιλία» ή «μονόπλευρα» δεδομένα (μεροληψία)
   Δεδομένα: ai-kartes {classes, cards: [[id, κατηγορία, φως, ζεστό]], pool, test, sets}. Οι εικόνες ζωγραφίζονται εδώ (SVG).
   Μοντέλο: κοντινότερο «κέντρο» κάθε κατηγορίας (μαθαίνει από τα παραδείγματα, όχι από κανόνες). */
BG.engine("ai", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, NS = "http://www.w3.org/2000/svg";
  var CL = data.classes || [], CARDS = {}, i;
  (data.cards || []).forEach(function (c) { if (c && c.length >= 4) CARDS[c[0]] = { id: c[0], c: c[1], f: c[2], z: c[3] }; });
  function list(ids) { return (ids || []).map(function (id) { return CARDS[id]; }).filter(function (x) { return !!x; }); }
  var POOL = list(data.pool), TEST = list(data.test), SETS = data.sets || {};
  if (CL.length < 2 || !POOL.length || !TEST.length) return BG.msg(root, "Δεν υπάρχουν ακόμη εικόνες για τη δραστηριότητα.");
  var CLS_COL = ["#BF9000", "#1F4E79", "#C55A11", "#548235"];

  /* ---------- εικόνα από αριθμούς ---------- */
  function mix(a, b, t) {
    function p(s, k) { return parseInt(s.substr(1 + 2 * k, 2), 16); }
    var out = "#", k, v;
    for (k = 0; k < 3; k++) { v = Math.round(p(a, k) + (p(b, k) - p(a, k)) * t); out += (v < 16 ? "0" : "") + v.toString(16); }
    return out;
  }
  function el(tag, a) { var e = document.createElementNS(NS, tag), k; for (k in a) if (a.hasOwnProperty(k)) e.setAttribute(k, a[k]); return e; }
  var gid = 0;
  function pic(card, size) {
    var f = card.f / 100, z = card.z / 100, s = el("svg", { viewBox: "0 0 100 70", width: size || 96, height: Math.round((size || 96) * 0.7), role: "img", "aria-label": "εικόνα " + card.id });
    var seed = 0; for (var j = 0; j < card.id.length; j++) seed += card.id.charCodeAt(j) * (j + 7);
    var top = mix("#0b1736", "#5fb2ee", f), bottom = mix(top, "#f59e0b", z * 0.95), id = "bg-ai-g" + (++gid);
    var defs = el("defs", {}), g = el("linearGradient", { id: id, x1: 0, y1: 0, x2: 0, y2: 1 });
    g.appendChild(el("stop", { offset: "0", "stop-color": top })); g.appendChild(el("stop", { offset: "1", "stop-color": bottom }));
    defs.appendChild(g); s.appendChild(defs);
    s.appendChild(el("rect", { x: 0, y: 0, width: 100, height: 70, fill: "url(#" + id + ")" }));
    if (card.f < 30) {
      for (var k = 0; k < 8; k++) s.appendChild(el("circle", { cx: (seed * (k + 3) * 7) % 100, cy: (seed * (k + 5) * 3) % 38 + 2, r: 0.9, fill: "#fff" }));
      s.appendChild(el("circle", { cx: 20 + seed % 60, cy: 14, r: 6, fill: "#f1f5f9" }));
      s.appendChild(el("circle", { cx: 23 + seed % 60, cy: 12, r: 5.5, fill: top }));
    } else {
      var sy = 50 - 38 * Math.max(0, f - z * 0.6) - 4, sc = mix("#fde047", "#f97316", z);
      s.appendChild(el("circle", { cx: 25 + seed % 50, cy: Math.max(8, Math.min(52, sy)), r: 7, fill: sc }));
    }
    if (seed % 3 === 0) s.appendChild(el("ellipse", { cx: 30 + seed % 40, cy: 24, rx: 14, ry: 4, fill: mix("#ffffff", top, 0.45), opacity: 0.8 }));
    var land = mix("#0f172a", seed % 2 ? "#3f7d3a" : "#2b6cb0", Math.max(0.15, f));
    s.appendChild(el("path", { d: seed % 2 ? "M0 52 Q25 44 50 52 T100 50 V70 H0Z" : "M0 54 H100 V70 H0Z", fill: land }));
    return s;
  }

  /* ---------- μοντέλο ---------- */
  function train(cards) {
    var sum = {}, n = {}, m = {};
    cards.forEach(function (c) { var k = c.lab === undefined ? c.c : c.lab; sum[k] = sum[k] || [0, 0]; sum[k][0] += c.f; sum[k][1] += c.z; n[k] = (n[k] || 0) + 1; });
    for (var k in sum) if (sum.hasOwnProperty(k)) m[k] = [sum[k][0] / n[k], sum[k][1] / n[k]];
    return m;
  }
  function predict(m, card) {   /* → {k, p: [ποσοστό ανά κατηγορία]} */
    var d = [], tot = 0, best = -1, bd = 1e9, k;
    for (k = 0; k < CL.length; k++) {
      if (!m[k]) { d.push(0); continue; }
      var dist = Math.sqrt(Math.pow(card.f - m[k][0], 2) + Math.pow(card.z - m[k][1], 2));
      if (dist < bd) { bd = dist; best = k; }
      var w = 1 / Math.pow(dist + 4, 2); d.push(w); tot += w;
    }
    return { k: best, p: d.map(function (w) { return tot ? Math.round(w / tot * 100) : 0; }) };
  }
  function bars(res) {
    var box = h("div", { "class": "bg-ai-bars" });
    CL.forEach(function (name, k) {
      box.appendChild(h("div", { "class": "bg-ai-bar" + (k === res.k ? " bg-ai-best" : "") }, [
        h("span", { "class": "bg-ai-bname" }, name),
        h("span", { "class": "bg-ai-btrack" }, h("span", { "class": "bg-ai-bfill", style: "width:" + res.p[k] + "%;background:" + CLS_COL[k % 4] })),
        h("span", { "class": "bg-ai-bpc" }, res.p[k] + "%")]));
    });
    return box;
  }
  function stages(n) {
    var ol = h("ol", { "class": "bg-ai-stages" });
    ["Εισαγωγή Δεδομένων Εκπαίδευσης", "Εκπαίδευση-Ανάπτυξη Μοντέλου", "Εξαγωγή του Μοντέλου", "Δοκιμή με νέα δεδομένα"].forEach(function (s, j) {
      ol.appendChild(h("li", { "class": j < n ? "bg-ai-past" : j === n ? "bg-ai-cur" : "" }, s));
    });
    return ol;
  }

  /* ================= Ώρα 23 ================= */
  function ekpaidefsi() {
    var lab = {}, sel = null, model = null, stage = 0, tested = {}, right = 0;
    function draw() {
      root.innerHTML = "";
      root.appendChild(stages(stage));
      if (stage === 0) step1(); else if (stage === 1) step2(); else if (stage === 2) step3(); else step4();
    }
    function step1() {
      root.appendChild(h("p", { "class": "bg-quiz-text" }, "Βάλε τις εικόνες σε κατηγορίες: πάτησε μια εικόνα και μετά την κατηγορία της (μεταφόρτωση, upload). Χρειάζονται τουλάχιστον 2 εικόνες σε κάθε κατηγορία."));
      var folder = root.appendChild(h("div", { "class": "bg-ai-folder", "aria-label": "φάκελος εικόνων" }));
      var bins = root.appendChild(h("div", { "class": "bg-ai-bins" }));
      var counts = [], total = 0;
      CL.forEach(function (name, k) {
        var body = h("div", { "class": "bg-ai-binbody" });
        bins.appendChild(h("div", { "class": "bg-ai-bin", role: "button", tabindex: "0", style: "border-color:" + CLS_COL[k % 4], onclick: function () { put(k); },
          onkeydown: function (e) { if (e.keyCode === 13 || e.keyCode === 32) { e.preventDefault(); put(k); } } },
          [h("div", { "class": "bg-ai-binname", style: "color:" + CLS_COL[k % 4] }, name), body]));
        counts.push(0);
        POOL.forEach(function (c) { if (lab[c.id] === k) { body.appendChild(thumb(c, 44)); counts[k]++; total++; } });
        body.appendChild(h("div", { "class": "bg-ai-cnt" }, counts[k] + (counts[k] === 1 ? " εικόνα" : " εικόνες")));
      });
      POOL.forEach(function (c) {
        if (lab[c.id] !== undefined) return;
        folder.appendChild(h("button", { type: "button", "class": "bg-ai-card" + (sel === c.id ? " bg-on" : ""), "aria-pressed": sel === c.id ? "true" : "false",
          onclick: function () { sel = sel === c.id ? null : c.id; draw(); } }, pic(c, 88)));
      });
      if (!folder.children.length) folder.appendChild(h("p", { "class": "bg-src" }, "Ο φάκελος άδειασε."));
      root.appendChild(h("p", { "class": "bg-ai-total" }, "Σύνολο δεδομένων εκπαίδευσης: " + total + " εικόνες"));
      var ok = counts.every(function (n) { return n >= 2; });
      root.appendChild(h("button", { type: "button", "class": "bg-b", disabled: !ok, onclick: function () { stage = 1; draw(); } }, "Train Model"));
      root.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { lab = {}; sel = null; draw(); } }, "Άδειασμα κατηγοριών"));
      function put(k) { if (sel === null) return; lab[sel] = k; sel = null; draw(); }
    }
    function thumb(c, s) {
      return h("button", { type: "button", "class": "bg-ai-thumb", title: "πάτησέ με για να γυρίσω στον φάκελο", "aria-label": "βγάλε την εικόνα " + c.id,
        onclick: function (e) { if (sel !== null) return; e.stopPropagation(); delete lab[c.id]; draw(); } }, pic(c, s));
    }
    function step2() {
      root.appendChild(h("p", { "class": "bg-quiz-text" }, "Το νευρωνικό δίκτυο μαθαίνει από τα παραδείγματα…"));
      var bar = h("span", { "class": "bg-ai-bfill", style: "width:0%;background:#7a2e4f" });
      root.appendChild(h("div", { "class": "bg-ai-train" }, h("span", { "class": "bg-ai-btrack" }, bar)));
      var p = 0, t = setInterval(function () {
        p += 20; bar.style.width = p + "%";
        if (p >= 100) {
          clearInterval(t);
          model = train(POOL.filter(function (c) { return lab[c.id] !== undefined; }).map(function (c) { return { f: c.f, z: c.z, lab: lab[c.id] }; }));
          stage = 2; draw();
        }
      }, 150);
    }
    function step3() {
      root.appendChild(h("p", { "class": "bg-quiz-text" }, "Η εκπαίδευση τελείωσε. Στο Teachable Machine τώρα ανεβάζουμε το μοντέλο στο νέφος και παίρνουμε σύνδεσμο. Εδώ το μοντέλο μένει στη σελίδα."));
      root.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () { stage = 3; draw(); } }, "Εξαγωγή μοντέλου → Δοκιμή"));
      root.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { stage = 0; model = null; draw(); } }, "Πίσω στις κατηγορίες"));
    }
    function step4() {
      root.appendChild(h("p", { "class": "bg-quiz-text" }, "Δοκίμασε το μοντέλο με νέες εικόνες, που δεν είδε στην εκπαίδευση. Πάτησε μια εικόνα."));
      var grid = root.appendChild(h("div", { "class": "bg-ai-folder" }));
      var outBox = root.appendChild(h("div", { "class": "bg-ai-out", "aria-live": "polite" }));
      var sc = root.appendChild(h("div", { "class": "bg-score" }));
      TEST.forEach(function (c) {
        grid.appendChild(h("button", { type: "button", "class": "bg-ai-card" + (tested[c.id] === true ? " bg-ai-ok" : tested[c.id] === false ? " bg-ai-no" : ""), onclick: function () {
          var r = predict(model, c), ok = r.k === c.c;
          if (tested[c.id] === undefined) { tested[c.id] = ok; if (ok) right++; }
          this.className = "bg-ai-card " + (ok ? "bg-ai-ok" : "bg-ai-no");
          outBox.innerHTML = "";
          outBox.appendChild(h("div", { "class": "bg-ai-big" }, pic(c, 150)));
          outBox.appendChild(bars(r));
          var fb = outBox.appendChild(h("div", { "class": "bg-fb" }));
          BG.fb(fb, ok, "Το μοντέλο λέει: " + CL[r.k] + ". Η εικόνα είναι: " + CL[c.c] + "." + (ok ? "" : " Ίσως χρειάζονται περισσότερες και διαφορετικές εικόνες εκπαίδευσης."));
          var n = 0; for (var k in tested) if (tested.hasOwnProperty(k)) n++;
          sc.textContent = "Δοκιμάστηκαν " + n + " από " + TEST.length + " · σωστές: " + right;
          if (n === TEST.length) api.done(right, TEST.length);
        } }, pic(c, 88)));
      });
      root.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { stage = 0; model = null; tested = {}; right = 0; draw(); } }, "Ξανά από την αρχή (άλλες κατηγορίες)"));
    }
    draw();
  }

  /* ================= Ώρα 24 ================= */
  function elegxos() {
    var NAMES = { poikilia: "Α. Δεδομένα με ποικιλία", monopleura: "Β. Μονόπλευρα δεδομένα" };
    var keys = ["poikilia", "monopleura"].filter(function (k) { return SETS[k] && SETS[k].length; });
    if (!keys.length) keys = ["_pool"];
    var res = {};
    function draw(which) {
      root.innerHTML = "";
      root.appendChild(h("p", { "class": "bg-quiz-text" }, "Διάλεξε με ποιες εικόνες εκπαιδεύτηκε το μοντέλο. Μετά δοκίμασέ το με 10 νέες εικόνες (σύνολο δεδομένων δοκιμής) και βρες το ποσοστό επιτυχίας."));
      var row = root.appendChild(h("div", { "class": "bg-row" }));
      keys.forEach(function (k) {
        row.appendChild(h("button", { type: "button", "class": "bg-b2" + (k === which ? " bg-on" : ""), onclick: function () { draw(k); } }, NAMES[k] || "Εικόνες εκπαίδευσης"));
      });
      if (!which) return;
      var trainSet = which === "_pool" ? POOL : list(SETS[which]);
      var box = root.appendChild(h("div", { "class": "bg-ai-bins" }));
      CL.forEach(function (name, k) {
        var these = trainSet.filter(function (c) { return c.c === k; });
        box.appendChild(h("div", { "class": "bg-ai-bin bg-ai-static", style: "border-color:" + CLS_COL[k % 4] }, [
          h("div", { "class": "bg-ai-binname", style: "color:" + CLS_COL[k % 4] }, name + " (" + these.length + ")"),
          h("div", { "class": "bg-ai-binbody" }, these.map(function (c) { return pic(c, 44); }))]));
      });
      root.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () { test(which, trainSet); } }, "Δοκιμή με 10 νέες εικόνες"));
      root.appendChild(h("div", { "class": "bg-ai-res" }));
    }
    function test(which, trainSet) {
      var m = train(trainSet), right = 0, holder = root.querySelector(".bg-ai-res");
      holder.innerHTML = "";
      var tb = h("tbody");
      TEST.forEach(function (c, j) {
        var r = predict(m, c), ok = r.k === c.c; if (ok) right++;
        tb.appendChild(h("tr", { "class": ok ? "bg-yes" : "bg-no" }, [h("td", null, String(j + 1)), h("td", null, pic(c, 56)), h("td", null, CL[c.c]), h("td", null, CL[r.k]), h("td", null, ok ? "✔ σωστά" : "✘ λάθος")]));
      });
      holder.appendChild(h("table", { "class": "bg-tbl bg-ai-tbl" }, [h("thead", null, h("tr", null, [h("th", null, "#"), h("th", null, "Εικόνα"), h("th", null, "Είναι"), h("th", null, "Το μοντέλο λέει"), h("th", null, "")])), tb]));
      var f = h("input", { type: "text", inputmode: "numeric", "class": "bg-field", size: 4 }), fb = h("div", { "class": "bg-fb" });
      holder.appendChild(h("div", { "class": "bg-row" }, ["Μέτρησε τις σωστές. Ποσοστό επιτυχίας: ", f, " % ",
        h("button", { type: "button", "class": "bg-b", onclick: function () {
          var r = BG.check({ t: "num", a: right * 10 }, String(f.value).replace("%", ""));
          BG.fb(fb, r.ok, (r.ok ? "" : "Σωστές " + right + " από 10 → " + right + " × 10 = " + (right * 10) + "%. ") + moral(which, right));
          res[which] = right;
          if (r.ok) api.done(1, 1);
        } }, "Έλεγχος")]));
      holder.appendChild(fb);
    }
    function moral(which, right) {
      if (which === "monopleura") return "Στην εκπαίδευση υπήρχαν λίγες εικόνες λυκόφωτος/χαραυγής και μόνο φωτεινές. Γι' αυτό το μοντέλο μπερδεύει το σκοτεινό λυκόφως με τη νύχτα: μεροληψία. Τη διορθώνω με περισσότερες και διαφορετικές εικόνες.";
      if (which === "poikilia") return "Με περισσότερες και διαφορετικές εικόνες το μοντέλο κάνει λιγότερα λάθη. Δεν είναι όμως τέλειο: " + (10 - right) + " λάθη στις 10." + (res.monopleura === undefined ? " Δοκίμασε και το Β." : "");
      return "";
    }
    draw(null);
  }

  var run = opt.mode === "elegxos" ? elegxos : ekpaidefsi;
  run();
  return { reset: run };
});
