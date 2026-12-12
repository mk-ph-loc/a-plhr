/* bg-start.js · φορτώνεται ΤΕΛΕΥΤΑΙΟ (μετά από πυρήνα, μηχανές, δεδομένα).
   Μετατρέπει τα <section data-bg-title> κάθε .bg-tabsrc σε καρτέλες και ξεκινά τις μηχανές.
   Ξεκινά ανεξάρτητα από το αν έχει ήδη συμβεί το DOMContentLoaded. */
(function () {
  "use strict";
  function tabify(src) {
    var secs = [], i, c = src.children;
    for (i = 0; i < c.length; i++) if (c[i].tagName === "SECTION") secs.push(c[i]);
    var holder = document.createElement("div");
    src.parentNode.insertBefore(holder, src);
    src.parentNode.removeChild(src);
    BG.tabs(holder, secs.map(function (s) {
      return { title: s.getAttribute("data-bg-title"), build: function (pane) {
        while (s.firstChild) pane.appendChild(s.firstChild);
        var imgs = pane.querySelectorAll("[data-bg-src]");
        for (var k = 0; k < imgs.length; k++) if (!imgs[k].getAttribute("src")) imgs[k].src = BG.asset(imgs[k].getAttribute("data-bg-src"));
      } };
    }));
  }
  function start() {
    if (!window.BG) return;
    var src = document.querySelectorAll(".bg-tabsrc"), i;
    for (i = 0; i < src.length; i++) tabify(src[i]);
    BG.mount(document);
    var big = document.querySelectorAll(".bg-bigbtn");
    for (i = 0; i < big.length; i++) big[i].addEventListener("click", function () { BG.big(); });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
