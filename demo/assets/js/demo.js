/* Design preview only (not on the live site): serif headlines, logo options, video hero,
   testimonials, soft blur-in loading, reveal on scroll and the new photo viewer. */
(function () {
  "use strict";
  var root = document.documentElement;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }

  /* ---------- preview controls: serif on/off, logo 1/2/3 ---------- */
  function apply() {
    root.classList.toggle("serif", (store("pv-serif") || "on") === "on");
    root.setAttribute("data-logo", store("pv-logo") || "1");
  }
  apply();
  var pv = document.createElement("div");
  pv.className = "pv";
  pv.innerHTML = '<button type="button" class="pv-t">Preview options</button>' +
    '<div class="pv-panel"><p>Headlines (10)</p><div class="pv-row" data-k="pv-serif"><button data-v="on">Serif</button><button data-v="off">Jost (current)</button></div>' +
    '<p>Logo (17)</p><div class="pv-row" data-k="pv-logo"><button data-v="1">1</button><button data-v="2">2</button><button data-v="3">3</button></div>' +
    '<a href="index.html">Homepage preview →</a><a href="story.html">Story page preview (1, 7) →</a>' +
    '<p class="pv-note">This is a preview only. Names, quotes and credits marked “sample” are placeholders.</p></div>';
  document.body.appendChild(pv);
  function mark() {
    Array.prototype.forEach.call(pv.querySelectorAll(".pv-row"), function (r) {
      var cur = store(r.dataset.k) || (r.dataset.k === "pv-serif" ? "on" : "1");
      Array.prototype.forEach.call(r.querySelectorAll("button"), function (b) { b.classList.toggle("on", b.dataset.v === cur); });
    });
  }
  mark();
  pv.querySelector(".pv-t").addEventListener("click", function () { pv.classList.toggle("open"); });
  pv.addEventListener("click", function (e) {
    var b = e.target.closest(".pv-row button"); if (!b) return;
    store(b.parentNode.dataset.k, b.dataset.v); apply(); mark();
  });

  /* ---------- 9. video hero: wide reel on computers, tall reel on phones ---------- */
  var vid = document.querySelector(".hero video");
  if (vid) {
    var tall = window.innerWidth < window.innerHeight;
    vid.src = vid.dataset[tall ? "tall" : "wide"];
    vid.addEventListener("playing", function () { vid.classList.add("on"); });
    if (reduce) { vid.removeAttribute("autoplay"); vid.classList.add("on"); }
    else { var pl = vid.play(); if (pl && pl.catch) pl.catch(function () { vid.classList.add("on"); }); }
  }

  /* ---------- 3. testimonials: one at a time ---------- */
  var tq = document.querySelector(".tq");
  if (tq) {
    var qs = tq.querySelectorAll("figure"), dots = document.querySelector(".tq-dots"), at = 0, timer;
    for (var i = 0; i < qs.length; i++) { var d = document.createElement("button"); d.type = "button"; d.setAttribute("aria-label", "Quote " + (i + 1)); dots.appendChild(d); }
    var db = dots.querySelectorAll("button");
    function show(n) { at = (n + qs.length) % qs.length; for (var k = 0; k < qs.length; k++) { qs[k].classList.toggle("on", k === at); db[k].classList.toggle("on", k === at); } }
    function auto() { clearInterval(timer); if (!reduce) timer = setInterval(function () { show(at + 1); }, 6500); }
    dots.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; show(Array.prototype.indexOf.call(db, b)); auto(); });
    show(0); auto();
  }

  /* ---------- 6. soft blur-in: a tiny blurred preview shows first, the photo fades in sharp ---------- */
  function tiny(src) { return src.replace(/(\/image\/upload\/(?:[^/]+\/)*?)(v\d+\/)/, "$1w_48,q_20,e_blur:300,f_auto/$2"); }
  Array.prototype.forEach.call(document.querySelectorAll("img"), function (img) {
    var src = img.getAttribute("src") || "";
    if (src.indexOf("res.cloudinary.com") < 0 || img.closest(".hero, .bar, .mnav, #intro, .vw, .wa-fab")) return;
    var box = img.parentNode;
    if (!box || box === document.body) return;
    box.classList.add("bl");
    box.style.backgroundImage = 'url("' + tiny(src) + '")';
    img.classList.add("bl-img");
    function done() { img.classList.add("bl-done"); setTimeout(function () { box.style.backgroundImage = ""; }, 1400); }
    if (img.complete && img.naturalWidth) { requestAnimationFrame(function () { requestAnimationFrame(done); }); }
    else { img.addEventListener("load", done); img.addEventListener("error", done); }
  });

  /* ---------- 8. reveal on scroll ---------- */
  var rv = document.querySelectorAll(".shead, .st-head, .st-row, .st-text, .st-next, .st-card, .gv3 > a, .ww, .tq-wrap, .hfilms > a, .hedit, .hcta, .about > *, .fa-frame");
  if ("IntersectionObserver" in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("rv-in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    Array.prototype.forEach.call(rv, function (el, n) { el.classList.add("rv"); el.style.transitionDelay = ((n % 3) * 0.08) + "s"; io.observe(el); });
  }

  /* ---------- 7. photo viewer: grows from the photo you tap, swipe or arrows to move ---------- */
  var pics = Array.prototype.slice.call(document.querySelectorAll(".story figure .ph img"));
  if (!pics.length) return;
  var vw, big, cur = 0, cap1, cap2;
  function hi(src) { return src.replace(/\/image\/upload\/(?:[^/]+\/)*?(v\d+\/)/, "/image/upload/f_auto,q_auto,w_2400/$1"); }
  function fit(img) {
    var W = window.innerWidth, H = window.innerHeight, padX = W < 640 ? 0 : 96, padT = 64, padB = W < 640 ? 96 : 72;
    var r = (img.naturalWidth || 3) / (img.naturalHeight || 2), w = W - padX * 2, h = H - padT - padB;
    if (w / h > r) w = h * r; else h = w / r;
    return { left: (W - w) / 2, top: padT + (H - padT - padB - h) / 2, width: w, height: h };
  }
  function rectOf(el) { var r = el.getBoundingClientRect(); return { left: r.left, top: r.top, width: r.width, height: r.height }; }
  function place(el, r) { el.style.left = r.left + "px"; el.style.top = r.top + "px"; el.style.width = r.width + "px"; el.style.height = r.height + "px"; }
  function anim(el, from, to, ms, done) {
    if (reduce) { place(el, to); if (done) done(); return; }
    var a = el.animate([{ left: from.left + "px", top: from.top + "px", width: from.width + "px", height: from.height + "px" },
      { left: to.left + "px", top: to.top + "px", width: to.width + "px", height: to.height + "px" }], { duration: ms, easing: "cubic-bezier(.22,1,.36,1)" });
    place(el, to); a.onfinish = function () { if (done) done(); };
  }
  function caption(i) {
    var f = pics[i].closest("figure");
    cap1.textContent = (f.dataset.title || "") + " — The Corset Edit";
    cap2.textContent = f.dataset.credit || "";
  }
  function open(i) {
    cur = i;
    vw = document.createElement("div"); vw.className = "vw";
    vw.innerHTML = '<div class="vw-bg"></div><div class="vw-ui"><button class="vw-x" type="button">Close</button>' +
      '<div class="vw-nav"><button class="p" type="button" aria-label="Previous"><svg viewBox="0 0 16 16"><path d="M10 3 5 8l5 5"/></svg></button>' +
      '<button class="n" type="button" aria-label="Next"><svg viewBox="0 0 16 16"><path d="m6 3 5 5-5 5"/></svg></button></div>' +
      '<div class="vw-cap"><span></span><span></span></div></div>';
    document.body.appendChild(vw);
    cap1 = vw.querySelector(".vw-cap span"); cap2 = vw.querySelectorAll(".vw-cap span")[1];
    var src = pics[i];
    big = document.createElement("img"); big.className = "vw-img"; big.alt = src.alt; big.src = src.currentSrc || src.src;
    vw.appendChild(big);
    var from = rectOf(src); place(big, from);
    src.style.visibility = "hidden";
    requestAnimationFrame(function () { vw.classList.add("open"); anim(big, from, fit(src), 650); });
    var sharp = new Image(); sharp.onload = function () { if (big) big.src = sharp.src; }; sharp.src = hi(src.src);
    caption(i);
    vw.querySelector(".vw-x").onclick = close;
    vw.querySelector(".vw-bg").onclick = close;
    vw.querySelector(".p").onclick = function () { go(-1); };
    vw.querySelector(".n").onclick = function () { go(1); };
    var sx, sy;
    vw.addEventListener("touchstart", function (e) { sx = e.touches[0].clientX; sy = e.touches[0].clientY; }, { passive: true });
    vw.addEventListener("touchend", function (e) {
      var dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy;
      if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy)) go(dx < 0 ? 1 : -1);
      else if (dy > 90) close();
    });
    document.addEventListener("keydown", key);
  }
  function key(e) { if (e.key === "Escape") close(); if (e.key === "ArrowRight") go(1); if (e.key === "ArrowLeft") go(-1); }
  function go(d) {
    var n = (cur + d + pics.length) % pics.length, old = big, src = pics[n];
    pics[cur].style.visibility = ""; src.style.visibility = "hidden"; cur = n;
    big = document.createElement("img"); big.className = "vw-img"; big.alt = src.alt; big.src = src.currentSrc || src.src;
    big.style.opacity = "0"; place(big, fit(src)); vw.insertBefore(big, vw.querySelector(".vw-ui"));
    var sharp = new Image(), mine = big; sharp.onload = function () { mine.src = sharp.src; }; sharp.src = hi(src.src);
    big.animate([{ opacity: 0, transform: "translateX(" + (d * 30) + "px)" }, { opacity: 1, transform: "none" }], { duration: 500, easing: "cubic-bezier(.22,1,.36,1)" });
    big.style.opacity = "1";
    old.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 300 }).onfinish = function () { old.remove(); };
    caption(n);
  }
  function close() {
    if (!vw) return;
    document.removeEventListener("keydown", key);
    var src = pics[cur], r = src.getBoundingClientRect(), v = vw, b = big;
    vw.classList.remove("open"); vw = null; big = null;
    var visible = r.bottom > 0 && r.top < window.innerHeight;
    if (visible) anim(b, rectOf(b), rectOf(src), 500, function () { src.style.visibility = ""; v.remove(); });
    else { b.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 300 }).onfinish = function () { src.style.visibility = ""; v.remove(); }; }
  }
  pics.forEach(function (img, i) { img.closest(".ph").addEventListener("click", function () { open(i); }); });
})();
