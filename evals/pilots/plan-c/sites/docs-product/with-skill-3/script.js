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

  var status = document.createElement('div');
  status.setAttribute('role', 'status');
  status.className = 'sr-only';
  status.style.cssText = 'position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap';
  document.body.appendChild(status);

  document.querySelectorAll('[data-copy]').forEach(function (fig) {
    var head = fig.querySelector('.code-head');
    var code = fig.querySelector('code');
    var label = (head.textContent || 'code').trim();
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'copy';
    btn.textContent = 'Copy';
    btn.setAttribute('aria-label', 'Copy ' + label + ' code to clipboard');
    var timer;
    btn.addEventListener('click', function () {
      copy(code.textContent).then(function (ok) {
        clearTimeout(timer);
        btn.textContent = ok ? 'Copied' : 'Press Ctrl+C';
        btn.dataset.state = ok ? 'done' : 'fail';
        status.textContent = ok ? 'Copied to clipboard' : 'Copy failed. Select the text and copy it manually.';
        if (!ok) {
          var r = document.createRange(); r.selectNodeContents(code);
          var s = getSelection(); s.removeAllRanges(); s.addRange(r);
        }
        timer = setTimeout(function () {
          btn.textContent = 'Copy'; delete btn.dataset.state; status.textContent = '';
        }, 2000);
      });
    });
    head.appendChild(btn);
  });
})();
