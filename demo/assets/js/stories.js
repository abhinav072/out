/* Preview only: scroll-driven horizontal exhibition for Stories, and the Stories tab on the Portfolio page. */
(function () {
  "use strict";
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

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

/* Homepage Stories (preview): design switch, A spotlight rotation, B stacking depth */
(function () {
  "use strict";
  var root = document.documentElement, reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var pick = document.querySelector(".hs-pick");
  if (pick) {
    var v = "a"; try { v = (location.search.match(/[?&]s=([ab])/) || [])[1] || sessionStorage.getItem("hs") || "a"; } catch (e) {}
    function set(x) { v = x; root.classList.toggle("hs-b-on", x === "b"); Array.prototype.forEach.call(pick.querySelectorAll("button"), function (b) { b.classList.toggle("on", b.dataset.v === x); }); try { sessionStorage.setItem("hs", x); } catch (e) {} window.dispatchEvent(new Event("scroll")); }
    pick.addEventListener("click", function (e) { var b = e.target.closest("button"); if (b) set(b.dataset.v); });
    set(v);
  }
  // A — spotlight
  var spot = document.querySelector(".spot");
  if (spot) {
    var figs = spot.querySelectorAll(".spot-ph figure"), rows = spot.querySelectorAll(".spot-list a[data-i]"), at = 0, t;
    function show(n) {
      at = (n + rows.length) % rows.length;
      for (var k = 0; k < rows.length; k++) { figs[k].classList.toggle("on", k === at); rows[k].classList.toggle("on", k === at); }
      var bar = rows[at].querySelector(".bar b"); bar.style.animation = "none"; void bar.offsetWidth; bar.style.animation = "";
    }
    function next() { if (!spot.classList.contains("paused")) show(at + 1); }
    function start() { clearInterval(t); if (!reduce) t = setInterval(next, 6500); }
    Array.prototype.forEach.call(rows, function (r, k) {
      r.addEventListener("mouseenter", function () { if (window.matchMedia("(hover: hover)").matches) { show(k); spot.classList.add("paused"); } });
    });
    spot.addEventListener("mouseleave", function () { spot.classList.remove("paused"); start(); });
    // only rotate while the section is on screen
    if ("IntersectionObserver" in window) new IntersectionObserver(function (es) { if (es[0].isIntersecting) { show(at); start(); } else clearInterval(t); }).observe(spot);
    else start();
  }
  // B — each card shrinks a touch and fades back as the next one slides over it
  var cards = Array.prototype.slice.call(document.querySelectorAll(".stack .card"));
  if (cards.length) {
    cards.forEach(function (c) { var s = document.createElement("i"); s.className = "shade"; c.appendChild(s); });
    function depth() {
      if (!root.classList.contains("hs-b-on") || reduce) return;
      for (var k = 0; k < cards.length - 1; k++) {
        var me = cards[k].getBoundingClientRect(), nx = cards[k + 1].getBoundingClientRect();
        var p = Math.max(0, Math.min(1, 1 - (nx.top - me.top) / me.height));
        cards[k].style.transform = "scale(" + (1 - 0.06 * p).toFixed(4) + ")";
        cards[k].querySelector(".shade").style.opacity = (0.35 * p).toFixed(3);
      }
    }
    window.addEventListener("scroll", function () { requestAnimationFrame(depth); }, { passive: true });
    window.addEventListener("resize", depth); depth();
  }
})();
