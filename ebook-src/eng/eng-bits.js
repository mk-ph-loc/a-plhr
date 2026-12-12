/* eng-bits.js · μηχανή «bits» (Ώρα 1, Βιβλίο σελ. 7–8). Μεταφορά του interactives/bits-explorer.
   Καρτέλες: 1. Εξερεύνηση (+/− bits, διπλασιασμός) · 2. Πόσα bits χρειάζομαι; · 3. Κωδικοποίηση.
   Δεν χρειάζεται δεδομένα. opt: tab = 1|2|3 (μόνο μία καρτέλα). innerHTML μόνο με αριθμούς/σταθερά κείμενα. */
BG.engine("bits", function (root, opt, data, api) {
  "use strict";
  function stack(host, list) {           /* ενότητες η μία κάτω από την άλλη (χωρίς εσωτερικές καρτέλες) */
    list.forEach(function (it) {
      var sec = host.appendChild(BG.h("section", { "class": "bg-bits-sec" }));
      if (list.length > 1) sec.appendChild(BG.h("h3", { "class": "bg-bits-sectitle" }, it.title));
      it.build(sec);
    });
  }
  var h = BG.h;
  var SETS = {
    epoxes: { label: "Εποχές", items: ["Χειμώνας", "Άνοιξη", "Καλοκαίρι", "Φθινόπωρο"] },
    fanari: { label: "Φανάρι", items: ["Κόκκινο", "Πορτοκαλί", "Πράσινο"] },
    meres: { label: "Μέρες", items: ["Κυριακή", "Δευτέρα", "Τρίτη", "Τετάρτη", "Πέμπτη", "Παρασκευή", "Σάββατο"] },
    mines: { label: "Μήνες", items: ["Ιανουάριος", "Φεβρουάριος", "Μάρτιος", "Απρίλιος", "Μάιος", "Ιούνιος", "Ιούλιος", "Αύγουστος", "Σεπτέμβριος", "Οκτώβριος", "Νοέμβριος", "Δεκέμβριος"] }
  };
  var PRESETS = [["Εποχές", 4], ["Μέρες εβδομάδας", 7], ["Μήνες", 12], ["Ελληνικά κεφαλαία", 24], ["Μέρες μήνα", 31]];
  function pad(s, n) { while (s.length < n) s = "0" + s; return s; }
  function code(i, n) { return pad(i.toString(2), n); }
  function bitsFor(N) { var n = 1; while (Math.pow(2, n) < N) n++; return n; }
  function left(k) { return k === 0 ? "δεν περισσεύει κανένας συνδυασμός" : (k === 1 ? "περισσεύει 1 συνδυασμός" : "περισσεύουν " + k + " συνδυασμοί"); }
  function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }

  /* 1. Εξερεύνηση */
  function explore(p) {
    var n = 2;
    var nEl = h("b"), total = h("p", { "class": "bg-total" }), chain = h("div", { "class": "bg-chain" });
    var g0h = h("h4"), g0 = h("div", { "class": "bg-grid" }), g1h = h("h4"), g1 = h("div", { "class": "bg-grid" });
    var g1box = h("div", null, [g1h, g1]), hint = h("p", { "class": "bg-hint" });
    function btn(d, label, aria) {
      return h("button", { type: "button", "class": "bg-btn", "aria-label": aria, onclick: function () { n = Math.max(1, Math.min(8, n + d)); draw(); } }, label);
    }
    p.appendChild(h("div", { "class": "bg-ctrl" }, [btn(-1, "−", "ένα bit λιγότερο"), h("span", null, ["Πλήθος bits: ", nEl]), btn(1, "+", "ένα bit περισσότερο")]));
    p.appendChild(total); p.appendChild(chain);
    p.appendChild(h("div", { "class": "bg-groups" }, [h("div", null, [g0h, g0]), g1box]));
    p.appendChild(hint);
    function draw() {
      var all = Math.pow(2, n), half = all / 2, i, s0 = "", s1 = "", ch = "";
      nEl.textContent = n;
      total.innerHTML = "Συνδυασμοί: " + BG.sup("2^" + n) + " = <span class='bg-big'>" + all + "</span>";
      for (i = 1; i <= 8; i++) ch += "<span class='" + (i === n ? "bg-cur" : (i < n ? "bg-past" : "")) + "'>" + Math.pow(2, i) + "</span>" + (i < 8 ? "<i>×2</i>" : "");
      chain.innerHTML = ch;
      for (i = 0; i < all; i++) {
        var c = code(i, n), cell = "<span><b>" + c.charAt(0) + "</b>" + c.slice(1) + "</span>";
        if (i < half) s0 += cell; else s1 += cell;
      }
      if (n === 1) {
        g0h.textContent = "Ένα bit: 0 ή 1"; g1box.style.display = "none";
        g0.innerHTML = "<span><b>0</b></span><span><b>1</b></span>";
        hint.textContent = "Πάτησε + για να προσθέσεις ένα bit.";
      } else {
        g1box.style.display = "";
        g0h.textContent = "Με 0 μπροστά (" + half + ")"; g1h.textContent = "Με 1 μπροστά (" + half + ")";
        g0.innerHTML = s0; g1.innerHTML = s1;
        hint.innerHTML = "Οι " + half + " συνδυασμοί των " + (n - 1) + " bits γράφονται μία φορά με <b>0</b> και μία με <b>1</b> μπροστά: " +
          half + " + " + half + " = <b>" + all + "</b>. Κάθε νέο bit <b>διπλασιάζει</b> τους συνδυασμούς.";
      }
    }
    draw();
  }

  /* 2. Πόσα bits χρειάζομαι; */
  function needed(p) {
    var inp = h("input", { type: "number", "class": "bg-in", min: "2", max: "1000", value: "12", "aria-label": "πλήθος" });
    var tb = h("tbody"), ans = h("p", { "class": "bg-answer" }), shown = 0, pre = h("p");
    p.appendChild(h("p", null, ["Πόσα πράγματα θέλεις να κωδικοποιήσεις; ", inp, " ",
      h("button", { type: "button", "class": "bg-act", onclick: step }, "Επόμενη δοκιμή"), " ",
      h("button", { type: "button", "class": "bg-act", onclick: function () { var t = bitsFor(N()); while (shown < t) step(); } }, "Όλες οι δοκιμές")]));
    p.appendChild(pre);
    p.appendChild(h("table", { "class": "bg-tbl" }, [h("thead", null, h("tr", null, [h("th", null, "Bits"), h("th", null, "Συνδυασμοί"), h("th", null, "Φτάνουν;")])), tb]));
    p.appendChild(ans);
    PRESETS.forEach(function (pr) {
      pre.appendChild(h("button", { type: "button", "class": "bg-chip", onclick: function () { inp.value = pr[1]; reset(); } }, pr[0] + " (" + pr[1] + ")"));
    });
    function N() { var v = parseInt(inp.value, 10); return isNaN(v) ? 2 : Math.max(2, Math.min(1000, v)); }
    function reset() { shown = 0; tb.innerHTML = ""; ans.innerHTML = ""; }
    function step() {
      var target = bitsFor(N());
      if (shown >= target) return;
      shown++;
      var c = Math.pow(2, shown), ok = c >= N();
      tb.appendChild(h("tr", { "class": ok ? "bg-yes" : "bg-no" }, [h("td", null, shown), h("td", null, BG.sup("2^" + shown) + " = " + c), h("td", null, ok ? "ΝΑΙ" : "ΟΧΙ")]));
      if (ok) {
        ans.innerHTML = "";
        BG.add(ans, ["Χρειάζονται ", h("b", null, shown + " bits"), ". " + cap(left(c - N())) + " (" + c + " − " + N() + ")."]);
      }
    }
    inp.addEventListener("input", reset);
  }

  /* 3. Κωδικοποίηση */
  function encode(p) {
    var pre = h("p"), sum = h("p"), tb = h("tbody"), cur = "meres";
    p.appendChild(pre); p.appendChild(sum);
    p.appendChild(h("table", { "class": "bg-tbl" }, [h("thead", null, h("tr", null, [h("th", null, "Α/Α"), h("th", null, "Συνδυασμός"), h("th", null, "Σημαίνει")])), tb]));
    ["epoxes", "fanari", "meres", "mines"].forEach(function (k) {
      pre.appendChild(h("button", { type: "button", "class": "bg-chip", onclick: function () { cur = k; draw(); } }, SETS[k].label + " (" + SETS[k].items.length + ")"));
    });
    function draw() {
      var items = SETS[cur].items, n = bitsFor(items.length), all = Math.pow(2, n), i;
      tb.innerHTML = "";
      for (i = 0; i < all; i++) {
        tb.appendChild(h("tr", { "class": i >= items.length ? "bg-free" : "" }, [h("td", null, i), h("td", { "class": "bg-mono" }, code(i, n)), h("td", null, items[i] || "— (περισσεύει)")]));
      }
      sum.innerHTML = "";
      BG.add(sum, [SETS[cur].label + ": " + items.length + " στοιχεία → ", h("b", null, n + " bits"), " (" + BG.sup("2^" + n) + " = " + all + " συνδυασμοί, " + left(all - items.length) + ")."]);
    }
    draw();
  }

  var list = [{ title: "1. Εξερεύνηση", build: explore }, { title: "2. Πόσα bits χρειάζομαι;", build: needed }, { title: "3. Κωδικοποίηση", build: encode }];
  if (opt.tab && list[opt.tab - 1]) list = [list[opt.tab - 1]];
  stack(root.appendChild(h("div", { "class": "bg-bits" })), list);
  return {};
});
