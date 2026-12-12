/* bg-scorm-pick.js · επιλογή ερωτήσεων σε κάθε άνοιγμα πακέτου SCORM (φορτώνεται μετά το data/scorm-cfg.js,
   πριν από το bg-start.js). Δεδομένα: BG.data("scorm-cfg", {n, maxPerParent, keepOrder, groups: [{n?, items: [...]}]}).
   Ομάδες με n: παίρνει n από την καθεμία (π.χ. 3/4/3). Ομάδες χωρίς n: εκ περιτροπής (ώρες ή ενότητες), ώστε να
   καλύπτονται όλες. Το πολύ maxPerParent υποερωτήματα της ίδιας ερώτησης. Αποτέλεσμα: BG.data("scorm-items", {items}). */
(function () {
  "use strict";
  if (!window.BG) return;
  var c = BG.get("scorm-cfg");
  if (!c || !c.groups) return;
  var rng = BG.rng(c.seed), n = c.n || 10, maxPer = c.maxPerParent || 2, out = [], per = {}, used = {};
  function parent(id) { return String(id).replace(/[a-z]$/, ""); }
  function fits(it) { return !used[it.id] && (per[parent(it.id)] || 0) < maxPer; }
  function take(it) { out.push(it); used[it.id] = 1; per[parent(it.id)] = (per[parent(it.id)] || 0) + 1; }
  function first(pool, strict) {
    for (var i = 0; i < pool.length; i++) if (strict ? fits(pool[i]) : !used[pool[i].id]) return pool[i];
    return null;
  }
  var pools = [], quota = false, i, k, it;
  for (i = 0; i < c.groups.length; i++) {
    if (!c.groups[i].items || !c.groups[i].items.length) continue;
    pools.push({ n: c.groups[i].n || 0, items: BG.shuffle(c.groups[i].items, rng) });
    if (c.groups[i].n) quota = true;
  }
  if (quota) {
    for (i = 0; i < pools.length; i++)
      for (k = 0; k < pools[i].n && (it = first(pools[i].items, true)); k++) take(it);
  } else {
    pools = BG.shuffle(pools, rng);
    for (var strict = 1; strict >= 0 && out.length < n; strict--) {
      var moved = true;
      while (out.length < n && moved) {
        moved = false;
        for (i = 0; i < pools.length && out.length < n; i++) {
          it = first(pools[i].items, !!strict);
          if (it) { take(it); moved = true; }
        }
      }
    }
  }
  if (!c.keepOrder) out = BG.shuffle(out, rng);
  BG.data("scorm-items", { items: out.slice(0, n) });
})();
