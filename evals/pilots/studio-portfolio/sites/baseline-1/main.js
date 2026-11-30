(function () {
  'use strict';
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var NS = 'http://www.w3.org/2000/svg';

  /* ---------- Hero: tree rings with a hollow centre ---------- */
  var svg = document.getElementById('rings');
  if (svg) {
    var rings = 26, r = 46, seed = 11;
    function rnd() { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }
    var phases = [rnd() * 6.28, rnd() * 6.28, rnd() * 6.28];
    var hole = document.createElementNS(NS, 'circle');
    hole.setAttribute('r', 40); hole.setAttribute('class', 'hollow');
    var paths = [];
    for (var i = 0; i < rings; i++) {
      r += 6 + rnd() * 9; // uneven growth, like real years
      var pts = [], n = 96;
      for (var k = 0; k <= n; k++) {
        var a = (k / n) * Math.PI * 2;
        var w = 1 + 0.035 * Math.sin(a * 2 + phases[0]) + 0.02 * Math.sin(a * 3 + phases[1] + i * .15) + 0.012 * Math.sin(a * 5 + phases[2]);
        pts.push([Math.cos(a) * r * w, Math.sin(a) * r * w * 0.97]);
      }
      var d = 'M' + pts.map(function (p) { return p[0].toFixed(1) + ' ' + p[1].toFixed(1); }).join('L');
      var p = document.createElementNS(NS, 'path');
      p.setAttribute('d', d + 'Z');
      p.setAttribute('pathLength', '1');
      if (i === 8 || i === 17) p.setAttribute('class', 'accent');
      p.style.strokeDasharray = '1';
      p.style.strokeDashoffset = reduce ? '0' : '1';
      p.style.transition = reduce ? 'none' : 'stroke-dashoffset 2.4s cubic-bezier(.3,.6,.2,1) ' + (i * 0.07) + 's';
      svg.appendChild(p); paths.push(p);
    }
    svg.appendChild(hole);
    var crack = document.createElementNS(NS, 'path');
    crack.setAttribute('d', 'M0 0 L60 -14 L110 -6 L170 -30 L230 -22 L290 -40');
    crack.setAttribute('class', 'crack'); crack.setAttribute('fill', 'none');
    crack.style.opacity = '.0';
    svg.insertBefore(crack, hole.nextSibling);
    // crack as a narrow wedge cut from the centre, drawn in paper colour
    crack.setAttribute('d', 'M0 0 L300 -34');
    crack.style.strokeWidth = '2.2'; crack.style.opacity = '1';
    requestAnimationFrame(function () { requestAnimationFrame(function () { paths.forEach(function (p) { p.style.strokeDashoffset = '0'; }); }); });
  }

  /* ---------- Pointer parallax on the rings ---------- */
  var heroRings = document.querySelector('.hero-rings svg');
  if (heroRings && !reduce) {
    var px = 0, py = 0;
    window.addEventListener('pointermove', function (e) {
      px = (e.clientX / window.innerWidth - .5) * 24;
      py = (e.clientY / window.innerHeight - .5) * 24;
      heroRings.style.transform = 'translate(' + px + 'px,calc(-50% + ' + py + 'px))';
    }, { passive: true });
  }

  /* ---------- Scroll progress ring in the header ---------- */
  var prog = document.getElementById('progressRing');
  function onScroll() {
    var max = document.documentElement.scrollHeight - window.innerHeight;
    var v = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
    if (prog) prog.style.strokeDashoffset = String(100 - v * 100);
    if (svg && !reduce) {
      var rot = Math.min(window.scrollY, 900) * 0.03;
      svg.style.rotate = rot + 'deg';
    }
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ---------- Reveal on scroll ---------- */
  var items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('in'); });
  }

  /* ---------- The Long Table: accessible tabs ---------- */
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.tabs [role=tab]'));
  function selectTab(t, focus) {
    tabs.forEach(function (x) {
      var on = x === t;
      x.setAttribute('aria-selected', on ? 'true' : 'false');
      x.tabIndex = on ? 0 : -1;
      document.getElementById(x.getAttribute('aria-controls')).hidden = !on;
    });
    if (focus) t.focus();
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { selectTab(t); });
    t.addEventListener('keydown', function (e) {
      var j = null;
      if (e.key === 'ArrowRight') j = (i + 1) % tabs.length;
      else if (e.key === 'ArrowLeft') j = (i - 1 + tabs.length) % tabs.length;
      else if (e.key === 'Home') j = 0;
      else if (e.key === 'End') j = tabs.length - 1;
      if (j !== null) { e.preventDefault(); selectTab(tabs[j], true); }
    });
  });

  /* ---------- Northlight: timeline scrubber ---------- */
  var framesEl = document.getElementById('frames');
  var ticksEl = document.getElementById('ticks');
  var scrub = document.getElementById('timeScrub');
  var count = document.getElementById('northCount');
  if (framesEl && scrub) {
    var N = 12;
    var tones = [
      ['#3b4a43', '#8aa396'], ['#5a4a3a', '#c7a57a'], ['#2e3a4a', '#7b97b3'], ['#4a3b3b', '#b88b82'],
      ['#41463a', '#a6ae8a'], ['#3a3a4f', '#9a98c0'], ['#50443a', '#d2b48c'], ['#2f4247', '#79a5ad'],
      ['#4b3f33', '#b59a76'], ['#37433d', '#92b09f'], ['#463a46', '#b998b9'], ['#3d3f4a', '#8e93ad']
    ];
    var f = [], t = [];
    for (var i = 0; i < N; i++) {
      var el = document.createElement('div');
      el.className = 'frame';
      el.dataset.n = String(i + 1).padStart(2, '0');
      el.style.setProperty('--c1', tones[i][0]);
      el.style.setProperty('--c2', tones[i][1]);
      el.style.setProperty('--a', i % 2 ? '180deg' : '0deg');
      el.style.setProperty('--h', (35 + (i * 17) % 40) + '%');
      framesEl.appendChild(el); f.push(el);
      var tk = document.createElement('i'); ticksEl.appendChild(tk); t.push(tk);
    }
    function update() {
      var v = +scrub.value;
      var vp = framesEl.parentElement.clientWidth;
      var fw = f[0].offsetWidth + 12;
      var offset = v * fw - (vp - f[0].offsetWidth) / 2 + f[0].offsetWidth / 2 - f[0].offsetWidth / 2;
      offset = Math.max(0, Math.min(offset, N * fw - 12 - vp));
      framesEl.style.transform = 'translateX(' + (-offset) + 'px)';
      f.forEach(function (x, i) { x.classList.toggle('on', i === v); });
      t.forEach(function (x, i) { x.classList.toggle('on', i === v); });
      var txt = 'Frame ' + (v + 1) + ' of ' + N;
      count.textContent = txt;
      scrub.setAttribute('aria-valuetext', txt);
    }
    scrub.addEventListener('input', update);
    window.addEventListener('resize', update);
    update();
  }
})();
