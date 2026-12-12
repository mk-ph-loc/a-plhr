/* eng-kwriter.js · μηχανή «kwriter»: μίνι επεξεργαστής κειμένου με αποστολές (Ώρες 22-25 · Ενότητα 7).
   opt: mode = edit | format | object | table (προαιρετικό: αν λείπει, διαβάζεται από κάθε αποστολή: kind).
   Δεδομένα: missions [{kind, title, task?, hint?, …}]
     edit:   {text, caret, goal, hint}                 (Backspace, Delete, κενό, Enter, γράμμα)
     format: {task, paras:[{t, goal:{bold,italic,underline,size,align,list}}]}
     object: {task, goal:{size, wrap, fill, text}, icon?}
     table:  {task, goal:{rows, cols, mergeTop}}
   Ό,τι γράφει ο μαθητής μπαίνει ΜΟΝΟ με textContent. Τίποτα δεν αποθηκεύεται. */
BG.engine("kwriter", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, all = (data.missions || []).slice();
  var mode = opt.mode;
  if (mode) all = all.filter(function (m) { return m.kind === mode; });
  if (!all.length) { BG.msg(root, "Δεν υπάρχουν ακόμη αποστολές για εδώ."); return {}; }
  var idx = 0, solved = 0, done = {};
  var WRAP = [["none", "Χωρίς αναδίπλωση"], ["before", "Πριν"], ["after", "Μετά"], ["parallel", "Παράλληλα"], ["through", "Μέσα από"], ["background", "Σε φόντο"]];
  var COLORS = [["yellow", "Κίτρινο", "#FFEB3B"], ["red", "Κόκκινο", "#EF5350"], ["blue", "Μπλε", "#42A5F5"], ["green", "Πράσινο", "#66BB6A"], ["white", "Άσπρο", "#FFFFFF"]];
  var SIZES = { small: "Μικρό", medium: "Μεσαίο", large: "Μεγάλο" };
  var LOREM = ["Σήμερα στο σχολείο μάθαμε", "να γράφουμε κείμενα στον", "υπολογιστή και να τα", "διορθώνουμε εύκολα και", "γρήγορα με το πληκτρολόγιο."];

  var head, body, fb, nav;
  function start() {
    root.innerHTML = "";
    head = root.appendChild(h("div", { "class": "bg-kwriter-head" }));
    body = root.appendChild(h("div", { "class": "bg-kwriter-body" }));
    fb = root.appendChild(h("div", { "class": "bg-fb", "aria-live": "polite" }));
    nav = root.appendChild(h("div", { "class": "bg-row" }));
    load();
  }
  function load() {
    var m = all[idx];
    head.innerHTML = ""; body.innerHTML = ""; fb.textContent = ""; fb.className = "bg-fb"; nav.innerHTML = "";
    head.appendChild(h("p", { "class": "bg-progress" }, "Αποστολή " + (idx + 1) + " από " + all.length + " · λυμένες: " + solved));
    head.appendChild(h("p", { "class": "bg-kwriter-title" }, m.title || ""));
    if (m.task) head.appendChild(h("p", { "class": "bg-kwriter-task" }, m.task));
    nav.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { load(); } }, "↺ Από την αρχή"));
    if (m.hint) nav.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { BG.fb(fb, true, "Βοήθεια: " + m.hint); } }, "💡 Βοήθεια"));
    nav.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { go(-1); } }, "◀ Προηγούμενη"));
    nav.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () { go(1); } }, "Επόμενη ▶"));
    ({ edit: mEdit, format: mFormat, object: mObject, table: mTable }[m.kind] || function () { BG.msg(body, "Άγνωστο είδος αποστολής."); })(m);
  }
  function go(d) { idx = (idx + d + all.length) % all.length; load(); }
  function win(msg) {
    if (!done[idx]) { done[idx] = 1; solved++; }
    BG.fb(fb, true, "✔ " + msg);
    if (solved === all.length) api.done(solved, all.length);
  }

  /* ---------- edit ---------- */
  function mEdit(m) {
    var text = String(m.text || ""), caret = Math.max(0, Math.min(text.length, m.caret || 0));
    var paper = body.appendChild(h("div", { "class": "bg-kwriter-paper", "aria-live": "polite" }));
    body.appendChild(h("p", { "class": "bg-src" }, "Στόχος: «" + String(m.goal).replace(/\n/g, " ⏎ ") + "»"));
    var row = body.appendChild(h("div", { "class": "bg-row" }));
    function key(label, fn, title) { row.appendChild(h("button", { type: "button", "class": "bg-b2", title: title || label, onclick: function () { fn(); draw(); } }, label)); }
    key("◀", function () { caret = Math.max(0, caret - 1); }, "Δρομέας αριστερά");
    key("▶", function () { caret = Math.min(text.length, caret + 1); }, "Δρομέας δεξιά");
    key("⌫ Backspace", function () { if (caret > 0) { text = text.slice(0, caret - 1) + text.slice(caret); caret--; } });
    key("⌦ Delete", function () { if (caret < text.length) text = text.slice(0, caret) + text.slice(caret + 1); });
    key("␣ Κενό", function () { text = text.slice(0, caret) + " " + text.slice(caret); caret++; });
    key("⏎ Enter", function () { text = text.slice(0, caret) + "\n" + text.slice(caret); caret++; });
    var inp = h("input", { type: "text", maxlength: "1", size: "2", "aria-label": "γράμμα", "class": "bg-field" });
    row.appendChild(inp);
    key("Γράψε γράμμα", function () { var c = inp.value; if (c) { text = text.slice(0, caret) + c + text.slice(caret); caret += c.length; inp.value = ""; } });
    function draw() {
      paper.innerHTML = "";
      var parts = (text.slice(0, caret) + "\u0001" + text.slice(caret)).split("\n");
      parts.forEach(function (p) {
        var line = h("p", { "class": "bg-kwriter-line" });
        var i = p.indexOf("\u0001");
        if (i < 0) line.appendChild(document.createTextNode(p || " "));
        else { line.appendChild(document.createTextNode(p.slice(0, i))); line.appendChild(h("span", { "class": "bg-kwriter-caret" }, "")); line.appendChild(document.createTextNode(p.slice(i + 1))); }
        paper.appendChild(line);
      });
      if (text === String(m.goal)) win("Μπράβο! Το κείμενο διορθώθηκε.");
      else { fb.textContent = ""; fb.className = "bg-fb"; }
    }
    draw();
  }

  /* ---------- format ---------- */
  function mFormat(m) {
    var DEF = { bold: 0, italic: 0, underline: 0, size: 12, align: "left", list: "" };
    var st = (m.paras || []).map(function () { return { bold: 0, italic: 0, underline: 0, size: 12, align: "left", list: "" }; });
    var sel = 0;
    var bar = body.appendChild(h("div", { "class": "bg-row bg-kwriter-bar" }));
    var paper = body.appendChild(h("div", { "class": "bg-kwriter-paper" }));
    function tog(k) { return function () { st[sel][k] = st[sel][k] ? 0 : 1; draw(); }; }
    function set(k, v) { return function () { st[sel][k] = (st[sel][k] === v && k === "list") ? "" : v; draw(); }; }
    bar.appendChild(h("button", { type: "button", "class": "bg-b2", title: "Έντονα", onclick: tog("bold") }, h("b", null, "B")));
    bar.appendChild(h("button", { type: "button", "class": "bg-b2", title: "Πλάγια", onclick: tog("italic") }, h("i", null, "I")));
    bar.appendChild(h("button", { type: "button", "class": "bg-b2", title: "Υπογράμμιση", onclick: tog("underline") }, h("u", null, "U")));
    var sz = h("select", { "aria-label": "Μέγεθος", "class": "bg-field", onchange: function () { st[sel].size = +sz.value; draw(); } });
    [10, 12, 14, 16, 18, 20, 24].forEach(function (n) { sz.appendChild(h("option", { value: String(n) }, String(n))); });
    sz.value = "12"; bar.appendChild(sz);
    [["left", "⬅ Αριστερά"], ["center", "↔ Κέντρο"], ["right", "➡ Δεξιά"], ["justify", "☰ Πλήρης"]].forEach(function (a) { bar.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: set("align", a[0]) }, a[1])); });
    bar.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: set("list", "bullet") }, "• Κουκκίδες"));
    bar.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: set("list", "number") }, "1. Αρίθμηση"));
    body.appendChild(h("div", { "class": "bg-row" }, [h("button", { type: "button", "class": "bg-b", onclick: check }, "Έλεγχος")]));
    function draw() {
      paper.innerHTML = "";
      var num = 0;
      (m.paras || []).forEach(function (p, i) {
        var s = st[i];
        if (s.list === "number") num++; else num = 0;
        var el = h("p", { "class": "bg-kwriter-para" + (i === sel ? " bg-on" : ""), tabindex: "0", onclick: function () { sel = i; sz.value = String(st[i].size); draw(); } });
        el.style.fontWeight = s.bold ? "700" : "400"; el.style.fontStyle = s.italic ? "italic" : "normal";
        el.style.textDecoration = s.underline ? "underline" : "none"; el.style.fontSize = (s.size * 1.1) + "px"; el.style.textAlign = s.align;
        var pre = s.list === "bullet" ? "• " : s.list === "number" ? num + ". " : "";
        el.appendChild(document.createTextNode(pre + p.t));
        paper.appendChild(el);
      });
    }
    function check() {
      var bad = [];
      (m.paras || []).forEach(function (p, i) {
        var g = {}, k, ok = true;
        for (k in DEF) g[k] = DEF[k];
        for (k in (p.goal || {})) g[k] = p.goal[k];
        for (k in DEF) if (String(st[i][k]) !== String(g[k])) ok = false;
        if (!ok) bad.push(i + 1);
      });
      if (!bad.length) win("Σωστή μορφοποίηση!");
      else BG.fb(fb, false, "Δες ξανά τις παραγράφους: " + bad.join(", ") + ". Έλεγξε μέγεθος, στοίχιση, έντονα, πλάγια, υπογράμμιση και λίστα.");
    }
    draw();
  }

  /* ---------- object ---------- */
  function mObject(m) {
    var g = m.goal || {}, hasFill = g.fill !== undefined || g.text !== undefined;
    var icon = m.icon || (/κλόουν/i.test(m.title || "") ? "🤡" : /κομφετί/i.test(m.title || "") ? "🎊" : "🖼️");
    var s = { size: "medium", wrap: "none", fill: "white", text: "" };
    var ctl = body.appendChild(h("div", { "class": "bg-row" }));
    var page = body.appendChild(h("div", { "class": "bg-kwriter-paper bg-kwriter-page" }));
    function row(label, kids) { var r = h("div", { "class": "bg-row" }, [h("span", { "class": "bg-kwriter-lbl" }, label)]); kids.forEach(function (k) { r.appendChild(k); }); body.insertBefore(r, page); return r; }
    function btn(txt, fn) { return h("button", { type: "button", "class": "bg-b2", onclick: function () { fn(); draw(); } }, txt); }
    body.removeChild(ctl);
    if (g.size !== undefined) row("Μέγεθος:", Object.keys(SIZES).map(function (k) { return btn(SIZES[k], function () { s.size = k; }); }));
    if (g.wrap !== undefined) row("Αναδίπλωση:", WRAP.map(function (w) { return btn(w[1], function () { s.wrap = w[0]; }); }));
    if (g.fill !== undefined) row("Χρώμα:", COLORS.map(function (c) { return btn(c[1], function () { s.fill = c[0]; }); }));
    if (g.text !== undefined) {
      var ti = h("input", { type: "text", "class": "bg-field", size: "28", "aria-label": "Κείμενο μέσα στο σχήμα", maxlength: "60", oninput: function () { s.text = ti.value; draw(); } });
      row("Κείμενο στο σχήμα:", [ti]);
    }
    body.appendChild(h("div", { "class": "bg-row" }, [h("button", { type: "button", "class": "bg-b", onclick: check }, "Έλεγχος")]));
    function draw() {
      page.innerHTML = "";
      var sizePx = { small: 40, medium: 70, large: 110 }[s.size];
      var obj = h("div", { "class": "bg-kwriter-obj bg-kwriter-w-" + s.wrap });
      if (hasFill) {
        var col = "#fff"; COLORS.forEach(function (c) { if (c[0] === s.fill) col = c[2]; });
        obj.style.background = col; obj.style.width = "170px"; obj.style.height = "56px"; obj.style.border = "2px solid #555"; obj.style.borderRadius = "10px";
        obj.appendChild(document.createTextNode(s.text));
      } else {
        obj.style.fontSize = sizePx + "px"; obj.style.lineHeight = "1"; obj.appendChild(document.createTextNode(icon));
      }
      var txt = h("div", { "class": "bg-kwriter-txt" }, LOREM.map(function (l) { return h("p", null, l); }));
      if (s.wrap === "before") { page.appendChild(obj); page.appendChild(txt); }
      else if (s.wrap === "after") { page.appendChild(txt); page.appendChild(obj); }
      else { page.appendChild(obj); page.appendChild(txt); }
    }
    function check() {
      var ok = true;
      ["size", "wrap", "fill"].forEach(function (k) { if (g[k] !== undefined && s[k] !== g[k]) ok = false; });
      if (g.text !== undefined && BG.norm(s.text) !== BG.norm(g.text)) ok = false;
      if (ok) win("Σωστά! Το αντικείμενο έγινε όπως ζητήθηκε.");
      else BG.fb(fb, false, "Όχι ακόμη. Διάβασε ξανά την εκφώνηση και δες τα κουμπιά.");
    }
    draw();
  }

  /* ---------- table ---------- */
  function mTable(m) {
    var g = m.goal || {}, st = { rows: 2, cols: 2, merge: 0 };
    var r1 = body.appendChild(h("div", { "class": "bg-row" }));
    var out = body.appendChild(h("div", { "class": "bg-kwriter-paper" }));
    function step(label, k, lo, hi) {
      var v = h("strong", { "class": "bg-kwriter-val" }, String(st[k]));
      r1.appendChild(h("span", { "class": "bg-kwriter-lbl" }, label));
      r1.appendChild(h("button", { type: "button", "class": "bg-b2", "aria-label": label + " λιγότερα", onclick: function () { st[k] = Math.max(lo, st[k] - 1); v.textContent = st[k]; draw(); } }, "−"));
      r1.appendChild(v);
      r1.appendChild(h("button", { type: "button", "class": "bg-b2", "aria-label": label + " περισσότερα", onclick: function () { st[k] = Math.min(hi, st[k] + 1); v.textContent = st[k]; draw(); } }, "+"));
    }
    step("Στήλες:", "cols", 1, 8); step("Γραμμές:", "rows", 1, 10);
    r1.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { st.merge = st.merge ? 0 : 1; draw(); } }, "⊞ Συγχώνευση πρώτης γραμμής"));
    body.appendChild(h("div", { "class": "bg-row" }, [h("button", { type: "button", "class": "bg-b", onclick: check }, "Έλεγχος")]));
    function draw() {
      out.innerHTML = "";
      var t = h("table", { "class": "bg-tbl" });
      for (var r = 0; r < st.rows; r++) {
        var tr = h("tr");
        if (r === 0 && st.merge && st.cols > 1) tr.appendChild(h("td", { colspan: String(st.cols), "class": "bg-kwriter-merged" }, " "));
        else for (var c = 0; c < st.cols; c++) tr.appendChild(h("td", null, " "));
        t.appendChild(tr);
      }
      out.appendChild(t);
    }
    function check() {
      var ok = st.rows === g.rows && st.cols === g.cols && (st.merge ? 1 : 0) === (g.mergeTop ? 1 : 0);
      if (ok) win("Σωστός πίνακας!");
      else BG.fb(fb, false, "Μέτρησε ξανά στήλες και γραμμές και δες αν χρειάζεται συγχώνευση.");
    }
    draw();
  }

  start();
  return { reset: function () { idx = 0; solved = 0; done = {}; start(); } };
});
