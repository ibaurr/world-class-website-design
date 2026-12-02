(function () {
  var status = document.createElement('div');
  status.setAttribute('role', 'status');
  status.style.cssText = 'position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)';
  document.body.appendChild(status);

  function fallbackCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.cssText = 'position:fixed;top:0;left:-9999px';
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
    var pre = box.querySelector('pre');
    var label = box.getAttribute('data-label') || 'code';
    pre.tabIndex = 0;
    pre.setAttribute('role', 'region');
    pre.setAttribute('aria-label', label);
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'copy';
    btn.textContent = 'Copy';
    btn.setAttribute('aria-label', 'Copy ' + label);
    var timer;
    btn.addEventListener('click', function () {
      copy(pre.innerText.replace(/\n$/, '')).then(function (ok) {
        btn.textContent = ok ? 'Copied' : 'Failed';
        status.textContent = ok ? label + ' copied to clipboard' : 'Copy failed. Select the text and copy manually.';
        clearTimeout(timer);
        timer = setTimeout(function () { btn.textContent = 'Copy'; }, 2000);
      });
    });
    box.appendChild(btn);
  });
})();
