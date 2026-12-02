(function () {
  var status = document.getElementById('copy-status');
  function textOf(block) {
    var code = block.querySelector('code');
    // Copy exactly what the reader sees, minus the "$ " prompt decoration.
    var clone = code.cloneNode(true);
    clone.querySelectorAll('.p').forEach(function (n) { n.remove(); });
    return clone.textContent;
  }
  function fallback(text) {
    var ta = document.createElement('textarea');
    ta.value = text; ta.setAttribute('readonly', '');
    ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) {}
    document.body.removeChild(ta);
    return ok;
  }
  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).then(function () { return true; }, function () { return fallback(text); });
    }
    return Promise.resolve(fallback(text));
  }
  document.querySelectorAll('[data-copy]').forEach(function (block) {
    var label = (block.querySelector('pre').getAttribute('aria-label') || 'code');
    var btn = document.createElement('button');
    btn.type = 'button'; btn.className = 'copy'; btn.textContent = 'Copy';
    btn.setAttribute('aria-label', 'Copy: ' + label);
    var timer;
    btn.addEventListener('click', function () {
      copy(textOf(block)).then(function (ok) {
        btn.textContent = ok ? 'Copied' : 'Copy failed';
        btn.dataset.state = ok ? 'done' : 'error';
        status.textContent = ok ? label + ' copied to clipboard' : 'Copy failed. Select the text and copy it manually.';
        clearTimeout(timer);
        timer = setTimeout(function () { btn.textContent = 'Copy'; delete btn.dataset.state; status.textContent = ''; }, 2000);
      });
    });
    block.appendChild(btn);
  });
})();
