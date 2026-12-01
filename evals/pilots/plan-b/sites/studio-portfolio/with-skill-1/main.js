(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const root = document.documentElement;
  // Reveal on scroll (content is visible by default without JS or with reduced motion)
  if (!reduce.matches && 'IntersectionObserver' in window) {
    const els = document.querySelectorAll('.project, .cols li, .statement p, .section-head');
    const io = new IntersectionObserver((es) => es.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    }), { rootMargin: '0px 0px -8% 0px' });
    els.forEach(el => { el.classList.add('reveal'); io.observe(el); });
  }
  // Rings slowly turn and swell as the hero scrolls away
  if (!reduce.matches) {
    let ticking = false;
    const update = () => {
      const p = Math.min(1, Math.max(0, scrollY / innerHeight));
      root.style.setProperty('--s', p.toFixed(3));
      ticking = false;
    };
    addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    update();
  }
})();
