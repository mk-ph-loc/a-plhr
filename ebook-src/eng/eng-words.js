/* eng-words.js · μηχανή «words»: κρυπτόλεξο και σταυρόλεξο από τους όρους (oroi).
   Δεδομένα: items [{term, def, unit, h, p}]. Λέξη = ο όρος χωρίς παρένθεση, μία λέξη, 3–12 γράμματα, κεφαλαία χωρίς τόνους.
   opt: unit = "1" ή "1,2" (σταθερές ενότητες, χωρίς επιλογή) · mode = krypto | stavro (μία μόνο καρτέλα) · n (λέξεις, 8) · seed
   Νέο πλέγμα σε κάθε άνοιγμα· «Εκτύπωση» για χαρτί. Τίποτα δεν αποθηκεύεται. */
BG.engine("words", function (root, opt, data, api) {
  "use strict";
  function stack(host, list) {           /* ενότητες η μία κάτω από την άλλη (χωρίς εσωτερικές καρτέλες) */
    list.forEach(function (it) {
      var sec = host.appendChild(BG.h("section", { "class": "bg-words-sec" }));
      if (list.length > 1) sec.appendChild(BG.h("h3", { "class": "bg-words-sectitle" }, it.title));
      it.build(sec);
    });
  }
  var h = BG.h, rng = BG.rng(opt.seed), meta = BG.get("meta") || {}, N = opt.n || 8;
  function word(term) {
    var s = String(term || "").replace(/\([^)]*\)/g, "").replace(/^\s+|\s+$/g, "");
    if (/\s/.test(s)) return null;
    s = s.toUpperCase();
    if (s.normalize) s = s.normalize("NFD").replace(/[̀-ͯ]/g, "");
    s = s.replace(/Ϊ/g, "Ι").replace(/Ϋ/g, "Υ");
    return /^[A-ZΑ-Ω]{3,12}$/.test(s) ? s : null;
  }
  var all = [], seen = {};
  (data.items || []).forEach(function (x) {
    var w = word(x.term);
    if (w && x.def && !seen[w]) { seen[w] = 1; all.push({ w: w, term: x.term, def: String(x.def).replace(/\*\*/g, ""), unit: x.unit, p: x.p }); }
  });
  var fixed = opt.unit !== undefined && opt.unit !== "" ? String(opt.unit).split(",") : null;
  if (fixed) all = all.filter(function (x) { return fixed.indexOf(String(x.unit)) > -1; });
  if (all.length < 3) { BG.msg(root, "Δεν υπάρχουν ακόμη αρκετοί όροι για κρυπτόλεξο ή σταυρόλεξο."); return {}; }

  function letters(u) { var a = []; u.forEach(function (x) { a = a.concat(x.w.split("")); }); return a; }
  function choose(pool) { return BG.shuffle(pool, rng).slice(0, N); }
  function printBtn() {
    return h("button", { type: "button", "class": "bg-b2", onclick: function () { try { window.print(); } catch (e) {} } }, "🖨 Εκτύπωση");
  }

  /* ---------- επιλογή ενοτήτων ---------- */
  function picker(el, start) {
    if (fixed) return start(all);
    var units = [], s = {}, chosen = {};
    all.forEach(function (x) { if (x.unit && !s[x.unit]) { s[x.unit] = 1; units.push(x.unit); } });
    units.sort(function (a, b) { return a - b; });
    var row = h("div", { "class": "bg-row" }), box = h("div");
    units.forEach(function (u) {
      var t = ((meta.units || {})[u] || {}).title || "";
      var b = h("button", { type: "button", "class": "bg-b2", "aria-pressed": "false", onclick: function () {
        chosen[u] = !chosen[u]; b.className = "bg-b2" + (chosen[u] ? " bg-on" : ""); b.setAttribute("aria-pressed", chosen[u] ? "true" : "false");
      } }, "Ενότητα " + u + (t ? ": " + t : ""));
      row.appendChild(b);
    });
    el.appendChild(h("p", { "class": "bg-words-noprint" }, "Διάλεξε ενότητες (καμία = όλες) και πάτησε «Νέο πλέγμα»."));
    el.appendChild(row);
    el.appendChild(h("button", { type: "button", "class": "bg-b bg-words-noprint", onclick: function () {
      var pool = all.filter(function (x) { return chosen[x.unit]; });
      if (pool.length < 3) pool = all;
      box.innerHTML = ""; start(pool, box);
    } }, "Νέο πλέγμα"));
    el.appendChild(box);
    start(all, box);
  }

  /* ---------- κρυπτόλεξο ---------- */
  function krypto(el, pool, box) {
    box = box || el;
    var list = choose(pool), S = 12, g = [], placed = [], i, j, DIRS = [[0, 1], [1, 0], [1, 1]];
    for (i = 0; i < S; i++) { g.push([]); for (j = 0; j < S; j++) g[i].push(""); }
    list.sort(function (a, b) { return b.w.length - a.w.length; });
    list.forEach(function (x) {
      for (var t = 0; t < 200; t++) {
        var d = DIRS[Math.floor(rng() * DIRS.length)], L = x.w.length;
        var r0 = Math.floor(rng() * (S - d[0] * (L - 1))), c0 = Math.floor(rng() * (S - d[1] * (L - 1))), ok = true, k;
        for (k = 0; k < L && ok; k++) { var c = g[r0 + d[0] * k][c0 + d[1] * k]; if (c && c !== x.w.charAt(k)) ok = false; }
        if (!ok) continue;
        for (k = 0; k < L; k++) g[r0 + d[0] * k][c0 + d[1] * k] = x.w.charAt(k);
        placed.push({ x: x, r: r0, c: c0, d: d, found: false });
        return;
      }
    });
    var fill = letters(list);
    for (i = 0; i < S; i++) for (j = 0; j < S; j++) if (!g[i][j]) g[i][j] = fill[Math.floor(rng() * fill.length)];
    var cells = [], sel = null, found = 0, fb = h("div", { "class": "bg-fb" });
    var tbl = h("div", { "class": "bg-words-grid", style: "grid-template-columns:repeat(" + S + ",1fr)", role: "grid", "aria-label": "κρυπτόλεξο" });
    for (i = 0; i < S; i++) { cells.push([]); for (j = 0; j < S; j++) (function (r, c) {
      var b = h("button", { type: "button", "class": "bg-words-cell", "aria-label": "γραμμή " + (r + 1) + ", στήλη " + (c + 1) + ": " + g[r][c], onclick: function () { tap(r, c); } }, g[r][c]);
      cells[r].push(b); tbl.appendChild(b);
    })(i, j); }
    var ul = h("ul", { "class": "bg-words-list" });
    placed.forEach(function (pl) { pl.li = ul.appendChild(h("li", null, [h("b", null, pl.x.w), " · " + pl.x.def])); });
    box.appendChild(h("p", { "class": "bg-words-noprint" }, "Βρες τις " + placed.length + " λέξεις (οριζόντια, κάθετα ή διαγώνια). Πάτησε το πρώτο και μετά το τελευταίο γράμμα της λέξης."));
    box.appendChild(h("div", { "class": "bg-words-wrap" }, [tbl, ul]));
    box.appendChild(fb);
    box.appendChild(h("div", { "class": "bg-row bg-words-noprint" }, [
      h("button", { type: "button", "class": "bg-b2", onclick: function () { placed.forEach(function (pl) { mark(pl, "bg-words-show"); }); } }, "Λύση"),
      printBtn()]));
    function mark(pl, cls) { for (var k = 0; k < pl.x.w.length; k++) { var b = cells[pl.r + pl.d[0] * k][pl.c + pl.d[1] * k]; if (b.className.indexOf(cls) < 0) b.className += " " + cls; } }
    function tap(r, c) {
      if (!sel) { sel = [r, c]; cells[r][c].className += " bg-on"; return; }
      var a = sel; sel = null;
      cells[a[0]][a[1]].className = cells[a[0]][a[1]].className.replace(" bg-on", "");
      for (var k = 0; k < placed.length; k++) {
        var pl = placed[k], L = pl.x.w.length - 1, er = pl.r + pl.d[0] * L, ec = pl.c + pl.d[1] * L;
        if (!pl.found && ((a[0] === pl.r && a[1] === pl.c && r === er && c === ec) || (r === pl.r && c === pl.c && a[0] === er && a[1] === ec))) {
          pl.found = true; found++; mark(pl, "bg-words-found"); pl.li.className = "bg-words-done";
          BG.fb(fb, true, pl.x.w + (found === placed.length ? " · Τις βρήκες όλες!" : " · Βρήκες " + found + " από " + placed.length + "."));
          if (found === placed.length) api.done(found, placed.length);
          return;
        }
      }
      BG.fb(fb, false, "Δεν είναι λέξη της λίστας. Πάτησε το πρώτο και το τελευταίο γράμμα.");
    }
  }

  /* ---------- σταυρόλεξο ---------- */
  function layout(list) {
    var B = {}, words = [];
    function key(r, c) { return r + "," + c; }
    function can(w, r, c, dr, dc) {
      var cross = 0, k;
      if (B[key(r - dr, c - dc)] || B[key(r + dr * w.length, c + dc * w.length)]) return -1;
      for (k = 0; k < w.length; k++) {
        var rr = r + dr * k, cc = c + dc * k, v = B[key(rr, cc)];
        if (v) { if (v !== w.charAt(k)) return -1; cross++; continue; }
        if (B[key(rr + dc, cc + dr)] || B[key(rr - dc, cc - dr)]) return -1;   /* γειτονικά κελιά κάθετα στην κατεύθυνση */
      }
      return cross === w.length ? -1 : cross;
    }
    function put(x, r, c, dr, dc) { for (var k = 0; k < x.w.length; k++) B[key(r + dr * k, c + dc * k)] = x.w.charAt(k); words.push({ x: x, r: r, c: c, dr: dr, dc: dc }); }
    list.forEach(function (x, idx) {
      if (!idx) { put(x, 0, 0, 0, 1); return; }
      var opts = [];
      words.forEach(function (pw) {
        for (var a = 0; a < pw.x.w.length; a++) for (var b = 0; b < x.w.length; b++) if (pw.x.w.charAt(a) === x.w.charAt(b)) {
          var dr = pw.dc, dc = pw.dr, r = pw.r + pw.dr * a - dr * b, c = pw.c + pw.dc * a - dc * b;
          if (can(x.w, r, c, dr, dc) > 0) opts.push([r, c, dr, dc]);
        }
      });
      if (opts.length) { var o = opts[Math.floor(rng() * opts.length)]; put(x, o[0], o[1], o[2], o[3]); }
    });
    return words;
  }
  function stavro(el, pool, box) {
    box = box || el;
    var best = [], t;
    for (t = 0; t < 12; t++) {
      var list = choose(pool).sort(function (a, b) { return b.w.length - a.w.length; }), w = layout(list);
      if (w.length > best.length) best = w;
      if (best.length >= Math.min(N, pool.length) - 1) break;
    }
    var r0 = 1e9, c0 = 1e9, r1 = -1e9, c1 = -1e9;
    best.forEach(function (w) {
      r0 = Math.min(r0, w.r); c0 = Math.min(c0, w.c);
      r1 = Math.max(r1, w.r + w.dr * (w.x.w.length - 1)); c1 = Math.max(c1, w.c + w.dc * (w.x.w.length - 1));
    });
    var R = r1 - r0 + 1, C = c1 - c0 + 1, sol = {}, num = {}, n = 0;
    best.sort(function (a, b) { return a.r - b.r || a.c - b.c; });
    best.forEach(function (w) {
      w.r -= r0; w.c -= c0;
      var k = w.r + "," + w.c;
      if (!num[k]) num[k] = ++n;
      w.n = num[k];
      for (var i = 0; i < w.x.w.length; i++) sol[(w.r + w.dr * i) + "," + (w.c + w.dc * i)] = w.x.w.charAt(i);
    });
    var grid = h("div", { "class": "bg-words-cw", style: "grid-template-columns:repeat(" + C + ",2.1rem)" }), inputs = {}, i, j;
    for (i = 0; i < R; i++) for (j = 0; j < C; j++) {
      var k = i + "," + j;
      if (!sol[k]) { grid.appendChild(h("div", { "class": "bg-words-blank" })); continue; }
      var inp = h("input", { type: "text", maxlength: "1", "class": "bg-words-in", "aria-label": "γράμμα γραμμή " + (i + 1) + " στήλη " + (j + 1), autocomplete: "off" });
      inputs[k] = inp;
      grid.appendChild(h("div", { "class": "bg-words-sq" }, [num[k] ? h("span", { "class": "bg-words-num" }, num[k]) : null, inp]));
    }
    function clues(dr, title) {
      var ul = h("ul", { "class": "bg-words-clues" });
      best.forEach(function (w) { if (w.dr === dr) ul.appendChild(h("li", null, [h("b", null, w.n + ". "), w.x.def + " (" + w.x.w.length + ")"])); });
      return h("div", null, [h("h4", null, title), ul]);
    }
    var fb = h("div", { "class": "bg-fb" });
    box.appendChild(h("p", { "class": "bg-words-noprint" }, "Γράψε ένα γράμμα σε κάθε τετράγωνο (κεφαλαία ή πεζά, με ή χωρίς τόνο)."));
    box.appendChild(h("div", { "class": "bg-words-wrap" }, [grid, h("div", null, [clues(0, "Οριζόντια"), clues(1, "Κάθετα")])]));
    box.appendChild(fb);
    box.appendChild(h("div", { "class": "bg-row bg-words-noprint" }, [
      h("button", { type: "button", "class": "bg-b", onclick: check }, "Έλεγχος"),
      h("button", { type: "button", "class": "bg-b2", onclick: function () { for (var k in inputs) if (inputs.hasOwnProperty(k)) { inputs[k].value = sol[k]; inputs[k].className = "bg-words-in"; } } }, "Λύση"),
      printBtn()]));
    function check() {
      var ok = 0, all = 0, empty = 0, k;
      for (k in inputs) if (inputs.hasOwnProperty(k)) {
        all++;
        var v = BG.norm(inputs[k].value).toUpperCase();
        if (!v) { empty++; inputs[k].className = "bg-words-in"; continue; }
        var good = v === sol[k];
        if (good) ok++;
        inputs[k].className = "bg-words-in " + (good ? "bg-words-ok" : "bg-words-no");
      }
      BG.fb(fb, ok === all, ok + " από " + all + " γράμματα σωστά" + (empty ? " · " + empty + " κενά." : "."));
      if (ok === all) api.done(best.length, best.length);
    }
  }

  var tabs = [
    { title: "Κρυπτόλεξο", build: function (el) { picker(el, function (pool, box) { krypto(el, pool, box); }); } },
    { title: "Σταυρόλεξο", build: function (el) { picker(el, function (pool, box) { stavro(el, pool, box); }); } }];
  if (opt.mode === "krypto") tabs = [tabs[0]];
  if (opt.mode === "stavro") tabs = [tabs[1]];
  stack(root.appendChild(h("div", { "class": "bg-words" })), tabs);
  return {};
});
