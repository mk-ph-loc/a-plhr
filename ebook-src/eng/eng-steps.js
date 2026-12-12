/* eng-steps.js · μηχανή «steps» (λυμένο παράδειγμα βήμα-βήμα).
   Δεδομένα: steps [html, …] (το 1ο = εκφώνηση, τα επόμενα = βήματα· από το ::: paradeigma του hNN-syn.md).
   Το HTML προέρχεται από το βιβλίο μας (pandoc), όχι από είσοδο μαθητή. */
BG.engine("steps", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, steps = data.steps || [];
  if (steps.length < 2) { BG.msg(root, "Δεν υπάρχει ακόμη λυμένο παράδειγμα για εδώ."); return {}; }
  function reset() {
    var k = 0;
    root.innerHTML = "";
    var box = root.appendChild(h("div", { "class": "bg-paradeigma" }, [
      h("p", { "class": "bg-boxtitle" }, "Λυμένο παράδειγμα"),
      h("div", { "class": "bg-steps-q", html: steps[0] })]));
    var ol = box.appendChild(h("ol", { "class": "bg-steps-list", "aria-live": "polite" }));
    var row = root.appendChild(h("div", { "class": "bg-row" }));
    var nx = row.appendChild(h("button", { type: "button", "class": "bg-b", onclick: next }, "Επόμενο βήμα ▶"));
    var allb = row.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { while (k < steps.length - 1) next(); } }, "Όλα τα βήματα"));
    row.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: reset }, "Από την αρχή"));
    root.appendChild(h("p", { "class": "bg-src" }, "Σκέψου πρώτα μόνος/η σου το επόμενο βήμα και μετά πάτα το κουμπί."));
    function next() {
      if (k >= steps.length - 1) return;
      k++;
      ol.appendChild(h("li", { "class": k === steps.length - 1 ? "bg-steps-last" : "", html: steps[k] }));
      if (k === steps.length - 1) { nx.disabled = allb.disabled = true; api.done(1, 1); }
    }
  }
  reset();
  return { reset: reset };
});
