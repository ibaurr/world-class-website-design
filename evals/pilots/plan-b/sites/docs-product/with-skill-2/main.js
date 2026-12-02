(function () {
  var live = document.createElement('div');
  live.className = 'sr';
  live.setAttribute('role', 'status');
  live.setAttribute('aria-live', 'polite');
  document.body.appendChild(live);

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

  document.querySelectorAll('[data-copy-block]').forEach(function (block) {
    var pre = block.querySelector('pre');
    var label = (block.querySelector('.code-bar') ? block.querySelector('.code-bar').textContent.trim() : pre.textContent.trim());
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'copy';
    btn.textContent = 'Copy';
    btn.setAttribute('aria-label', 'Copy ' + (label.length > 40 ? 'code' : label));
    var timer;
    btn.addEventListener('click', function () {
      var text = pre.textContent.replace(/\n$/, '');
      copyText(text).then(function () {
        btn.dataset.state = 'done'; btn.textContent = 'Copied';
        live.textContent = 'Copied to clipboard';
      }, function () {
        btn.dataset.state = 'fail'; btn.textContent = 'Press Ctrl+C';
        live.textContent = 'Copy failed. Select the text and copy it manually.';
        var r = document.createRange(); r.selectNodeContents(pre);
        var s = getSelection(); s.removeAllRanges(); s.addRange(r);
      });
      clearTimeout(timer);
      timer = setTimeout(function () { btn.removeAttribute('data-state'); btn.textContent = 'Copy'; live.textContent = ''; }, 2000);
    });
    block.classList.add('has-copy');
    block.appendChild(btn);
    pre.tabIndex = 0;
    pre.setAttribute('role', 'region');
    pre.setAttribute('aria-label', label.length > 40 ? 'Code' : label);
  });
})();
