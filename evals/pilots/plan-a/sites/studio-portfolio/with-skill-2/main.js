(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');

  // Rings: the hollow slowly opens as you scroll past the hero.
  const rings = document.querySelector('.rings');
  const hero = document.querySelector('.hero');
  let ticking = false;
  const update = () => {
    ticking = false;
    if (reduce.matches) { rings.style.removeProperty('--s'); rings.style.removeProperty('--r'); return; }
    const p = Math.min(1, Math.max(0, scrollY / hero.offsetHeight));
    rings.style.setProperty('--s', (1 + p * 0.5).toFixed(3));
    rings.style.setProperty('--r', (p * 14).toFixed(2) + 'deg');
    rings.style.opacity = (0.55 * (1 - p * 0.7)).toFixed(3);
    // Long Table headline drifts sideways like a table running off the page
    const t = document.querySelector('.table-type');
    if (t) {
      const r = t.getBoundingClientRect();
      const k = (r.top / innerHeight - 0.5);
      t.style.setProperty('--tx', (k * 40).toFixed(1) + 'px');
    }
  };
  addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
  reduce.addEventListener?.('change', update);
  update();

  // Reveal on scroll (content is visible by default if this fails)
  const targets = document.querySelectorAll('.plate__copy, .studio__big, .facts div, .services li, .contact > *');
  if ('IntersectionObserver' in window) {
    targets.forEach(el => el.classList.add('rv'));
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    }), { rootMargin: '0px 0px -8% 0px' });
    targets.forEach(el => io.observe(el));
  }

  // Northlight timeline
  const tl = document.querySelector('[data-timeline]');
  if (tl) {
    const input = tl.querySelector('input');
    const frames = [...tl.querySelectorAll('.tl-frames span')];
    const out = tl.querySelector('output');
    const ticks = tl.querySelector('.tl-ticks');
    const heights = [18, 34, 10, 40, 24, 8, 36, 20, 42, 14, 30, 22];
    frames.forEach((f, i) => f.style.setProperty('--h', heights[i] + '%'));
    ticks.innerHTML = '<i></i>'.repeat(frames.length * 2 - 1);
    const set = () => {
      const v = +input.value;
      frames.forEach((f, i) => f.classList.toggle('on', Math.abs(i - v) <= 1 ? i === v : false));
      out.textContent = v + 1;
      input.setAttribute('aria-valuetext', `Position ${v + 1} of ${frames.length}`);
    };
    input.addEventListener('input', set);
    set();
  }
})();
