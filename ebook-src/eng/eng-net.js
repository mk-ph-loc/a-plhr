/* eng-net.js · μηχανή «net»: τοπικό δίκτυο (Ώρα 6, Βιβλίο σελ. 22–28).
   Καρτέλες: Στείλε πακέτο (διαδρομή, βλάβες, ping) · Ενεργός ή παθητικός; · Έγκυρη IPv4;
   Δεν χρειάζεται δεδομένα. opt: seed. Είσοδος μαθητή μόνο με textContent. */
BG.engine("net", function (root, opt, data, api) {
  "use strict";
  function stack(host, list) {           /* ενότητες η μία κάτω από την άλλη (χωρίς εσωτερικές καρτέλες) */
    list.forEach(function (it) {
      var sec = host.appendChild(BG.h("section", { "class": "bg-net-sec" }));
      if (list.length > 1) sec.appendChild(BG.h("h3", { "class": "bg-net-sectitle" }, it.title));
      it.build(sec);
    });
  }
  var h = BG.h, rng = BG.rng(opt.seed);

  /* ---------- 1. Στείλε πακέτο ---------- */
  var N = {
    inet: { name: "Διαδίκτυο", ico: "🌐", ip: "203.0.113.5", up: null, row: 0, col: "1 / 5" },
    router: { name: "Δρομολογητής (router)", ico: "📶", ip: "192.168.10.1", up: "inet", via: "γραμμή παρόχου", row: 1, col: "1 / 5", act: 1 },
    sw: { name: "Μεταγωγέας (switch)", ico: "🔀", ip: "", up: "router", via: "UTP", row: 2, col: "1 / 5", act: 1 },
    pc1: { name: "Η/Υ 1", ico: "🖥", ip: "192.168.10.11", up: "sw", via: "UTP", row: 3, col: "1" },
    pc2: { name: "Η/Υ 2", ico: "🖥", ip: "192.168.10.12", up: "sw", via: "UTP", row: 3, col: "2" },
    prn: { name: "Εκτυπωτής", ico: "🖨", ip: "192.168.10.20", up: "sw", via: "UTP", row: 3, col: "3" },
    ap: { name: "Access point", ico: "📡", ip: "192.168.10.2", up: "sw", via: "UTP", row: 3, col: "4", act: 1 },
    tab: { name: "Tablet", ico: "📱", ip: "192.168.10.31", up: "ap", via: "Wi-Fi", row: 4, col: "4" }
  };
  var ORDER = ["inet", "router", "sw", "pc1", "pc2", "prn", "ap", "tab"];
  var FAULTS = [["sw", "off", "Σβήσε τον μεταγωγέα"], ["router", "off", "Σβήσε τον δρομολογητή"], ["ap", "off", "Σβήσε το access point"], ["pc2", "cut", "Βγάλε το καλώδιο του Η/Υ 2"]];
  function chain(a) { var out = []; while (a) { out.push(a); a = N[a].up; } return out; }
  function path(a, b) {
    var ua = chain(a), ub = chain(b), i, j;
    for (i = 0; i < ua.length; i++) { j = ub.indexOf(ua[i]); if (j > -1) return ua.slice(0, i + 1).concat(ub.slice(0, j).reverse()); }
    return [];
  }
  function sender(p) {
    var st = { off: {}, cut: {} }, els = {}, timer = null, busy = false;
    var from = h("select", { "class": "bg-field", "aria-label": "από" }), to = h("select", { "class": "bg-field", "aria-label": "προς" });
    ORDER.forEach(function (k) {
      if (N[k].act) return;
      from.appendChild(h("option", { value: k }, N[k].name)); to.appendChild(h("option", { value: k }, N[k].name));
    });
    from.value = "pc1"; to.value = "inet";
    var map = h("div", { "class": "bg-net-map" }), fb = h("div", { "class": "bg-fb" }), route = h("p", { "class": "bg-net-route", "aria-live": "polite" });
    var out = h("pre", { "class": "bg-net-out", "aria-live": "polite" }), faults = h("div", { "class": "bg-row" });
    p.appendChild(h("p", null, "Διάλεξε από πού και προς τα πού. Πάτησε «Στείλε πακέτο» και δες από ποιες συσκευές περνά. Μετά δημιούργησε μια βλάβη και ξαναδοκίμασε."));
    p.appendChild(h("div", { "class": "bg-row" }, [h("span", null, "Από:"), from, h("span", null, "Προς:"), to,
      h("button", { type: "button", "class": "bg-b", onclick: function () { send(false); } }, "Στείλε πακέτο"),
      h("button", { type: "button", "class": "bg-b2", onclick: function () { send(true); } }, "ping")]));
    p.appendChild(map); p.appendChild(route); p.appendChild(fb); p.appendChild(out);
    p.appendChild(h("p", { "class": "bg-note" }, "Βλάβες (πάτησε ξανά για να τη διορθώσεις):"));
    p.appendChild(faults);
    FAULTS.forEach(function (f) {
      var b = h("button", { type: "button", "class": "bg-b2", "aria-pressed": "false", onclick: function () {
        st[f[1]][f[0]] = !st[f[1]][f[0]];
        b.className = "bg-b2" + (st[f[1]][f[0]] ? " bg-on" : ""); b.setAttribute("aria-pressed", st[f[1]][f[0]] ? "true" : "false");
        draw();
      } }, f[2]);
      faults.appendChild(b);
    });
    ORDER.forEach(function (k) {
      var n = N[k], via = h("div", { "class": "bg-net-via" }), box = h("div", { "class": "bg-net-node", style: "grid-row:" + (n.row + 1) + ";grid-column:" + n.col },
        [h("div", { "class": "bg-net-ico", "aria-hidden": "true" }, n.ico), h("div", { "class": "bg-net-name" }, n.name),
          n.ip ? h("div", { "class": "bg-net-ip" }, n.ip) : null, via]);
      els[k] = { box: box, via: via }; map.appendChild(box);
    });
    function draw(lit, bad) {
      ORDER.forEach(function (k) {
        var n = N[k], e = els[k], cls = "bg-net-node";
        if (n.act) cls += " bg-net-act";
        if (st.off[k]) cls += " bg-net-off";
        if (lit && lit.indexOf(k) > -1) cls += " bg-net-lit";
        if (bad === k) cls += " bg-net-bad";
        e.box.className = cls;
        e.via.textContent = n.up ? (st.cut[k] ? "✂ χωρίς καλώδιο" : "↑ " + n.via) + (st.off[k] ? " · σβηστό" : "") : "";
      });
    }
    function problem(pth) {                     /* → [κόμβος, αιτία] ή null */
      for (var i = 0; i < pth.length; i++) {
        var k = pth[i], nx = pth[i + 1];
        if (st.off[k]) return [k, (k === "ap" ? "το access point είναι σβηστό" : k === "sw" ? "ο μεταγωγέας είναι σβηστός" : "ο δρομολογητής είναι σβηστός") + " (ενεργός εξοπλισμός: θέλει ρεύμα)."];
        if (nx && st.cut[k] && N[k].up === nx) return [k, "ο " + N[k].name + " δεν έχει καλώδιο."];
        if (nx && st.cut[nx] && N[nx].up === k) return [nx, "ο " + N[nx].name + " δεν έχει καλώδιο."];
      }
      return null;
    }
    function send(ping) {
      if (busy) return;
      var a = from.value, b = to.value;
      fb.className = "bg-fb"; fb.innerHTML = ""; out.textContent = "";
      if (a === b) { BG.fb(fb, false, "Διάλεξε διαφορετικό προορισμό."); return; }
      var pth = path(a, b), bad = problem(pth), stop = bad ? pth.indexOf(bad[0]) : pth.length - 1, i = 0, lit = [];
      route.textContent = "Διαδρομή: " + pth.map(function (k) { return N[k].name; }).join(" → ");
      busy = true;
      timer = setInterval(function () {
        lit.push(pth[i]); draw(lit, bad && i === stop ? bad[0] : null); i++;
        if (i > stop) {
          clearInterval(timer); timer = null; busy = false;
          if (bad) BG.fb(fb, false, "Το πακέτο δεν έφτασε: " + bad[1]);
          else BG.fb(fb, true, "Το πακέτο έφτασε στον προορισμό.");
          if (ping) {
            var ip = N[b].ip, ms = b === "inet" ? 20 : 2, L = ["ping " + ip, ""], k;
            for (k = 0; k < 4; k++) L.push(bad ? "Request timed out." : "Reply from " + ip + ": time=" + (ms + k % 2) + "ms");
            L.push("", "Packets: Sent = 4, Received = " + (bad ? 0 : 4) + (bad ? "" : ", Average = " + ms + "ms"));
            L.push(bad ? "→ Ο προορισμός δεν απαντά. Ψάξε τη βλάβη." : "→ Η σύνδεση δουλεύει.");
            out.textContent = L.join("\n");
          }
        }
      }, 350);
    }
    draw();
    return { reset: function () { if (timer) clearInterval(timer); busy = false; } };
  }

  /* ---------- 2. Ενεργός ή παθητικός; ---------- */
  var EQ = [["μεταγωγέας (switch)", 1], ["δρομολογητής (router)", 1], ["access point", 1], ["καλώδιο UTP", 0], ["ικρίωμα (rack)", 0], ["patch panel", 0]];
  function active(p) {
    p.appendChild(h("p", null, "Ενεργός εξοπλισμός θέλει ρεύμα. Παθητικός δεν θέλει. Διάλεξε για κάθε συσκευή."));
    var list = h("div"), score = h("div", { "class": "bg-score", "aria-live": "polite" });
    p.appendChild(list); p.appendChild(score);
    p.appendChild(h("button", { type: "button", "class": "bg-b2", onclick: run }, "Ξανά"));
    function run() {
      list.innerHTML = ""; score.textContent = "";
      var right = 0, n = 0;
      BG.shuffle(EQ, rng).forEach(function (e) {
        var fb = h("span", { "class": "bg-net-mark", "aria-live": "polite" }), done = false, b1, b2;
        function ans(v) {
          if (done) return; done = true; n++;
          var ok = v === e[1]; if (ok) right++;
          b1.disabled = b2.disabled = true;
          fb.textContent = ok ? "✔ Σωστά" : "✘ Είναι " + (e[1] ? "ενεργός" : "παθητικός");
          fb.className = "bg-net-mark " + (ok ? "bg-net-ok" : "bg-net-no");
          if (n === EQ.length) { score.textContent = "Σωστές: " + right + " από " + EQ.length; api.done(right, EQ.length); }
        }
        b1 = h("button", { type: "button", "class": "bg-b2", onclick: function () { ans(1); } }, "Ενεργός");
        b2 = h("button", { type: "button", "class": "bg-b2", onclick: function () { ans(0); } }, "Παθητικός");
        list.appendChild(h("div", { "class": "bg-row bg-net-eq" }, [h("span", { "class": "bg-net-eqname" }, e[0]), b1, b2, fb]));
      });
    }
    run();
  }

  /* ---------- 3. Έγκυρη IPv4; ---------- */
  var AVOID = ["192.168.1.20", "192.168.1.5", "10.0.0.15", "172.16.5.10", "10.1.1.7"];   /* διευθύνσεις φύλλων/τεστ */
  function validate(s) {
    s = String(s).replace(/^\s+|\s+$/g, "");
    if (!s) return { ok: false, why: "Γράψε μια διεύθυνση." };
    if (/[,:\-\s]/.test(s)) return { ok: false, why: "Οι αριθμοί χωρίζονται μόνο με τελείες." };
    var parts = s.split(".");
    if (parts.length !== 4) return { ok: false, why: "Θέλει 4 αριθμούς (έχει " + parts.length + ")." };
    for (var i = 0; i < 4; i++) {
      if (!/^\d{1,3}$/.test(parts[i])) return { ok: false, why: "Κάθε κομμάτι πρέπει να είναι αριθμός από 0 έως 255." };
      if (Number(parts[i]) > 255) return { ok: false, why: "Το " + parts[i] + " είναι πάνω από 255." };
    }
    return { ok: true, why: "4 αριθμοί από 0 έως 255, με τελείες." };
  }
  function r(a, b) { return a + Math.floor(rng() * (b - a + 1)); }
  function makeIp() {
    var pre = [[192, 168], [10, r(0, 9)], [172, 16]][r(0, 2)], p = [pre[0], pre[1], r(0, 20), r(1, 254)], k = r(0, 9), s;
    if (k < 4) s = p.join(".");
    else if (k === 4) { p[r(1, 3)] = r(256, 399); s = p.join("."); }
    else if (k === 5) s = p.slice(0, 3).join(".");
    else if (k === 6) s = p.join(",");
    else if (k === 7) s = p.join(":");
    else if (k === 8) s = p.join("-");
    else s = p.join(".") + "." + r(1, 9);
    return AVOID.indexOf(s) > -1 ? makeIp() : s;
  }
  function ipv4(p) {
    var ROUNDS = 8, k, right, cur, done, fin = false;
    var q = h("div", { "class": "bg-net-ipq", "aria-live": "polite" }), fb = h("div", { "class": "bg-fb" }), prog = h("div", { "class": "bg-progress" });
    var yes = h("button", { type: "button", "class": "bg-b", onclick: function () { ans(true); } }, "Έγκυρη");
    var no = h("button", { type: "button", "class": "bg-b", onclick: function () { ans(false); } }, "Μη έγκυρη");
    var nxt = h("button", { type: "button", "class": "bg-b2", onclick: function () { if (fin) start(); else next(); } }, "Επόμενη ▶");
    p.appendChild(h("p", null, "Διεύθυνση IPv4: 4 αριθμοί από 0 έως 255, με τελείες. Είναι έγκυρη;"));
    p.appendChild(prog); p.appendChild(q); p.appendChild(h("div", { "class": "bg-row" }, [yes, no, nxt])); p.appendChild(fb);
    var mine = h("input", { type: "text", "class": "bg-field", "aria-label": "δική μου διεύθυνση", placeholder: "π.χ. 192.168.10.11" }), fb2 = h("div", { "class": "bg-fb" });
    p.appendChild(h("h4", null, "Έλεγξε μια δική σου διεύθυνση (π.χ. του σταθμού σου):"));
    p.appendChild(h("div", { "class": "bg-row" }, [mine, h("button", { type: "button", "class": "bg-b2", onclick: function () {
      var v = validate(mine.value); BG.fb(fb2, v.ok, (v.ok ? "Έγκυρη. " : "Μη έγκυρη. ") + v.why);
    } }, "Έλεγχος")]));
    p.appendChild(fb2);
    function start() { k = 0; right = 0; fin = false; next(); }
    function next() {
      if (k >= ROUNDS) {
        q.textContent = "Σωστές: " + right + " από " + ROUNDS; prog.textContent = "";
        yes.disabled = no.disabled = true; fb.className = "bg-fb"; fb.innerHTML = "";
        nxt.textContent = "Ξανά"; nxt.disabled = false; fin = true;
        api.done(right, ROUNDS);
        return;
      }
      cur = makeIp(); done = false; k++; nxt.textContent = "Επόμενη ▶";
      prog.textContent = "Διεύθυνση " + k + " από " + ROUNDS;
      q.textContent = cur; yes.disabled = no.disabled = false; nxt.disabled = true; fb.className = "bg-fb"; fb.innerHTML = "";
    }
    function ans(v) {
      if (done) return; done = true;
      var t = validate(cur), ok = t.ok === v; if (ok) right++;
      BG.fb(fb, ok, (t.ok ? "Είναι έγκυρη: " : "Δεν είναι έγκυρη: ") + t.why);
      yes.disabled = no.disabled = true; nxt.disabled = false;
    }
    start();
  }

  var ctl = [];
  stack(root.appendChild(h("div", { "class": "bg-net" })), [
    { title: "Στείλε πακέτο", build: function (p) { ctl.push(sender(p)); } },
    { title: "Ενεργός ή παθητικός;", build: active },
    { title: "Έγκυρη IPv4;", build: ipv4 }]);
  return { reset: function () { ctl.forEach(function (c) { c.reset(); }); } };
});
