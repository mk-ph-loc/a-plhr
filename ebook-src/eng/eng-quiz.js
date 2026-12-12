/* eng-quiz.js · μηχανή «quiz» (κουίζ). Δεδομένα: items = άτομα ερωτήσεων {id,h,src,t,q,a,opts,pairs,fig,p}.
   opt: n (πλήθος, 6) · mix (ανακάτεμα, 1) · mode = solo | pick | exam · h = "h03,h04" · unit = 1 · seed */
BG.engine("quiz", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, TYPES = { tf: 1, mc: 1, fill: 1, num: 1, match: 1, order: 1 };
  var all = (data.items || []).filter(function (x) { return TYPES[x.t]; });
  var meta = BG.get("meta") || {}, rng = BG.rng(opt.seed);
  function hourUnit(hh) { return ((meta.hours || {})[hh] || {}).unit; }
  if (opt.h) { var hs = String(opt.h).split(","); all = all.filter(function (x) { return hs.indexOf(x.h) > -1; }); }
  if (opt.unit) all = all.filter(function (x) { return String(hourUnit(x.h)) === String(opt.unit); });
  var N = opt.n || 6, exam = opt.mode === "exam";
  if (!all.length) { BG.msg(root, "Δεν υπάρχουν ακόμη ερωτήσεις για εδώ."); return {}; }
  function clean(s) { return String(s === undefined ? "" : s).replace(/\*\*/g, ""); }

  /* ---------- επιλογή ενοτήτων (mode=pick) ---------- */
  function picker() {
    root.innerHTML = "";
    var units = [], seen = {}, chosen = {}, i;
    all.forEach(function (x) { var u = hourUnit(x.h); if (u && !seen[u]) { seen[u] = 1; units.push(u); } });
    units.sort(function (a, b) { return a - b; });
    var row = h("div", { "class": "bg-row bg-quiz-units" });
    units.forEach(function (u) {
      var title = ((meta.units || {})[u] || {}).title || "";
      var b = h("button", { type: "button", "class": "bg-b2", "aria-pressed": "false", onclick: function () {
        chosen[u] = !chosen[u]; b.className = "bg-b2" + (chosen[u] ? " bg-on" : ""); b.setAttribute("aria-pressed", chosen[u] ? "true" : "false");
      } }, "Ενότητα " + u + (title ? ": " + title : ""));
      row.appendChild(b);
    });
    var sel = h("select", { "class": "bg-field", "aria-label": "Πλήθος ερωτήσεων" });
    [5, 10, 15, 20].forEach(function (k) { sel.appendChild(h("option", { value: k }, k + " ερωτήσεις")); });
    sel.value = 10;
    root.appendChild(h("p", null, "Διάλεξε ενότητες (καμία = όλες) και πλήθος ερωτήσεων."));
    root.appendChild(row);
    root.appendChild(h("div", { "class": "bg-row" }, [sel, h("button", { type: "button", "class": "bg-b", onclick: function () {
      var pool = all.filter(function (x) { return chosen[hourUnit(x.h)]; });
      if (!pool.length) pool = all;
      run(pool, Number(sel.value), picker);
    } }, "Ξεκίνα")]));
  }

  /* ---------- εκτέλεση ---------- */
  function run(pool, n, back) {
    var list = (opt.mix === 0 ? pool : BG.shuffle(pool, rng)).slice(0, n), k = 0, score = 0, log = [];
    function next() {
      root.innerHTML = "";
      if (k >= list.length) return finish();
      var it = list[k], box = h("div", { "class": "bg-quiz-q" }), fb = h("div", { "class": "bg-fb" }), answered = false;
      root.appendChild(h("div", { "class": "bg-progress" }, "Ερώτηση " + (k + 1) + " από " + list.length));
      root.appendChild(box);
      var go = h("button", { type: "button", "class": "bg-b bg-quiz-next", style: "display:none", onclick: function () { k++; next(); } },
        k + 1 < list.length ? "Επόμενη ▶" : "Τέλος ▶");
      function submit(value, mark) {
        if (answered) return;
        answered = true;
        var r = BG.check(it, value);
        if (r.ok) score++;
        log.push({ it: it, ok: r.ok, right: r.right });
        if (mark) mark(r);
        if (!exam) BG.fb(fb, r.ok, r.ok ? "" : "Σωστή απάντηση: " + clean(r.right) + (it.p ? " · Βιβλίο σελ. " + it.p : ""));
        go.style.display = "";
        go.focus();
      }
      render(it, box, submit);
      root.appendChild(fb);
      root.appendChild(go);
    }
    function finish() {
      api.done(score, list.length);
      root.appendChild(h("div", { "class": "bg-score", "aria-live": "polite" }, "Σκορ: " + score + " / " + list.length));
      if (exam) {
        var ul = h("ol", { "class": "bg-quiz-review" });
        log.forEach(function (l) { ul.appendChild(h("li", { "class": l.ok ? "bg-quiz-ok" : "bg-quiz-no" },
          (l.ok ? "✔ " : "✘ ") + clean(l.it.q) + (l.ok ? "" : " → " + clean(l.right)))); });
        root.appendChild(ul);
      }
      root.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () { run(pool, n, back); } }, "Ξανά με νέες ερωτήσεις"));
      if (back) root.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: back }, "Αλλαγή ενοτήτων"));
    }
    next();
  }

  /* ---------- απόδοση ανά τύπο ---------- */
  function render(it, box, submit) {
    var q = clean(it.q);
    if (it.fig) box.appendChild(h("p", { "class": "bg-fig" }, h("img", { src: BG.asset(it.fig), alt: "σχήμα της ερώτησης" })));
    if (it.t === "tf" || it.t === "mc") {
      box.appendChild(h("p", { "class": "bg-quiz-text" }, q));
      var opts = it.t === "tf" ? ["Σωστό", "Λάθος"] : it.opts || [], btns = [], L = "ΑΒΓΔΕ";
      var row = h("div", { "class": it.t === "mc" ? "bg-quiz-opts" : "bg-row" });
      opts.forEach(function (o, i) {
        var val = it.t === "tf" ? i === 0 : i;
        var b = h("button", { type: "button", "class": "bg-b2 bg-quiz-opt", onclick: function () {
          submit(val, function (r) {
            btns.forEach(function (x) { x.disabled = true; });
            b.className += exam ? " bg-on" : r.ok ? " bg-quiz-right" : " bg-quiz-wrong";
          });
        } }, (it.t === "mc" ? L.charAt(i) + ". " : "") + clean(o));
        btns.push(b); row.appendChild(b);
      });
      box.appendChild(row);
      return;
    }
    if (it.t === "fill" || it.t === "num") {
      var inp = h("input", { type: "text", "class": "bg-field", "aria-label": "απάντηση", autocomplete: "off",
        inputmode: it.t === "num" ? "decimal" : null,
        onkeydown: function (e) { if (e.keyCode === 13) ok(); } });
      var p = h("p", { "class": "bg-quiz-text" }), parts = q.split("___");
      if (it.t === "fill" && parts.length > 1) { p.appendChild(document.createTextNode(parts[0])); p.appendChild(inp); p.appendChild(document.createTextNode(parts.slice(1).join("___"))); }
      else { p.appendChild(document.createTextNode(q + " ")); p.appendChild(inp); }
      var btn = h("button", { type: "button", "class": "bg-b", onclick: ok }, "Έλεγχος");
      function ok() {
        if (!/\S/.test(inp.value)) { inp.focus(); return; }
        submit(inp.value, function () { inp.disabled = true; btn.disabled = true; });
      }
      box.appendChild(p); box.appendChild(btn);
      return;
    }
    if (it.t === "match") {
      box.appendChild(h("p", { "class": "bg-quiz-text" }, q));
      var rights = it.pairs.map(function (x) { return x[1]; });
      (it.opts || []).forEach(function (o) { if (rights.indexOf(o) < 0) rights.push(o); });
      rights = BG.shuffle(rights, rng);
      var sels = [], tb = h("table", { "class": "bg-tbl bg-quiz-match" });
      it.pairs.forEach(function (pr) {
        var s = h("select", { "class": "bg-field", "aria-label": clean(pr[0]) }, h("option", { value: "" }, "…"));
        rights.forEach(function (r) { s.appendChild(h("option", { value: r }, clean(r))); });
        sels.push(s);
        tb.appendChild(h("tr", null, [h("td", null, clean(pr[0])), h("td", null, s)]));
      });
      box.appendChild(tb);
      var mb = h("button", { type: "button", "class": "bg-b", onclick: function () {
        submit(sels.map(function (s) { return s.value; }), function (r) {
          mb.disabled = true;
          sels.forEach(function (s, i) { s.disabled = true; if (!exam) s.parentNode.appendChild(h("span", { "class": r.parts[i] ? "bg-quiz-ok" : "bg-quiz-no" }, r.parts[i] ? " ✔" : " ✘")); });
        });
      } }, "Έλεγχος");
      box.appendChild(mb);
      return;
    }
    if (it.t === "order") {
      box.appendChild(h("p", { "class": "bg-quiz-text" }, q));
      var cur = BG.shuffle(it.a, rng), ol = h("ol", { "class": "bg-quiz-order" });
      function draw() {
        ol.innerHTML = "";
        cur.forEach(function (x, i) {
          ol.appendChild(h("li", null, [clean(x) + " ",
            h("button", { type: "button", "class": "bg-b2", "aria-label": "πάνω", disabled: i === 0, onclick: function () { var t = cur[i - 1]; cur[i - 1] = cur[i]; cur[i] = t; draw(); } }, "↑"),
            h("button", { type: "button", "class": "bg-b2", "aria-label": "κάτω", disabled: i === cur.length - 1, onclick: function () { var t = cur[i + 1]; cur[i + 1] = cur[i]; cur[i] = t; draw(); } }, "↓")]));
        });
      }
      draw(); box.appendChild(ol);
      var ob = h("button", { type: "button", "class": "bg-b", onclick: function () {
        submit(cur.slice(), function () { ob.disabled = true; [].forEach.call(ol.querySelectorAll("button"), function (b) { b.disabled = true; }); });
      } }, "Έλεγχος");
      box.appendChild(ob);
    }
  }

  function reset() { if (opt.mode === "pick") picker(); else run(all, N, null); }
  reset();
  return { reset: reset };
});
