/* eng-ascii.js · μηχανή «ascii»: αναπαράσταση χαρακτήρων (Ώρα 6, Βιβλίο σελ. 19-20).
   Καρτέλες (opt tab = pinakas | kodikopoiisi | apokodikopoiisi· χωρίς tab: όλες):
     pinakas          πίνακας ASCII: πάτησε έναν χαρακτήρα και δες τον κωδικό του (δεκαδικό και 8 bit)
     kodikopoiisi     γράψε μια λέξη (λατινικά) και δες τους κωδικούς της, δεκαδικούς και δυαδικούς· τα ελληνικά θέλουν Unicode
     apokodikopoiisi  8 γύροι: από κωδικούς σε λέξη (με πίνακα βοήθειας)
   opt: seed.  Δεν χρειάζεται δεδομένα. Τίποτα δεν αποθηκεύεται. Είσοδος μαθητή μόνο ως value/textContent. */
BG.engine("ascii", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, rng = BG.rng(opt.seed);
  function pad(s, n) { while (s.length < n) s = "0" + s; return s; }
  function b8(n) { return pad(n.toString(2), 8); }
  function chName(c) { return c === 32 ? "κενό" : String.fromCharCode(c); }

  function pinakas(p) {
    var out = h("div", { "class": "bg-ascii-out" }), grid = h("div", { "class": "bg-ascii-grid" }), cur = null, mode = "ABC";
    var sets = { ABC: [65, 90], abc: [97, 122], num: [48, 57] };
    p.appendChild(h("p", { "class": "bg-src" }, "Πάτησε έναν χαρακτήρα για να δεις τον κωδικό του ASCII."));
    p.appendChild(h("div", { "class": "bg-row" }, [
      h("button", { type: "button", "class": "bg-b", onclick: function () { mode = "ABC"; draw(); } }, "Κεφαλαία"),
      h("button", { type: "button", "class": "bg-b2", onclick: function () { mode = "abc"; draw(); } }, "Μικρά"),
      h("button", { type: "button", "class": "bg-b2", onclick: function () { mode = "num"; draw(); } }, "Ψηφία"),
      h("button", { type: "button", "class": "bg-b2", onclick: function () { show(32); } }, "Κενό")]));
    p.appendChild(grid); p.appendChild(out);
    function show(c) {
      cur = c; out.innerHTML = "";
      var bits = b8(c).split("").map(function (b) { return h("span", { "class": "bg-ascii-bit" + (b === "1" ? " bg-on" : "") }, b); });
      BG.add(out, [h("p", { "class": "bg-ascii-big" }, [h("b", null, chName(c)), "  →  ", h("b", null, String(c))]),
        h("div", { "class": "bg-ascii-bits" }, bits), h("p", null, "Στο δυαδικό: " + b8(c) + " (8 bit = 1 byte)")]);
    }
    function draw() {
      grid.innerHTML = "";
      var r = sets[mode], c;
      for (c = r[0]; c <= r[1]; c++) (function (c) {
        grid.appendChild(h("button", { type: "button", "class": "bg-ascii-key", "aria-label": "χαρακτήρας " + String.fromCharCode(c), onclick: function () { show(c); } }, [h("b", null, String.fromCharCode(c)), h("span", null, String(c))]));
      })(c);
      show(r[0]);
    }
    draw();
  }

  function kodikopoiisi(p) {
    var inp = h("input", { type: "text", "class": "bg-field", maxlength: "10", value: "HELLO", "aria-label": "λέξη", oninput: draw }), out = h("div");
    p.appendChild(h("p", { "class": "bg-src" }, "Γράψε μια λέξη με λατινικούς χαρακτήρες (έως 10) και δες πώς τη γράφει ο υπολογιστής."));
    p.appendChild(h("div", { "class": "bg-row" }, [inp])); p.appendChild(out);
    function draw() {
      out.innerHTML = "";
      var s = inp.value, i, rows = [], bad = false;
      for (i = 0; i < s.length; i++) {
        var c = s.charCodeAt(i);
        if (c > 127) { bad = true; rows.push(h("tr", null, [h("td", null, s.charAt(i)), h("td", { colspan: "2" }, "δεν υπάρχει στον ASCII (χρειάζεται Unicode)")])); }
        else rows.push(h("tr", null, [h("td", { "class": "bg-mono" }, chName(c)), h("td", null, String(c)), h("td", { "class": "bg-mono" }, b8(c))]));
      }
      if (!s.length) return;
      out.appendChild(h("table", { "class": "bg-tbl" }, [h("thead", null, h("tr", null, [h("th", null, "Χαρακτήρας"), h("th", null, "Κωδικός"), h("th", null, "Δυαδικός (8 bit)")])), h("tbody", null, rows)]));
      var okc = s.length - rows.filter(function (r) { return r.lastChild.colSpan === 2; }).length;
      BG.add(out, [h("p", null, "Η λέξη έχει " + s.length + " χαρακτήρες, άρα χρειάζεται " + s.length + " byte" + (s.length > 1 ? "s" : "") + " = " + (s.length * 8) + " bit." + (bad ? " Τα ελληνικά γράμματα (και τα emoji) γράφονται με Unicode." : ""))]);
    }
    draw();
  }

  var WORDS = ["DOG", "SUN", "BYTE", "CODE", "WEB", "MOUSE", "PIXEL", "DATA", "HELLO", "BIT", "ROBOT", "LAB"];
  function apokodikopoiisi(p) {
    var N = 8, r = 0, score = 0, head = h("div", { "class": "bg-progress" }), stage = h("div"), pool = WORDS.slice();
    p.appendChild(head);
    p.appendChild(h("details", { "class": "bg-ascii-help" }, [h("summary", null, "Πίνακας βοήθειας (A = 65)"), h("p", { "class": "bg-mono" }, tbl())]));
    p.appendChild(stage);
    function tbl() { var s = "", c; for (c = 65; c <= 90; c++) s += String.fromCharCode(c) + "=" + c + (c % 7 === 0 ? "\n" : "  "); return s; }
    function shuffle(a) { var i, j, t; for (i = a.length - 1; i > 0; i--) { j = Math.floor(rng() * (i + 1)); t = a[i]; a[i] = a[j]; a[j] = t; } }
    shuffle(pool);
    function round() {
      stage.innerHTML = "";
      if (r >= N) return end();
      head.textContent = "Μήνυμα " + (r + 1) + " από " + N + " · σωστά: " + score;
      var w = pool[r], codes = w.split("").map(function (c) { return c.charCodeAt(0); }), fb = h("div", { "class": "bg-fb" }), done = false;
      var inp = h("input", { type: "text", "class": "bg-field", maxlength: "8", "aria-label": "λέξη" });
      stage.appendChild(h("p", { "class": "bg-quiz-text" }, "Ποια λέξη κρύβεται στους κωδικούς ASCII;"));
      stage.appendChild(h("p", { "class": "bg-ascii-big" }, codes.join("  ")));
      stage.appendChild(h("div", { "class": "bg-row" }, [inp])); stage.appendChild(fb);
      stage.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () {
        if (done) return; done = true;
        var ok = inp.value.trim().toUpperCase() === w; if (ok) score++;
        BG.fb(fb, ok, ok ? w + ": " + codes.join(" ") : "Η λέξη είναι " + w + " (" + w.split("").map(function (c) { return c + "=" + c.charCodeAt(0); }).join(", ") + ")");
        stage.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { r++; round(); } }, r + 1 >= N ? "Τέλος" : "Επόμενο ➜"));
      } }, "Έλεγχος"));
    }
    function end() {
      head.textContent = "";
      stage.appendChild(h("p", { "class": "bg-score" }, score + " / " + N));
      stage.appendChild(h("p", null, score >= 7 ? "Εξαιρετικά! Διαβάζεις τη γλώσσα του υπολογιστή." : "Ξαναδές τον πίνακα ASCII και δοκίμασε πάλι."));
      stage.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () { r = 0; score = 0; shuffle(pool); round(); } }, "Ξανά"));
      if (api && api.done) api.done(score, N);
    }
    round();
  }

  var all = { pinakas: ["Πίνακας ASCII", pinakas], kodikopoiisi: ["Γράψε μια λέξη", kodikopoiisi], apokodikopoiisi: ["Αποκωδικοποίηση", apokodikopoiisi] };
  var want = opt.tab ? String(opt.tab).split(",") : ["pinakas", "kodikopoiisi", "apokodikopoiisi"];
  if (want.length === 1 && all[want[0]]) { all[want[0]][1](root); return {}; }
  BG.tabs(root, want.filter(function (k) { return all[k]; }).map(function (k) { return { title: all[k][0], build: all[k][1] }; }));
  return {};
});
