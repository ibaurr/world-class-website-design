// Hollow Oak Studio. Progressive enhancement only: the page works without this file.
(function () {
  'use strict';

  // 1. Links from "What we do" point at projects inside closed <details>; open the target.
  function openFromHash() {
    var id = decodeURIComponent(location.hash.slice(1));
    if (!id) return;
    var el = document.getElementById(id);
    if (el && el.tagName === 'DETAILS' && !el.open) el.open = true;
    if (el && el.tagName === 'DETAILS') el.scrollIntoView({ block: 'start' });
  }
  window.addEventListener('hashchange', openFromHash);
  openFromHash();

  // 2. Northlight sketch: build ticks and frames, let the range input move the marker.
  var ticks = document.getElementById('ticks');
  var frames = document.getElementById('frames');
  var marker = document.getElementById('marker');
  var input = document.getElementById('scrub');
  if (!ticks || !frames || !marker || !input) return;
  var NS = 'http://www.w3.org/2000/svg';
  var X0 = 24, X1 = 376, N = 26, frameEls = [];
  for (var i = 0; i <= N; i++) {
    var x = X0 + (X1 - X0) * i / N;
    var major = i % 5 === 0;
    var t = document.createElementNS(NS, 'line');
    t.setAttribute('x1', x); t.setAttribute('x2', x);
    t.setAttribute('y1', 190); t.setAttribute('y2', 190 + (major ? 14 : 7));
    ticks.appendChild(t);
    if (i % 2 === 1 || i % 7 === 0) {
      var h = 18 + ((i * 37) % 5) * 9;
      var r = document.createElementNS(NS, 'rect');
      r.setAttribute('x', x - 7); r.setAttribute('y', 178 - h);
      r.setAttribute('width', 14); r.setAttribute('height', h);
      frames.appendChild(r);
      frameEls.push({ el: r, x: x });
    }
  }
  function update() {
    var x = X0 + (X1 - X0) * input.value / 100;
    marker.setAttribute('transform', 'translate(' + x + ' 0)');
    frameEls.forEach(function (f) { f.el.classList.toggle('on', Math.abs(f.x - x) < 16); });
  }
  input.addEventListener('input', update);
  update();
})();
