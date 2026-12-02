(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Hollow: the ring window shows the specimen for the project being pointed at.
  var links = document.querySelectorAll('.index a');
  var specs = document.querySelectorAll('.hollow .spec');
  function show(name) {
    specs.forEach(function (s) { s.classList.toggle('is-on', s.dataset.name === name); });
    links.forEach(function (a) { a.classList.toggle('is-active', a.dataset.spec === name); });
  }
  links.forEach(function (a) {
    a.addEventListener('mouseenter', function () { show(a.dataset.spec); });
    a.addEventListener('focus', function () { show(a.dataset.spec); });
  });
  show('marrow');

  // Reveal on scroll (content stays visible if IntersectionObserver is missing).
  var items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('in'); });
  }

  // Copy email.
  var btn = document.getElementById('copy');
  var status = document.getElementById('copy-status');
  var addr = document.getElementById('email').textContent.trim();
  btn.addEventListener('click', function () {
    var done = function (msg) {
      status.textContent = msg;
      btn.textContent = msg === 'Address copied' ? 'Copied' : 'Copy failed';
      setTimeout(function () { btn.textContent = btn.dataset.label; status.textContent = ''; }, 2500);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(addr).then(function () { done('Address copied'); }, function () { done('Copy failed. Select the address instead.'); });
    } else { done('Copy failed. Select the address instead.'); }
  });

  document.getElementById('yr').textContent = new Date().getFullYear();
})();
