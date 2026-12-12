/* eng-match.js · μηχανή «match»: αντιστοίχιση ζευγών, ταξινόμηση σε κάδους, σειρά.
   mode=pairs (προεπιλογή): items t:"match" (pairs) ή data.pairs [[α,β]] · n = γύροι (3) · timer=1 χρονόμετρο
   mode=sort: data.bins [..], data.cards [[κείμενο, κάδος (όνομα ή αριθμός από 0)]]
   mode=order: data.order [..] (η σωστή σειρά) ή items t:"order" (a)
   Κοινά: title (πάνω από τη δραστηριότητα), h = "h05,h06" (φίλτρο ωρών για items), seed */
BG.engine("match", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, rng = BG.rng(opt.seed), mode = opt.mode || "pairs";
  function clean(s) { return String(s === undefined ? "" : s).replace(/\*\*/g, ""); }
  var items = data.items || [];
  if (opt.h) { var hs = String(opt.h).split(","); items = items.filter(function (x) { return hs.indexOf(x.h) > -1; }); }

  /* ---------- ζεύγη ---------- */
  function pairs() {
    var rounds = items.filter(function (x) { return x.t === "match" && x.pairs && x.pairs.length > 1; })
      .map(function (x) { return { q: x.q, pairs: x.pairs, p: x.p }; });
    if (data.pairs && data.pairs.length) rounds.unshift({ q: data.title || "Αντιστοίχισε.", pairs: data.pairs });
    if (!rounds.length) return BG.msg(root, "Δεν υπάρχουν ακόμη ζεύγη για αντιστοίχιση.");
    rounds = BG.shuffle(rounds, rng).slice(0, opt.n || 3);
    var r = 0, miss = 0, total = 0, t0 = new Date().getTime(), timer = null;
    root.innerHTML = "";
    var head = root.appendChild(h("div", { "class": "bg-progress" })), clock = root.appendChild(h("div", { "class": "bg-match-clock", "aria-live": "off" }));
    var stage = root.appendChild(h("div"));
    if (opt.timer) timer = setInterval(function () { clock.textContent = "⏱ " + secs() + " δευτ."; }, 500);
    function secs() { return Math.round((new Date().getTime() - t0) / 1000); }
    function round() {
      stage.innerHTML = "";
      if (r >= rounds.length) return end();
      var R = rounds[r], left = BG.shuffle(R.pairs, rng), right = BG.shuffle(R.pairs, rng), sel = null, done = 0;
      head.textContent = "Γύρος " + (r + 1) + " από " + rounds.length;
      stage.appendChild(h("p", { "class": "bg-quiz-text" }, clean(R.q)));
      var L = h("div", { "class": "bg-match-col" }), Rc = h("div", { "class": "bg-match-col" }), fb = h("div", { "class": "bg-fb" });
      stage.appendChild(h("div", { "class": "bg-match-cols" }, [L, Rc]));
      stage.appendChild(fb);
      left.forEach(function (p) {
        var b = h("button", { type: "button", "class": "bg-b2 bg-match-item", onclick: function () {
          if (sel) sel.className = sel.className.replace(" bg-on", "");
          sel = b; b.className += " bg-on";
        } }, clean(p[0]));
        b.bgPair = p; L.appendChild(b);
      });
      right.forEach(function (p) {
        var b = h("button", { type: "button", "class": "bg-b2 bg-match-item", onclick: function () {
          if (!sel) { BG.fb(fb, false, "Διάλεξε πρώτα κάτι από την αριστερή στήλη."); return; }
          if (BG.norm(sel.bgPair[1]) === BG.norm(p[1])) {
            sel.disabled = b.disabled = true;
            sel.className = b.className = "bg-b2 bg-match-item bg-match-done";
            sel = null; done++; total++;
            BG.fb(fb, true, "");
            if (done === R.pairs.length) { r++; setTimeout(round, 700); }
          } else {
            miss++;
            BG.fb(fb, false, "Δοκίμασε ξανά.");
            b.className += " bg-match-bad";
            setTimeout(function () { b.className = b.className.replace(" bg-match-bad", ""); }, 600);
          }
        } }, clean(p[1]));
        Rc.appendChild(b);
      });
    }
    function end() {
      if (timer) clearInterval(timer);
      var score = Math.max(0, total - miss);
      api.done(score, total);
      head.textContent = "";
      stage.appendChild(h("div", { "class": "bg-score", "aria-live": "polite" },
        "Ζεύγη: " + total + " · λάθη: " + miss + (opt.timer ? " · χρόνος: " + secs() + " δευτ." : "")));
      stage.appendChild(h("button", { type: "button", "class": "bg-b", onclick: pairs }, "Ξανά"));
    }
    round();
  }

  /* ---------- κάδοι ---------- */
  function sort() {
    var bins = data.bins || [], cards = (data.cards || []).map(function (c) {
      var b = typeof c[1] === "number" ? c[1] : bins.indexOf(c[1]);
      return { text: c[0], bin: b, at: -1 };
    }).filter(function (c) { return c.bin > -1; });
    if (!bins.length || !cards.length) return BG.msg(root, "Δεν υπάρχουν ακόμη κάρτες για ταξινόμηση.");
    cards = BG.shuffle(cards, rng);
    var sel = null, fb, binEls = [];
    root.innerHTML = "";
    if (data.title) root.appendChild(h("p", { "class": "bg-quiz-text" }, clean(data.title)));
    root.appendChild(h("p", { "class": "bg-src" }, "Πάτησε μια κάρτα και μετά τον κάδο (ή σύρε την κάρτα στον κάδο)."));
    var pool = root.appendChild(h("div", { "class": "bg-match-pool" }));
    var row = root.appendChild(h("div", { "class": "bg-match-bins" }));
    bins.forEach(function (name, i) {
      var el = h("div", { "class": "bg-match-bin", role: "button", tabindex: "0", "aria-label": "κάδος " + clean(name),
        onclick: function () { put(i); }, onkeydown: function (e) { if (e.keyCode === 13 || e.keyCode === 32) { e.preventDefault(); put(i); } },
        ondragover: function (e) { e.preventDefault(); }, ondrop: function (e) { e.preventDefault(); put(i); } },
        [h("div", { "class": "bg-match-binname" }, clean(name)), h("div", { "class": "bg-match-binbody" })]);
      binEls.push(el); row.appendChild(el);
    });
    fb = root.appendChild(h("div", { "class": "bg-fb" }));
    var chk = root.appendChild(h("button", { type: "button", "class": "bg-b", onclick: check }, "Έλεγχος"));
    root.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: sort }, "Από την αρχή"));
    function draw() {
      pool.innerHTML = ""; binEls.forEach(function (b) { b.lastChild.innerHTML = ""; });
      cards.forEach(function (c) {
        var el = h("button", { type: "button", draggable: "true", "class": "bg-b2 bg-match-card" + (c === sel ? " bg-on" : "") + (c.mark ? " " + c.mark : ""),
          onclick: function (e) { e.stopPropagation(); sel = c === sel ? null : c; draw(); },
          ondragstart: function (e) { sel = c; try { e.dataTransfer.setData("text", "x"); } catch (x) {} } }, clean(c.text));
        (c.at < 0 ? pool : binEls[c.at].lastChild).appendChild(el);
      });
    }
    function put(i) { if (!sel) return; sel.at = i; sel.mark = ""; sel = null; draw(); }
    function check() {
      var left = cards.filter(function (c) { return c.at < 0; }).length, ok = 0;
      if (left) { BG.fb(fb, false, "Μένουν " + left + " κάρτες χωρίς κάδο."); return; }
      cards.forEach(function (c) { c.mark = c.at === c.bin ? "bg-match-done" : "bg-match-bad"; if (c.at === c.bin) ok++; });
      draw();
      BG.fb(fb, ok === cards.length, ok + " από " + cards.length + " στη σωστή θέση." + (ok < cards.length ? " Μετακίνησε τις κόκκινες κάρτες." : ""));
      if (ok === cards.length) { chk.disabled = true; api.done(ok, cards.length); }
    }
    draw();
  }

  /* ---------- σειρά ---------- */
  function order() {
    var right = data.order, q = data.title || "Βάλε στη σωστή σειρά.";
    if (!right) { var o = items.filter(function (x) { return x.t === "order"; }); if (o.length) { o = o[Math.floor(rng() * o.length)]; right = o.a; q = o.q; } }
    if (!right || right.length < 2) return BG.msg(root, "Δεν υπάρχει ακόμη δραστηριότητα σειράς.");
    var cur = BG.shuffle(right, rng), fb;
    root.innerHTML = "";
    root.appendChild(h("p", { "class": "bg-quiz-text" }, clean(q)));
    var ol = root.appendChild(h("ol", { "class": "bg-match-order" }));
    fb = root.appendChild(h("div", { "class": "bg-fb" }));
    root.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () {
      var r = BG.check({ t: "order", a: right }, cur);
      draw(r.parts);
      BG.fb(fb, r.ok, r.ok ? "" : "Οι κόκκινες θέσεις δεν είναι σωστές.");
      if (r.ok) api.done(1, 1);
    } }, "Έλεγχος"));
    root.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: order }, "Ανακάτεμα"));
    function mv(i, d) { var t = cur[i + d]; cur[i + d] = cur[i]; cur[i] = t; draw(); }
    function draw(parts) {
      ol.innerHTML = "";
      cur.forEach(function (x, i) {
        ol.appendChild(h("li", { "class": parts ? (parts[i] ? "bg-match-done" : "bg-match-bad") : "" }, [
          h("span", { "class": "bg-match-otext" }, clean(x)),
          h("button", { type: "button", "class": "bg-b2", "aria-label": "πάνω", disabled: i === 0, onclick: function () { mv(i, -1); } }, "↑"),
          h("button", { type: "button", "class": "bg-b2", "aria-label": "κάτω", disabled: i === cur.length - 1, onclick: function () { mv(i, 1); } }, "↓")]));
      });
    }
    draw();
  }

  var run = mode === "sort" ? sort : mode === "order" ? order : pairs;
  run();
  return { reset: run };
});
