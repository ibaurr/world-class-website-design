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
    return ok ? Promise.resolve() : Promise.reject(new Error('copy failed'));
  }
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).catch(function () { return fallbackCopy(text); });
    }
    return fallbackCopy(text);
  }
  var live = document.createElement('div');
  live.setAttribute('role', 'status');
  live.style.cssText = 'position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)';
  document.body.appendChild(live);

  document.querySelectorAll('.copy').forEach(function (btn) {
    var timer;
    btn.addEventListener('click', function () {
      var code = btn.closest('.code').querySelector('code');
      copyText(code.textContent).then(function () {
        show('Copied', 'done', 'Copied to clipboard');
      }, function () {
        show('Press Ctrl+C', 'fail', 'Copy failed. Select the text and copy manually.');
        var r = document.createRange(); r.selectNodeContents(code);
        var s = getSelection(); s.removeAllRanges(); s.addRange(r);
      });
    });
    function show(label, cls, msg) {
      clearTimeout(timer);
      btn.textContent = label; btn.className = 'copy ' + cls; live.textContent = msg;
      timer = setTimeout(function () { btn.textContent = 'Copy'; btn.className = 'copy'; live.textContent = ''; }, 2000);
    }
  });
  // Make scrollable code blocks keyboard-reachable
  document.querySelectorAll('.code pre').forEach(function (p) {
    if (p.scrollWidth > p.clientWidth) p.tabIndex = 0;
  });
})();
