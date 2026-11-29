/* Homepage: filmstrip arrows, genre index. */
(function () {
  "use strict";
  var strip = document.getElementById("strip");
  if (window.renderGenreIndex) renderGenreIndex(document.getElementById("gindex"));
  if (!strip) return;
  var figs = Array.prototype.slice.call(strip.children);

  // phones open on an upright photo, so it fills the screen
  if (window.innerWidth <= 640 && figs.length > 2) {
    var r0 = parseFloat(figs[0].querySelector(".img").style.aspectRatio) || 1;
    var r1 = parseFloat(figs[1].querySelector(".img").style.aspectRatio) || 1;
    if (r0 > 1 && r1 < 1) strip.insertBefore(figs[1], figs[0]);
    figs = Array.prototype.slice.call(strip.children);
    strip.scrollLeft = 0;
    requestAnimationFrame(function () { strip.scrollLeft = 0; });
  }

  // where the strip sits when photo k is "the current one": centred on phones, left-aligned on larger screens
  function target(f) {
    var centred = getComputedStyle(f).scrollSnapAlign.indexOf("center") > -1;
    var x = f.offsetLeft - strip.offsetLeft;
    if (centred) return x - (strip.clientWidth - f.offsetWidth) / 2;
    return x - (parseFloat(getComputedStyle(strip).paddingLeft) || 0);
  }
  // step from the photo nearest to where the strip is now (works with centred or left-aligned snapping)
  function go(d) {
    var x = strip.scrollLeft, max = strip.scrollWidth - strip.clientWidth, t = figs.map(target), k, i;
    if (d > 0 && x >= max - 2) return;                       // already at the end
    if (d < 0 && x >= max - 2) {                             // at the end: go back to the photo just left of here
      k = 0; for (i = t.length - 1; i >= 0; i--) if (t[i] < x - 8) { k = i; break; }
    } else {
      var cur = 0, best = Infinity;
      t.forEach(function (v, n) { var dd = Math.abs(v - x); if (dd < best) { best = dd; cur = n; } });
      k = Math.max(0, Math.min(t.length - 1, cur + d));
    }
    strip.scrollTo({ left: Math.max(0, Math.min(max, t[k])), behavior: "smooth" });
  }
  document.getElementById("prev").addEventListener("click", function () { go(-1); });
  document.getElementById("next").addEventListener("click", function () { go(1); });
})();
