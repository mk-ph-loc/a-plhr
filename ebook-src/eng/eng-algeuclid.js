/* eng-algeuclid.js · μηχανή «algeuclid»: Ο Ευκλείδης (Ώρα 30 · Βιβλίο σελ. 98-99).
   Δεδομένα: tasks [{x, y}] · Ο μαθητής γράφει το υπόλοιπο x mod y σε κάθε γραμμή ή πατά «Δείξε το βήμα».
   ΜΚΔ(x, y) = ΜΚΔ(y, x mod y) μέχρι υπόλοιπο 0. Δοκιμάζει και δικούς του αριθμούς (1-999). */
BG.engine("algeuclid", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, tasks = data.tasks || [];
  if (!tasks.length) { BG.msg(root, "Δεν υπάρχουν ακόμη αριθμοί για εδώ."); return {}; }
  var x0, y0, rows, fin;
  function pick(x, y) { x0 = x; y0 = y; rows = []; fin = false; draw(); }
  function cur() { return rows.length ? { x: rows[rows.length - 1].y, y: rows[rows.length - 1].r } : { x: x0, y: y0 }; }
  function add(r) { var c = cur(); rows.push({ x: c.x, y: c.y, r: r }); if (r === 0) { fin = true; } }
  function draw() {
    root.innerHTML = "";
    var bar = root.appendChild(h("div", { "class": "bg-row" }));
    tasks.forEach(function (t) { bar.appendChild(h("button", { type: "button", "class": "bg-b2" + (t.x === x0 && t.y === y0 ? " bg-on" : ""), onclick: function () { pick(t.x, t.y); } }, "ΜΚΔ(" + t.x + ", " + t.y + ")")); });
    var ix = h("input", { type: "number", min: "1", max: "999", "class": "bg-field", "aria-label": "πρώτος αριθμός", value: String(x0), style: "width:5rem" });
    var iy = h("input", { type: "number", min: "1", max: "999", "class": "bg-field", "aria-label": "δεύτερος αριθμός", value: String(y0), style: "width:5rem" });
    bar.appendChild(h("span", null, "ή δικοί σου: ")); bar.appendChild(ix); bar.appendChild(iy);
    bar.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { var a = Math.floor(+ix.value), b = Math.floor(+iy.value); if (a >= 1 && b >= 1 && a <= 999 && b <= 999) pick(Math.max(a, b), Math.min(a, b)); } }, "Δοκίμασε"));
    var tb = root.appendChild(h("table", { "class": "bg-tbl bg-algeuclid-tbl" }));
    tb.appendChild(h("tr", null, [h("th", null, "x"), h("th", null, "y"), h("th", null, "x mod y (υπόλοιπο)")]));
    rows.forEach(function (r) { tb.appendChild(h("tr", null, [h("td", null, String(r.x)), h("td", null, String(r.y)), h("td", null, String(r.r))])); });
    var fb = root.appendChild(h("div", { "class": "bg-fb", "aria-live": "polite" }));
    if (!fin) {
      var c = cur(), inp = h("input", { type: "number", min: "0", "class": "bg-field", "aria-label": "υπόλοιπο", style: "width:5rem" });
      var r = h("tr", null, [h("td", null, String(c.x)), h("td", null, String(c.y)), h("td", null, [inp])]); tb.appendChild(r);
      var row = root.appendChild(h("div", { "class": "bg-row" }));
      row.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () {
        if (inp.value === "") { BG.fb(fb, false, "Γράψε το υπόλοιπο της διαίρεσης " + c.x + " : " + c.y + "."); return; }
        if (+inp.value === c.x % c.y) { add(c.x % c.y); draw(); } else BG.fb(fb, false, "Όχι ακόμη. Πόσες φορές χωράει το " + c.y + " στο " + c.x + " και τι περισσεύει;");
      } }, "Έλεγχος"));
      row.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { add(c.x % c.y); draw(); } }, "Δείξε το βήμα"));
    } else {
      BG.fb(fb, true, "✔ Το υπόλοιπο έγινε 0. Ο ΜΚΔ(" + x0 + ", " + y0 + ") είναι ο προτελευταίος αριθμός: " + rows[rows.length - 1].y + ".");
      api.done(1, 1);
    }
    root.appendChild(h("div", { "class": "bg-row" }, [h("button", { type: "button", "class": "bg-b2", onclick: function () { pick(x0, y0); } }, "↺ Από την αρχή")]));
  }
  pick(tasks[0].x, tasks[0].y);
  return { reset: function () { pick(tasks[0].x, tasks[0].y); } };
});
