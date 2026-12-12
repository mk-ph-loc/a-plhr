/* eng-kodikos.js · μηχανή «kodikos»: πόσο δυνατός είναι ένας κωδικός; (έλεγχος κανόνων + φράση-κωδικός από λέξεις)
   Καρτέλες: «Δοκιμάζω» (γράψε ΔΟΚΙΜΑΣΤΙΚΟ κωδικό· ΜΗΝ γράψεις τον πραγματικό σου) · «Φτιάχνω φράση-κωδικό» (τυχαίες λέξεις).
   Δεδομένα (προαιρετικά): {words: [λέξεις], common: [συνηθισμένοι κωδικοί]}. opt: seed.
   Ο κωδικός δεν αποθηκεύεται ούτε στέλνεται πουθενά· εμφανίζεται μόνο με textContent. */
BG.engine("kodikos", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, rng = BG.rng(opt.seed);
  var COMMON = (data.common && data.common.length) ? data.common : ["123456", "12345678", "password", "qwerty", "abc123", "111111", "000000", "iloveyou", "kodikos", "κωδικος", "123456789", "asdfgh"];
  var WORDS = (data.words && data.words.length) ? data.words : ["ήλιος", "βουνό", "κουμπί", "θάλασσα", "πράσινο", "σύννεφο", "πεταλούδα", "τραπέζι", "αστέρι", "καράβι", "μολύβι", "σοκολάτα"];
  var RULES = [
    ["Έχει τουλάχιστον 12 χαρακτήρες", function (s) { return s.length >= 12; }],
    ["Έχει και κεφαλαία και μικρά γράμματα", function (s) { return /[A-ZΑ-Ω]/.test(s) && /[a-zα-ω]/.test(s); }],
    ["Έχει τουλάχιστον έναν αριθμό", function (s) { return /\d/.test(s); }],
    ["Έχει τουλάχιστον ένα σύμβολο (! ? # $ % & *)", function (s) { return /[^A-Za-zΑ-Ωα-ωά-ώ0-9]/.test(s); }],
    ["Δεν είναι από τους πολύ γνωστούς κωδικούς", function (s) { var n = BG.norm(s); return n.length > 0 && COMMON.indexOf(n) < 0 && !/^(.)\1+$/.test(s) && !/^(0123|1234|2345|3456|4567|5678|6789)/.test(s); }]];
  function test(host) {
    host.appendChild(h("p", { "class": "bg-kod-warn" }, "⚠ Γράψε έναν ΔΟΚΙΜΑΣΤΙΚΟ κωδικό. Μην γράψεις τον πραγματικό σου κωδικό ούτε προσωπικά στοιχεία."));
    var inp = h("input", { type: "text", "class": "bg-field bg-kod-in", maxlength: 40, "aria-label": "Δοκιμαστικός κωδικός", autocomplete: "off" });
    var bar = h("div", { "class": "bg-kod-bar" }, h("div", { "class": "bg-kod-fill" })), lab = h("p", { "class": "bg-kod-lab", "aria-live": "polite" });
    var list = h("ul", { "class": "bg-kod-rules" });
    var rows = RULES.map(function (r) { var li = h("li", null, r[0]); list.appendChild(li); return li; });
    function upd() {
      var s = inp.value, n = 0, fill = bar.firstChild;
      RULES.forEach(function (r, i) { var ok = s.length > 0 && r[1](s); if (ok) n++; rows[i].className = ok ? "bg-kod-yes" : ""; rows[i].firstChild.nodeValue = (ok ? "✔ " : "○ ") + r[0]; });
      fill.style.width = (n * 20) + "%"; fill.className = "bg-kod-fill bg-kod-l" + n;
      lab.textContent = !s ? "Γράψε κάτι για να δεις το αποτέλεσμα." : n <= 2 ? "Αδύναμος κωδικός 😟" : n <= 4 ? "Μέτριος κωδικός 🙂" : "Δυνατός κωδικός 💪";
    }
    inp.addEventListener("input", upd);
    host.appendChild(inp); host.appendChild(bar); host.appendChild(lab); host.appendChild(list); upd();
    host.appendChild(h("p", null, "Θυμήσου: διαφορετικός κωδικός για κάθε λογαριασμό και δεν τον λέω σε κανέναν."));
  }
  function make(host) {
    var out = h("p", { "class": "bg-kod-phrase", "aria-live": "polite" });
    function roll() {
      var w = BG.shuffle(WORDS, rng).slice(0, 3), n = 10 + Math.floor(rng() * 90), sy = "!?#$%&*".charAt(Math.floor(rng() * 7));
      out.textContent = w[0] + "-" + w[1].toUpperCase() + "-" + w[2] + sy + n;
    }
    host.appendChild(h("p", null, "Μια φράση-κωδικός από τρεις τυχαίες λέξεις, έναν αριθμό και ένα σύμβολο είναι μακριά, δυνατή και εύκολη στη μνήμη. Αυτή είναι μόνο παράδειγμα· φτιάξε τη δική σου με άλλες λέξεις."));
    host.appendChild(out); host.appendChild(h("button", { type: "button", "class": "bg-b", onclick: roll }, "Άλλο παράδειγμα")); roll();
  }
  BG.tabs(root, [{ title: "Δοκιμάζω", build: test }, { title: "Φτιάχνω φράση-κωδικό", build: make }]);
  return {};
});
