/* eng-varka.js · μηχανή «varka»: Η βάρκα (Ώρα 22 · Βιβλίο σελ. 76, Παράδειγμα 2 χωρίς λάχανο).
   Άνθρωπος, πρόβατο, λύκος· η βάρκα χωράει δύο και την οδηγεί πάντα ο άνθρωπος. Λύση: 3 διαδρομές.
   Μεταφορά του interactives/h22-varka/ στο βιβλίο. Δεν χρειάζεται δεδομένα ούτε opt. */
BG.engine("varka", function (root, opt, data, api) {
  "use strict";
  var ICON = {
    man: '<svg viewBox="0 0 60 60" aria-hidden="true"><circle cx="30" cy="15" r="10" fill="#fcd9b6" stroke="#7c2d12" stroke-width="2"/><path d="M20 10 q10 -10 20 0 v-3 q-10 -8 -20 0z" fill="#7c2d12"/><path d="M14 56 v-14 q0 -14 16 -14 q16 0 16 14 v14z" fill="#2563eb" stroke="#1e3a8a" stroke-width="2"/><circle cx="26" cy="15" r="1.6"/><circle cx="34" cy="15" r="1.6"/><path d="M26 20 q4 3 8 0" stroke="#7c2d12" stroke-width="1.6" fill="none"/></svg>',
    sheep: '<svg viewBox="0 0 60 60" aria-hidden="true"><g fill="#fff" stroke="#6b7280" stroke-width="2"><circle cx="22" cy="30" r="9"/><circle cx="32" cy="26" r="9"/><circle cx="40" cy="32" r="8"/><circle cx="28" cy="36" r="9"/></g><line x1="22" y1="44" x2="22" y2="54" stroke="#374151" stroke-width="3"/><line x1="36" y1="42" x2="36" y2="54" stroke="#374151" stroke-width="3"/><ellipse cx="12" cy="26" rx="6" ry="7" fill="#374151"/><circle cx="10" cy="24" r="1.4" fill="#fff"/></svg>',
    wolf: '<svg viewBox="0 0 60 60" aria-hidden="true"><path d="M10 30 l6 -18 l7 11 h14 l7 -11 l6 18 q0 18 -20 22 q-20 -4 -20 -22z" fill="#9ca3af" stroke="#374151" stroke-width="2"/><path d="M22 38 l8 10 l8 -10z" fill="#e5e7eb" stroke="#374151" stroke-width="1.5"/><circle cx="30" cy="40" r="2.5" fill="#111827"/><path d="M20 28 l6 2 M40 28 l-6 2" stroke="#111827" stroke-width="2"/><circle cx="23" cy="31" r="1.8" fill="#fbbf24"/><circle cx="37" cy="31" r="1.8" fill="#fbbf24"/></svg>'
  };
  var NAME = { man: "Άνθρωπος", sheep: "Πρόβατο", wolf: "Λύκος" };
  var ORDER = ["man", "sheep", "wolf"];
  var HULL = '<svg class="bg-varka-hull" viewBox="0 0 200 40" preserveAspectRatio="none" aria-hidden="true"><path d="M2 4 h196 l-26 34 h-144 z" fill="#a16207" stroke="#713f12" stroke-width="4"/><line x1="10" y1="12" x2="190" y2="12" stroke="#ca8a04" stroke-width="3"/></svg>';

    var app = root;
  app.innerHTML =
    '<div class="bg-varka-scene">' +
    '<div class="bg-varka-bank" data-side="L"><h4>Αρχική όχθη</h4></div>' +
    '<div class="bg-varka-river"><div class="bg-varka-boat"><div class="bg-varka-seats"></div>' + HULL + '</div></div>' +
    '<div class="bg-varka-bank" data-side="R"><h4>Απέναντι όχθη</h4></div></div>' +
    '<div class="bg-varka-bar"><button type="button" class="bg-varka-go">Πέρνα τη βάρκα ⛵</button>' +
    '<span class="bg-varka-count">Διαδρομές: <b class="bg-varka-n">0</b></span>' +
    '<button type="button" class="bg-varka-reset">Από την αρχή</button></div>' +
    '<div class="bg-varka-msg" role="status" aria-live="polite"></div>' +
    '<table class="bg-tbl"><thead><tr><th>Διαδρομή</th><th>Ποιοι είναι στη βάρκα</th><th>Προς τα πού</th></tr></thead><tbody></tbody></table>';
    var q = function (s) { return app.querySelector(s); };
    var banks = { L: q('[data-side="L"]'), R: q('[data-side="R"]') };
    var boatEl = q(".bg-varka-boat"), seats = q(".bg-varka-seats"), go = q(".bg-varka-go"), msgEl = q(".bg-varka-msg"), tbody = q("tbody"), cnt = q(".bg-varka-n");
    var btn = {}, st;

    ORDER.forEach(function (k) {
      var b = document.createElement("button");
      b.type = "button"; b.className = "bg-varka-piece"; b.setAttribute("data-k", k);
      b.innerHTML = ICON[k] + "<span>" + NAME[k] + "</span>";
      b.onclick = function () { tap(k); };
      btn[k] = b;
    });

    function reset() {
      st = { pos: { man: "L", sheep: "L", wolf: "L" }, boat: "L", load: [], trips: 0, over: false };
      tbody.innerHTML = "";
      say("Πάτησε έναν χαρακτήρα για να μπει στη βάρκα. Μετά πάτησε «Πέρνα τη βάρκα».", "");
      draw();
    }
    function say(t, cls) { msgEl.textContent = t; msgEl.className = "bg-varka-msg" + (cls ? " " + cls : ""); }
    function inBoat(k) { return st.load.indexOf(k) > -1; }

    function tap(k) {
      if (st.over) return;
      if (inBoat(k)) { st.load.splice(st.load.indexOf(k), 1); say(NAME[k] + ": βγήκε από τη βάρκα.", ""); }
      else if (st.pos[k] !== st.boat) { say("Η βάρκα είναι στην άλλη όχθη.", ""); return; }
      else if (st.load.length >= 2) { say("Η βάρκα χωράει μόνο δύο!", "bg-varka-bad"); return; }
      else { st.load.push(k); say(NAME[k] + ": μπήκε στη βάρκα.", ""); }
      draw();
    }

    function cross() {
      if (st.over) return;
      if (!inBoat("man")) { say("Τη βάρκα την οδηγεί πάντα ο άνθρωπος. Βάλε τον άνθρωπο στη βάρκα.", "bg-varka-bad"); return; }
      var to = st.boat === "L" ? "R" : "L";
      st.trips++;
      var who = ORDER.filter(inBoat).map(function (k) { return NAME[k].toLowerCase(); });
      var tr = document.createElement("tr");
      tr.innerHTML = "<td>" + st.trips + "</td><td>" + who.join(" + ") + "</td><td>" + (to === "R" ? "απέναντι →" : "← πίσω") + "</td>";
      tbody.appendChild(tr);
      st.load.forEach(function (k) { st.pos[k] = to; });
      st.boat = to; st.load = [];
      draw();
      var left = to === "R" ? "L" : "R";
      if (st.pos.sheep === left && st.pos.wolf === left && st.pos.man !== left) {
        st.over = true; tr.className = "bg-no";
        say("Ωχ! Ο λύκος έμεινε μόνος με το πρόβατο και το έφαγε. Πάτησε «Από την αρχή».", "bg-varka-bad");
      } else if (st.pos.man === "R" && st.pos.sheep === "R" && st.pos.wolf === "R") {
        st.over = true;
        if (st.trips === 3) { tr.className = "bg-yes"; api.done(1, 1); say("Τα κατάφερες σε 3! Αυτός είναι ο μικρότερος αριθμός διαδρομών.", "bg-varka-ok"); }
        else { api.done(0, 1); say("Πέρασαν όλοι σε " + st.trips + " διαδρομές. Μπορείς σε λιγότερες; Δοκίμασε ξανά.", "bg-varka-ok"); }
      } else {
        say("Η βάρκα έφτασε " + (to === "R" ? "απέναντι" : "πίσω") + ". Ποιος μπαίνει τώρα;", "");
      }
      draw();
    }

    function draw() {
      ORDER.forEach(function (k) {
        var b = btn[k];
        if (inBoat(k)) seats.appendChild(b); else banks[st.pos[k]].appendChild(b);
        b.disabled = st.over || (!inBoat(k) && st.pos[k] !== st.boat);
        b.setAttribute("aria-label", NAME[k] + (inBoat(k) ? ", στη βάρκα" : ", στην " + (st.pos[k] === "L" ? "αρχική" : "απέναντι") + " όχθη"));
      });
      boatEl.className = "bg-varka-boat" + (st.boat === "R" ? " bg-varka-r" : "");
      cnt.textContent = st.trips;
      go.disabled = st.over || !inBoat("man");
    }

    go.onclick = cross;
    q(".bg-varka-reset").onclick = reset;
    reset();
  return { reset: reset };
});
