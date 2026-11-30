(function () {
  'use strict';
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var root = document.documentElement;

  /* ---- hero headline: split into masked words (real text kept for assistive tech) ---- */
  document.querySelectorAll('[data-split]').forEach(function (el) {
    var text = el.textContent.trim();
    var emText = (el.querySelector('em') || {}).textContent || '';
    var words = text.split(/\s+/);
    var emWords = emText.trim().split(/\s+/).filter(Boolean);
    var firstEm = emWords.length ? words.length - emWords.length : -1;

    var real = document.createElement('span');
    real.className = 'sr-only';
    real.textContent = text;

    var visual = document.createElement('span');
    visual.setAttribute('aria-hidden', 'true');
    words.forEach(function (w, i) {
      var outer = document.createElement('span');
      outer.className = 'word';
      var inner = document.createElement('span');
      inner.className = 'word-inner' + (firstEm >= 0 && i >= firstEm ? ' em-word' : '');
      inner.style.setProperty('--i', i);
      inner.textContent = w;
      outer.appendChild(inner);
      visual.appendChild(outer);
      if (i < words.length - 1) visual.appendChild(document.createTextNode(' '));
    });
    el.replaceChildren(real, visual);
    // start on the next frame so the transition runs
    requestAnimationFrame(function () { requestAnimationFrame(function () { el.classList.add('is-visible'); }); });
  });

  /* ---- reveals ---- */
  var targets = document.querySelectorAll('.reveal, .reveal-plate');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        e.target.classList.add('in');
        (e.target.__plates || []).forEach(function (p) { p.classList.add('in'); });
        io.unobserve(e.target);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
    // a clipped plate can never intersect, so watch its parent article and reveal the plate with it
    targets.forEach(function (t) {
      if (t.classList.contains('reveal-plate')) {
        var host = t.parentElement;
        host.__plates = (host.__plates || []).concat(t);
        io.observe(host);
      } else { io.observe(t); }
    });
  } else {
    targets.forEach(function (t) { t.classList.add('in'); });
  }

  /* ---- scroll: ring drift in the hero, growth ring in the header ---- */
  var hero = document.querySelector('.hero');
  var header = document.querySelector('.site-header');
  var brand = document.querySelector('.brand-ring .grow');
  var ticking = false;
  function onScroll() {
    ticking = false;
    var y = window.scrollY || 0;
    var h = hero ? hero.offsetHeight : 1;
    if (hero && !reduce) hero.style.setProperty('--p', Math.min(1, Math.max(0, y / h)).toFixed(3));
    var max = document.documentElement.scrollHeight - window.innerHeight;
    if (brand) brand.style.setProperty('--progress', max > 0 ? Math.min(1, y / max).toFixed(3) : 0);
    if (header) header.classList.toggle('is-scrolled', y > 8);
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
  }, { passive: true });
  onScroll();

  /* ---- timeline sketch (Northlight Archive) ---- */
  var scrub = document.querySelector('.scrub');
  var input = document.getElementById('scrub-input');
  var marker = document.getElementById('marker');
  var frames = Array.prototype.slice.call(document.querySelectorAll('[data-f]'));
  if (scrub && input && marker && frames.length) {
    scrub.hidden = false;
    var X0 = 70, X1 = 930;
    var centres = frames.map(function (f) { return +f.getAttribute('x') + +f.getAttribute('width') / 2; });
    var update = function () {
      var t = +input.value / 100;
      var x = X0 + t * (X1 - X0);
      marker.setAttribute('transform', 'translate(' + x.toFixed(1) + ' 0)');
      var best = 0, d = Infinity;
      centres.forEach(function (c, i) { var dd = Math.abs(c - x); if (dd < d) { d = dd; best = i; } });
      frames.forEach(function (f, i) { f.classList.toggle('is-lit', i === best); });
      input.setAttribute('aria-valuetext', 'Frame ' + (best + 1) + ' of ' + frames.length);
    };
    input.addEventListener('input', update);
    update();
  }

  /* ---- copy address, with honest success and failure states ---- */
  var copy = document.getElementById('copy');
  var status = document.getElementById('copy-status');
  var link = document.querySelector('.mail-link');
  if (copy && status && link) {
    copy.hidden = false;
    var addr = link.textContent.trim();
    var timer;
    var say = function (msg, state) {
      status.textContent = msg;
      status.dataset.state = state;
      clearTimeout(timer);
      timer = setTimeout(function () { status.textContent = ''; }, 5000);
    };
    copy.addEventListener('click', function () {
      if (!navigator.clipboard || !navigator.clipboard.writeText) {
        say('Copying is not available here. The address is selectable above.', 'error');
        return;
      }
      navigator.clipboard.writeText(addr).then(
        function () { say('Copied ' + addr, 'ok'); },
        function () { say('Could not copy. The address is selectable above.', 'error'); }
      );
    });
  }
})();
