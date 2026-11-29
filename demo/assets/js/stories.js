/* Preview only: scroll-driven horizontal exhibition for Stories, and the Stories tab on the Portfolio page. */
(function () {
  "use strict";
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Portfolio page: add a "Stories" tab after "Selected" */
  var filters = document.getElementById("filters");
  if (filters && !document.querySelector(".stories-page")) {
    var add = function () {
      var first = filters.querySelector("button");
      if (!first || filters.querySelector(".ftab")) return;
      var a = document.createElement("a"); a.className = "ftab"; a.href = "stories.html"; a.textContent = "Stories";
      first.insertAdjacentElement("afterend", a);
    };
    add(); setTimeout(add, 300);
  }

  /* Stories pages: vertical scrolling moves the row of photos sideways (larger screens) */
  var hxs = Array.prototype.slice.call(document.querySelectorAll(".hx"));
  if (!hxs.length) return;
  var wide = window.matchMedia("(min-width: 821px)");
  function layout() {
    hxs.forEach(function (s) {
      var track = s.querySelector(".hx-track");
      if (!wide.matches) { s.style.height = ""; return; }
      s._dist = Math.max(0, track.scrollWidth - window.innerWidth);
      s.style.height = (window.innerHeight + s._dist) + "px";
    });
    tick();
  }
  function tick() {
    if (!wide.matches) return;
    hxs.forEach(function (s) {
      var r = s.getBoundingClientRect(), d = s._dist || 1;
      var p = Math.max(0, Math.min(1, -r.top / d));
      var track = s.querySelector(".hx-track");
      track.style.transform = "translate3d(" + (-p * d).toFixed(1) + "px,0,0)";
      var bar = s.querySelector(".hx-bar i"); if (bar) bar.style.transform = "scaleX(" + p.toFixed(4) + ")";
      s.classList.toggle("moved", p > 0.02);
      if (reduce) return;
      // gentle depth: each photo drifts a little inside its frame as it travels
      Array.prototype.forEach.call(track.querySelectorAll(".hx-ph img"), function (img) {
        var b = img.parentNode.getBoundingClientRect(), c = (b.left + b.width / 2 - window.innerWidth / 2) / window.innerWidth;
        img.style.transform = "scale(1.08) translate3d(" + (c * -3.2).toFixed(2) + "%,0,0)";
      });
    });
  }
  var raf = 0;
  window.addEventListener("scroll", function () { if (!raf) raf = requestAnimationFrame(function () { raf = 0; tick(); }); }, { passive: true });
  window.addEventListener("resize", layout);
  window.addEventListener("load", layout);
  Array.prototype.forEach.call(document.querySelectorAll(".hx img"), function (img) { if (!img.complete) img.addEventListener("load", layout); });
  layout();
})();
