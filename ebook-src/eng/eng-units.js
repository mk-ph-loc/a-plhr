/* eng-units.js · μηχανή «units»: μονάδες μέτρησης (Ώρα 2) και χρόνος λήψης (Ώρα 3).
   opt: mode = bytes (Μετατροπέας, Πόσα χωράνε;, Άσκηση) · xronos (Χρόνος λήψης, Κερδίζει η αργή, Άσκηση) · gen (μόνο Άσκηση)
        h = h02 | h03 (για mode=gen: ποιες γεννήτριες) · seed
   Δεδομένα (gen-units): gen: [{hour, kind, vars}] · kind ∈ conv, bits, fit (h02) · speed, time, slow (h03).
   Οι ασκήσεις χρησιμοποιούν ΜΟΝΟ τιμές από τα vars (τα ελέγχει το vivlio.py για διαρροές ΦΑ/τεστ).
   Συντελεστής 1.000 ανά σκαλί (όπως στο βιβλίο). Είσοδος μαθητή μόνο με textContent. */
BG.engine("units", function (root, opt, data, api) {
  "use strict";
  function stack(host, list) {           /* ενότητες η μία κάτω από την άλλη (χωρίς εσωτερικές καρτέλες) */
    list.forEach(function (it) {
      var sec = host.appendChild(BG.h("section", { "class": "bg-units-sec" }));
      if (list.length > 1) sec.appendChild(BG.h("h3", { "class": "bg-units-sectitle" }, it.title));
      it.build(sec);
    });
  }
  var h = BG.h, rng = BG.rng(opt.seed), mode = opt.mode || "bytes";
  var UNITS = ["bit", "Byte", "KB", "MB", "GB", "TB", "PB"];

  /* ---------- βοηθητικά ---------- */
  function r6(x) { return Math.round(x * 1e6) / 1e6; }
  function th(n) {                                   /* 4000 → «4.000», 2.5 → «2,5» */
    var s = BG.fmt(r6(n)).split(","), i = s[0], out = "";
    while (i.length > 3) { out = "." + i.slice(-3) + out; i = i.slice(0, -3); }
    return i + out + (s[1] ? "," + s[1] : "");
  }
  function pick(a) { return a[Math.floor(rng() * a.length)]; }
  function field(val, label) { return h("input", { type: "text", inputmode: "decimal", "class": "bg-field bg-units-in", value: val, "aria-label": label }); }
  function select(list, val, label) {
    var s = h("select", { "class": "bg-field", "aria-label": label });
    list.forEach(function (u) { s.appendChild(h("option", { value: u }, u)); });
    s.value = val; return s;
  }
  function val(inp) { var v = BG.num(inp.value); return isNaN(v) || v < 0 ? NaN : v; }
  function lines(el, arr) {
    el.innerHTML = "";
    var ol = h("ol", { "class": "bg-units-steps" });
    arr.forEach(function (s) { ol.appendChild(h("li", null, s)); });
    el.appendChild(ol);
  }
  function gens(kind) {
    var g = data.gen instanceof Array ? data.gen : data.gen ? [data.gen] : [];
    for (var i = 0; i < g.length; i++) if (g[i].kind === kind && g[i].vars) return g[i].vars;
    return null;
  }

  /* ---------- Ώρα 2: Μετατροπέας ---------- */
  function convSteps(v, from, to) {
    var a = UNITS.indexOf(from), b = UNITS.indexOf(to), out = [], x = v, i, y;
    if (a === b) return { steps: ["Ίδια μονάδα: δεν αλλάζει τίποτα."], x: v };
    var dir = b > a ? 1 : -1;
    for (i = a; i !== b; i += dir) {
      var big = dir > 0 ? i + 1 : i, f = big === 1 ? 8 : 1000;        /* bit ↔ Byte: 8 · αλλιώς 1.000 */
      y = dir > 0 ? x / f : x * f;
      out.push(th(x) + " " + UNITS[i] + (dir > 0 ? " : " : " · ") + th(f) + " = " + th(y) + " " + UNITS[i + dir]);
      x = r6(y);
    }
    return { steps: out, x: x };
  }
  function converter(p) {
    var inp = field("3", "τιμή"), from = select(UNITS, "GB", "από μονάδα"), to = select(UNITS, "MB", "σε μονάδα");
    var res = h("div", { "class": "bg-score", "aria-live": "polite" }), st = h("div"), fb = h("div", { "class": "bg-fb" });
    p.appendChild(h("p", null, "Γράψε έναν αριθμό, διάλεξε μονάδες και πάτησε «Μετατροπή»."));
    p.appendChild(h("div", { "class": "bg-row" }, [inp, from, h("span", null, "→"), to,
      h("button", { type: "button", "class": "bg-b", onclick: go }, "Μετατροπή")]));
    p.appendChild(fb); p.appendChild(res); p.appendChild(st);
    p.appendChild(h("p", { "class": "bg-note" }, "Από μεγάλη σε μικρή μονάδα: · 1.000 (από Byte σε bit: · 8). Από μικρή σε μεγάλη: : 1.000 (από bit σε Byte: : 8)."));
    function go() {
      var v = val(inp);
      if (isNaN(v)) { BG.fb(fb, false, "Γράψε έναν αριθμό, π.χ. 3 ή 2,5."); res.textContent = ""; st.innerHTML = ""; return; }
      fb.className = "bg-fb"; fb.innerHTML = "";
      var r = convSteps(v, from.value, to.value);
      res.textContent = th(v) + " " + from.value + " = " + th(r.x) + " " + to.value;
      lines(st, r.steps);
    }
    go();
  }

  /* ---------- Ώρα 2: Πόσα χωράνε; ---------- */
  function fits(p) {
    var fv = field("4", "μέγεθος αρχείου"), fu = select(["KB", "MB", "GB"], "MB", "μονάδα αρχείου");
    var dv = field("32", "χωρητικότητα"), du = select(["MB", "GB", "TB"], "GB", "μονάδα δίσκου");
    var res = h("div", { "class": "bg-score", "aria-live": "polite" }), st = h("div"), fb = h("div", { "class": "bg-fb" });
    p.appendChild(h("p", null, "Πόσα αρχεία χωράνε σε ένα USB stick, μια κάρτα ή έναν δίσκο;"));
    p.appendChild(h("div", { "class": "bg-row" }, [h("span", null, "Αρχείο:"), fv, fu]));
    p.appendChild(h("div", { "class": "bg-row" }, [h("span", null, "Χωρητικότητα:"), dv, du,
      h("button", { type: "button", "class": "bg-b", onclick: go }, "Υπολογισμός")]));
    p.appendChild(fb); p.appendChild(res); p.appendChild(st);
    function go() {
      var f = val(fv), d = val(dv);
      if (isNaN(f) || isNaN(d) || f === 0) { BG.fb(fb, false, "Γράψε δύο αριθμούς (το αρχείο όχι 0)."); res.textContent = ""; st.innerHTML = ""; return; }
      fb.className = "bg-fb"; fb.innerHTML = "";
      var fi = UNITS.indexOf(fu.value), di = UNITS.indexOf(du.value), steps = [], F = f, D = d, U = fu.value;
      if (di > fi) { var c = convSteps(d, du.value, fu.value); D = c.x; steps.push("Ίδια μονάδα: " + th(d) + " " + du.value + " = " + th(D) + " " + fu.value + "."); }
      else if (fi > di) { var c2 = convSteps(f, fu.value, du.value); F = c2.x; U = du.value; steps.push("Ίδια μονάδα: " + th(f) + " " + fu.value + " = " + th(F) + " " + du.value + "."); }
      else steps.push("Ίδια μονάδα ήδη (" + U + ").");
      var n = Math.floor(r6(D / F));
      steps.push("Διαίρεση: " + th(D) + " : " + th(F) + " = " + th(r6(D / F)) + (r6(D / F) !== n ? " → κρατάμε τα ακέραια: " + th(n) : "") + ".");
      res.textContent = "Χωράνε " + th(n) + " αρχεία.";
      lines(st, steps);
    }
    go();
  }

  /* ---------- Ώρα 3: Χρόνος λήψης ---------- */
  function timeCalc(p) {
    var sv = field("600", "μέγεθος αρχείου"), su = select(["MB", "GB"], "MB", "μονάδα"), sp = field("40", "ταχύτητα σε Mbps");
    var res = h("div", { "class": "bg-score", "aria-live": "polite" }), st = h("div"), fb = h("div", { "class": "bg-fb" });
    var bar = h("div", { "class": "bg-units-bar" }), fill = h("div", { "class": "bg-units-fill" }), lab = h("div", { "class": "bg-progress" }), timer = null;
    bar.appendChild(fill);
    p.appendChild(h("p", null, "Πόση ώρα θέλει ένα αρχείο για να κατέβει;"));
    p.appendChild(h("div", { "class": "bg-row" }, [h("span", null, "Αρχείο:"), sv, su]));
    p.appendChild(h("div", { "class": "bg-row" }, [h("span", null, "Σύνδεση:"), sp, h("span", null, "Mbps"),
      h("button", { type: "button", "class": "bg-b", onclick: go }, "Υπολογισμός")]));
    p.appendChild(fb); p.appendChild(res); p.appendChild(st); p.appendChild(bar); p.appendChild(lab);
    p.appendChild(h("p", { "class": "bg-note" }, "Μικρό b = bit, κεφαλαίο B = Byte. Η μπάρα δείχνει τη λήψη πιο γρήγορα από την πραγματικότητα."));
    function go() {
      if (timer) { clearInterval(timer); timer = null; }
      var s = val(sv), m = val(sp);
      if (isNaN(s) || isNaN(m) || m === 0) { BG.fb(fb, false, "Γράψε μέγεθος και ταχύτητα (όχι 0)."); res.textContent = ""; st.innerHTML = ""; return; }
      fb.className = "bg-fb"; fb.innerHTML = "";
      var MB = su.value === "GB" ? r6(s * 1000) : s, MBps = r6(m / 8), sec = r6(MB / MBps), steps = [];
      steps.push("Ταχύτητα σε MBps: " + th(m) + " : 8 = " + th(MBps) + " MBps.");
      if (su.value === "GB") steps.push("Μέγεθος σε MB: " + th(s) + " GB · 1.000 = " + th(MB) + " MB.");
      steps.push("Χρόνος: " + th(MB) + " : " + th(MBps) + " = " + th(sec) + " δευτερόλεπτα.");
      if (sec >= 60) steps.push("Σε λεπτά: " + th(sec) + " : 60 = " + th(Math.round(sec / 60 * 10) / 10) + " λεπτά.");
      res.textContent = "Χρόνος: " + th(sec) + " δευτερόλεπτα";
      lines(st, steps);
      var t = 0, N = 30;
      fill.style.width = "0%";
      timer = setInterval(function () {
        t++; fill.style.width = Math.round(t / N * 100) + "%";
        lab.textContent = "⬇ " + th(Math.round(sec * t / N)) + " από " + th(sec) + " δευτ.";
        if (t >= N) { clearInterval(timer); timer = null; lab.textContent = "✔ Ολοκληρώθηκε σε " + th(sec) + " δευτ."; }
      }, 100);
    }
    go();
    return { reset: function () { if (timer) clearInterval(timer); } };
  }

  /* ---------- Ώρα 3: Κερδίζει η αργή ---------- */
  function slowest(p) {
    var up = field("10", "ταχύτητα αποστολής"), down = field("100", "ταχύτητα λήψης");
    var res = h("div", { "class": "bg-score", "aria-live": "polite" }), expl = h("p"), fb = h("div", { "class": "bg-fb" });
    var boxA = h("div", { "class": "bg-units-node" }), boxB = h("div", { "class": "bg-units-node" });
    p.appendChild(h("p", null, "Ο αποστολέας στέλνει (μεταφόρτωση) και ο λήπτης κατεβάζει (λήψη). Με ποια ταχύτητα γίνεται η μεταφορά;"));
    p.appendChild(h("div", { "class": "bg-row" }, [h("span", null, "Αποστολή (upload) αποστολέα:"), up, h("span", null, "Mbps")]));
    p.appendChild(h("div", { "class": "bg-row" }, [h("span", null, "Λήψη (download) λήπτη:"), down, h("span", null, "Mbps"),
      h("button", { type: "button", "class": "bg-b", onclick: go }, "Δείξε")]));
    p.appendChild(fb);
    p.appendChild(h("div", { "class": "bg-units-path" }, [boxA, h("span", { "class": "bg-units-arrow" }, "→"), boxB]));
    p.appendChild(res); p.appendChild(expl);
    function go() {
      var u = val(up), d = val(down);
      if (isNaN(u) || isNaN(d)) { BG.fb(fb, false, "Γράψε δύο ταχύτητες."); return; }
      fb.className = "bg-fb"; fb.innerHTML = "";
      var m = Math.min(u, d);
      boxA.textContent = "Αποστολέας ↑ " + th(u) + " Mbps"; boxB.textContent = "Λήπτης ↓ " + th(d) + " Mbps";
      boxA.className = "bg-units-node" + (u === m ? " bg-units-slow" : ""); boxB.className = "bg-units-node" + (d === m ? " bg-units-slow" : "");
      res.textContent = "Η μεταφορά γίνεται με " + th(m) + " Mbps.";
      expl.textContent = u === d ? "Οι δύο ταχύτητες είναι ίσες." :
        "Κερδίζει η πιο αργή: " + (u < d ? "ο αποστολέας δεν μπορεί να στείλει πιο γρήγορα από " + th(u) + " Mbps." : "ο λήπτης δεν μπορεί να κατεβάσει πιο γρήγορα από " + th(d) + " Mbps.");
    }
    go();
  }

  /* ---------- Γεννήτρια ασκήσεων ---------- */
  var MAKERS = {
    conv: function (v) {
      var n = pick(v.n), pr = pick([["KB", "Bytes"], ["MB", "KB"], ["GB", "MB"], ["TB", "GB"]]);
      if (rng() < 0.5) return { q: th(n) + " " + pr[0] + " = ___ " + pr[1], a: n * 1000, u: pr[1],
        steps: ["Από μεγάλη σε μικρή μονάδα: πολλαπλασιάζω με 1.000.", th(n) + " · 1.000 = " + th(n * 1000) + " " + pr[1] + "."] };
      return { q: th(n * 1000) + " " + pr[1] + " = ___ " + pr[0], a: n, u: pr[0],
        steps: ["Από μικρή σε μεγάλη μονάδα: διαιρώ με 1.000.", th(n * 1000) + " : 1.000 = " + th(n) + " " + pr[0] + "."] };
    },
    bits: function (v) {
      var b = pick(v.bytes);
      if (rng() < 0.5) return { q: th(b) + " Bytes = πόσα bits;", a: b * 8, u: "bits", steps: ["1 Byte = 8 bits. Από Bytes σε bits: · 8.", th(b) + " · 8 = " + th(b * 8) + " bits."] };
      return { q: th(b * 8) + " bits = πόσα Bytes;", a: b, u: "Bytes", steps: ["1 Byte = 8 bits. Από bits σε Bytes: : 8.", th(b * 8) + " : 8 = " + th(b) + " Bytes."] };
    },
    fit: function (v) {
      var f = pick(v.file), d = pick(v.disk), what = pick(["φωτογραφίες", "τραγούδια", "βιβλία"]), dev = pick(["USB stick", "κάρτα μνήμης"]);
      return { q: "Πόσα αρχεία (" + what + ") των " + th(f) + " MB χωράνε σε " + dev + " " + th(d) + " GB;", a: d * 1000 / f, u: "αρχεία",
        steps: ["Ίδια μονάδα: " + th(d) + " GB = " + th(d * 1000) + " MB.", "Διαίρεση: " + th(d * 1000) + " : " + th(f) + " = " + th(d * 1000 / f) + " αρχεία."] };
    },
    speed: function (v) {
      var m = pick(v.mbyte);
      if (rng() < 0.5) return { q: th(m * 8) + " Mbps = ___ MBps", a: m, u: "MBps", steps: ["Από Mbps σε MBps: : 8.", th(m * 8) + " : 8 = " + th(m) + " MBps."] };
      return { q: th(m) + " MBps = ___ Mbps", a: m * 8, u: "Mbps", steps: ["Από MBps σε Mbps: · 8.", th(m) + " · 8 = " + th(m * 8) + " Mbps."] };
    },
    time: function (v) {
      var mbps = pick(v.mbps), sec = pick(v.sec), MBps = mbps / 8, MB = MBps * sec, gb = MB % 1000 === 0 && rng() < 0.5;
      var steps = ["Ταχύτητα: " + th(mbps) + " : 8 = " + th(MBps) + " MBps."];
      if (gb) steps.push("Μέγεθος: " + th(MB / 1000) + " GB = " + th(MB) + " MB.");
      steps.push("Χρόνος: " + th(MB) + " : " + th(MBps) + " = " + th(sec) + " δευτερόλεπτα.");
      return { q: "Πόσα δευτερόλεπτα χρειάζεται αρχείο " + (gb ? th(MB / 1000) + " GB" : th(MB) + " MB") + " με σύνδεση " + th(mbps) + " Mbps;", a: sec, u: "δευτ.", steps: steps };
    },
    slow: function (v) {
      var f = pick(v.fast), s = pick(v.slow), sw = rng() < 0.5, L = sw ? s : f, A = sw ? f : s;
      return { q: "Λήψη " + th(L) + " Mbps, αποστολή " + th(A) + " Mbps. Με πόσα Mbps θα γίνει η μεταφορά;", a: Math.min(L, A), u: "Mbps",
        steps: ["Η μεταφορά γίνεται με την πιο αργή από τις δύο ταχύτητες.", "Η πιο αργή είναι " + th(Math.min(L, A)) + " Mbps."] };
    }
  };
  var KINDS = { h02: ["conv", "bits", "fit"], h03: ["speed", "time", "slow"] };
  function exercise(p, kinds) {
    var avail = kinds.filter(function (k) { return gens(k); });
    if (!avail.length) return BG.msg(p, "Δεν υπάρχουν ακόμη δεδομένα για ασκήσεις.");
    var right = 0, tried = 0, ex, done;
    var q = h("p", { "class": "bg-units-q" }), inp = field("", "απάντηση"), u = h("span"), fb = h("div", { "class": "bg-fb" });
    var sol = h("div"), score = h("div", { "class": "bg-progress", "aria-live": "polite" });
    p.appendChild(h("p", { "class": "bg-note" }, "Νέα άσκηση κάθε φορά. Γράψε μόνο τον αριθμό. Οι σωστές μετρούν μόνο σε αυτή τη σελίδα."));
    p.appendChild(q);
    p.appendChild(h("div", { "class": "bg-row" }, [inp, u, h("button", { type: "button", "class": "bg-b", onclick: check }, "Έλεγχος"),
      h("button", { type: "button", "class": "bg-b2", onclick: function () { lines(sol, ex.steps); } }, "Λύση"),
      h("button", { type: "button", "class": "bg-b2", onclick: next }, "Νέα άσκηση ▶")]));
    p.appendChild(fb); p.appendChild(sol); p.appendChild(score);
    inp.addEventListener("keydown", function (e) { if (e.keyCode === 13) check(); });
    function next() {
      var k = pick(avail);
      ex = MAKERS[k](gens(k)); done = false;
      q.textContent = ex.q; u.textContent = ex.u; inp.value = ""; fb.className = "bg-fb"; fb.innerHTML = ""; sol.innerHTML = "";
    }
    function check() {
      if (!/\S/.test(inp.value)) { BG.fb(fb, false, "Γράψε πρώτα μια απάντηση."); return; }
      var r = BG.check({ t: "num", a: ex.a }, inp.value);
      if (!done) { done = true; tried++; if (r.ok) right++; api.done(right, tried); }
      BG.fb(fb, r.ok, r.ok ? "" : "Δοκίμασε ξανά ή πάτησε «Λύση».");
      if (r.ok) lines(sol, ex.steps);
      score.textContent = "Σωστές με την πρώτη: " + right + " από " + tried;
    }
    next();
  }

  /* ---------- σύνθεση ---------- */
  var ctl = [], list;
  if (mode === "gen") list = [{ title: "Άσκηση", build: function (p) { exercise(p, KINDS[opt.h] || KINDS.h02.concat(KINDS.h03)); } }];
  else if (mode === "xronos") list = [
    { title: "Χρόνος λήψης", build: function (p) { ctl.push(timeCalc(p)); } },
    { title: "Κερδίζει η αργή", build: slowest },
    { title: "Άσκηση", build: function (p) { exercise(p, KINDS.h03); } }];
  else list = [{ title: "Μετατροπέας", build: converter }, { title: "Πόσα χωράνε;", build: fits },
    { title: "Άσκηση", build: function (p) { exercise(p, KINDS.h02); } }];
  var wrap = root.appendChild(h("div", { "class": "bg-units" }));
  stack(wrap, list);
  return { reset: function () { ctl.forEach(function (c) { if (c && c.reset) c.reset(); }); } };
});
