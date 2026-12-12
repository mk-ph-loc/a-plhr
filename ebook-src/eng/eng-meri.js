/* eng-meri.js · μηχανή «meri»: ονομάζω τα μέρη ενός κειμένου (URL, διεύθυνση email, εντολή αναζήτησης, άδεια CC…).
   Δεδομένα: {title, labels: [..όλες οι ετικέτες..], rounds: [{title, parts: [[κείμενο, ετικέτα], …], hint}]}
   Κάθε κομμάτι εμφανίζεται σε πλαίσιο με λίστα επιλογής· «Έλεγχος» χρωματίζει σωστά/λάθος. opt: n (γύροι), seed. */
BG.engine("meri", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, rng = BG.rng(opt.seed), all = (data.rounds || []).filter(function (r) { return r && r.parts && r.parts.length; });
  if (!all.length) { BG.msg(root, "Δεν υπάρχουν ακόμη παραδείγματα."); return {}; }
  var labels = data.labels || [];
  all.forEach(function (r) { r.parts.forEach(function (p) { if (labels.indexOf(p[1]) < 0) labels.push(p[1]); }); });
  var rounds, i, good, total;
  function start() { rounds = BG.shuffle(all, rng).slice(0, opt.n || all.length); i = 0; good = 0; total = 0; show(); }
  function show() {
    root.innerHTML = "";
    if (data.title) root.appendChild(h("p", { "class": "bg-quiz-text" }, data.title));
    if (i >= rounds.length) return end();
    var R = rounds[i];
    root.appendChild(h("div", { "class": "bg-progress" }, "Παράδειγμα " + (i + 1) + " από " + rounds.length));
    if (R.title) root.appendChild(h("p", { "class": "bg-meri-title" }, R.title));
    var row = root.appendChild(h("div", { "class": "bg-meri-row" })), sels = [];
    R.parts.forEach(function (p, k) {
      var sel = h("select", { "class": "bg-field bg-meri-sel", "aria-label": "Τι είναι το «" + p[0] + "»;" });
      sel.appendChild(h("option", { value: "" }, "— διάλεξε —"));
      BG.shuffle(labels, rng).forEach(function (l) { sel.appendChild(h("option", { value: l }, l)); });
      var cell = h("div", { "class": "bg-meri-cell" }, [h("code", { "class": "bg-meri-part" }, p[0]), sel]);
      sels.push({ sel: sel, cell: cell, right: p[1] }); row.appendChild(cell);
    });
    var fb = root.appendChild(h("div", { "class": "bg-fb", "aria-live": "polite" }));
    var chk = root.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () {
      var ok = 0;
      sels.forEach(function (s) {
        var right = s.sel.value === s.right; if (right) ok++;
        s.cell.className = "bg-meri-cell " + (right ? "bg-meri-ok" : "bg-meri-no");
        var old = s.cell.querySelector(".bg-meri-ans"); if (old) s.cell.removeChild(old);
        if (!right) s.cell.appendChild(h("span", { "class": "bg-meri-ans" }, "→ " + s.right));
      });
      BG.fb(fb, ok === sels.length, ok + " από " + sels.length + " σωστά." + (R.hint && ok < sels.length ? " " + R.hint : ""));
      good += ok; total += sels.length; chk.disabled = true; nxt.style.display = "";
    } }, "Έλεγχος"));
    var nxt = root.appendChild(h("button", { type: "button", "class": "bg-b2", style: "display:none", onclick: function () { i++; show(); } }, i + 1 < rounds.length ? "Επόμενο ▶" : "Αποτέλεσμα"));
  }
  function end() {
    root.appendChild(h("div", { "class": "bg-score" }, (good === total ? "🏆 " : "⭐ ") + good + " από " + total + " σωστά"));
    root.appendChild(h("button", { type: "button", "class": "bg-b", onclick: start }, "Παίζω ξανά"));
    api.done(good, total);
  }
  start();
  return { reset: start };
});
