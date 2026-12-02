(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');

  // Reveal on scroll (content is visible by default without JS)
  const targets = document.querySelectorAll('.sec-head, .read > *, .cols li, .band-in, .finale .wrap > *:not(.giant)');
  if ('IntersectionObserver' in window && !reduce.matches) {
    targets.forEach(el => el.classList.add('reveal'));
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    }), { rootMargin: '0px' });
    targets.forEach(el => io.observe(el));
  }

  // Slow rotation of the growth rings with scroll (transform only)
  const rings = document.querySelector('.rings');
  if (rings && !reduce.matches) {
    let ticking = false;
    addEventListener('scroll', () => {
      if (ticking) return; ticking = true;
      requestAnimationFrame(() => { rings.style.rotate = (scrollY * 0.03) + 'deg'; ticking = false; });
    }, { passive: true });
  }

  // Service links open the matching project before jumping to it
  document.querySelectorAll('[data-open]').forEach(a => a.addEventListener('click', () => {
    const d = document.getElementById(a.dataset.open); if (d) d.open = true;
  }));
  // Direct hash links to a project open it too
  const openHash = () => { const d = document.querySelector('details.proj' + location.hash.replace(/[^#\w-]/g, '')); if (d) d.open = true; };
  if (location.hash.length > 1) try { openHash(); } catch (_) {}

  // Copy email
  const btn = document.getElementById('copy-mail'), status = document.getElementById('copy-status');
  if (btn) btn.addEventListener('click', async () => {
    const addr = 'hello@hollowoak.example';
    try { await navigator.clipboard.writeText(addr); status.textContent = 'Copied ' + addr; }
    catch (_) { status.textContent = 'Could not copy. Select the address above instead.'; }
    setTimeout(() => status.textContent = '', 4000);
  });
})();
