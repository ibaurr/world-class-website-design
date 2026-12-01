// Adds a copy button to every code figure. Without JavaScript the code is still selectable.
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
    try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    return ok ? Promise.resolve() : Promise.reject(new Error('copy failed'));
  }

  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).catch(function () { return fallbackCopy(text); });
    }
    return fallbackCopy(text);
  }

  document.querySelectorAll('figure.code').forEach(function (fig) {
    var code = fig.querySelector('code');
    var label = fig.getAttribute('data-label') || 'code';
    var btn = document.createElement('button');
    var timer;
    btn.type = 'button';
    btn.className = 'copy';
    btn.innerHTML = '<span class="copy-text">Copy</span><span class="sr-only"> ' + label + '</span>';
    btn.addEventListener('click', function () {
      var text = code.textContent;
      var t = btn.querySelector('.copy-text');
      copy(text).then(function () {
        t.textContent = 'Copied';
        btn.classList.remove('failed');
        if (status) status.textContent = label + ' copied to clipboard.';
      }, function () {
        t.textContent = 'Press Ctrl/Cmd+C';
        btn.classList.add('failed');
        var r = document.createRange(); r.selectNodeContents(code);
        var s = window.getSelection(); s.removeAllRanges(); s.addRange(r);
        if (status) status.textContent = 'Copy failed. The text is selected; press Control or Command and C.';
      }).then(function () {
        clearTimeout(timer);
        timer = setTimeout(function () {
          t.textContent = 'Copy';
          btn.classList.remove('failed');
          if (status) status.textContent = '';
        }, 2200);
      });
    });
    fig.appendChild(btn);
  });
})();
