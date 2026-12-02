(function () {
  'use strict';
  var live = document.getElementById('live');

  function fallbackCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.top = '0';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    ta.setSelectionRange(0, text.length);
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    return ok ? Promise.resolve() : Promise.reject(new Error('copy failed'));
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).catch(function () { return fallbackCopy(text); });
    }
    return fallbackCopy(text);
  }

  function setState(btn, state, label, message) {
    btn.textContent = label;
    btn.dataset.state = state;
    if (live) live.textContent = message;
    clearTimeout(btn._t);
    btn._t = setTimeout(function () {
      btn.textContent = 'Copy';
      delete btn.dataset.state;
      if (live) live.textContent = '';
    }, 2000);
  }

  document.querySelectorAll('[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var code = btn.closest('[data-copy-block]').querySelector('pre code');
      copyText(code.textContent.replace(/\n$/, '')).then(
        function () { setState(btn, 'done', 'Copied', 'Copied to clipboard'); },
        function () { setState(btn, 'error', 'Press Ctrl+C', 'Copy failed. Select the text and copy it manually.'); }
      );
    });
  });

  // Highlight current section in the on-page contents.
  var links = document.querySelectorAll('.toc a');
  if ('IntersectionObserver' in window && links.length) {
    var map = {};
    links.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          links.forEach(function (a) { a.removeAttribute('aria-current'); });
          map[e.target.id].setAttribute('aria-current', 'true');
        }
      });
    }, { rootMargin: '-15% 0px -70% 0px' });
    Object.keys(map).forEach(function (id) {
      var el = document.getElementById(id);
      if (el) io.observe(el);
    });
  }
})();
