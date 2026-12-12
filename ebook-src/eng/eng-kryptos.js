/* eng-kryptos.js · μηχανή «kryptos»: κρυπτογράφηση του Καίσαρα με το ελληνικό αλφάβητο (24 γράμματα).
   Καρτέλες: «Κρυπτογραφώ» (κείμενο + κλειδί → κρυπτογράφημα, και αντίστροφα) · «Σπάω το μήνυμα» (βρες το κλειδί).
   Δεδομένα (προαιρετικά): {puzzles: [{cipher, shift, plain, hint}]}. opt: mode = kryptografisi | spasimo (μία καρτέλα), seed.
   Το κείμενο του μαθητή μπαίνει μόνο με textContent. Τίποτα δεν αποθηκεύεται. */
BG.engine("kryptos", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, rng = BG.rng(opt.seed), AB = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ", N = AB.length;
  var PUZ = (data.puzzles && data.puzzles.length) ? data.puzzles : [
    { shift: 3, plain: "ΣΧΟΛΕΙΟ", hint: "Το κλειδί είναι μικρότερο από 5." },
    { shift: 5, plain: "ΥΠΟΛΟΓΙΣΤΗΣ", hint: "Δοκίμασε τα κλειδιά με τη σειρά, από το 1." }];
  function clean(s) {
    s = String(s || "").toUpperCase();
    if (s.normalize) s = s.normalize("NFD").replace(/[̀-ͯ]/g, "");
    return s.replace(/Σ/g, "Σ").replace(/ς/g, "Σ");
  }
  function shiftText(text, k) {
    var out = "", i, c, p;
    for (i = 0; i < text.length; i++) { c = text.charAt(i); p = AB.indexOf(c); out += p < 0 ? c : AB.charAt(((p + k) % N + N) % N); }
    return out;
  }
  PUZ.forEach(function (p) { if (!p.cipher) p.cipher = shiftText(p.plain, p.shift); });

  function strip(parent, k) {
    var top = "", bot = "", i;
    var t = h("div", { "class": "bg-kr-strip" }), b = h("div", { "class": "bg-kr-strip bg-kr-low" });
    for (i = 0; i < N; i++) {
      t.appendChild(h("span", { "class": "bg-kr-ch" }, AB.charAt(i)));
      b.appendChild(h("span", { "class": "bg-kr-ch bg-kr-sh" }, AB.charAt((i + k + N * 100) % N)));
    }
    parent.innerHTML = ""; parent.appendChild(h("p", { "class": "bg-kr-cap" }, "Πάνω: το γράμμα του μηνύματος · κάτω: το γράμμα που το αντικαθιστά (κλειδί " + k + ")"));
    parent.appendChild(t); parent.appendChild(b);
  }
  function keyBox(get, set, onchange) {
    var inp = h("input", { type: "number", min: 1, max: N - 1, "class": "bg-field bg-kr-key", value: get(), "aria-label": "Κλειδί (πόσες θέσεις)" });
    function upd(v) { v = Math.round(Number(v)); if (isNaN(v)) v = 1; v = Math.max(1, Math.min(N - 1, v)); set(v); inp.value = v; onchange(); }
    inp.addEventListener("input", function () { upd(inp.value); });
    return h("div", { "class": "bg-row bg-kr-keybox" }, [h("span", null, "Κλειδί: "),
      h("button", { type: "button", "class": "bg-b2", onclick: function () { upd(get() - 1); } }, "−"), inp,
      h("button", { type: "button", "class": "bg-b2", onclick: function () { upd(get() + 1); } }, "+")]);
  }

  function encode(host) {
    var k = 2, dir = 1;
    var txt = h("input", { type: "text", "class": "bg-field bg-kr-text", value: "ΚΑΛΗΜΕΡΑ", maxlength: 40, "aria-label": "Μήνυμα" });
    var out = h("p", { "class": "bg-kr-out", "aria-live": "polite" }), sv = h("div", { "class": "bg-kr-wrap" });
    var mode = h("button", { type: "button", "class": "bg-b2", onclick: function () { dir = -dir; mode.textContent = dir > 0 ? "Κρυπτογράφηση ➜" : "Αποκρυπτογράφηση ➜"; draw(); } }, "Κρυπτογράφηση ➜");
    function draw() { strip(sv, k * dir); out.textContent = shiftText(clean(txt.value), k * dir); }
    txt.addEventListener("input", draw);
    host.appendChild(h("p", null, "Γράψε ένα μήνυμα με ελληνικά γράμματα (όχι προσωπικά στοιχεία) και διάλεξε κλειδί."));
    host.appendChild(txt); host.appendChild(keyBox(function () { return k; }, function (v) { k = v; }, draw)); host.appendChild(mode);
    host.appendChild(sv); host.appendChild(h("p", { "class": "bg-kr-lab" }, "Αποτέλεσμα:")); host.appendChild(out); draw();
  }

  function crack(host) {
    var order = BG.shuffle(PUZ, rng), n = 0;
    function one() {
      host.innerHTML = "";
      var P = order[n % order.length], k = 1, got = false;
      host.appendChild(h("div", { "class": "bg-progress" }, "Μήνυμα " + (n % order.length + 1) + " από " + order.length));
      host.appendChild(h("p", null, "Κάποιος σου έστειλε αυτό το κρυπτογραφημένο μήνυμα. Δοκίμασε κλειδιά, μέχρι να διαβάζεται σωστά (αποκρυπτογράφηση)."));
      host.appendChild(h("p", { "class": "bg-kr-out" }, P.cipher));
      var res = h("p", { "class": "bg-kr-out bg-kr-try", "aria-live": "polite" }), sv = h("div", { "class": "bg-kr-wrap" }), fb = h("div", { "class": "bg-fb" });
      function draw() { strip(sv, -k); res.textContent = shiftText(P.cipher, -k); }
      host.appendChild(keyBox(function () { return k; }, function (v) { k = v; }, draw));
      host.appendChild(sv); host.appendChild(h("p", { "class": "bg-kr-lab" }, "Με αυτό το κλειδί διαβάζεται:")); host.appendChild(res);
      host.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () {
        var ok = shiftText(P.cipher, -k) === P.plain;
        BG.fb(fb, ok, ok ? "Το κλειδί ήταν " + P.shift + ". Το μήνυμα: " + P.plain + "." : (P.hint || "Δοκίμασε άλλο κλειδί.")); if (ok && !got) { got = true; api.done(1, 1); nx.style.display = ""; }
      } }, "Βρήκα το κλειδί"));
      host.appendChild(fb);
      var nx = host.appendChild(h("button", { type: "button", "class": "bg-b2", style: "display:none", onclick: function () { n++; one(); } }, "Επόμενο μήνυμα ▶"));
      draw();
    }
    one();
  }
  if (opt.mode === "kryptografisi") encode(root);
  else if (opt.mode === "spasimo") crack(root);
  else BG.tabs(root, [{ title: "Κρυπτογραφώ", build: encode }, { title: "Σπάω το μήνυμα", build: crack }]);
  return {};
});
