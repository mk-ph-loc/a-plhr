/* bg-scorm12.js · προσαρμογέας SCORM 1.2 για τις σελίδες του build/scorm.py. ES5, χωρίς δίκτυο/αποθήκευση.
   Βρίσκει το API του LMS (parent/opener) · LMSInitialize · lesson_status=incomplete (αν δεν υπάρχει ήδη αποτέλεσμα)
   · στο ΠΡΩΤΟ γεγονός BG "done": score.raw/min/max (0–100), lesson_status passed/failed, session_time, LMSCommit, LMSFinish.
   Αν η σελίδα κλείσει πριν το τέλος (pagehide/beforeunload· όχι unload, που οι νέοι browsers μπλοκάρουν): session_time, LMSCommit, LMSFinish (μία φορά). Χωρίς LMS (file://, βιβλίο): απλή εξάσκηση.
   Όχι suspend_data, όχι interactions. Ρύθμιση: BG.get("scorm-cfg").mastery (προεπιλογή 50). */
(function (w) {
  "use strict";
  var BG = w.BG;
  if (!BG || BG.scorm) return;
  var api = null, live = false, finished = false, recorded = false, t0 = new Date().getTime();

  function findIn(win) {
    var n = 0;
    try {
      while (win && n < 500) {
        if (win.API) return win.API;
        if (!win.parent || win.parent === win) break;
        win = win.parent; n++;
      }
    } catch (e) {}
    return null;
  }
  function getAPI() {
    var a = findIn(w);
    if (!a) try { if (w.opener) a = findIn(w.opener); } catch (e) {}
    if (!a) try { if (w.top && w.top.opener) a = findIn(w.top.opener); } catch (e) {}
    return a;
  }
  function call(fn, a, b) {
    if (!api) return "";
    try { return String(b === undefined ? api[fn](a) : api[fn](a, b)); } catch (e) { return ""; }
  }
  function set(k, v) { return call("LMSSetValue", k, String(v)); }
  function pad(n, l) { n = String(n); while (n.length < l) n = "0" + n; return n; }
  function span() {                                   /* CMITimespan HHHH:MM:SS */
    var s = Math.max(0, Math.round((new Date().getTime() - t0) / 1000));
    return pad(Math.floor(s / 3600), 2) + ":" + pad(Math.floor(s % 3600 / 60), 2) + ":" + pad(s % 60, 2);
  }
  function mastery() {
    var m = Number(call("LMSGetValue", "cmi.student_data.mastery_score"));
    if (!isFinite(m) || m <= 0 || m > 100) m = Number((BG.get("scorm-cfg") || {}).mastery);
    return isFinite(m) && m > 0 ? m : 50;
  }
  function status(text) {
    var els = document.querySelectorAll(".bg-scorm-status"), i;
    for (i = 0; i < els.length; i++) els[i].textContent = text;
  }

  function start() {
    api = getAPI();
    if (api) live = call("LMSInitialize", "") === "true";
    if (!live) { api = null; status("Εξάσκηση: ο βαθμός δεν καταγράφεται (η σελίδα δεν άνοιξε από τη Γραμμή Μάθησης)."); return; }
    var st = call("LMSGetValue", "cmi.core.lesson_status");
    if (!/^(passed|failed|completed)$/.test(st)) set("cmi.core.lesson_status", "incomplete");
    call("LMSCommit", "");
    status("Η Γραμμή Μάθησης είναι συνδεδεμένη: ο βαθμός καταγράφεται στο τέλος (μία προσπάθεια ανά άνοιγμα).");
  }
  function finish() {
    if (!live || finished) return;
    finished = true;
    set("cmi.core.session_time", span());
    call("LMSCommit", "");
    call("LMSFinish", "");
  }

  BG.on("done", function (p) {
    if (recorded || !p || !p.max) return;               /* μόνο η πρώτη ολοκλήρωση μετρά */
    recorded = true;
    var raw = Math.round(100 * p.score / p.max), ok = raw >= mastery();
    if (live && !finished) {
      set("cmi.core.score.min", 0);
      set("cmi.core.score.max", 100);
      set("cmi.core.score.raw", raw);
      set("cmi.core.lesson_status", ok ? "passed" : "failed");
      finish();
      status("Ο βαθμός σου καταγράφηκε: " + raw + "/100 (" + (ok ? "επιτυχία" : "δοκίμασε ξανά αργότερα") + "). Μπορείς να κλείσεις τη σελίδα.");
    } else {
      status("Βαθμός: " + raw + "/100 (εξάσκηση, δεν καταγράφηκε).");
    }
  });

  BG.scorm = { finish: finish, live: function () { return live; } };
  if (w.addEventListener) {
    w.addEventListener("pagehide", finish);
    w.addEventListener("beforeunload", finish);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})(window);
