/* eng-algcaesar.js · μηχανή «algcaesar»: Κώδικας του Καίσαρα (Ώρα 29 · Βιβλίο σελ. 95-96).
   24 ελληνικά κεφαλαία γράμματα, μετάθεση προς τα εμπρός: με κλειδί 3 το Α γίνεται Δ.
   Δεδομένα: tasks [{kind: enc|dec, text, key}] · crack [{text, key, hint}] · opt: mode = tasks | crack.
   Το κείμενο του μαθητή διαβάζεται μόνο ως τιμή πεδίου. */
BG.engine("algcaesar", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, AL = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ", mode = opt.mode || "tasks";
  function shift(s, k) { var o = ""; for (var i = 0; i < s.length; i++) { var j = AL.indexOf(s.charAt(i)); o += j < 0 ? s.charAt(i) : AL.charAt(((j + k) % 24 + 24) % 24); } return o; }
  function clean(s) {
    var t = String(s || "").toUpperCase().replace(/Σ/g, "Σ");
    try { t = t.normalize("NFD").replace(/[̀-ͯ]/g, ""); } catch (e) { /* χωρίς normalize */ }
    return t.replace(/\s+/g, "");
  }
  function strips(k) {
    var wrap = h("div", { "class": "bg-algcaesar-strips", "aria-label": "Κανονικό και κρυπτογραφικό αλφάβητο με κλειδί " + k });
    ["Κανονικό", "Κρυπτογραφικό"].forEach(function (lbl, r) {
      var row = h("div", { "class": "bg-algcaesar-row" }, [h("span", { "class": "bg-algcaesar-tag" }, lbl)]);
      for (var i = 0; i < 24; i++) row.appendChild(h("span", { "class": "bg-algcaesar-ch" + (r ? " bg-algcaesar-c" : "") }, r ? AL.charAt((i + k) % 24) : AL.charAt(i)));
      wrap.appendChild(row);
    });
    return wrap;
  }
  var list = mode === "crack" ? (data.crack || []) : (data.tasks || []);
  if (!list.length) { BG.msg(root, "Δεν υπάρχουν ακόμη αποστολές για εδώ."); return {}; }
  var solved = {}, nsolved = 0;
  function finish() { nsolved++; if (nsolved === list.length) api.done(nsolved, list.length); }
  function buildTasks() {
    list.forEach(function (t, i) {
      var enc = t.kind === "enc", target = enc ? shift(t.text, t.key) : shift(t.text, -t.key);
      var card = root.appendChild(h("div", { "class": "bg-algcaesar-card" }));
      card.appendChild(h("p", null, [h("strong", null, (i + 1) + ". "), enc ? "Κρυπτογράφησε με κλειδί " + t.key + " τη λέξη " : "Αποκρυπτογράφησε με κλειδί " + t.key + " τη λέξη ", h("strong", null, t.text), "."]));
      card.appendChild(strips(t.key));
      var inp = h("input", { type: "text", "class": "bg-field", "aria-label": "απάντηση", size: "16", autocomplete: "off" });
      var fb = h("span", { "class": "bg-fb", "aria-live": "polite" });
      card.appendChild(h("div", { "class": "bg-row" }, [inp, h("button", { type: "button", "class": "bg-b", onclick: function () {
        if (clean(inp.value) === target) { BG.fb(fb, true, "✔ Σωστά!"); if (!solved[i]) { solved[i] = 1; finish(); } }
        else BG.fb(fb, false, "Όχι ακόμη. Κοίτα τις δύο λωρίδες γράμμα προς γράμμα.");
      } }, "Έλεγχος"), fb]));
    });
  }
  function buildCrack() {
    list.forEach(function (t, i) {
      var card = root.appendChild(h("div", { "class": "bg-algcaesar-card" }));
      card.appendChild(h("p", null, [h("strong", null, (i + 1) + ". "), "Μήνυμα: ", h("strong", null, t.text), " (κλειδί άγνωστο). Δοκίμασε κλειδιά, μέχρι να βγει λέξη με νόημα."]));
      var k = 0, out = h("p", { "class": "bg-algcaesar-out", "aria-live": "polite" }), sw = h("div");
      function show() { out.textContent = "Κλειδί " + k + " → " + shift(t.text, -k); sw.innerHTML = ""; sw.appendChild(strips(k)); }
      card.appendChild(h("div", { "class": "bg-row" }, [
        h("button", { type: "button", "class": "bg-b2", onclick: function () { k = (k + 23) % 24; show(); } }, "− κλειδί"),
        h("button", { type: "button", "class": "bg-b2", onclick: function () { k = (k + 1) % 24; show(); } }, "+ κλειδί")]));
      card.appendChild(out); card.appendChild(sw);
      if (t.hint) card.appendChild(h("p", { "class": "bg-src" }, "Βοήθεια: " + t.hint));
      var inp = h("input", { type: "text", "class": "bg-field", "aria-label": "η λέξη", size: "16", autocomplete: "off" }), fb = h("span", { "class": "bg-fb", "aria-live": "polite" });
      card.appendChild(h("div", { "class": "bg-row" }, [inp, h("button", { type: "button", "class": "bg-b", onclick: function () {
        if (clean(inp.value) === shift(t.text, -t.key)) { BG.fb(fb, true, "✔ Έσπασες το μήνυμα! Το κλειδί ήταν " + t.key + "."); if (!solved[i]) { solved[i] = 1; finish(); } }
        else BG.fb(fb, false, "Δεν είναι αυτή η λέξη. Συνέχισε να δοκιμάζεις κλειδιά.");
      } }, "Έλεγχος"), fb]));
      show();
    });
  }
  (mode === "crack" ? buildCrack : buildTasks)();
  return { reset: function () { root.innerHTML = ""; solved = {}; nsolved = 0; (mode === "crack" ? buildCrack : buildTasks)(); } };
});
