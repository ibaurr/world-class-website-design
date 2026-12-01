(function () {
  var status = document.getElementById('copy-status');
  var timers = new WeakMap();

  function fallbackCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text; ta.setAttribute('readonly', '');
    ta.style.cssText = 'position:fixed;top:0;left:0;opacity:0';
    document.body.appendChild(ta); ta.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) {}
    document.body.removeChild(ta);
    return ok ? Promise.resolve() : Promise.reject(new Error('copy failed'));
  }
  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).catch(function () { return fallbackCopy(text); });
    }
    return fallbackCopy(text);
  }
  function flash(btn, state, label, msg) {
    var span = btn.querySelector('.copy-text');
    btn.dataset.state = state; span.textContent = label;
    status.textContent = ''; // re-announce repeated copies
    setTimeout(function () { status.textContent = msg; }, 30);
    clearTimeout(timers.get(btn));
    timers.set(btn, setTimeout(function () { delete btn.dataset.state; span.textContent = 'Copy'; }, 2000));
  }
  document.querySelectorAll('.copy').forEach(function (btn) {
    btn.addEventListener('click', function () {
      copy(btn.getAttribute('data-copy')).then(
        function () { flash(btn, 'done', 'Copied', 'Copied to clipboard'); },
        function () { flash(btn, 'fail', 'Failed', 'Copy failed. Select the text and copy it manually.'); }
      );
    });
  });

  // Mark the current section in the nav
  var links = Array.prototype.slice.call(document.querySelectorAll('.top nav a'));
  if ('IntersectionObserver' in window) {
    var map = {};
    links.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
    var secs = ['install', 'quick-start', 'rules', 'safety', 'commands', 'flags']
      .map(function (id) { return document.getElementById(id); }).filter(Boolean);
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        links.forEach(function (a) { a.removeAttribute('aria-current'); });
        map[e.target.id].setAttribute('aria-current', 'true');
      });
    }, { rootMargin: '-20% 0px -65% 0px' });
    secs.forEach(function (s) { io.observe(s); });
  }
})();
