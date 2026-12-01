(function () {
  var status = document.getElementById('copy-status');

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
    return ok ? Promise.resolve() : Promise.reject(new Error('copy failed'));
  }

  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).catch(function () { return fallbackCopy(text); });
    }
    return fallbackCopy(text);
  }

  document.querySelectorAll('[data-copy]').forEach(function (box) {
    var code = box.querySelector('code');
    var label = box.querySelector('pre').getAttribute('aria-label') || 'code';
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'copy';
    btn.textContent = 'Copy';
    btn.setAttribute('aria-label', 'Copy: ' + label);
    var timer;
    btn.addEventListener('click', function () {
      copy(code.textContent).then(function () {
        btn.textContent = 'Copied';
        status.textContent = 'Copied to clipboard.';
      }, function () {
        btn.textContent = 'Failed';
        status.textContent = 'Copy failed. Select the text and copy it manually.';
      });
      clearTimeout(timer);
      timer = setTimeout(function () { btn.textContent = 'Copy'; status.textContent = ''; }, 2000);
    });
    box.appendChild(btn);
  });
})();
