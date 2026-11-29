/* Preview only: scroll-driven horizontal exhibition for Stories, and the Stories tab on the Portfolio page. */
(function () {
  "use strict";
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Stories pages: vertical scrolling moves the row of photos sideways (larger screens) */
  var hxs = Array.prototype.slice.call(document.querySelectorAll(".hx"));
  if (!hxs.length) return;
  var wide = window.matchMedia("(min-width: 821px)");
  // on: larger screens always; on phones only where the page asks for it (Stories page and each story)
  function on(s) { return wide.matches || s.classList.contains("hx-always"); }
  // steady screen height: phone address bars change window.innerHeight while scrolling, which caused the jitter
  var probe = document.createElement("div");
  probe.style.cssText = "position:fixed;left:0;top:0;width:0;height:100vh;height:100svh;visibility:hidden;pointer-events:none";
  document.body.appendChild(probe);
  function screenH() { return probe.offsetHeight || window.innerHeight; }
  function layout() {
    hxs.forEach(function (s) {
      var track = s.querySelector(".hx-track");
      if (!on(s)) { s.style.height = ""; s.style.removeProperty("--hxh"); return; }
      s._dist = Math.max(0, track.scrollWidth - window.innerWidth);
      var hh = (screenH() + s._dist) + "px";
      s.style.height = hh; s.style.setProperty("--hxh", hh);
    });
    tick();
  }
  function tick() {
    hxs.forEach(function (s) {
      if (!on(s)) return;
      var r = s.getBoundingClientRect(), d = s._dist || 1;
      var p = Math.max(0, Math.min(1, -r.top / d));
      var track = s.querySelector(".hx-track");
      var tx = "translate3d(" + (-p * d).toFixed(1) + "px,0,0)";
      track.style.transform = tx; track.style.setProperty("--tx", tx);
      var bar = s.querySelector(".hx-bar i"); if (bar) bar.style.transform = "scaleX(" + p.toFixed(4) + ")";
      s.classList.toggle("moved", p > 0.02);
      if (reduce || !wide.matches) return;
      // gentle depth: each photo drifts a little inside its frame as it travels
      Array.prototype.forEach.call(track.querySelectorAll(".hx-ph img"), function (img) {
        var b = img.parentNode.getBoundingClientRect(), c = (b.left + b.width / 2 - window.innerWidth / 2) / window.innerWidth;
        img.style.transform = "scale(1.08) translate3d(" + (c * -3.2).toFixed(2) + "%,0,0)";
      });
    });
  }
  var raf = 0;
  window.addEventListener("scroll", function () { if (!raf) raf = requestAnimationFrame(function () { raf = 0; tick(); }); }, { passive: true });
  var lastW = window.innerWidth;
  window.addEventListener("resize", function () { if (window.innerWidth !== lastW) { lastW = window.innerWidth; layout(); } });
  window.addEventListener("load", layout);
  Array.prototype.forEach.call(document.querySelectorAll(".hx img"), function (img) { if (!img.complete) img.addEventListener("load", layout); });
  layout();
})();

/* Story pages: narration lines fade in as they come into view (sideways on computers, down the page on phones) */
(function () {
  var says = document.querySelectorAll(".st-say");
  if (!says.length) return;
  if (!("IntersectionObserver" in window)) { Array.prototype.forEach.call(says, function (s) { s.classList.add("in"); }); return; }
  var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }); }, { threshold: 0.4 });
  Array.prototype.forEach.call(says, function (s) { io.observe(s); });
})();

/* Homepage Stories on phones: each card shrinks a touch and fades back as the next one slides over it */
(function () {
  "use strict";
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var cards = Array.prototype.slice.call(document.querySelectorAll(".stack .card"));
  if (!cards.length || reduce) return;
  cards.forEach(function (c) { var s = document.createElement("i"); s.className = "shade"; c.appendChild(s); });
  function depth() {
    if (window.innerWidth > 820) return;
    for (var k = 0; k < cards.length - 1; k++) {
      var me = cards[k].getBoundingClientRect(), nx = cards[k + 1].getBoundingClientRect();
      var p = Math.max(0, Math.min(1, 1 - (nx.top - me.top) / me.height));
      cards[k].style.setProperty("--s", (1 - 0.05 * p).toFixed(4));
      cards[k].querySelector(".shade").style.opacity = (0.3 * p).toFixed(3);
    }
  }
  window.addEventListener("scroll", function () { requestAnimationFrame(depth); }, { passive: true });
  window.addEventListener("resize", depth); depth();
})();
