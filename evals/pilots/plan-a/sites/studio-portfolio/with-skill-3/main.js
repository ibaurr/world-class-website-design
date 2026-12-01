(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const $ = (s, r = document) => r.querySelector(s);

  // Seats along the long table (decorative)
  const seats = $('.seats');
  if (seats) {
    const ns = 'http://www.w3.org/2000/svg';
    for (let i = 0; i < 14; i++) for (const y of [26, 124]) {
      const c = document.createElementNS(ns, 'circle');
      c.setAttribute('cx', 55 + i * 85); c.setAttribute('cy', y); c.setAttribute('r', 13);
      seats.appendChild(c);
    }
  }

  // Marginalia stroke lengths for the draw-in
  document.querySelectorAll('.marks *').forEach(p => {
    if (p.getTotalLength) p.style.setProperty('--len', Math.ceil(p.getTotalLength()) + 2);
  });

  // Reveal on scroll
  const rv = document.querySelectorAll('.rv');
  if ('IntersectionObserver' in window && !reduce.matches) {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    }), { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    rv.forEach(el => io.observe(el));
  } else rv.forEach(el => el.classList.add('in'));

  // Signature moment: the hollow opens until it fills the screen
  const hero = $('.hero'), bloom = $('.bloom'), arch = $('.arch');
  let g = null;
  const measure = () => {
    const h = hero.getBoundingClientRect(), a = arch.getBoundingClientRect();
    g = { t: a.top - h.top, l: a.left - h.left, r: h.right - a.right, w: a.width };
  };
  const draw = () => {
    if (!g) return;
    const p = reduce.matches ? 0 : Math.min(1, Math.max(0, scrollY / (innerHeight * 0.7)));
    const e = 1 - Math.pow(1 - p, 3), k = 1 - e;
    bloom.style.setProperty('--clip',
      `inset(${(g.t * k).toFixed(1)}px ${(g.r * k).toFixed(1)}px 0 ${(g.l * k).toFixed(1)}px round ${(g.w / 2 * k).toFixed(1)}px ${(g.w / 2 * k).toFixed(1)}px 0 0)`);
  };
  let tick = false;
  const on = () => { if (!tick) { tick = true; requestAnimationFrame(() => { tick = false; draw(); }); } };
  const remeasure = () => { measure(); draw(); };
  remeasure();
  addEventListener('scroll', on, { passive: true });
  addEventListener('resize', remeasure);
  reduce.addEventListener?.('change', draw);
  if (document.fonts?.ready) document.fonts.ready.then(remeasure);

  // Northlight timeline sketch
  const tl = $('#tl'), out = $('#tl-out'), frames = $('#frames');
  if (tl) {
    const months = ['January','February','March','April','May','June','July','August','September','October','November','December'];
    const cells = [];
    for (let i = 0; i < 24; i++) {
      if (i < 12) { const f = document.createElement('i'); frames.appendChild(f); cells.push(f); }
    }
    const ticks = $('.ticks');
    for (let i = 0; i < 24; i++) ticks.appendChild(document.createElement('i'));
    const upd = () => {
      const v = +tl.value;
      out.textContent = `${months[v % 12]} ${2023 + Math.floor(v / 12)}`;
      cells.forEach((c, i) => {
        const d = Math.abs(i - (v % 12));
        c.style.opacity = d === 0 ? 1 : Math.max(.12, .6 - d * .12);
        c.style.transform = d === 0 ? 'translateY(-6px)' : 'none';
      });
    };
    tl.addEventListener('input', upd); upd();
  }
})();
