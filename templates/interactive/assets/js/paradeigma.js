/* Παράδειγμα διαδραστικού (μετατροπή λεπτών σε δευτερόλεπτα).
   Vanilla JS (ES5), χωρίς CDN/fetch, δεδομένα μέσα στο JS.
   Ξεκινά είτε φορτωθεί πριν είτε μετά το DOMContentLoaded (το φορτώνει δυναμικά ο bg-loader). */
(function () {
  function init() {
    var app = document.getElementById("paradeigma-app");
    if (!app || app.getAttribute("data-ready")) return;
    app.setAttribute("data-ready", "1");
    app.innerHTML = '<div class="bg-ctrl">Λεπτά: <button type="button" class="bg-btn" data-d="-1">−</button>' +
      '<span class="bg-big" id="bg-min">1</span><button type="button" class="bg-btn" data-d="1">+</button></div>' +
      '<p class="bg-total" id="bg-out"></p>';
    var n = 1;
    function draw() {
      document.getElementById("bg-min").textContent = n;
      document.getElementById("bg-out").innerHTML = n + " · 60 = <b>" + (n * 60) + "</b> δευτερόλεπτα";
    }
    app.addEventListener("click", function (e) {
      var d = e.target.getAttribute("data-d");
      if (d) { n = Math.max(0, Math.min(60, n + (+d))); draw(); }
    });
    draw();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
