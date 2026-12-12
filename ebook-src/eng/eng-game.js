/* eng-game.js · μηχανή «game»: παιχνίδι τάξης στον προβολέα.
   Δεδομένα: items (bank-*, μόνο FT). Τύποι: tf, mc, fill, num (στο mode=kartes μόνο tf, mc).
   opt: mode = omades (προεπιλογή: 2–4 ομάδες, «με τη σειρά» ή «όποιος σηκώσει πρώτος χέρι») · kartes (ψηφοφορία με κάρτες Α–Δ)
        n (ερωτήσεις, 10) · h = "h01,h02" · unit = 1 · seed
   Πόντοι μόνο στη μνήμη της σελίδας. Κουμπί «Μεγάλα γράμματα» (BG.big). */
BG.engine("game", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, rng = BG.rng(opt.seed), meta = BG.get("meta") || {}, kartes = opt.mode === "kartes";
  var OK = kartes ? { tf: 1, mc: 1 } : { tf: 1, mc: 1, fill: 1, num: 1 }, LET = ["Α", "Β", "Γ", "Δ"];
  function hourUnit(x) { return ((meta.hours || {})[x] || {}).unit; }
  function clean(s) { return String(s === undefined ? "" : s).replace(/\*\*/g, ""); }
  var all = (data.items || []).filter(function (x) { return OK[x.t] && x.q; });
  if (opt.h) { var hs = String(opt.h).split(","); all = all.filter(function (x) { return hs.indexOf(x.h) > -1; }); }
  if (opt.unit) all = all.filter(function (x) { return String(hourUnit(x.h)) === String(opt.unit); });
  if (!all.length) { BG.msg(root, "Δεν υπάρχουν ακόμη ερωτήσεις για το παιχνίδι."); return {}; }
  var lab = null;
  function bigBtn() { return h("button", { type: "button", "class": "bg-b2", onclick: function () { BG.big(lab || undefined); } }, "⛶ Μεγάλα γράμματα"); }
  (function () { var e = root; while (e && e.className !== undefined && !/\bbg-lab\b/.test(e.className)) e = e.parentNode; lab = e && e.className !== undefined ? e : null; })();

  function chips(list, val, onpick) {
    var row = h("div", { "class": "bg-row" }), btns = [];
    list.forEach(function (it) {
      var b = h("button", { type: "button", "class": "bg-b2" + (it[0] === val ? " bg-on" : ""), onclick: function () {
        btns.forEach(function (x) { x.className = "bg-b2"; }); b.className = "bg-b2 bg-on"; onpick(it[0]);
      } }, it[1]);
      btns.push(b); row.appendChild(b);
    });
    return row;
  }

  /* ---------- ρυθμίσεις ---------- */
  var cfg = { teams: 2, turn: true, n: opt.n || 10 }, chosen = {};
  function setup() {
    root.innerHTML = "";
    var units = [], s = {};
    all.forEach(function (x) { var u = hourUnit(x.h); if (u && !s[u]) { s[u] = 1; units.push(u); } });
    units.sort(function (a, b) { return a - b; });
    root.appendChild(h("p", { "class": "bg-game-lead" }, kartes ?
      "Ψηφοφορία χωρίς συσκευές: κάθε μαθητής ή ομάδα έχει 4 κάρτες (Α, Β, Γ, Δ). Η ερώτηση φαίνεται στον προβολέα· όλοι σηκώνουν μαζί την κάρτα τους και μετά αποκαλύπτουμε τη σωστή." :
      "Παιχνίδι για τον προβολέα με 2–4 ομάδες. Οι πόντοι κρατιούνται μόνο σε αυτή τη σελίδα."));
    if (!kartes) {
      root.appendChild(h("h4", null, "Ομάδες"));
      root.appendChild(chips([[2, "2 ομάδες"], [3, "3 ομάδες"], [4, "4 ομάδες"]], cfg.teams, function (v) { cfg.teams = v; }));
      root.appendChild(h("h4", null, "Ποιος απαντά;"));
      root.appendChild(chips([[true, "Με τη σειρά"], [false, "Όποιος σηκώσει πρώτος χέρι"]], cfg.turn, function (v) { cfg.turn = v; }));
    }
    root.appendChild(h("h4", null, "Ερωτήσεις"));
    root.appendChild(chips([[5, "5"], [10, "10"], [15, "15"], [20, "20"]], cfg.n, function (v) { cfg.n = v; }));
    if (units.length > 1) {
      root.appendChild(h("h4", null, "Ενότητες (καμία = όλες)"));
      var row = h("div", { "class": "bg-row" });
      units.forEach(function (u) {
        var t = ((meta.units || {})[u] || {}).title || "";
        var b = h("button", { type: "button", "class": "bg-b2" + (chosen[u] ? " bg-on" : ""), "aria-pressed": chosen[u] ? "true" : "false", onclick: function () {
          chosen[u] = !chosen[u]; b.className = "bg-b2" + (chosen[u] ? " bg-on" : ""); b.setAttribute("aria-pressed", chosen[u] ? "true" : "false");
        } }, "Ενότητα " + u + (t ? ": " + t : ""));
        row.appendChild(b);
      });
      root.appendChild(row);
    }
    root.appendChild(h("div", { "class": "bg-row" }, [bigBtn(),
      kartes ? h("button", { type: "button", "class": "bg-b2", onclick: printCards }, "🖨 Κάρτες Α–Δ για εκτύπωση") : null,
      h("button", { type: "button", "class": "bg-b", onclick: start }, "Ξεκίνα ▶")]));
    if (kartes) root.appendChild(cardsEl());
  }

  /* ---------- κάρτες Α–Δ ---------- */
  function cardsEl() {
    var box = h("div", { "class": "bg-game-cards", "aria-hidden": "true" });
    LET.forEach(function (l) { box.appendChild(h("div", { "class": "bg-game-card" }, l)); });
    return box;
  }
  function printCards() {
    var host = lab || root;
    host.className += " bg-game-printing";
    function off() { host.className = host.className.replace(/\s*bg-game-printing/g, ""); }
    try { window.print(); } catch (e) {}
    setTimeout(off, 1000);
  }

  /* ---------- παιχνίδι ---------- */
  function start() {
    var pool = all.filter(function (x) { return chosen[hourUnit(x.h)]; });
    if (!pool.length) pool = all;
    var qs = BG.shuffle(pool, rng).slice(0, cfg.n), k = 0, pts = [], turn = 0, i;
    for (i = 0; i < cfg.teams; i++) pts.push(0);
    function board() {
      if (kartes) return null;
      var row = h("div", { "class": "bg-game-board", "aria-live": "polite" });
      pts.forEach(function (p, j) {
        row.appendChild(h("div", { "class": "bg-game-team bg-game-t" + j + (cfg.turn && j === turn ? " bg-game-cur" : "") }, [h("div", null, "Ομάδα " + (j + 1)), h("b", null, p)]));
      });
      return row;
    }
    function rightText(it) {
      if (it.t === "mc") return LET[it.a] + ". " + clean((it.opts || [])[it.a]);
      if (it.t === "tf") return kartes ? (it.a ? "Α. Σωστό" : "Β. Λάθος") : (it.a ? "Σωστό" : "Λάθος");
      return clean(BG.check(it, null).right);
    }
    function show() {
      root.innerHTML = "";
      if (k >= qs.length) return end();
      var it = qs[k], optsEl = null, ansEl = h("div", { "class": "bg-game-ans", "aria-live": "polite" }), act = h("div", { "class": "bg-row" });
      root.appendChild(h("div", { "class": "bg-row bg-game-top" }, [h("span", { "class": "bg-progress" }, "Ερώτηση " + (k + 1) + " από " + qs.length +
        (!kartes && cfg.turn ? " · Απαντά η Ομάδα " + (turn + 1) : "")), bigBtn()]));
      var b = board(); if (b) root.appendChild(b);
      root.appendChild(h("p", { "class": "bg-game-q" }, (it.t === "tf" && !/^Σωστό ή Λάθος/.test(clean(it.q)) ? "Σωστό ή Λάθος; " : "") + clean(it.q)));
      if (it.fig) root.appendChild(h("p", { "class": "bg-fig" }, h("img", { src: BG.asset(it.fig), alt: "σχήμα ερώτησης" })));
      var opts = it.t === "mc" ? (it.opts || []) : it.t === "tf" && kartes ? ["Σωστό", "Λάθος"] : null;
      if (opts) {
        optsEl = h("ol", { "class": "bg-game-opts" });
        opts.forEach(function (o, j) { optsEl.appendChild(h("li", null, [h("b", null, LET[j] + ". "), clean(o)])); });
        root.appendChild(optsEl);
      }
      root.appendChild(ansEl); root.appendChild(act);
      act.appendChild(h("button", { type: "button", "class": "bg-b", onclick: reveal }, "Δείξε την απάντηση"));
      function reveal() {
        ansEl.textContent = "Απάντηση: " + rightText(it) + (it.p ? " · Βιβλίο σελ. " + it.p : "");
        if (optsEl) { var idx = it.t === "mc" ? it.a : (it.a ? 0 : 1); optsEl.children[idx].className = "bg-game-right"; }
        act.innerHTML = "";
        if (kartes) { act.appendChild(h("button", { type: "button", "class": "bg-b", onclick: nxt }, k + 1 < qs.length ? "Επόμενη ▶" : "Τέλος ▶")); return; }
        if (cfg.turn) {
          act.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () { pts[turn]++; nxt(); } }, "✔ Σωστά: +1 στην Ομάδα " + (turn + 1)));
          act.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: nxt }, "✘ Λάθος: 0"));
        } else {
          pts.forEach(function (p, j) { act.appendChild(h("button", { type: "button", "class": "bg-b bg-game-t" + j, onclick: function () { pts[j]++; nxt(); } }, "+1 Ομάδα " + (j + 1))); });
          act.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: nxt }, "Κανείς"));
        }
      }
    }
    function nxt() { k++; turn = (turn + 1) % cfg.teams; show(); }
    function end() {
      if (kartes) {
        root.appendChild(h("div", { "class": "bg-score" }, "Τέλος! Συζητήστε τις ερωτήσεις που δυσκόλεψαν."));
      } else {
        var max = Math.max.apply(null, pts), win = [];
        pts.forEach(function (p, j) { if (p === max) win.push(j + 1); });
        root.appendChild(board());
        root.appendChild(h("div", { "class": "bg-score", "aria-live": "polite" }, win.length > 1 ? "Ισοπαλία: Ομάδες " + win.join(", ") + "!" : "Κερδίζει η Ομάδα " + win[0] + "! 🎉"));
        api.done(max, qs.length);
      }
      root.appendChild(h("button", { type: "button", "class": "bg-b", onclick: setup }, "Νέο παιχνίδι"));
    }
    show();
  }

  setup();
  return { reset: setup };
});
