(function () {
  'use strict';
  var status = document.getElementById('copy-status');
  var ICON = '<svg viewBox="0 0 16 16" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="5" y="5" width="8" height="8" rx="1.5"/><path d="M3 10.5V4a1 1 0 0 1 1-1h6.5"/></svg>';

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
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).catch(function () { return fallbackCopy(text); });
    }
    return fallbackCopy(text);
  }

  document.querySelectorAll('.codeblock').forEach(function (block) {
    var code = block.querySelector('code');
    var pre = block.querySelector('pre');
    if (!code) return;
    var label = block.getAttribute('data-label') || 'code';
    pre.setAttribute('tabindex', '0');
    pre.setAttribute('role', 'region');
    pre.setAttribute('aria-label', label);
    var btn = document.createElement('button');
    btn.type = 'button'; btn.className = 'copy';
    btn.setAttribute('aria-label', 'Copy ' + label);
    var idle = ICON + '<span>Copy</span>';
    btn.innerHTML = idle;
    var timer;
    function show(state, text, announce) {
      btn.setAttribute('data-state', state);
      btn.innerHTML = (state === 'idle' ? ICON : '') + '<span>' + text + '</span>';
      if (announce && status) { status.textContent = ''; setTimeout(function () { status.textContent = announce; }, 30); }
    }
    btn.addEventListener('click', function () {
      clearTimeout(timer);
      copyText(code.textContent.replace(/\n$/, '')).then(function () {
        show('copied', 'Copied', label + ' copied to clipboard');
      }, function () {
        show('failed', 'Press Ctrl+C', 'Copy failed. Select the text and press Ctrl+C or Command+C.');
        var r = document.createRange(); r.selectNodeContents(code);
        var s = window.getSelection(); s.removeAllRanges(); s.addRange(r);
      });
      timer = setTimeout(function () { show('idle', 'Copy'); }, 2200);
    });
    block.classList.add('has-copy');
    block.appendChild(btn);
  });

  // mark current section in the nav
  var links = {};
  document.querySelectorAll('.site-nav a[href^="#"]').forEach(function (a) { links[a.getAttribute('href').slice(1)] = a; });
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting && links[e.target.id]) {
          Object.keys(links).forEach(function (k) { links[k].removeAttribute('aria-current'); });
          links[e.target.id].setAttribute('aria-current', 'true');
        }
      });
    }, { rootMargin: '-20% 0px -70% 0px' });
    Object.keys(links).forEach(function (id) { var s = document.getElementById(id); if (s) io.observe(s); });
  }
})();
