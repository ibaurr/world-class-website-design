(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');

  /* --- Knothole: scroll progress through the runway drives the hole radius --- */
  const hollow = document.querySelector('.hollow');
  const stage = hollow.querySelector('.hollow-stage');
  const ring = hollow.querySelector('.hollow-ring');
  const probe = hollow.querySelector('.probe');
  let ticking = false;

  function update() {
    ticking = false;
    if (reduce.matches) { hollow.style.removeProperty('--r'); ring.style.opacity = ''; return; }
    const runway = hollow.offsetHeight - stage.offsetHeight;
    if (runway <= 0) return;
    const top = hollow.getBoundingClientRect().top - parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--head') || 56);
    const p = Math.min(1, Math.max(0, -top / runway));
    const q = Math.min(1, Math.max(0, (p - 0.06) / 0.8));
    const e = q < .5 ? 2 * q * q : 1 - Math.pow(-2 * q + 2, 2) / 2;
    const w = stage.offsetWidth, h = stage.offsetHeight;
    const cs = getComputedStyle(hollow);
    const cx = parseFloat(cs.getPropertyValue('--cx')) / 100 * w;
    const cy = parseFloat(cs.getPropertyValue('--cy')) / 100 * h;
    const rmax = Math.hypot(Math.max(cx, w - cx), Math.max(cy, h - cy)) + 4;
    const r0 = probe.offsetWidth;
    hollow.style.setProperty('--r', (r0 + (rmax - r0) * e).toFixed(1) + 'px');
    ring.style.opacity = q > .97 ? 0 : 1;
  }
  const req = () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } };
  addEventListener('scroll', req, { passive: true });
  addEventListener('resize', req);
  reduce.addEventListener('change', req);
  update();

  /* --- Reveals --- */
  const items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((es) => es.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    }), { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
    items.forEach(i => io.observe(i));
  } else items.forEach(i => i.classList.add('in'));

  /* --- Northlight timeline sketch --- */
  const tl = document.querySelector('[data-timeline]');
  if (tl) {
    tl.hidden = false;
    const heights = [.55, .8, .5, .95, .65, .75, .45, .85, .6];
    const frames = tl.querySelector('.frames');
    heights.forEach(h => { const f = document.createElement('span'); f.className = 'frame'; f.style.setProperty('--h', (h * 100) + '%'); frames.appendChild(f); });
    const ticks = tl.querySelector('.ticks');
    for (let i = 0; i < 41; i++) ticks.appendChild(document.createElement('i'));
    const input = tl.querySelector('input'), out = tl.querySelector('output');
    const set = () => {
      const v = +input.value, txt = `Frame ${v} of ${heights.length}`;
      frames.querySelectorAll('.frame').forEach((f, i) => f.classList.toggle('on', i === v - 1));
      out.textContent = txt; input.setAttribute('aria-valuetext', txt);
    };
    input.addEventListener('input', set); set();
  }

  /* --- Copy address --- */
  const btn = document.querySelector('.copy'), status = document.querySelector('.copy-status');
  btn.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(btn.dataset.copy); status.textContent = 'Copied.'; }
    catch { status.textContent = 'Copy failed. Select the address above.'; }
    setTimeout(() => status.textContent = '', 3000);
  });
})();
