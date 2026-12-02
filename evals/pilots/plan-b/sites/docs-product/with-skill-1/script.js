(function () {
  document.documentElement.classList.add('js');
  var status = document.getElementById('copy-status');
  var timers = new WeakMap();

  function fallbackCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) {}
    document.body.removeChild(ta);
    return ok;
  }

  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).then(function () { return true; }, function () { return fallbackCopy(text); });
    }
    return Promise.resolve(fallbackCopy(text));
  }

  function show(btn, ok) {
    var label = btn.querySelector('.copy-text');
    label.textContent = ok ? 'Copied' : 'Copy failed';
    btn.dataset.state = ok ? 'done' : 'error';
    status.textContent = ok ? 'Copied to clipboard.' : 'Copy failed. Select the text and copy it manually.';
    clearTimeout(timers.get(btn));
    timers.set(btn, setTimeout(function () {
      label.textContent = 'Copy';
      delete btn.dataset.state;
      status.textContent = '';
    }, 2000));
  }

  document.querySelectorAll('.copy').forEach(function (btn) {
    btn.addEventListener('click', function () {
      copy(btn.getAttribute('data-copy')).then(function (ok) { show(btn, ok); });
    });
  });
})();
