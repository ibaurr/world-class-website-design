(function () {
  'use strict';
  // Copy buttons: added by JS so no dead controls appear without it.
  function fallbackCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text; ta.setAttribute('readonly', '');
    ta.style.cssText = 'position:fixed;top:0;left:0;opacity:0';
    document.body.appendChild(ta); ta.select();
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
  document.querySelectorAll('[data-copy]').forEach(function (box, i) {
    var pre = box.querySelector('pre');
    var btn = document.createElement('button');
    btn.type = 'button'; btn.className = 'copy'; btn.textContent = 'Copy';
    var label = box.closest('li') ? box.closest('li').querySelector('code').textContent : (box.closest('.install') ? 'install command' : 'code');
    btn.setAttribute('aria-label', 'Copy ' + label);
    var status = document.createElement('span');
    status.className = 'copy-status'; status.setAttribute('role', 'status');
    var timer;
    btn.addEventListener('click', function () {
      // Copy text without the decorative "$ " prompt.
      var clone = pre.cloneNode(true);
      clone.querySelectorAll('.prompt').forEach(function (n) { n.remove(); });
      var text = clone.textContent.replace(/\s+$/, '');
      copy(text).then(function (ok) {
        btn.textContent = ok ? 'Copied' : 'Copy failed';
        btn.dataset.state = ok ? 'copied' : 'error';
        status.textContent = ok ? 'Copied to clipboard' : 'Could not copy. Select the text and copy it manually.';
        clearTimeout(timer);
        timer = setTimeout(function () { btn.textContent = 'Copy'; delete btn.dataset.state; status.textContent = ''; }, 2000);
      });
    });
    box.appendChild(btn); box.appendChild(status);
  });

  // Tabs (arrow keys, Home/End).
  document.querySelectorAll('[data-flow]').forEach(function (root) {
    var tabs = Array.prototype.slice.call(root.querySelectorAll('[role=tab]'));
    function select(t, focus) {
      tabs.forEach(function (x) {
        var on = x === t;
        x.setAttribute('aria-selected', on);
        x.tabIndex = on ? 0 : -1;
        document.getElementById(x.getAttribute('aria-controls')).hidden = !on;
      });
      if (focus) t.focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { select(t); });
      t.addEventListener('keydown', function (e) {
        var n = null;
        if (e.key === 'ArrowRight') n = tabs[(i + 1) % tabs.length];
        else if (e.key === 'ArrowLeft') n = tabs[(i - 1 + tabs.length) % tabs.length];
        else if (e.key === 'Home') n = tabs[0];
        else if (e.key === 'End') n = tabs[tabs.length - 1];
        if (n) { e.preventDefault(); select(n, true); }
      });
    });
  });
})();
