(function () {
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

  document.querySelectorAll('.code').forEach(function (block) {
    var head = block.querySelector('.code-head');
    var code = block.querySelector('pre code');
    if (!head || !code) return;
    var label = block.getAttribute('data-label') || 'code';

    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'copy';
    btn.textContent = 'Copy';
    btn.setAttribute('aria-label', 'Copy: ' + label);

    var status = document.createElement('span');
    status.className = 'sr-only';
    status.setAttribute('role', 'status');

    var timer;
    btn.addEventListener('click', function () {
      copy(code.textContent.replace(/\n$/, '')).then(function (ok) {
        btn.textContent = ok ? 'Copied' : 'Press Ctrl+C';
        btn.setAttribute('data-state', ok ? 'done' : 'fail');
        status.textContent = ok ? label + ' copied to clipboard' : 'Copy failed. Select the text and copy manually.';
        clearTimeout(timer);
        timer = setTimeout(function () {
          btn.textContent = 'Copy';
          btn.removeAttribute('data-state');
          status.textContent = '';
        }, 2000);
      });
    });

    head.appendChild(btn);
    head.appendChild(status);
  });
})();
