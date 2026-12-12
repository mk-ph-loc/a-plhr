/* bg-core.js · Πυρήνας Ηλεκτρονικού Βιβλίου (API v1). ES5, χωρίς δίκτυο, χωρίς αποθήκευση.
   Μία global: window.BG. Συμβόλαιο: ebook-src/README.md. */
(function (w) {
  "use strict";
  if (w.BG && w.BG.v) return;
  var BG = { v: 1 }, store = {}, engines = {}, handlers = {};

  /* ---------- δεδομένα & μηχανές ---------- */
  BG.data = function (name, obj) { store[name] = obj; };
  BG.get = function (name) { return store[name]; };
  BG.engine = function (name, init) { engines[name] = init; };
  BG.has = function (name) { return !!engines[name]; };

  function merge(list) {
    var out = {}, i, k, o;
    for (i = 0; i < list.length; i++) {
      o = list[i]; if (!o) continue;
      for (k in o) if (o.hasOwnProperty(k)) {
        if (out[k] instanceof Array && o[k] instanceof Array) out[k] = out[k].concat(o[k]);
        else if (!(k in out)) out[k] = o[k] instanceof Array ? o[k].slice() : o[k];
      }
    }
    return out;
  }
  BG.merge = merge;

  function parseOpt(s) {
    var o = {}, parts = (s || "").split(";"), i, kv, v;
    for (i = 0; i < parts.length; i++) {
      if (!/\S/.test(parts[i])) continue;
      kv = parts[i].split("="); v = kv.slice(1).join("=").replace(/^\s+|\s+$/g, "");
      if (kv.length === 1) v = "1";
      o[kv[0].replace(/^\s+|\s+$/g, "")] = /^-?\d+(\.\d+)?$/.test(v) ? Number(v) : v;
    }
    return o;
  }
  BG.opt = parseOpt;

  function msg(root, text) {
    root.innerHTML = "";
    root.appendChild(BG.h("div", { "class": "bg-msg" }, text));
  }
  BG.msg = msg;

  BG.mount = function (scope) {
    var els = (scope || document).querySelectorAll("[data-bg-eng]"), i;
    for (i = 0; i < els.length; i++) mountOne(els[i]);
  };
  function mountOne(el) {
    if (el.getAttribute("data-bg-ok")) return;
    el.setAttribute("data-bg-ok", "1");
    var name = el.getAttribute("data-bg-eng"), init = engines[name];
    var names = (el.getAttribute("data-bg-data") || "").split(","), list = [], i, n;
    for (i = 0; i < names.length; i++) { n = names[i].replace(/\s/g, ""); if (n && store[n]) list.push(store[n]); }
    var opt = parseOpt(el.getAttribute("data-bg-opt"));
    if (!init) { msg(el, "Η δραστηριότητα «" + name + "» δεν είναι ακόμη διαθέσιμη."); return; }
    var api = {
      name: name, opt: opt,
      done: function (score, max) { BG.emit("done", { eng: name, score: score, max: max, el: el }); }
    };
    el.innerHTML = "";
    el.className += (el.className ? " " : "") + "bg-eng bg-eng-" + name;
    try { el.bgCtl = init(el, opt, merge(list), api) || {}; }
    catch (e) { msg(el, "Η δραστηριότητα δεν μπόρεσε να ξεκινήσει."); if (w.console) console.error("BG " + name + ":", e); }
  }

  /* ---------- DOM ---------- */
  BG.h = function (tag, attrs, kids) {
    var el = document.createElement(tag), k, v;
    if (attrs) for (k in attrs) if (attrs.hasOwnProperty(k)) {
      v = attrs[k];
      if (v === null || v === undefined || v === false) continue;
      if (k === "text") el.appendChild(document.createTextNode(String(v)));
      else if (k === "html") el.innerHTML = v;               /* ΜΟΝΟ για HTML του βιβλίου, ποτέ για είσοδο μαθητή */
      else if (k.slice(0, 2) === "on" && typeof v === "function") el.addEventListener(k.slice(2), v);
      else if (k === "class") el.className = v;
      else if (k === "value") el.value = v;
      else el.setAttribute(k, v === true ? "" : v);
    }
    add(el, kids);
    return el;
  };
  function add(el, kids) {
    if (kids === null || kids === undefined || kids === false) return;
    if (kids instanceof Array) { for (var i = 0; i < kids.length; i++) add(el, kids[i]); return; }
    el.appendChild(typeof kids === "object" ? kids : document.createTextNode(String(kids)));
  }
  BG.add = add;

  BG.tabs = function (root, list) {
    var bar = BG.h("div", { "class": "bg-tabs", role: "tablist" }), panes = [], btns = [], i;
    root.appendChild(bar);
    function show(j) {
      for (var k = 0; k < panes.length; k++) {
        panes[k].style.display = k === j ? "" : "none";
        btns[k].className = "bg-tab" + (k === j ? " bg-on" : "");
        btns[k].setAttribute("aria-selected", k === j ? "true" : "false");
      }
      if (!panes[j].bgBuilt) { panes[j].bgBuilt = 1; if (list[j].build) list[j].build(panes[j]); BG.mount(panes[j]); }
    }
    for (i = 0; i < list.length; i++) (function (j) {
      btns.push(bar.appendChild(BG.h("button", { type: "button", "class": "bg-tab", role: "tab", onclick: function () { show(j); } }, list[j].title)));
      panes.push(root.appendChild(BG.h("div", { "class": "bg-pane", role: "tabpanel" })));
    })(i);
    if (list.length < 2) bar.style.display = "none";
    if (list.length) show(0);
    return { show: show, panes: panes };
  };

  /* ---------- τυχαιότητα ---------- */
  BG.rng = function (seed) {
    var a = (seed === undefined || seed === null || seed === "") ? Math.floor(Math.random() * 4294967296) : Number(seed) >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      var t = a;
      t = Math.imul ? Math.imul(t ^ (t >>> 15), t | 1) : (t ^ (t >>> 15)) * (t | 1);
      t ^= t + (Math.imul ? Math.imul(t ^ (t >>> 7), t | 61) : (t ^ (t >>> 7)) * (t | 61));
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  };
  BG.shuffle = function (a, rng) {
    rng = rng || Math.random; a = a.slice();
    for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(rng() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; }
    return a;
  };

  /* ---------- κείμενο & αριθμοί ---------- */
  BG.norm = function (s) {
    s = String(s === undefined || s === null ? "" : s).toLowerCase();
    if (s.normalize) s = s.normalize("NFD").replace(/[̀-ͯ]/g, "");
    return s.replace(/ς/g, "σ").replace(/,/g, ".").replace(/\s+/g, " ").replace(/^\s+|\s+$/g, "");
  };
  BG.fmt = function (n) {
    if (typeof n !== "number") return String(n);
    var s = String(Math.round(n * 10000) / 10000);
    return s.replace(".", ",");
  };
  var SUP = { "0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴", "5": "⁵", "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹", "n": "ⁿ" };
  BG.sup = function (s) {
    function conv(m, d) { return d.replace(/./g, function (c) { return SUP[c] || c; }); }
    return String(s).replace(/\^([0-9n]+)\^/g, conv).replace(/\^(\d+)/g, conv);
  };
  function num(v) {
    if (typeof v === "number") return v;
    var s = String(v).replace(/\s/g, "");
    if (/^-?\d{1,3}(\.\d{3})+(,\d+)?$/.test(s)) s = s.replace(/\./g, "");   /* 4.000 → 4000 (ελληνική γραφή) */
    s = s.replace(",", ".");
    return /^-?\d+(\.\d+)?$/.test(s) ? Number(s) : NaN;
  }
  BG.num = num;

  /* ---------- έλεγχος απάντησης (κοινός για quiz, game, SCORM) ---------- */
  function same(a, b) {
    var x = num(a), y = num(b);
    if (!isNaN(x) && !isNaN(y)) return Math.abs(x - y) < 1e-9;
    return BG.norm(a) === BG.norm(b);
  }
  function show(a) { return typeof a === "number" ? BG.fmt(a) : (a === true ? "Σωστό" : a === false ? "Λάθος" : String(a)); }
  BG.check = function (atom, value) {
    var t = atom.t, a = atom.a, i, ok, parts;
    if (t === "tf") return { ok: value === a, right: show(a) };
    if (t === "mc") return { ok: Number(value) === Number(a), right: (atom.opts || [])[a] };
    if (t === "fill" || t === "short") {
      var alts = a instanceof Array ? a : [a];
      for (i = 0; i < alts.length; i++) if (same(value, alts[i])) return { ok: true, right: show(alts[0]) };
      return { ok: false, right: show(alts[0]) };
    }
    if (t === "num") return { ok: same(value, a), right: show(a) };
    if (t === "match") {
      ok = true; parts = [];
      for (i = 0; i < atom.pairs.length; i++) { parts.push(!!value && same(value[i], atom.pairs[i][1])); ok = ok && parts[i]; }
      return { ok: ok, parts: parts, right: atom.pairs.map(function (p) { return p[0] + " → " + p[1]; }).join(" · ") };
    }
    if (t === "order") {
      ok = !!value && value.length === a.length; parts = [];
      for (i = 0; i < a.length; i++) { parts.push(!!value && same(value[i], a[i])); ok = ok && parts[i]; }
      return { ok: ok, parts: parts, right: a.join(" → ") };
    }
    return { ok: false, right: "" };
  };

  BG.fb = function (el, ok, text) {
    el.className = "bg-fb " + (ok ? "bg-fb-ok" : "bg-fb-no");
    el.setAttribute("aria-live", "polite");
    el.innerHTML = "";
    el.appendChild(BG.h("b", null, ok ? "✔ Σωστά! " : "✘ Όχι ακόμη. "));
    if (text) el.appendChild(document.createTextNode(text));
    return el;
  };

  BG.asset = function (path) { return (w.bgBase || "") + path; };

  /* ---------- γεγονότα ---------- */
  BG.on = function (ev, fn) { (handlers[ev] = handlers[ev] || []).push(fn); };
  BG.emit = function (ev, p) {
    var l = handlers[ev] || [], i;
    for (i = 0; i < l.length; i++) { try { l[i](p); } catch (e) { if (w.console) console.error(e); } }
  };

  /* ---------- προβολέας ---------- */
  BG.big = function (root) {
    root = root || document.querySelector(".bg-lab") || document.body;
    var on = !/\bbg-bigmode\b/.test(root.className);
    root.className = on ? root.className + " bg-bigmode" : root.className.replace(/\s*bg-bigmode/g, "");
    var inFrame = false;
    try { inFrame = w.self !== w.top; } catch (e) { inFrame = true; }
    var fs = root.requestFullscreen || root.webkitRequestFullscreen;
    if (on && fs && !inFrame) { try { var p = fs.call(root); if (p && p["catch"]) p["catch"](function () {}); } catch (e) {} }
    else if (!on && document.fullscreenElement && document.exitFullscreen) { try { document.exitFullscreen(); } catch (e) {} }
    var link = root.querySelector(".bg-newtab");
    if (on && inFrame && !link) {
      link = BG.h("p", { "class": "bg-newtab" }, BG.h("a", { href: location.href, target: "_blank", rel: "noopener" }, "Άνοιγμα σε νέα καρτέλα (πλήρης οθόνη με F11)"));
      root.insertBefore(link, root.firstChild);
    } else if (!on && link) link.parentNode.removeChild(link);
    return on;
  };

  w.BG = BG;
})(window);
