/* eng-algqueens.js · μηχανή «algqueens»: Οι βασίλισσες (Ώρα 26 · Βιβλίο σελ. 90).
   Δεδομένα: sizes [4,5,8] · opt: n = αρχικό μέγεθος. Κλικ σε τετράγωνο = βάζω/βγάζω βασίλισσα.
   Κόκκινες βασίλισσες = απειλούνται. Λύση: n βασίλισσες χωρίς απειλή. Κουμπί «Δείξε μια λύση». */
BG.engine("algqueens", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, sizes = data.sizes || [4, 8], n = opt.n || sizes[0], q;
  function solve(N) {
    var pos = [];
    function ok(r, c) { for (var i = 0; i < r; i++) if (pos[i] === c || Math.abs(pos[i] - c) === r - i) return false; return true; }
    function go(r) { if (r === N) return true; for (var c = 0; c < N; c++) if (ok(r, c)) { pos[r] = c; if (go(r + 1)) return true; } return false; }
    return go(0) ? pos.slice() : null;
  }
  function reset(N) { if (N) n = N; q = {}; draw(); }
  function threatened() {
    var cells = Object.keys(q).map(function (k) { return k.split(",").map(Number); }), bad = {};
    for (var i = 0; i < cells.length; i++) for (var j = i + 1; j < cells.length; j++) {
      var a = cells[i], b = cells[j];
      if (a[0] === b[0] || a[1] === b[1] || Math.abs(a[0] - b[0]) === Math.abs(a[1] - b[1])) { bad[a.join(",")] = 1; bad[b.join(",")] = 1; }
    }
    return { bad: bad, count: cells.length };
  }
  function draw() {
    root.innerHTML = "";
    var t = threatened(), bar = root.appendChild(h("div", { "class": "bg-row" }));
    sizes.forEach(function (s) { bar.appendChild(h("button", { type: "button", "class": "bg-b2" + (s === n ? " bg-on" : ""), onclick: function () { reset(s); } }, s + "×" + s)); });
    root.appendChild(h("p", { "class": "bg-progress", "aria-live": "polite" }, "Βασίλισσες: " + t.count + " από " + n + " · απειλούνται: " + Object.keys(t.bad).length));
    var board = root.appendChild(h("div", { "class": "bg-algqueens-board", role: "grid" }));
    board.style.gridTemplateColumns = "repeat(" + n + ", " + Math.min(3, 24 / n) + "rem)";
    for (var r = 0; r < n; r++) for (var c = 0; c < n; c++) (function (r, c) {
      var k = r + "," + c, has = q[k], cell = h("button", { type: "button", "class": "bg-algqueens-cell" + ((r + c) % 2 ? " bg-algqueens-d" : "") + (has ? (t.bad[k] ? " bg-algqueens-bad" : " bg-algqueens-q") : ""),
        "aria-label": "γραμμή " + (r + 1) + " στήλη " + (c + 1) + (has ? " βασίλισσα" : ""), onclick: function () { if (q[k]) delete q[k]; else q[k] = 1; draw(); } }, has ? "♛" : "");
      cell.style.height = Math.min(3, 24 / n) + "rem"; board.appendChild(cell);
    })(r, c);
    var fb = root.appendChild(h("div", { "class": "bg-fb", "aria-live": "polite" }));
    if (t.count === n && !Object.keys(t.bad).length) { BG.fb(fb, true, "✔ Μπράβο! Όλες οι βασίλισσες είναι ασφαλείς."); api.done(1, 1); }
    var bar2 = root.appendChild(h("div", { "class": "bg-row" }));
    bar2.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { reset(); } }, "↺ Καθαρισμός"));
    bar2.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { var s = solve(n); q = {}; if (s) s.forEach(function (c, r) { q[r + "," + c] = 1; }); draw(); } }, "👁 Δείξε μια λύση"));
    root.appendChild(h("p", { "class": "bg-src" }, "Στρατηγική: βάζω μία βασίλισσα σε κάθε γραμμή και τη μετακινώ μέχρι να μην απειλείται."));
  }
  reset();
  return { reset: reset };
});
