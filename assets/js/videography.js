/* Videography: play films in place; short-form previews loop silently, open full screen with sound. */
(function () {
  "use strict";
  document.querySelectorAll(".player").forEach(function (p) {
    p.querySelector(".play-btn").addEventListener("click", function () {
      var v = document.createElement("video");
      v.src = p.dataset.src; v.controls = true; v.playsInline = true; v.autoplay = true;
      v.poster = p.querySelector("img").src;
      p.innerHTML = ""; p.appendChild(v);
      v.play().catch(function () {});
    });
  });

  // only one video with sound plays at a time: starting a film or short pauses any other film or short
  // (the silent looping previews on the short-form cards are left alone)
  function solo(v) {
    if (!v || v.muted || v.paused) return;
    Array.prototype.forEach.call(document.querySelectorAll("video"), function (o) { if (o !== v && !o.muted && !o.paused) o.pause(); });
  }
  document.addEventListener("play", function (e) { solo(e.target); }, true);
  document.addEventListener("volumechange", function (e) { solo(e.target); }, true);

  var frames = document.querySelectorAll(".short .vframe[data-src]");
  if (!frames.length) return;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // landscape videos are shown whole, with black bars above and below, instead of being cropped to fill the tall card
  function wide(f, w, h) { if (w && h && w > h * 1.05) f.classList.add("wide"); }
  frames.forEach(function (f) {
    var img = f.querySelector("img"); if (!img) return;
    if (img.complete) wide(f, img.naturalWidth, img.naturalHeight);
    else img.addEventListener("load", function () { wide(f, img.naturalWidth, img.naturalHeight); });
  });

  // silent looping preview while a card is on screen (small, low-resolution file)
  if (!reduce && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        var f = en.target, v = f.querySelector("video");
        if (en.isIntersecting) {
          if (!v) {
            v = document.createElement("video");
            v.muted = true; v.loop = true; v.playsInline = true; v.setAttribute("muted", ""); v.preload = "metadata";
            v.src = f.dataset.preview;
            f.insertBefore(v, f.firstChild);
            v.addEventListener("playing", function () { f.classList.add("live"); });
            v.addEventListener("loadedmetadata", function () { wide(f, v.videoWidth, v.videoHeight); });
          }
          v.play().catch(function () {});
        } else if (v) { v.pause(); }
      });
    }, { threshold: 0.35 });
    frames.forEach(function (f) { io.observe(f); });
  }

  // full screen with sound, one video per screen: swipe up / down to move between them (buttons, arrow keys and wheel on computers).
  // One shared <video> moves from slide to slide, so sound keeps working after the first tap (phones only allow sound on a video the visitor started).
  var box = document.getElementById("vlb"), feed = document.getElementById("vfeed"), num = document.getElementById("vlbn"), hint = document.getElementById("vhint");
  var bp = document.getElementById("vprev"), bn = document.getElementById("vnext");
  var list = Array.prototype.slice.call(frames), at = -1, pushed = false, aim = -1, raf = 0;
  var player = document.createElement("video");
  player.playsInline = true; player.setAttribute("playsinline", ""); player.preload = "auto"; player.loop = true;
  var PLAYI = '<svg viewBox="0 0 10 10" fill="currentColor" aria-hidden="true"><path d="M1 0v10l9-5z"/></svg>';
  function cap(f) { var c = f.parentNode.querySelector("figcaption"); return c ? c.innerHTML : ""; }
  function build() {
    feed.innerHTML = list.map(function (f) {
      var img = f.querySelector("img");
      return '<div class="vsl"><div class="vbox"><img src="' + img.src + '" alt=""><span class="vstate">' + PLAYI + '</span>' +
        '<button class="vsnd" type="button">Tap for sound</button><div class="vcap">' + cap(f) + '</div>' +
        '<div class="vtl"><div class="vtrack" role="slider" aria-label="Seek" tabindex="0"><i></i><b></b></div><span class="vtime">0:00 / 0:00</span></div></div></div>';
    }).join("");
  }
  function vb(n) { var s = feed.children[n]; return s && s.querySelector(".vbox"); }
  function start(n) {
    if (n === at) return;
    var old = vb(at); if (old) old.classList.remove("on", "paused", "muted");
    at = n; var b = vb(n); if (!b) return;
    player.pause(); player.src = list[n].dataset.src; b.insertBefore(player, b.firstChild.nextSibling);
    player.muted = false; player.currentTime = 0;
    player.play().then(function () { b.classList.add("on"); }).catch(function () {
      player.muted = true; b.classList.add("muted");             // the browser refused sound: play silently, tap for sound
      player.play().then(function () { b.classList.add("on"); }).catch(function () { b.classList.add("paused"); });
    });
    num.textContent = String(n + 1).padStart(2, "0") + " / " + String(list.length).padStart(2, "0");
    bp.disabled = n === 0; bn.disabled = n === list.length - 1;
    if (n > 0) hint.classList.add("gone");
  }
  player.addEventListener("playing", function () { var b = vb(at); if (b) { b.classList.add("on"); b.classList.remove("paused"); } });
  // timeline: shows where the video is, and lets the visitor tap or drag to any moment
  function mmss(t) { t = Math.max(0, Math.floor(t || 0)); return Math.floor(t / 60) + ":" + String(t % 60).padStart(2, "0"); }
  function paint(b, t) {
    var d = player.duration || 0, f = d ? Math.max(0, Math.min(1, t / d)) : 0;
    b.querySelector(".vtrack i").style.transform = "scaleX(" + f.toFixed(4) + ")";
    b.querySelector(".vtrack b").style.left = (f * 100).toFixed(2) + "%";
    b.querySelector(".vtime").textContent = mmss(t) + " / " + mmss(d);
  }
  var dragging = false;
  ["timeupdate", "loadedmetadata", "seeked"].forEach(function (ev) { player.addEventListener(ev, function () { var b = vb(at); if (b && !dragging) paint(b, player.currentTime); }); });
  function seekTo(track, x) {
    var r = track.getBoundingClientRect(), f = Math.max(0, Math.min(1, (x - r.left) / r.width)), t = f * (player.duration || 0);
    if (player.duration) { player.currentTime = t; paint(track.closest(".vbox"), t); }
  }
  feed.addEventListener("pointerdown", function (e) {
    var tr = e.target.closest(".vtrack"); if (!tr || tr.closest(".vbox") !== vb(at)) return;
    e.preventDefault(); dragging = true; tr.classList.add("drag");
    try { tr.setPointerCapture(e.pointerId); } catch (er) {}
    seekTo(tr, e.clientX);
    function mv(ev) { seekTo(tr, ev.clientX); }
    function up() { dragging = false; tr.classList.remove("drag"); tr.removeEventListener("pointermove", mv); tr.removeEventListener("pointerup", up); tr.removeEventListener("pointercancel", up); }
    tr.addEventListener("pointermove", mv); tr.addEventListener("pointerup", up); tr.addEventListener("pointercancel", up);
  });
  function nudge(s) { if (player.duration) player.currentTime = Math.max(0, Math.min(player.duration - 0.1, player.currentTime + s)); }
  function current() { return Math.round(feed.scrollTop / (feed.clientHeight || 1)); }
  function go(n, smooth) {
    n = Math.max(0, Math.min(list.length - 1, n));
    aim = smooth && !reduce ? n : -1;
    feed.scrollTo({ top: n * feed.clientHeight, behavior: aim >= 0 ? "smooth" : "auto" });
    start(n);
  }
  feed.addEventListener("scroll", function () {
    if (!raf) raf = requestAnimationFrame(function () { raf = 0; if (box.hidden) return; var c = current(); if (aim >= 0 && c !== aim) return; aim = -1; start(c); });
  }, { passive: true });
  ["touchstart", "wheel"].forEach(function (ev) { feed.addEventListener(ev, function () { aim = -1; }, { passive: true }); });
  feed.addEventListener("click", function (e) {
    var b = e.target.closest(".vbox"); if (!b || b !== vb(at)) return;
    if (e.target.closest(".vtl")) return;
    if (e.target.closest(".vsnd")) { player.muted = false; b.classList.remove("muted"); return; }
    if (player.paused) { player.play().catch(function () {}); b.classList.remove("paused"); } else { player.pause(); b.classList.add("paused"); }
  });
  function open(n) {
    Array.prototype.forEach.call(document.querySelectorAll(".player video"), function (v) { v.pause(); });
    build(); box.hidden = false; document.documentElement.style.overflow = "hidden"; document.body.style.overflow = "hidden";
    hint.classList.toggle("gone", list.length < 2);
    at = -1; go(n, false);
    if (!pushed) { try { history.pushState({ vlb: 1 }, ""); pushed = true; } catch (e) {} }
    feed.focus({ preventScroll: true });
  }
  function shut() {
    player.pause(); player.removeAttribute("src"); player.load(); if (player.parentNode) player.parentNode.removeChild(player);
    box.hidden = true; feed.innerHTML = ""; at = -1; document.documentElement.style.overflow = ""; document.body.style.overflow = "";
  }
  function close() { if (pushed) history.back(); else shut(); }
  addEventListener("popstate", function () { if (pushed) { pushed = false; shut(); } });
  addEventListener("resize", function () { if (!box.hidden && at >= 0) feed.scrollTop = at * feed.clientHeight; });
  list.forEach(function (f, i) {
    f.setAttribute("role", "button"); f.setAttribute("tabindex", "0");
    f.addEventListener("click", function () { open(i); });
    f.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(i); } });
  });
  bp.addEventListener("click", function () { go((aim >= 0 ? aim : at) - 1, true); });
  bn.addEventListener("click", function () { go((aim >= 0 ? aim : at) + 1, true); });
  box.querySelector(".vlb-x").addEventListener("click", close);
  document.addEventListener("keydown", function (e) {
    if (box.hidden) return;
    if (e.key === "Escape") close();
    else if (e.key === "ArrowDown") { e.preventDefault(); bn.click(); }
    else if (e.key === "ArrowUp") { e.preventDefault(); bp.click(); }
    else if (e.key === "ArrowRight") { e.preventDefault(); nudge(5); }    // jump 5 seconds
    else if (e.key === "ArrowLeft") { e.preventDefault(); nudge(-5); }
    else if (e.key === " ") { e.preventDefault(); var b = vb(at); if (b) b.click(); }
  });
})();
