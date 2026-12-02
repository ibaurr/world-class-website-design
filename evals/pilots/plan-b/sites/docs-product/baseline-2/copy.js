(function () {
  var status = document.getElementById('copy-status');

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
    return ok ? Promise.resolve() : Promise.reject(new Error('copy failed'));
  }

  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).catch(function () { return fallbackCopy(text); });
    }
    return fallbackCopy(text);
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
      var text = pre.innerText.replace(/\n$/, '');
      copy(text).then(function () {
        btn.textContent = 'Copied';
        status.textContent = 'Copied ' + label + ' to clipboard';
      }, function () {
        btn.textContent = 'Failed';
        status.textContent = 'Could not copy. Select the text and copy it manually.';
      });
      clearTimeout(timer);
      timer = setTimeout(function () { btn.textContent = 'Copy'; status.textContent = ''; }, 2000);
    });
    box.appendChild(btn);
  });
})();
