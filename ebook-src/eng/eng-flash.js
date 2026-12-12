/* eng-flash.js · μηχανή «flash» (κάρτες μνήμης). Δεδομένα: items [{term, def, unit, h, p}] (oroi).
   opt: unit = 1 · h = "h03,h04" · mode=pick (επιλογή ενοτήτων) · rev=1 (πρώτα ο ορισμός) · n (πλήθος) · seed
   Τίποτα δεν αποθηκεύεται: «το ξέρω / ξανά» μόνο στη μνήμη της σελίδας. */
BG.engine("flash", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, rng = BG.rng(opt.seed), meta = BG.get("meta") || {}, rev = !!opt.rev;
  function clean(s) { return String(s === undefined ? "" : s).replace(/\*\*/g, ""); }
  var all = (data.items || []).filter(function (x) { return x.term && x.def; });
  if (opt.h) { var hs = String(opt.h).split(","); all = all.filter(function (x) { return hs.indexOf(x.h) > -1; }); }
  if (opt.unit) { var us = String(opt.unit).split(","); all = all.filter(function (x) { return us.indexOf(String(x.unit)) > -1; }); }
  if (!all.length) { BG.msg(root, "Δεν υπάρχουν ακόμη κάρτες για εδώ."); return {}; }

  function picker() {
    root.innerHTML = "";
    var units = [], seen = {}, chosen = {};
    all.forEach(function (x) { if (x.unit && !seen[x.unit]) { seen[x.unit] = 1; units.push(x.unit); } });
    units.sort(function (a, b) { return a - b; });
    var row = h("div", { "class": "bg-row" });
    units.forEach(function (u) {
      var t = ((meta.units || {})[u] || {}).title || "";
      var b = h("button", { type: "button", "class": "bg-b2", "aria-pressed": "false", onclick: function () {
        chosen[u] = !chosen[u]; b.className = "bg-b2" + (chosen[u] ? " bg-on" : ""); b.setAttribute("aria-pressed", chosen[u] ? "true" : "false");
      } }, "Ενότητα " + u + (t ? ": " + t : ""));
      row.appendChild(b);
    });
    var rv = h("input", { type: "checkbox", id: "bg-flash-rev" }); rv.checked = rev;
    root.appendChild(h("p", null, "Διάλεξε ενότητες (καμία = όλες)."));
    root.appendChild(row);
    root.appendChild(h("p", null, [rv, h("label", { "for": "bg-flash-rev" }, " Πρώτα ο ορισμός, μετά ο όρος")]));
    root.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () {
      var pool = all.filter(function (x) { return chosen[x.unit]; });
      rev = rv.checked;
      run(pool.length ? pool : all, picker);
    } }, "Ξεκίνα"));
  }

  function run(pool, back) {
    var queue = BG.shuffle(pool, rng).slice(0, opt.n || pool.length), total = queue.length, known = 0, tries = 0, open = false, fin = false;
    root.innerHTML = "";
    var prog = root.appendChild(h("div", { "class": "bg-progress", "aria-live": "polite" }));
    var card = root.appendChild(h("button", { type: "button", "class": "bg-flash-card", onclick: flip }));
    var ctl = root.appendChild(h("div", { "class": "bg-row" }));
    var yes = h("button", { type: "button", "class": "bg-b", onclick: function () { known++; queue.shift(); tries++; show(); } }, "✔ Το ξέρω");
    var no = h("button", { type: "button", "class": "bg-b2", onclick: function () { queue.push(queue.shift()); tries++; show(); } }, "↻ Ξανά");
    ctl.appendChild(yes); ctl.appendChild(no);
    var bar = root.appendChild(h("div", { "class": "bg-row" }));
    bar.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { rev = !rev; show(); } }, "⇄ Ανάποδα"));
    bar.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { run(pool, back); } }, "Ανακάτεμα"));
    if (back) bar.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: back }, "Αλλαγή ενοτήτων"));
    function flip() {
      if (!queue.length) return;
      open = !open; draw();
    }
    function draw() {
      var c = queue[0], front = rev ? c.def : c.term, back2 = rev ? c.term : c.def;
      card.innerHTML = "";
      card.appendChild(h("span", { "class": "bg-flash-side" }, open ? (rev ? "Όρος" : "Ορισμός") : (rev ? "Ορισμός" : "Όρος")));
      card.appendChild(h("span", { "class": open ? "bg-flash-back" : "bg-flash-front" }, clean(open ? back2 : front)));
      if (open && c.p) card.appendChild(h("span", { "class": "bg-src" }, "Βιβλίο σελ. " + c.p));
      if (!open) card.appendChild(h("span", { "class": "bg-src" }, "πάτησε για να γυρίσει"));
      card.className = "bg-flash-card" + (open ? " bg-flash-open" : "");
      yes.disabled = no.disabled = !open;
    }
    function show() {
      open = false;
      prog.textContent = "Έμαθα " + known + " από " + total;
      if (!queue.length) {
        if (fin) return;
        fin = true;
        card.style.display = "none"; ctl.style.display = "none";
        root.insertBefore(h("div", { "class": "bg-score" }, "Μπράβο! Τις έμαθες όλες (" + total + " κάρτες, " + tries + " γυρίσματα)."), bar);
        api.done(total, total);
        return;
      }
      draw();
    }
    show();
  }

  function reset() { if (opt.mode === "pick") picker(); else run(all, null); }
  reset();
  return { reset: reset };
});
