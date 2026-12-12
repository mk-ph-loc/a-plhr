/* eng-labels.js · μηχανή «labels»: βάλε τα ονόματα σε αριθμημένα σημεία ενός σχήματος (Ώρες 7-8).
   Δεδομένα (data): { title, w, h, shapes: [{t:"rect", x, y, w, h, f, s} | {t:"text", x, y, txt, size, c}], marks: [{x, y, a}], terms: ["…"] }
     a = η σωστή ονομασία του σημείου (πρέπει να υπάρχει στο terms). Τα σημεία αριθμούνται αυτόματα 1, 2, 3…
   Ο μαθητής διαλέγει από μια λίστα για κάθε αριθμό και πατά «Έλεγχος». Η σειρά των όρων ανακατεύεται. Τίποτα δεν αποθηκεύεται.
   Το σχήμα ζωγραφίζεται με DOM (SVG) από τα δεδομένα· είσοδος μαθητή μόνο ως value. */
BG.engine("labels", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, rng = BG.rng(opt.seed), NS = "http://www.w3.org/2000/svg";
  if (!data || !data.shapes || !data.marks) return BG.msg(root, "Λείπουν τα δεδομένα του σχήματος.");
  function s(tag, attrs, txt) {
    var e = document.createElementNS(NS, tag), k;
    for (k in attrs) if (attrs.hasOwnProperty(k)) e.setAttribute(k, String(attrs[k]));
    if (txt !== undefined) e.textContent = txt;
    return e;
  }
  var terms = data.terms.slice(), i, j, t;
  for (i = terms.length - 1; i > 0; i--) { j = Math.floor(rng() * (i + 1)); t = terms[i]; terms[i] = terms[j]; terms[j] = t; }
  var svg = s("svg", { viewBox: "0 0 " + data.w + " " + data.h, "class": "bg-labels-svg", role: "img", "aria-label": data.title || "Σχήμα" });
  data.shapes.forEach(function (sh) {
    if (sh.t === "text") svg.appendChild(s("text", { x: sh.x, y: sh.y, "font-size": sh.size || 16, fill: sh.c || "#404040", "text-anchor": sh.anchor || "start", "font-weight": sh.b ? "bold" : "normal" }, sh.txt));
    else svg.appendChild(s("rect", { x: sh.x, y: sh.y, width: sh.w, height: sh.h, rx: sh.r === undefined ? 6 : sh.r, fill: sh.f || "#DEEBF7", stroke: sh.s || "#2E75B6", "stroke-width": 2 }));
  });
  data.marks.forEach(function (m, k) {
    svg.appendChild(s("circle", { cx: m.x, cy: m.y, r: 14, fill: "#C55A11", stroke: "#fff", "stroke-width": 2 }));
    svg.appendChild(s("text", { x: m.x, y: m.y + 6, "font-size": 17, "font-weight": "bold", fill: "#fff", "text-anchor": "middle" }, String(k + 1)));
  });
  var sels = [], rows = h("div", { "class": "bg-labels-rows" }), fb = h("div", { "class": "bg-fb" });
  data.marks.forEach(function (m, k) {
    var sel = h("select", { "class": "bg-field", "aria-label": "Όνομα για το σημείο " + (k + 1) }, [h("option", { value: "" }, "— διάλεξε —")].concat(terms.map(function (x) { return h("option", { value: x }, x); })));
    sels.push(sel);
    rows.appendChild(h("label", { "class": "bg-labels-row" }, [h("b", { "class": "bg-labels-n" }, String(k + 1)), sel, h("span", { "class": "bg-labels-mark" })]));
  });
  root.appendChild(h("p", { "class": "bg-src" }, data.title || "Ονόμασε κάθε αριθμημένο σημείο του σχήματος."));
  root.appendChild(h("div", { "class": "bg-labels" }, [h("div", { "class": "bg-labels-fig" }), rows]));
  root.querySelector(".bg-labels-fig").appendChild(svg);
  root.appendChild(fb);
  root.appendChild(h("div", { "class": "bg-row" }, [
    h("button", { type: "button", "class": "bg-b", onclick: check }, "Έλεγχος"),
    h("button", { type: "button", "class": "bg-b2", onclick: function () { sels.forEach(function (x) { x.value = ""; }); marks(null); fb.className = "bg-fb"; fb.innerHTML = ""; } }, "Καθάρισε")]));
  function marks(res) {
    var spans = rows.querySelectorAll(".bg-labels-mark");
    for (var q = 0; q < spans.length; q++) { var empty = res && !sels[q].value; spans[q].textContent = res ? (empty ? "…" : res[q] ? "✔" : "✘") : ""; spans[q].className = "bg-labels-mark" + (res && !empty ? (res[q] ? " bg-ok" : " bg-no") : ""); }
  }
  function check() {
    var res = data.marks.map(function (m, k) { return sels[k].value === m.a; }), n = res.filter(Boolean).length;
    marks(res);
    var wrong = data.marks.map(function (m, k) { return res[k] ? null : (k + 1) + " = " + m.a; }).filter(Boolean);
    BG.fb(fb, n === res.length, n === res.length ? "Μπράβο! Όλα σωστά (" + n + "/" + res.length + ")." : n + " από " + res.length + " σωστά. Ξαναδοκίμασε τα ✘.");
    if (api && api.done) api.done(n, res.length);
  }
  return {};
});
