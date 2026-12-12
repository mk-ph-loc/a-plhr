/* eng-slides.js · μηχανή «slides»: προσομοίωση λογισμικού παρουσιάσεων (Ενότητα 4). Χωρίς δεδομένα (όλα εδώ), χωρίς σκορ.
   opt.mode: kinisi (Ώρα 12: κίνηση αντικειμένων ή εναλλαγή διαφανειών, Με το Πάτημα / Μετά το προηγούμενο / Καθυστέρηση)
             kyria (Ώρα 13: κύρια διαφάνεια, ταξινόμηση, απόκρυψη, σημειώσεις, προβολή παρουσίασης)
             anagnosimotita (Ώρα 14: μέγεθος γραμμάτων, απόσταση, «απαγορευμένα» χρώματα, 24/18, έως 5 γραμμές, λεπτά → διαφάνειες)
   opt.lepta = "8,10,14" (προαιρετικά): λεπτά για την άσκηση «λεπτά → διαφάνειες». Είσοδος μαθητή μόνο ως textContent/value. */
BG.engine("slides", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, uid = "bgsl" + Math.floor(Math.random() * 1e9);
  var mode = opt.mode || "kyria";
  root.innerHTML = "";
  var box = root.appendChild(h("div", { "class": "bg-slides" }));
  function note(t) { return h("p", { "class": "bg-src" }, t); }
  function radios(name, list, cur, onpick) {          /* επιλογή με radio (όχι κουμπιά): σταθερό πλήθος κουμπιών στη σελίδα */
    var g = h("div", { "class": "bg-slides-radios", role: "radiogroup" });
    list.forEach(function (it, i) {
      var id = uid + name + i;
      var inp = h("input", { type: "radio", name: uid + name, id: id, value: String(i), checked: i === cur ? "checked" : null, onchange: function () { onpick(i); } });
      g.appendChild(h("label", { "for": id, "class": "bg-slides-radio" }, [inp, " " + it]));
    });
    return g;
  }
  function select(list, cur, label) {
    var s = h("select", { "class": "bg-field", "aria-label": label });
    list.forEach(function (t, i) { s.appendChild(h("option", { value: String(i) }, t)); });
    s.value = String(cur || 0);
    return s;
  }

  /* ================= Ώρα 12: κίνηση ή εναλλαγή ================= */
  function kinisi() {
    var OBJ = [{ name: "Τίτλος «Σχολική Εκδρομή»", cls: "bg-slides-k-title", text: "Σχολική Εκδρομή" },
               { name: "Σχήμα (λεωφορείο)", cls: "bg-slides-k-shape", text: "🚌" },
               { name: "Κείμενο «Δελφοί · Ολυμπία»", cls: "bg-slides-k-text", text: "Δελφοί · Ολυμπία" }];
    var START = ["Χωρίς κίνηση", "Με το Πάτημα", "Μετά το προηγούμενο"], FX = ["Εμφάνιση", "Ξεθώριασμα", "Πέταγμα από αριστερά"];
    var DELAY = [0, 1, 2, 3], TR = ["Με το Πάτημα", "Μετά: 2 δευτερόλεπτα", "Μετά: 4 δευτερόλεπτα"], TRSEC = [0, 2, 4];
    var TRFX = ["Ξεθώριασμα", "Κάλυψη από δεξιά"];
    box.appendChild(h("div", { "class": "bg-slides-two" }, [
      h("div", { "class": "bg-slides-def bg-slides-def-k" }, [h("b", null, "Κίνηση"), " = εφέ σε ένα ", h("b", null, "αντικείμενο"), " της διαφάνειας (Δεξί κλικ → Κίνηση)."]),
      h("div", { "class": "bg-slides-def bg-slides-def-e" }, [h("b", null, "Εναλλαγή διαφανειών"), " = εφέ στο ", h("b", null, "πέρασμα"), " από τη μία διαφάνεια στην άλλη."])]));
    var tbl = h("table", { "class": "bg-tbl bg-slides-set" }, h("tr", null, [h("th", null, "Αντικείμενο (διαφάνεια 1)"), h("th", null, "Έναρξη"), h("th", null, "Καθυστέρηση"), h("th", null, "Εφέ")]));
    var cfg = [[1, 0, 1], [2, 1, 2], [2, 2, 1]], sels = [];
    OBJ.forEach(function (o, i) {
      var s1 = select(START, cfg[i][0], "έναρξη " + o.name), s2 = select(DELAY.map(function (d) { return d + " δευτ."; }), cfg[i][1], "καθυστέρηση"), s3 = select(FX, cfg[i][2], "εφέ");
      sels.push([s1, s2, s3]);
      tbl.appendChild(h("tr", null, [h("td", null, o.name), h("td", null, s1), h("td", null, s2), h("td", null, s3)]));
    });
    box.appendChild(tbl);
    var tr1 = select(TR, 0, "εναλλαγή"), tr2 = select(TRFX, 0, "εφέ εναλλαγής");
    box.appendChild(h("div", { "class": "bg-row" }, [h("b", null, "Εναλλαγή προς τη διαφάνεια 2:"), tr1, tr2]));
    var bPlay = h("button", { type: "button", "class": "bg-b", onclick: play }, "▶ Προβολή διαφανειών");
    function press() { if (waiting) { var f = waiting; waiting = null; bClick.disabled = true; f(); } }
    var bClick = h("button", { type: "button", "class": "bg-b2", disabled: true, onclick: press }, "🖱 Πάτημα");
    var bStop = h("button", { type: "button", "class": "bg-b2", onclick: function () { stop("Η προβολή σταμάτησε."); } }, "■ Τέλος");
    box.appendChild(h("div", { "class": "bg-row" }, [bPlay, bClick, bStop]));
    var screen = box.appendChild(h("div", { "class": "bg-slides-screen", onclick: press }));
    var log = box.appendChild(h("div", { "class": "bg-slides-log", "aria-live": "polite" }));
    var run = 0, waiting = null, els = [];
    function slide1() {
      screen.innerHTML = ""; els = [];
      var s = screen.appendChild(h("div", { "class": "bg-slides-stage" }));
      OBJ.forEach(function (o) { els.push(s.appendChild(h("div", { "class": "bg-slides-k " + o.cls }, o.text))); });
      return s;
    }
    function stop(t) { run++; waiting = null; bClick.disabled = true; bPlay.disabled = false; log.textContent = t || ""; }
    function wait(sec, next, my) { if (!sec) return next(); setTimeout(function () { if (my === run) next(); }, sec * 1000); }
    function play() {
      var my = ++run; bPlay.disabled = true; waiting = null;
      var s = slide1(), plan = [];
      sels.forEach(function (x, i) {
        var st = Number(x[0].value), d = DELAY[Number(x[1].value)], fx = Number(x[2].value);
        if (st === 0) els[i].className += " bg-slides-in";
        else { els[i].className += " bg-slides-hide"; plan.push({ i: i, st: st, d: d, fx: fx }); }
      });
      var k = 0;
      function step() {
        if (my !== run) return;
        if (k >= plan.length) return transition();
        var p = plan[k++], o = OBJ[p.i];
        function show() { wait(p.d, function () { els[p.i].className = "bg-slides-k " + o.cls + " bg-slides-fx" + p.fx; log.textContent = "Εμφανίστηκε: " + o.name + "."; step(); }, my); }
        if (p.st === 1) { log.textContent = "Περιμένω πάτημα για: " + o.name + (p.d ? " (μετά, καθυστέρηση " + p.d + " δευτ.)" : "") + "."; waiting = show; bClick.disabled = false; }
        else { log.textContent = o.name + ": Μετά το προηγούμενο" + (p.d ? ", σε " + p.d + " δευτερόλεπτα" : ", αμέσως") + "."; show(); }
      }
      function transition() {
        var t = Number(tr1.value);
        function go() {
          if (my !== run) return;
          s.className = "bg-slides-stage bg-slides-out" + tr2.value;
          setTimeout(function () {
            if (my !== run) return;
            screen.innerHTML = "";
            screen.appendChild(h("div", { "class": "bg-slides-stage bg-slides-tr" + tr2.value }, h("div", { "class": "bg-slides-k bg-slides-k-title bg-slides-in" }, "Ευχαριστούμε!")));
            stop("Εναλλαγή διαφανειών: πέρασες στη διαφάνεια 2 (" + TRFX[Number(tr2.value)] + "). Τέλος προβολής.");
          }, 500);
        }
        if (t === 0) { log.textContent = "Εναλλαγή «Με το Πάτημα»: περιμένω πάτημα για τη διαφάνεια 2."; waiting = go; bClick.disabled = false; }
        else { log.textContent = "Εναλλαγή «Μετά: " + TRSEC[t] + " δευτερόλεπτα»: η διαφάνεια 2 έρχεται μόνη της."; wait(TRSEC[t], go, my); }
      }
      step();
    }
    slide1();
    log.textContent = "Διάλεξε ρυθμίσεις και πάτα «▶ Προβολή διαφανειών».";
    return { reset: function () { stop(""); slide1(); } };
  }

  /* ================= Ώρα 13: κύρια διαφάνεια και προβολές ================= */
  function kyria() {
    var BGS = [["#ffffff", "λευκό"], ["#DEEBF7", "γαλάζιο"], ["#F3E9D2", "μπεζ"], ["#1F3A68", "σκούρο μπλε"]];
    var TCOL = [["#1F4E79", "μπλε"], ["#7a2e4f", "μπορντό"], ["#111827", "μαύρο"], ["#ffffff", "λευκό"]];
    var M = { bg: 0, tc: 0, foot: "Σχολική Εκδρομή · Ομάδα 1", date: false, num: true, star: false };
    var slides = [
      { t: "Σχολική Εκδρομή", sub: "Ομάδα 1 · Β΄ Γυμνασίου", notes: "Καλημέρα. Θα σας πούμε τι βρήκαμε για την εκδρομή." },
      { t: "Τι θα δείξουμε", li: ["Συμμετέχοντες ανά τάξη", "Κόστος μεταφοράς", "Τι μάθαμε"], notes: "Τρία σημεία, ένα σε κάθε διαφάνεια." },
      { t: "Συμμετέχοντες ανά τάξη", tbl: [["Τάξη", "Συμμετέχοντες"], ["Α", "64"], ["Β", "56"], ["Γ", "40"]], notes: "Η τάξη Α έχει τους περισσότερους." },
      { t: "Κόστος μεταφοράς", li: ["Το κόστος μοιράζεται σε όλους", "Κάθε τμήμα πληρώνει για όσους πάνε"], notes: "Λέω πώς το βρήκαμε στο Calc." },
      { t: "Τι μάθαμε", li: ["Τα δεδομένα λένε μια ιστορία", "Ένα γράφημα δείχνει γρήγορα"], notes: "Ευχαριστούμε! Ερωτήσεις;" }];
    slides.forEach(function (s, i) { s.id = i + 1; s.hidden = false; });
    var cur = 0, view = 0, today = (function () { var d = new Date(); return d.getDate() + "/" + (d.getMonth() + 1) + "/" + d.getFullYear(); })();
    function render(s, small, numShown) {
      var tcol = TCOL[M.tc][0], bgc = BGS[M.bg][0];
      var el = h("div", { "class": "bg-slides-slide" + (small ? " bg-slides-thumb" : ""), style: "background:" + bgc + ";color:" + (M.bg === 3 ? "#ffffff" : "#111827") });
      if (M.star) el.appendChild(h("div", { "class": "bg-slides-star", "aria-hidden": "true" }, "★"));
      if (s.master) {
        el.appendChild(h("div", { "class": "bg-slides-title", style: "color:" + tcol }, "Πλαίσιο τίτλου"));
        el.appendChild(h("ul", { "class": "bg-slides-ul" }, [h("li", null, "Πρώτο επίπεδο κουκκίδας"), h("li", null, "Δεύτερη κουκκίδα")]));
      } else {
        el.appendChild(h("div", { "class": "bg-slides-title" + (s.sub ? " bg-slides-big" : ""), style: "color:" + tcol }, s.t));
        if (s.sub) el.appendChild(h("div", { "class": "bg-slides-sub" }, s.sub));
        if (s.li) el.appendChild(h("ul", { "class": "bg-slides-ul" }, s.li.map(function (x) { return h("li", null, x); })));
        if (s.tbl) el.appendChild(h("table", { "class": "bg-slides-tbl" }, s.tbl.map(function (r, i) { return h("tr", null, r.map(function (c) { return h(i ? "td" : "th", null, c); })); })));
      }
      el.appendChild(h("div", { "class": "bg-slides-foot" }, [h("span", null, M.date ? today : ""), h("span", null, M.foot), h("span", null, M.num ? (s.master ? "<αριθμός>" : String(numShown)) : "")]));
      return el;
    }
    var bar = box.appendChild(radios("view", ["Κανονική", "Κύρια διαφάνεια", "Ταξινόμηση διαφανειών", "Σημειώσεις", "Προβολή παρουσίασης"], 0, function (i) { view = i; draw(); }));
    bar.className += " bg-slides-views";
    var help = box.appendChild(h("p", { "class": "bg-slides-help" }));
    var area = box.appendChild(h("div"));
    var fb = box.appendChild(h("div", { "class": "bg-fb" }));
    /* σταθερά κουμπιά (δεν σβήνονται): ταξινόμηση + προβολή */
    var tools = box.appendChild(h("div", { "class": "bg-row" }));
    var bL = h("button", { type: "button", "class": "bg-b2", onclick: function () { move(-1); } }, "◀ Μετακίνηση");
    var bR = h("button", { type: "button", "class": "bg-b2", onclick: function () { move(1); } }, "Μετακίνηση ▶");
    var bH = h("button", { type: "button", "class": "bg-b2", onclick: hide }, "Απόκρυψη / Προβολή διαφάνειας");
    var bD = h("button", { type: "button", "class": "bg-b2", onclick: dup }, "Διπλασιασμός διαφάνειας");
    var bX = h("button", { type: "button", "class": "bg-b2", onclick: del }, "Διαγραφή διαφάνειας");
    var bP = h("button", { type: "button", "class": "bg-b2", onclick: function () { show(-1); } }, "◀ Προηγούμενη");
    var bN = h("button", { type: "button", "class": "bg-b", onclick: function () { show(1); } }, "Επόμενη ▶");
    var bA = h("button", { type: "button", "class": "bg-b2", onclick: function () { slides = slides.map(function (s) { s.hidden = false; return s; }); say(true, "Όλες οι διαφάνειες είναι ξανά ορατές."); draw(); } }, "↺ Όλες ορατές");
    [bL, bR, bH, bD, bX, bA, bP, bN].forEach(function (b) { tools.appendChild(b); });
    function say(ok, t) { BG.fb(fb, ok, t); fb.firstChild.textContent = ok ? "✔ " : "✘ "; }
    function thumbs(onpick) {
      var g = h("div", { "class": "bg-slides-sorter" });
      slides.forEach(function (s, i) {
        var t = h("div", { "class": "bg-slides-cell" + (i === cur ? " bg-on" : "") + (s.hidden ? " bg-slides-hidden" : ""), role: "button", tabindex: "0", "aria-label": "διαφάνεια " + (i + 1) + (s.hidden ? " (κρυφή)" : ""),
          onclick: function () { cur = i; if (onpick) onpick(i); draw(); }, onkeydown: function (e) { if (e.keyCode === 13 || e.keyCode === 32) { e.preventDefault(); cur = i; draw(); } } },
          [render(s, true, i + 1), h("div", { "class": "bg-slides-cap" }, (i + 1) + (s.hidden ? " · κρυφή" : ""))]);
        g.appendChild(t);
      });
      return g;
    }
    function visible() { return slides.filter(function (s) { return !s.hidden; }); }
    var pos = 0;
    function draw() {
      area.innerHTML = "";
      var sortOn = view === 2, showOn = view === 4;
      [bL, bR, bH, bD, bX, bA].forEach(function (b) { b.style.display = sortOn ? "" : "none"; });
      [bP, bN].forEach(function (b) { b.style.display = showOn ? "" : "none"; });
      bX.disabled = slides.length < 2; bL.disabled = cur === 0; bR.disabled = cur === slides.length - 1;
      if (view === 0) {
        help.textContent = "Κανονική προβολή: φτιάχνω μία μία τις διαφάνειες. Πάτησε μια μικρογραφία.";
        area.appendChild(h("div", { "class": "bg-slides-normal" }, [thumbs(), render(slides[cur], false, cur + 1)]));
      } else if (view === 1) {
        help.textContent = "Κύρια διαφάνεια (Προβολή → Κύρια διαφάνεια): μια αλλαγή εδώ αλλάζει ΟΛΕΣ τις διαφάνειες. Το υποσέλιδο το μορφοποιώ μόνο εδώ.";
        var foot = h("input", { "class": "bg-field", type: "text", value: M.foot, maxlength: "40", "aria-label": "κείμενο υποσέλιδου",
          oninput: function () { M.foot = foot.value; redrawMaster(); } });
        var cD = h("input", { type: "checkbox", id: uid + "d", checked: M.date ? "checked" : null, onchange: function () { M.date = cD.checked; redrawMaster(); } });
        var cN = h("input", { type: "checkbox", id: uid + "n", checked: M.num ? "checked" : null, onchange: function () { M.num = cN.checked; redrawMaster(); } });
        var cS = h("input", { type: "checkbox", id: uid + "s", checked: M.star ? "checked" : null, onchange: function () { M.star = cS.checked; redrawMaster(); } });
        area.appendChild(h("div", { "class": "bg-slides-ctrl" }, [
          h("div", { "class": "bg-row" }, [h("b", null, "Φόντο:"), radios("bg", BGS.map(function (x) { return x[1]; }), M.bg, function (i) { M.bg = i; redrawMaster(); })]),
          h("div", { "class": "bg-row" }, [h("b", null, "Χρώμα τίτλων:"), radios("tc", TCOL.map(function (x) { return x[1]; }), M.tc, function (i) { M.tc = i; redrawMaster(); })]),
          h("div", { "class": "bg-row" }, [h("b", null, "Κείμενο υποσέλιδου:"), foot]),
          h("div", { "class": "bg-row" }, [h("label", { "for": uid + "d" }, [cD, " Ημερομηνία"]), h("label", { "for": uid + "n" }, [cN, " Αρίθμηση διαφανειών"]), h("label", { "for": uid + "s" }, [cS, " Αντικείμενο: αστέρι στη γωνία"])])]));
        var mw = area.appendChild(h("div", { "class": "bg-slides-master" }));
        var all = area.appendChild(h("div"));
        var redrawMaster = function () {
          mw.innerHTML = ""; mw.appendChild(render({ master: true }, false)); all.innerHTML = "";
          all.appendChild(h("p", { "class": "bg-src" }, "Όλες οι διαφάνειες της παρουσίασης (αλλάζουν μαζί):"));
          var g = h("div", { "class": "bg-slides-sorter" });
          slides.forEach(function (s, i) { g.appendChild(h("div", { "class": "bg-slides-cell" }, [render(s, true, i + 1)])); });
          all.appendChild(g);
          if (M.bg === 3 && M.tc === 3) say(true, "Λευκοί τίτλοι σε σκούρο μπλε: καλή αντίθεση.");
          else if ((M.bg === 3 && M.tc !== 3) || (M.bg !== 3 && M.tc === 3)) say(false, "Οι τίτλοι δεν ξεχωρίζουν από το φόντο. Διάλεξε άλλο χρώμα.");
          else { fb.className = "bg-fb"; fb.innerHTML = ""; }
        };
        redrawMaster();
      } else if (view === 2) {
        help.textContent = "Ταξινόμηση διαφανειών (Προβολή → Ταξινόμηση διαφανειών): πάτησε μια μικρογραφία και χρησιμοποίησε τα κουμπιά. Η απόκρυψη ΔΕΝ διαγράφει.";
        area.appendChild(thumbs());
      } else if (view === 3) {
        help.textContent = "Σημειώσεις (Προβολή → Σημειώσεις): τις βλέπει μόνο ο ομιλητής, όχι οι θεατές.";
        var ta = h("textarea", { "class": "bg-slides-notes", rows: "3", "aria-label": "σημειώσεις ομιλητή", oninput: function () { slides[cur].notes = ta.value; } });
        ta.value = slides[cur].notes || "";
        area.appendChild(h("div", { "class": "bg-slides-normal" }, [thumbs(), h("div", null, [render(slides[cur], false, cur + 1), h("p", null, h("b", null, "Σημειώσεις ομιλητή:")), ta])]));
      } else {
        var vis = visible();
        if (pos >= vis.length) pos = Math.max(0, vis.length - 1);
        help.textContent = "Προβολή παρουσίασης: έτσι τη βλέπουν οι θεατές στο πανί. Οι κρυφές διαφάνειες και οι σημειώσεις δεν φαίνονται.";
        var scr = h("div", { "class": "bg-slides-show" });
        if (vis.length) scr.appendChild(render(vis[pos], false, slides.indexOf(vis[pos]) + 1));
        else scr.appendChild(h("p", { "class": "bg-slides-empty" }, "Όλες οι διαφάνειες είναι κρυφές."));
        area.appendChild(scr);
        bP.disabled = pos <= 0; bN.disabled = pos >= vis.length - 1;
      }
    }
    function show(d) { pos += d; draw(); }
    function move(d) {
      var j = cur + d; if (j < 0 || j >= slides.length) return;
      var t = slides[j]; slides[j] = slides[cur]; slides[cur] = t; cur = j;
      say(true, "Η διαφάνεια μετακινήθηκε στη θέση " + (cur + 1) + "."); draw();
    }
    function hide() {
      var s = slides[cur]; s.hidden = !s.hidden;
      say(true, s.hidden ? "Η διαφάνεια " + (cur + 1) + " κρύφτηκε: υπάρχει στο αρχείο, αλλά δεν φαίνεται στην προβολή παρουσίασης." : "Η διαφάνεια " + (cur + 1) + " φαίνεται ξανά στην προβολή.");
      draw();
    }
    function dup() {
      if (slides.length >= 8) { say(false, "Φτάνουν 8 διαφάνειες για τη δοκιμή."); return; }
      var s = slides[cur], c = { t: s.t, sub: s.sub, li: s.li, tbl: s.tbl, notes: s.notes, hidden: s.hidden };
      slides.splice(cur + 1, 0, c); cur++;
      say(true, "Φτιάχτηκε αντίγραφο της διαφάνειας (θέση " + (cur + 1) + ")."); draw();
    }
    function del() {
      if (slides.length < 2) return;
      slides.splice(cur, 1); if (cur >= slides.length) cur = slides.length - 1;
      say(false, "Η διαφάνεια διαγράφηκε: χάθηκε από το αρχείο. Αν ήθελες μόνο να μη φαίνεται, διάλεγες «Απόκρυψη»."); draw();
    }
    draw();
    return { reset: function () { view = 0; draw(); } };
  }

  /* ================= Ώρα 14: αναγνωσιμότητα ================= */
  function anagnosimotita() {
    var PAL = [["#ffffff", "λευκό"], ["#000000", "μαύρο"], ["#1F3A68", "σκούρο μπλε"], ["#1E5AC8", "μπλε"], ["#D01C1C", "κόκκινο"], ["#1E9E3A", "πράσινο"], ["#F2C200", "κίτρινο"], ["#F3E9D2", "μπεζ"]];
    var LINES = ["Αναχώρηση στις 8:00", "Μουσείο Δελφών", "Αρχαίο θέατρο", "Φαγητό στην Αράχωβα", "Βόλτα στο χωριό", "Στάση για αναμνηστικά", "Επιστροφή στις 19:00", "Κόστος: 5 € ο καθένας", "Τι παίρνουμε μαζί μας", "Ερωτήσεις"];
    var S = { th: 20, tx: 14, lines: 7, row: 6, fg: 4, bg: 3 };
    function rng(label, min, max, step, key, unit) {
      var out = h("b", { "class": "bg-slides-val" });
      var r = h("input", { type: "range", min: String(min), max: String(max), step: String(step), value: String(S[key]), "aria-label": label,
        oninput: function () { S[key] = Number(r.value); draw(); } });
      return { el: h("div", { "class": "bg-row" }, [h("span", { "class": "bg-slides-lbl" }, label), r, out]), out: out, unit: unit, key: key };
    }
    var ctl = [rng("Μέγεθος επικεφαλίδας", 12, 40, 2, "th", "pt"), rng("Μέγεθος κειμένου", 12, 40, 2, "tx", "pt"),
               rng("Γραμμές κειμένου", 2, 10, 1, "lines", ""), rng("Σειρά θρανίου (απόσταση)", 1, 8, 1, "row", "")];
    var panel = box.appendChild(h("div", { "class": "bg-slides-ctrl" }));
    ctl.forEach(function (c) { panel.appendChild(c.el); });
    function colors(label, key) {
      var g = h("div", { "class": "bg-row" }, h("span", { "class": "bg-slides-lbl" }, label));
      PAL.forEach(function (p, i) {
        var id = uid + key + i;
        var inp = h("input", { type: "radio", name: uid + key, id: id, checked: S[key] === i ? "checked" : null, onchange: function () { S[key] = i; draw(); } });
        g.appendChild(h("label", { "for": id, "class": "bg-slides-chip", title: p[1] }, [inp, h("span", { "class": "bg-slides-dot", style: "background:" + p[0] }), " " + p[1]]));
      });
      return g;
    }
    panel.appendChild(colors("Χρώμα γραμμάτων", "fg"));
    panel.appendChild(colors("Χρώμα φόντου", "bg"));
    var views = box.appendChild(h("div", { "class": "bg-slides-two" }));
    var near = h("div", { "class": "bg-slides-pv" }), far = h("div", { "class": "bg-slides-pv" });
    var farCap = h("p", { "class": "bg-slides-cap" });
    views.appendChild(h("div", null, [h("p", { "class": "bg-slides-cap" }, "Στον υπολογιστή μου"), near]));
    views.appendChild(h("div", null, [farCap, far]));
    var checks = box.appendChild(h("ul", { "class": "bg-slides-checks", "aria-live": "polite" }));
    var know = box.appendChild(h("div", { "class": "bg-slides-know" }));
    function lum(hex) {
      var c = [1, 3, 5].map(function (i) { var v = parseInt(hex.substr(i, 2), 16) / 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
      return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
    }
    function ratio(a, b) { var x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
    function slide(scale, row) {            /* row: σειρά θρανίου (0 = στον υπολογιστή μου) · θολώνει ό,τι είναι μικρό για αυτή την απόσταση */
      function bl(pt, need) { return row && pt < need ? ";filter:blur(" + Math.min(2.5, (need - pt) / 4).toFixed(2) + "px)" : ""; }
      var el = h("div", { "class": "bg-slides-slide", style: "background:" + PAL[S.bg][0] + ";color:" + PAL[S.fg][0] });
      el.appendChild(h("div", { style: "font-weight:700;line-height:1.15;margin-bottom:.3em;font-size:" + (S.th * scale).toFixed(1) + "px" + bl(S.th, 16 + row) }, "Η εκδρομή μας"));
      el.appendChild(h("ul", { "class": "bg-slides-ul", style: "font-size:" + (S.tx * scale).toFixed(1) + "px" + bl(S.tx, 10 + row) }, LINES.slice(0, S.lines).map(function (t) { return h("li", null, t); })));
      return el;
    }
    function draw() {
      ctl.forEach(function (c) { c.out.textContent = S[c.key] + (c.unit ? c.unit : ""); });
      var k = 0.9, kf = k * 6 / (5 + S.row);                   /* σειρά 1 ≈ κοντά· σειρά 8: εκεί πρέπει να διαβάζονται τα 24/18 */
      near.innerHTML = ""; near.appendChild(slide(k, 0));
      far.innerHTML = ""; far.appendChild(slide(kf, S.row));
      farCap.textContent = "Από το θρανίο της σειράς " + S.row + (S.row >= 6 ? " (τελευταίες σειρές)" : "");
      var bad = (S.fg === 4 && (S.bg === 3 || S.bg === 2)) || (S.fg === 5 && S.bg === 4);
      var cr = ratio(PAL[S.fg][0], PAL[S.bg][0]);
      var list = [
        [S.th >= 24, "Επικεφαλίδα " + S.th + "pt " + (S.th >= 24 ? "≥ 24pt" : "< 24pt: μεγάλωσέ την")],
        [S.tx >= 18, "Κείμενο " + S.tx + "pt " + (S.tx >= 18 ? "≥ 18pt" : "< 18pt: μεγάλωσέ το· αν δεν χωράει, «σπάσε» τη διαφάνεια σε δύο")],
        [S.lines <= 5, S.lines + " γραμμές κειμένου " + (S.lines <= 5 ? "(έως 5)" : "> 5: κράτα μόνο λέξεις-κλειδιά")],
        [!bad && cr >= 3, bad ? "ΠΟΤΕ " + (S.fg === 4 ? "κόκκινα γράμματα σε μπλε φόντο" : "πράσινα γράμματα σε κόκκινο φόντο") + ": κουράζουν τα μάτια"
          : cr >= 3 ? "Τα γράμματα ξεχωρίζουν από το φόντο" : "Τα γράμματα δεν ξεχωρίζουν από το φόντο: διάλεξε άλλο συνδυασμό"]];
      checks.innerHTML = ""; var ok = 0;
      list.forEach(function (x) { if (x[0]) ok++; checks.appendChild(h("li", { "class": x[0] ? "bg-slides-ok" : "bg-slides-no" }, (x[0] ? "✔ " : "✘ ") + x[1])); });
      checks.appendChild(h("li", { "class": "bg-slides-sum" }, ok === 4 ? "Η διαφάνεια τηρεί και τους 4 κανόνες!" : "Τηρούνται " + ok + " από τους 4 κανόνες."));
      know.innerHTML = "";
      know.appendChild(h("b", null, "💡 Ξέρεις ότι… "));
      know.appendChild(document.createTextNode("ο «λόγος αντίθεσης» αυτών των χρωμάτων είναι " + BG.fmt(Math.round(cr * 10) / 10) + " προς 1. Από 1 (ίδιο χρώμα) έως 21 (μαύρο σε λευκό). Όσο μεγαλύτερος, τόσο πιο εύκολα διαβάζεται."));
    }
    draw();
    /* ---- λεπτά → διαφάνειες (άσκηση με ανατροφοδότηση) ---- */
    var MIN = String(opt.lepta || "8,14,16,26,40,60").split(",").map(Number).filter(function (n) { return n > 0 && n % 2 === 0; });
    var mi = 0;
    var q = h("p", { "class": "bg-slides-q" }), inp = h("input", { "class": "bg-field", type: "text", inputmode: "numeric", "aria-label": "πλήθος διαφανειών",
      onkeydown: function (e) { if (e.keyCode === 13) check(); } }), fb = h("div", { "class": "bg-fb" }), stepsEl = h("ol", { "class": "bg-slides-steps" });
    box.appendChild(h("div", { "class": "bg-slides-time" }, [h("h4", null, "⏱ Ο χρόνος είναι χρήμα: πόσες διαφάνειες;"),
      h("p", { "class": "bg-src" }, "Κανόνας: 2 λεπτά για κάθε διαφάνεια + 1 διαφάνεια τίτλου."), q,
      h("div", { "class": "bg-row" }, [inp, h("button", { type: "button", "class": "bg-b", onclick: check }, "Έλεγχος"),
        h("button", { type: "button", "class": "bg-b2", onclick: steps }, "Δείξε τα βήματα"),
        h("button", { type: "button", "class": "bg-b2", onclick: function () { mi = (mi + 1) % MIN.length; ask(); } }, "Άλλη παρουσίαση")]), fb, stepsEl]));
    function ask() { q.textContent = "Παρουσίαση " + MIN[mi] + " λεπτών: πόσες διαφάνειες χρειάζεται;"; inp.value = ""; fb.className = "bg-fb"; fb.innerHTML = ""; stepsEl.innerHTML = ""; }
    function right() { return MIN[mi] / 2 + 1; }
    function check() {
      var v = BG.num(inp.value);
      if (isNaN(v)) { BG.fb(fb, false, "Γράψε έναν αριθμό."); return; }
      if (v === right()) BG.fb(fb, true, MIN[mi] + " : 2 = " + (MIN[mi] / 2) + " και + 1 τίτλου = " + right() + ".");
      else if (v === MIN[mi] / 2) BG.fb(fb, false, "Σχεδόν! Ξέχασες τη διαφάνεια τίτλου (+ 1).");
      else BG.fb(fb, false, "Διαίρεσε τα λεπτά με το 2 και πρόσθεσε 1.");
    }
    function steps() {
      stepsEl.innerHTML = "";
      [MIN[mi] + " λεπτά : 2 λεπτά = " + (MIN[mi] / 2) + " διαφάνειες με περιεχόμενο", "+ 1 διαφάνεια τίτλου", "Απάντηση: " + right() + " διαφάνειες"].forEach(function (t) { stepsEl.appendChild(h("li", null, t)); });
    }
    if (MIN.length) ask();
    return { reset: function () { draw(); } };
  }

  var fn = { kinisi: kinisi, kyria: kyria, anagnosimotita: anagnosimotita }[mode];
  if (!fn) { BG.msg(root, "Άγνωστη λειτουργία παρουσιάσεων «" + mode + "»."); return {}; }
  return fn();
});
