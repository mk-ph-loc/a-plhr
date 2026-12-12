/* eng-algjugs.js · μηχανή «algjugs»: Οι κανάτες (Ώρα 27 · Βιβλίο σελ. 93).
   Δεδομένα: puzzles [{title, caps:[5,3], start:[0,0], tap:true, goal:1, hint}] · opt: i = δείκτης γρίφου (0…).
   Εντολές: Γέμισε(Ν) [αν tap], Άδειασε(Ν), Μετακίνησε(Μ,Ν). Ο πίνακας γράφει το νερό μετά από κάθε εντολή. */
BG.engine("algjugs", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, ps = data.puzzles || [], p = ps[opt.i || 0];
  if (!p) { BG.msg(root, "Δεν υπάρχει ακόμη γρίφος για εδώ."); return {}; }
  var caps = p.caps, n = caps.length, cur, log, won;
  function reset() { cur = p.start.slice(); log = []; won = false; draw(); }
  function name(i) { return String(caps[i]); }
  function run(txt, nx) { log.push({ cmd: txt, st: cur.slice(), nx: nx.slice() }); cur = nx; if (cur.indexOf(p.goal) > -1) won = true; draw(); }
  function fill(i) { if (cur[i] === caps[i]) return; var nx = cur.slice(); nx[i] = caps[i]; run("Γέμισε(" + name(i) + ")", nx); }
  function empty(i) { if (!cur[i]) return; var nx = cur.slice(); nx[i] = 0; run("Άδειασε(" + name(i) + ")", nx); }
  function move(i, j) { if (!cur[i] || cur[j] === caps[j]) return; var m = Math.min(cur[i], caps[j] - cur[j]), nx = cur.slice(); nx[i] -= m; nx[j] += m; run("Μετακίνησε(" + name(i) + "," + name(j) + ")", nx); }
  function draw() {
    root.innerHTML = "";
    root.appendChild(h("p", { "class": "bg-algjugs-goal" }, [h("strong", null, p.title || "Μέτρησε"), " · Ζητούμενο: ακριβώς " + p.goal + " λίτρο/α σε ένα μπιτόνι."]));
    var scene = root.appendChild(h("div", { "class": "bg-algjugs-scene" }));
    caps.forEach(function (c, i) {
      var jug = h("div", { "class": "bg-algjugs-jug" }), box = h("div", { "class": "bg-algjugs-box" }), w = h("div", { "class": "bg-algjugs-water" });
      w.style.height = (cur[i] / Math.max.apply(null, caps) * 100) + "%";
      box.style.height = (c / Math.max.apply(null, caps) * 9) + "rem";
      w.style.height = (cur[i] / c * 100) + "%";
      box.appendChild(w);
      jug.appendChild(box);
      jug.appendChild(h("div", { "class": "bg-algjugs-lbl" }, c + " lt"));
      jug.appendChild(h("div", { "class": "bg-algjugs-amt" }, cur[i] + " lt"));
      scene.appendChild(jug);
    });
    var cmd = root.appendChild(h("div", { "class": "bg-row bg-algjugs-cmds" }));
    function b(t, fn) { cmd.appendChild(h("button", { type: "button", "class": "bg-b2", disabled: won, onclick: fn }, t)); }
    if (p.tap) caps.forEach(function (c, i) { b("Γέμισε(" + c + ")", function () { fill(i); }); });
    caps.forEach(function (c, i) { b("Άδειασε(" + c + ")", function () { empty(i); }); });
    caps.forEach(function (c, i) { caps.forEach(function (d, j) { if (i !== j) b("Μετακίνησε(" + c + "," + d + ")", function () { move(i, j); }); }); });
    var tb = root.appendChild(h("table", { "class": "bg-tbl bg-algjugs-tbl" }));
    var hr = h("tr", null, [h("th", null, "Εντολή")]); caps.forEach(function (c) { hr.appendChild(h("th", null, c + " lt")); }); tb.appendChild(hr);
    var r0 = h("tr", null, [h("td", null, "(αρχή)")]); p.start.forEach(function (v) { r0.appendChild(h("td", null, String(v))); }); tb.appendChild(r0);
    log.forEach(function (l) { var r = h("tr", null, [h("td", null, l.cmd)]); l.nx.forEach(function (v) { r.appendChild(h("td", null, String(v))); }); tb.appendChild(r); });
    var fb = root.appendChild(h("div", { "class": "bg-fb", "aria-live": "polite" }));
    if (won) { BG.fb(fb, true, "✔ Μπράβο! Έφτασες στον στόχο με " + log.length + " εντολές."); api.done(1, 1); }
    var bar = root.appendChild(h("div", { "class": "bg-row" }));
    bar.appendChild(h("button", { type: "button", "class": "bg-b2", disabled: !log.length || won, onclick: function () { var l = log.pop(); cur = l.st; won = false; draw(); } }, "↶ Αναίρεση"));
    bar.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: reset }, "↺ Από την αρχή"));
    if (p.hint) bar.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: function () { BG.fb(fb, true, "Βοήθεια: " + p.hint); } }, "💡 Βοήθεια"));
  }
  reset();
  return { reset: reset };
});
