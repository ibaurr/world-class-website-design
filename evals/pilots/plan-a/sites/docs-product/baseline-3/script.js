(function () {
  var live = document.getElementById('live');

  function fallbackCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.cssText = 'position:fixed;top:0;left:0;opacity:0';
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) {}
    document.body.removeChild(ta);
    return ok;
  }

  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).then(function () { return true; },
        function () { return fallbackCopy(text); });
    }
    return Promise.resolve(fallbackCopy(text));
  }

  document.querySelectorAll('.code').forEach(function (box) {
    var code = box.querySelector('code');
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'copy';
    btn.textContent = 'Copy';
    btn.setAttribute('aria-label', 'Copy ' + (box.dataset.label || 'code'));
    var timer;
    btn.addEventListener('click', function () {
      copy(code.textContent).then(function (ok) {
        btn.textContent = ok ? 'Copied' : 'Failed';
        btn.dataset.state = ok ? 'done' : 'fail';
        if (live) live.textContent = ok ? 'Copied to clipboard' : 'Copy failed; select the text manually';
        clearTimeout(timer);
        timer = setTimeout(function () {
          btn.textContent = 'Copy';
          delete btn.dataset.state;
          if (live) live.textContent = '';
        }, 2000);
      });
    });
    box.appendChild(btn);
  });

  // Mark current section in the side contents list.
  var links = document.querySelectorAll('.toc a');
  if ('IntersectionObserver' in window && links.length) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        links.forEach(function (a) {
          if (a.getAttribute('href') === '#' + e.target.id) a.setAttribute('aria-current', 'true');
          else a.removeAttribute('aria-current');
        });
      });
    }, { rootMargin: '-10% 0px -75% 0px' });
    document.querySelectorAll('main section[id]').forEach(function (s) { io.observe(s); });
  }
})();
