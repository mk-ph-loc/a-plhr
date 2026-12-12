/* eng-pixel.js · μηχανή «pixel»: ψηφιακή εικόνα (Ώρα 4, Βιβλίο σελ. 15–19).
   opt: mode = (κενό) όλες οι καρτέλες · gen (μόνο Άσκηση) · seed
   Καρτέλες: Ζωγραφίζω με pixels (8×8 / 16×16, βάθος χρώματος 1/8/24 bits → μέγεθος) · Μίκτης RGB · Μέγεθος φωτογραφίας · Άσκηση.
   Δεδομένα (gen-pixel): gen: [{hour: h04, kind: pixels|size|save, vars}] — οι ασκήσεις χρησιμοποιούν ΜΟΝΟ αυτές τις τιμές. */
BG.engine("pixel", function (root, opt, data, api) {
  "use strict";
  function stack(host, list) {           /* ενότητες η μία κάτω από την άλλη (χωρίς εσωτερικές καρτέλες) */
    list.forEach(function (it) {
      var sec = host.appendChild(BG.h("section", { "class": "bg-pixel-sec" }));
      if (list.length > 1) sec.appendChild(BG.h("h3", { "class": "bg-pixel-sectitle" }, it.title));
      it.build(sec);
    });
  }
  var h = BG.h, rng = BG.rng(opt.seed);
  var PAL = [["μαύρο", 0, 0, 0], ["άσπρο", 255, 255, 255], ["κόκκινο", 255, 0, 0], ["πράσινο", 0, 255, 0],
    ["μπλε", 0, 0, 255], ["κίτρινο", 255, 255, 0], ["κυανό", 0, 255, 255], ["ματζέντα", 255, 0, 255]];

  function r6(x) { return Math.round(x * 1e6) / 1e6; }
  function th(n) {
    var s = BG.fmt(r6(n)).split(","), i = s[0], out = "";
    while (i.length > 3) { out = "." + i.slice(-3) + out; i = i.slice(0, -3); }
    return i + out + (s[1] ? "," + s[1] : "");
  }
  function rgb(c) { return "rgb(" + c[1] + "," + c[2] + "," + c[3] + ")"; }
  function pick(a) { return a[Math.floor(rng() * a.length)]; }
  function field(v, label) { return h("input", { type: "text", inputmode: "decimal", "class": "bg-field bg-pixel-in", value: v, "aria-label": label }); }
  function lines(el, arr) {
    el.innerHTML = "";
    var ol = h("ol", { "class": "bg-pixel-steps" });
    arr.forEach(function (s) { ol.appendChild(h("li", null, s)); });
    el.appendChild(ol);
  }
  function gens(kind) {
    var g = data.gen instanceof Array ? data.gen : data.gen ? [data.gen] : [];
    for (var i = 0; i < g.length; i++) if (g[i].kind === kind && g[i].vars) return g[i].vars;
    return null;
  }

  /* ---------- Ζωγραφίζω με pixels ---------- */
  function paint(p) {
    var size = 8, depth = 24, cur = 2, cells = [], grid = h("div", { "class": "bg-pixel-grid", role: "grid", "aria-label": "πλέγμα pixels" });
    var palRow = h("div", { "class": "bg-row" }), info = h("div", { "class": "bg-pixel-info", "aria-live": "polite" });
    var sizeRow = h("div", { "class": "bg-row" }), depthRow = h("div", { "class": "bg-row" }), sizeBtns = [], depthBtns = [];
    p.appendChild(h("p", null, "Διάλεξε χρώμα και πάτησε τα τετράγωνα. Κάθε τετράγωνο είναι ένα pixel (εικονοστοιχείο)."));
    p.appendChild(palRow);
    [8, 16].forEach(function (s) {
      var b = h("button", { type: "button", "class": "bg-b2", onclick: function () { size = s; build(); } }, s + " × " + s);
      b.bgV = s; sizeBtns.push(b); sizeRow.appendChild(b);
    });
    sizeRow.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { for (var i = 0; i < cells.length; i++) cells[i] = 1; draw(); } }, "Καθάρισμα"));
    [1, 8, 24].forEach(function (d) {
      var b = h("button", { type: "button", "class": "bg-b2", onclick: function () { depth = d; if (d === 1) { cells = cells.map(function (c) { return c === 1 ? 1 : 0; }); if (cur > 1) cur = 0; } palette(); draw(); } }, d + (d === 1 ? " bit" : " bits"));
      b.bgV = d; depthBtns.push(b); depthRow.appendChild(b);
    });
    p.appendChild(h("div", { "class": "bg-row" }, [h("span", null, "Μέγεθος πλέγματος:"), sizeRow]));
    p.appendChild(h("div", { "class": "bg-row" }, [h("span", null, "Βάθος χρώματος:"), depthRow]));
    p.appendChild(grid); p.appendChild(info);
    function palette() {
      palRow.innerHTML = "";
      PAL.forEach(function (c, i) {
        if (depth === 1 && i > 1) return;
        palRow.appendChild(h("button", { type: "button", "class": "bg-pixel-sw" + (i === cur ? " bg-on" : ""), title: c[0], "aria-label": c[0] + " (" + c[1] + ", " + c[2] + ", " + c[3] + ")",
          style: "background:" + rgb(c), onclick: function () { cur = i; palette(); } }));
      });
      var c = PAL[cur];
      palRow.appendChild(h("span", { "class": "bg-pixel-code" }, c[0] + " = (" + c[1] + ", " + c[2] + ", " + c[3] + ")"));
    }
    function build() {
      cells = []; for (var i = 0; i < size * size; i++) cells.push(1);
      draw();
    }
    function draw() {
      grid.innerHTML = "";
      grid.style.gridTemplateColumns = "repeat(" + size + ", 1fr)";
      grid.className = "bg-pixel-grid bg-pixel-g" + size;
      cells.forEach(function (c, i) {
        grid.appendChild(h("button", { type: "button", "class": "bg-pixel-cell", style: "background:" + rgb(PAL[c]), "aria-label": "pixel " + (i + 1) + ": " + PAL[c][0],
          onclick: function () { cells[i] = cur; this.style.background = rgb(PAL[cur]); this.setAttribute("aria-label", "pixel " + (i + 1) + ": " + PAL[cur][0]); } }));
      });
      sizeBtns.forEach(function (b) { b.className = "bg-b2" + (b.bgV === size ? " bg-on" : ""); });
      depthBtns.forEach(function (b) { b.className = "bg-b2" + (b.bgV === depth ? " bg-on" : ""); });
      var px = size * size, bits = px * depth;
      info.innerHTML = "";
      lines(info, ["Pixels: " + size + " · " + size + " = " + th(px) + ".",
        "Βάθος χρώματος " + depth + (depth === 1 ? " bit: μόνο 2 χρώματα (μαύρο, άσπρο)." : depth === 8 ? " bits: έως 256 χρώματα." : " bits: 8 για κόκκινο, 8 για πράσινο, 8 για μπλε."),
        "Μέγεθος χωρίς συμπίεση: " + th(px) + " · " + depth + " = " + th(bits) + " bits = " + th(bits) + " : 8 = " + th(bits / 8) + " Bytes."]);
    }
    palette(); build();
  }

  /* ---------- Μίκτης RGB ---------- */
  function mixer(p) {
    var v = [255, 255, 0], names = ["Κόκκινο (R)", "Πράσινο (G)", "Μπλε (B)"], sl = [], nums = [];
    var sw = h("div", { "class": "bg-pixel-mix" }), code = h("div", { "class": "bg-score", "aria-live": "polite" });
    p.appendChild(h("p", null, "Κάθε χρώμα φτιάχνεται από κόκκινο, πράσινο και μπλε, με τιμές από 0 έως 255. Το 0 είναι σβηστό, το 255 το πιο φωτεινό."));
    names.forEach(function (n, i) {
      var s = h("input", { type: "range", min: "0", max: "255", value: v[i], "class": "bg-pixel-range", "aria-label": n });
      var num = h("input", { type: "number", min: "0", max: "255", value: v[i], "class": "bg-field bg-pixel-in", "aria-label": n + " τιμή" });
      s.addEventListener("input", function () { v[i] = Number(s.value); draw(); });
      num.addEventListener("input", function () { var x = parseInt(num.value, 10); if (!isNaN(x)) { v[i] = Math.max(0, Math.min(255, x)); draw(true); } });
      sl.push(s); nums.push(num);
      p.appendChild(h("div", { "class": "bg-row" }, [h("span", { "class": "bg-pixel-lab" }, n), s, num]));
    });
    var pre = h("div", { "class": "bg-row" });
    PAL.forEach(function (c) {
      pre.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { v = [c[1], c[2], c[3]]; draw(); } }, c[0]));
    });
    p.appendChild(h("div", { "class": "bg-row" }, [sw, code]));
    p.appendChild(h("p", { "class": "bg-note" }, "Δοκίμασε τα έτοιμα χρώματα:"));
    p.appendChild(pre);
    function draw(fromNum) {
      for (var i = 0; i < 3; i++) { sl[i].value = v[i]; if (!fromNum) nums[i].value = v[i]; }
      sw.style.background = "rgb(" + v.join(",") + ")";
      var name = "";
      PAL.forEach(function (c) { if (c[1] === v[0] && c[2] === v[1] && c[3] === v[2]) name = " = " + c[0]; });
      code.textContent = "(" + v.join(", ") + ")" + name;
    }
    draw();
  }

  /* ---------- Μέγεθος φωτογραφίας ---------- */
  function photo(p) {
    var mp = field("2", "MegaPixels"), dp = h("select", { "class": "bg-field", "aria-label": "βάθος χρώματος" }), cm = field("", "συμπιεσμένο μέγεθος MB");
    [24, 8, 1].forEach(function (d) { dp.appendChild(h("option", { value: d }, d + (d === 1 ? " bit" : " bits"))); });
    var res = h("div", { "class": "bg-score", "aria-live": "polite" }), st = h("div"), fb = h("div", { "class": "bg-fb" });
    p.appendChild(h("p", null, "Πόσο χώρο πιάνει μια φωτογραφία χωρίς συμπίεση; Μέγεθος (MB) = MP · βάθος χρώματος : 8."));
    p.appendChild(h("div", { "class": "bg-row" }, [h("span", null, "MegaPixels (MP):"), mp, h("span", null, "Βάθος χρώματος:"), dp]));
    p.appendChild(h("div", { "class": "bg-row" }, [h("span", null, "Συμπιεσμένο αρχείο (MB, προαιρετικά):"), cm,
      h("button", { type: "button", "class": "bg-b", onclick: go }, "Υπολογισμός")]));
    p.appendChild(fb); p.appendChild(res); p.appendChild(st);
    function go() {
      var m = BG.num(mp.value), d = Number(dp.value), c = /\S/.test(cm.value) ? BG.num(cm.value) : null;
      if (isNaN(m) || m <= 0 || (c !== null && (isNaN(c) || c < 0))) { BG.fb(fb, false, "Γράψε τα MP (π.χ. 2) και, αν θέλεις, το συμπιεσμένο μέγεθος."); res.textContent = ""; st.innerHTML = ""; return; }
      fb.className = "bg-fb"; fb.innerHTML = "";
      var mbit = r6(m * d), mb = r6(mbit / 8), steps = [th(m) + " · " + d + " = " + th(mbit) + " Mbits.", th(mbit) + " : 8 = " + th(mb) + " MB (χωρίς συμπίεση)."];
      if (c !== null) steps.push("Εξοικονόμηση με συμπίεση: " + th(mb) + " − " + th(c) + " = " + th(r6(mb - c)) + " MB.");
      res.textContent = "Χωρίς συμπίεση: " + th(mb) + " MB";
      lines(st, steps);
    }
    go();
  }

  /* ---------- Γεννήτρια ασκήσεων ---------- */
  var MAKERS = {
    pixels: function (v) {
      var w = pick(v.w), hh = pick(v.h);
      return { q: "Πόσα pixels έχει εικόνα " + th(w) + " x " + th(hh) + ";", a: w * hh, u: "pixels", steps: ["Pixels = οριζόντια · κάθετα.", th(w) + " · " + th(hh) + " = " + th(w * hh) + " pixels."] };
    },
    size: function (v) {
      var m = pick(v.mp), d = pick(v.depth);
      return { q: "Φωτογραφία " + th(m) + " MP, βάθος χρώματος " + d + " bits, χωρίς συμπίεση. Πόσα MB πιάνει;", a: r6(m * d / 8), u: "MB",
        steps: [th(m) + " · " + d + " = " + th(m * d) + " Mbits.", th(m * d) + " : 8 = " + th(r6(m * d / 8)) + " MB."] };
    },
    save: function (v) {
      var m = pick(v.mp), c = pick(v.comp), mb = m * 24 / 8;
      return { q: "Φωτογραφία " + th(m) + " MP, 24 bits, συμπιεσμένη " + th(c) + " MB. Πόσα MB εξοικονομούμε;", a: mb - c, u: "MB",
        steps: [th(m) + " · 24 = " + th(m * 24) + " Mbits.", th(m * 24) + " : 8 = " + th(mb) + " MB χωρίς συμπίεση.", th(mb) + " − " + th(c) + " = " + th(mb - c) + " MB."] };
    }
  };
  function exercise(p) {
    var avail = ["pixels", "size", "save"].filter(function (k) { return gens(k); });
    if (!avail.length) return BG.msg(p, "Δεν υπάρχουν ακόμη δεδομένα για ασκήσεις.");
    var right = 0, tried = 0, ex, done;
    var q = h("p", { "class": "bg-pixel-q" }), inp = field("", "απάντηση"), u = h("span"), fb = h("div", { "class": "bg-fb" });
    var sol = h("div"), score = h("div", { "class": "bg-progress", "aria-live": "polite" });
    p.appendChild(h("p", { "class": "bg-note" }, "Νέα άσκηση κάθε φορά. Γράψε μόνο τον αριθμό (π.χ. 4.000 ή 4000)."));
    p.appendChild(q);
    p.appendChild(h("div", { "class": "bg-row" }, [inp, u, h("button", { type: "button", "class": "bg-b", onclick: check }, "Έλεγχος"),
      h("button", { type: "button", "class": "bg-b2", onclick: function () { lines(sol, ex.steps); } }, "Λύση"),
      h("button", { type: "button", "class": "bg-b2", onclick: next }, "Νέα άσκηση ▶")]));
    p.appendChild(fb); p.appendChild(sol); p.appendChild(score);
    inp.addEventListener("keydown", function (e) { if (e.keyCode === 13) check(); });
    function next() {
      var k = pick(avail);
      ex = MAKERS[k](gens(k)); done = false;
      q.textContent = ex.q; u.textContent = ex.u; inp.value = ""; fb.className = "bg-fb"; fb.innerHTML = ""; sol.innerHTML = "";
    }
    function check() {
      if (!/\S/.test(inp.value)) { BG.fb(fb, false, "Γράψε πρώτα μια απάντηση."); return; }
      var r = BG.check({ t: "num", a: ex.a }, inp.value);
      if (!done) { done = true; tried++; if (r.ok) right++; api.done(right, tried); }
      BG.fb(fb, r.ok, r.ok ? "" : "Δοκίμασε ξανά ή πάτησε «Λύση».");
      if (r.ok) lines(sol, ex.steps);
      score.textContent = "Σωστές με την πρώτη: " + right + " από " + tried;
    }
    next();
  }

  var list = opt.mode === "gen" ? [{ title: "Άσκηση", build: exercise }] :
    [{ title: "Ζωγραφίζω με pixels", build: paint }, { title: "Μίκτης RGB", build: mixer }, { title: "Μέγεθος φωτογραφίας", build: photo }, { title: "Άσκηση", build: exercise }];
  stack(root.appendChild(h("div", { "class": "bg-pixel" })), list);
  return {};
});
