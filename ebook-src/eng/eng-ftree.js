/* eng-ftree.js · μηχανή «ftree»: αρχεία και φάκελοι (Ώρα 10, Βιβλίο σελ. 40-41).
   Καρτέλες (opt tab = tidy | path· χωρίς tab: και οι δύο):
     tidy  «Τακτοποίησε τα αρχεία»: διάλεξε ένα αρχείο και μετά τον φάκελό του· το αρχείο μπαίνει στον φάκελο αν είναι σωστός
     path  «Βρες τη διαδρομή»: δέντρο φακέλων και ερωτήσεις πολλαπλής επιλογής για τη διαδρομή ενός αρχείου
   Δεδομένα: { title, folders: ["Μαθηματικά", …], files: [{ name: "ασκήσεις.docx", to: "Μαθηματικά" }], tree: [{ name, children: [...] }], paths: [{ file, answer, wrong: ["…"] }] }
   Είσοδος μαθητή μόνο με κλικ. Τίποτα δεν αποθηκεύεται. */
BG.engine("ftree", function (root, opt, data, api) {
  "use strict";
  var h = BG.h, rng = BG.rng(opt.seed);
  function shuffle(a) { a = a.slice(); var i, j, t; for (i = a.length - 1; i > 0; i--) { j = Math.floor(rng() * (i + 1)); t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function icon(n) { var e = /\.([A-Za-z0-9]+)$/.exec(n); e = e ? e[1].toLowerCase() : ""; return { docx: "📝", odt: "📝", txt: "📝", pdf: "📕", xlsx: "📊", ods: "📊", pptx: "📽️", odp: "📽️", jpg: "🖼️", png: "🖼️", mp3: "🎵", mp4: "🎬", sb3: "🐱", py: "🐍" }[e] || "📄"; }

  function tidy(p) {
    var files = shuffle(data.files || []), folders = data.folders || [], sel = null, moved = 0, tries = 0, right = 0;
    var pool = h("div", { "class": "bg-ftree-pool" }), box = h("div", { "class": "bg-ftree-folders" }), fb = h("div", { "class": "bg-fb" }), score = h("div", { "class": "bg-progress", "aria-live": "polite" });
    var contents = {};
    p.appendChild(h("p", { "class": "bg-src" }, data.title || "Τακτοποίησε τα αρχεία: διάλεξε ένα αρχείο και μετά τον φάκελό του."));
    p.appendChild(pool); p.appendChild(box); p.appendChild(fb); p.appendChild(score);
    folders.forEach(function (f) {
      var list = h("ul", { "class": "bg-ftree-list" });
      contents[f] = list;
      box.appendChild(h("button", { type: "button", "class": "bg-ftree-folder", onclick: function () { drop(f); } }, [h("b", null, "📁 " + f), list]));
    });
    var btns = files.map(function (fl) {
      var b = h("button", { type: "button", "class": "bg-ftree-file", onclick: function () { choose(fl, b); } }, icon(fl.name) + " " + fl.name);
      pool.appendChild(b); return b;
    });
    function choose(fl, b) {
      if (b.disabled) return;
      sel = { f: fl, b: b };
      btns.forEach(function (x) { x.className = "bg-ftree-file" + (x.disabled ? " bg-gone" : x === b ? " bg-sel" : ""); });
      fb.className = "bg-fb"; fb.innerHTML = "";
    }
    function drop(folder) {
      if (!sel) { BG.fb(fb, false, "Διάλεξε πρώτα ένα αρχείο."); return; }
      tries++;
      if (sel.f.to === folder) {
        right++; moved++;
        contents[folder].appendChild(h("li", null, icon(sel.f.name) + " " + sel.f.name));
        sel.b.disabled = true; sel.b.className = "bg-ftree-file bg-gone";
        BG.fb(fb, true, sel.f.name + " → " + folder + (sel.f.why ? ". " + sel.f.why : ""));
        sel = null;
        if (moved === files.length) { BG.add(fb, [h("p", null, "Τακτοποίησες όλα τα αρχεία! Σωστές με την πρώτη: " + right + " από " + tries + " προσπάθειες.")]); if (api && api.done) api.done(files.length, tries); }
      } else BG.fb(fb, false, "Το «" + sel.f.name + "» δεν ανήκει στον φάκελο «" + folder + "». Δες τη λέξη του ονόματος και την επέκταση.");
      score.textContent = "Τακτοποιημένα: " + moved + " από " + files.length;
    }
    score.textContent = "Τακτοποιημένα: 0 από " + files.length;
  }

  function path(p) {
    var qs = shuffle(data.paths || []), i = 0, score = 0, stage = h("div"), head = h("div", { "class": "bg-progress" });
    function tree(nodes, depth) {
      var ul = h("ul", { "class": "bg-ftree-tree" });
      (nodes || []).forEach(function (n) {
        var li = h("li", null, (n.children ? "📁 " : icon(n.name) + " ") + n.name);
        if (n.children) li.appendChild(tree(n.children, depth + 1));
        ul.appendChild(li);
      });
      return ul;
    }
    p.appendChild(h("p", { "class": "bg-src" }, "Κοίτα το δέντρο των φακέλων και βρες τη διαδρομή του αρχείου."));
    p.appendChild(tree(data.tree, 0)); p.appendChild(head); p.appendChild(stage);
    function round() {
      stage.innerHTML = "";
      if (i >= qs.length) { head.textContent = ""; stage.appendChild(h("p", { "class": "bg-score" }, score + " / " + qs.length)); stage.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () { i = 0; score = 0; qs = shuffle(qs); round(); } }, "Ξανά")); if (api && api.done) api.done(score, qs.length); return; }
      head.textContent = "Ερώτηση " + (i + 1) + " από " + qs.length + " · σωστές: " + score;
      var q = qs[i], opts = shuffle([q.answer].concat(q.wrong)), fb = h("div", { "class": "bg-fb" }), done = false;
      stage.appendChild(h("p", { "class": "bg-quiz-text" }, "Ποια είναι η διαδρομή του αρχείου " + q.file + ";"));
      opts.forEach(function (o) {
        stage.appendChild(h("button", { type: "button", "class": "bg-b2 bg-ftree-opt", onclick: function () {
          if (done) return; done = true; var ok = o === q.answer; if (ok) score++;
          BG.fb(fb, ok, ok ? "Σωστά: " + q.answer : "Η σωστή διαδρομή είναι: " + q.answer);
          stage.appendChild(h("button", { type: "button", "class": "bg-b", onclick: function () { i++; round(); } }, "Επόμενη ➜"));
        } }, o));
      });
      stage.appendChild(fb);
    }
    round();
  }

  var all = { tidy: ["Τακτοποίησε τα αρχεία", tidy], path: ["Βρες τη διαδρομή", path] };
  var want = opt.tab ? String(opt.tab).split(",") : ["tidy", "path"];
  if (want.length === 1 && all[want[0]]) { all[want[0]][1](root); return {}; }
  BG.tabs(root, want.filter(function (k) { return all[k]; }).map(function (k) { return { title: all[k][0], build: all[k][1] }; }));
  return {};
});
