/* eng-krisi.js · μηχανή «krisi»: αποφασίζω σε μικρά σενάρια (κάρτες με επιλογές, εξήγηση, πόντοι, σερί).
   Δεδομένα: {title, intro, rounds: [{q, opts: [..], a: δείκτης 0…, why}]}  (δικά μας σενάρια, όχι ερωτήσεις ΦΑ/τεστ)
   opt: n (γύροι, προεπιλογή όλοι) · seed. Πόντοι μόνο στη μνήμη της σελίδας. */
BG.engine("krisi", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, rng = BG.rng(opt.seed), all = (data.rounds || []).filter(function (r) { return r && r.q && r.opts && r.opts.length > 1; });
  if (!all.length) { BG.msg(root, "Δεν υπάρχουν ακόμη σενάρια."); return {}; }
  function clean(s) { return String(s === undefined ? "" : s).replace(/\*\*/g, ""); }
  var rounds, i, score, streak, best, answered;
  function start() {
    rounds = BG.shuffle(all, rng).slice(0, opt.n || all.length); i = 0; score = 0; streak = 0; best = 0; show();
  }
  function show() {
    root.innerHTML = "";
    if (data.title) root.appendChild(h("p", { "class": "bg-quiz-text" }, clean(data.title)));
    if (i >= rounds.length) return end();
    var R = rounds[i]; answered = false;
    root.appendChild(h("div", { "class": "bg-progress" }, "Σενάριο " + (i + 1) + " από " + rounds.length + " · ⭐ " + score + (streak > 1 ? " · 🔥 σερί " + streak : "")));
    var card = root.appendChild(h("div", { "class": "bg-krisi-card" }, [h("p", { "class": "bg-krisi-q" }, clean(R.q))]));
    var fb = h("div", { "class": "bg-fb", "aria-live": "polite" }), btns = [];
    var order = BG.shuffle(R.opts.map(function (o, k) { return k; }), rng);
    var row = card.appendChild(h("div", { "class": "bg-krisi-opts" }));
    order.forEach(function (k) {
      var b = h("button", { type: "button", "class": "bg-b2 bg-krisi-opt", onclick: function () {
        if (answered) return; answered = true;
        var ok = k === R.a;
        if (ok) { score++; streak++; if (streak > best) best = streak; } else streak = 0;
        btns.forEach(function (x) { x.b.disabled = true; if (x.k === R.a) x.b.className += " bg-krisi-right"; });
        if (!ok) b.className += " bg-krisi-wrong";
        BG.fb(fb, ok, clean(R.why || (ok ? "" : "Σωστό: " + R.opts[R.a])));
        next.style.display = "";
      } }, clean(R.opts[k]));
      btns.push({ b: b, k: k }); row.appendChild(b);
    });
    card.appendChild(fb);
    var next = card.appendChild(h("button", { type: "button", "class": "bg-b", style: "display:none", onclick: function () { i++; show(); } }, i + 1 < rounds.length ? "Επόμενο ▶" : "Αποτέλεσμα"));
  }
  function end() {
    var n = rounds.length, stars = score >= n ? "🏆" : score >= n * 0.7 ? "🥈" : "🙂";
    root.appendChild(h("div", { "class": "bg-score" }, stars + " " + score + " από " + n + " σωστά" + (best > 1 ? " · καλύτερο σερί: " + best : "")));
    root.appendChild(h("p", null, score >= n ? "Τέλεια! Όλα σωστά." : "Δοκίμασε ξανά για να βελτιώσεις το σκορ σου."));
    root.appendChild(h("button", { type: "button", "class": "bg-b", onclick: start }, "Παίζω ξανά"));
    api.done(score, n);
  }
  start();
  return { reset: start };
});
