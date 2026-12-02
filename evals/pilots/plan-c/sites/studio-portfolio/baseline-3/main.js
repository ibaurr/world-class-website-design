(function () {
  'use strict';
  var root = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var NS = 'http://www.w3.org/2000/svg';

  /* ---- Tree rings with a hollow, seeded so it is stable between loads ---- */
  function rng(seed) { return function () { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }; }
  var host = document.getElementById('rings');
  if (host) {
    var rand = rng(42), N = 22, cx = 500, cy = 520;
    var svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('viewBox', '0 0 1000 1000');
    var g = document.createElementNS(NS, 'g');
    if (!reduce) g.setAttribute('class', 'draw');
    for (var i = 0; i < N; i++) {
      var r = 90 + i * 20, pts = 72, d = '', ph = rand() * 6.28, amp = 2 + rand() * 5;
      for (var k = 0; k <= pts; k++) {
        var a = (k / pts) * Math.PI * 2;
        var rr = r + Math.sin(a * 3 + ph) * amp + Math.sin(a * 7 + ph * 2) * amp * 0.4;
        // rings sag slightly toward the hollow side (lower right)
        var x = cx + Math.cos(a) * rr * 1.02, y = cy + Math.sin(a) * rr;
        d += (k ? 'L' : 'M') + x.toFixed(1) + ' ' + y.toFixed(1);
      }
      var p = document.createElementNS(NS, 'path');
      p.setAttribute('d', d + 'Z'); p.setAttribute('class', 'r');
      p.style.setProperty('--i', i);
      g.appendChild(p);
    }
    svg.appendChild(g);
    // the hollow: a dark opening off-centre
    var h = document.createElementNS(NS, 'path');
    h.setAttribute('class', 'hollow');
    h.setAttribute('d', 'M500 400C440 410 420 500 430 590C440 680 480 720 520 715C570 708 585 640 580 560C575 470 555 392 500 400Z');
    svg.appendChild(h);
    host.appendChild(svg);
    requestAnimationFrame(function () {
      g.querySelectorAll('path.r').forEach(function (p) { p.style.setProperty('--len', Math.ceil(p.getTotalLength())); });
    });
    if (!reduce) {
      var ticking = false;
      window.addEventListener('scroll', function () {
        if (ticking) return; ticking = true;
        requestAnimationFrame(function () {
          var y = Math.min(window.scrollY, window.innerHeight);
          svg.style.transform = 'rotate(' + (y / 22).toFixed(2) + 'deg)';
          ticking = false;
        });
      }, { passive: true });
    }
  }

  /* ---- Reveal on scroll (content stays visible without JS / if observer missing) ---- */
  var items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !reduce) {
    root.classList.add('js');
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { threshold: 0.12 });
    items.forEach(function (el) { io.observe(el); });
  }

  /* ---- Northlight timeline scrubber ---- */
  var ticks = document.getElementById('nl-ticks');
  var tiles = document.getElementById('nl-tiles');
  var win = document.getElementById('nl-win');
  var range = document.getElementById('nl-range');
  var out = document.getElementById('nl-out');
  if (ticks && tiles && win && range) {
    var rand2 = rng(9), COUNT = 28, x0 = 40, span = 560, winW = 160;
    var colors = ['#3b5568', '#56778c', '#7b97a8', '#a9bcc8', '#2c4152'];
    var rects = [];
    for (var i = 0; i < COUNT; i++) {
      var x = x0 + (i / (COUNT - 1)) * span;
      var t = document.createElementNS(NS, 'path');
      t.setAttribute('d', 'M' + x.toFixed(1) + ' 400v' + (i % 4 === 0 ? 22 : 12));
      ticks.appendChild(t);
      var w = 14 + Math.floor(rand2() * 10), hgt = 30 + Math.floor(rand2() * 150);
      var r = document.createElementNS(NS, 'rect');
      r.setAttribute('x', (x - w / 2).toFixed(1)); r.setAttribute('width', w);
      r.setAttribute('y', 390 - hgt); r.setAttribute('height', hgt);
      r.setAttribute('fill', colors[Math.floor(rand2() * colors.length)]);
      tiles.appendChild(r); rects.push({ el: r, x: x });
    }
    function update() {
      var v = +range.value, left = x0 + (v / 100) * (span - winW);
      win.setAttribute('x', left.toFixed(1));
      rects.forEach(function (o) {
        var inside = o.x >= left - 4 && o.x <= left + winW + 4;
        o.el.setAttribute('opacity', inside ? 1 : 0.35);
      });
      out.textContent = v === 0 ? 'Window at the start' : v === 100 ? 'Window at the end' : 'Window ' + v + '% along';
    }
    range.addEventListener('input', update); update();
  }
})();
