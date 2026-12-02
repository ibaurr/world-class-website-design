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

  document.querySelectorAll('button.copy').forEach(function (btn) {
    btn.hidden = false; // buttons only appear when JS is available
    var timer;
    btn.addEventListener('click', function () {
      copy(btn.getAttribute('data-copy')).then(function () {
        btn.textContent = 'Copied';
        btn.dataset.state = 'done';
        status.textContent = 'Copied to clipboard';
      }, function () {
        btn.textContent = 'Press Ctrl+C';
        btn.dataset.state = 'fail';
        status.textContent = 'Copy failed. Select the text and copy it manually.';
      }).then(function () {
        clearTimeout(timer);
        timer = setTimeout(function () {
          btn.textContent = 'Copy';
          delete btn.dataset.state;
          status.textContent = '';
        }, 2000);
      });
    });
  });
})();
