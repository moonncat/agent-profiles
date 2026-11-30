/* agent-profiles site: presentation animations (vanilla, no deps) */
(function () {
  "use strict";

  /* ---------- hero particle network ---------- */
  function particles() {
    var canvas = document.getElementById("particles");
    if (!canvas || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    var ctx = canvas.getContext("2d"), dots = [], W, H;
    function size() {
      W = canvas.width = canvas.offsetWidth;
      H = canvas.height = canvas.offsetHeight;
      var n = Math.min(70, Math.floor(W * H / 22000));
      dots = Array.from({ length: n }, function () {
        return { x: Math.random() * W, y: Math.random() * H,
                 vx: (Math.random() - .5) * .35, vy: (Math.random() - .5) * .35 };
      });
    }
    function frame() {
      ctx.clearRect(0, 0, W, H);
      for (var i = 0; i < dots.length; i++) {
        var d = dots[i];
        d.x += d.vx; d.y += d.vy;
        if (d.x < 0 || d.x > W) d.vx *= -1;
        if (d.y < 0 || d.y > H) d.vy *= -1;
        ctx.beginPath(); ctx.arc(d.x, d.y, 1.8, 0, Math.PI * 2);
        ctx.fillStyle = "rgba(0,229,255,.55)"; ctx.fill();
        for (var j = i + 1; j < dots.length; j++) {
          var e = dots[j], dx = d.x - e.x, dy = d.y - e.y, dist = dx * dx + dy * dy;
          if (dist < 15000) {
            ctx.beginPath(); ctx.moveTo(d.x, d.y); ctx.lineTo(e.x, e.y);
            ctx.strokeStyle = "rgba(124,77,255," + (.22 * (1 - dist / 15000)) + ")";
            ctx.stroke();
          }
        }
      }
      requestAnimationFrame(frame);
    }
    size(); frame();
    window.addEventListener("resize", size);
  }

  /* ---------- typewriter ---------- */
  function typewriter() {
    var el = document.getElementById("typewriter");
    if (!el) return;
    var lines = [
      "47 flows → 8 services → one decision engine",
      "Verdicts need file:line evidence — or they are not verdicts",
      "From 1 project to N: the factory is built once",
      "Gates are read-only to executors (Goodhart-proof)",
      "Baseline contracts + golden samples = migration safety"
    ];
    var li = 0, ci = 0, deleting = false;
    function tick() {
      var text = lines[li];
      el.textContent = text.slice(0, ci);
      if (!deleting && ci < text.length) { ci++; setTimeout(tick, 34); }
      else if (!deleting) { deleting = true; setTimeout(tick, 2200); }
      else if (ci > 0) { ci--; setTimeout(tick, 14); }
      else { deleting = false; li = (li + 1) % lines.length; setTimeout(tick, 350); }
    }
    tick();
  }

  /* ---------- scroll reveal + count-up ---------- */
  function reveal() {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add("is-visible");
        var num = en.target.querySelector && en.target.querySelector(".stat-num");
        if (num && !num.dataset.done) countUp(num);
        io.unobserve(en.target);
      });
    }, { threshold: .18 });
    document.querySelectorAll(".reveal").forEach(function (el, i) {
      el.style.transitionDelay = (i % 4) * 90 + "ms";
      io.observe(el);
    });
  }
  function countUp(el) {
    el.dataset.done = "1";
    var target = parseFloat(el.dataset.count || "0");
    var prefix = el.dataset.prefix || "", suffix = el.dataset.suffix || "";
    var t0 = null, dur = 1300;
    function step(ts) {
      if (!t0) t0 = ts;
      var p = Math.min((ts - t0) / dur, 1), eased = 1 - Math.pow(1 - p, 3);
      el.textContent = prefix + Math.round(target * eased) + suffix;
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  /* ---------- scroll progress bar ---------- */
  function progress() {
    var bar = document.createElement("div");
    bar.style.cssText = "position:fixed;top:0;left:0;height:3px;z-index:99;" +
      "background:linear-gradient(90deg,#00e5ff,#7c4dff,#ff4d94);width:0;transition:width .12s linear";
    document.body.appendChild(bar);
    window.addEventListener("scroll", function () {
      var h = document.documentElement;
      var p = h.scrollTop / (h.scrollHeight - h.clientHeight);
      bar.style.width = (p * 100) + "%";
    }, { passive: true });
  }

  document.addEventListener("DOMContentLoaded", function () {
    particles(); typewriter(); reveal(); progress();
  });
})();
