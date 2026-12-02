(function () {
  var form = document.getElementById('order-form');
  var summary = document.getElementById('error-summary');
  var success = document.getElementById('success');
  var dateInput = document.getElementById('date');

  function pad(n) { return String(n).padStart(2, '0'); }
  function iso(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function earliest(now) {
    // Orders close 18:00 the day before pick-up.
    var d = new Date(now.getFullYear(), now.getMonth(), now.getDate() + (now.getHours() >= 18 ? 2 : 1));
    return d;
  }
  dateInput.min = iso(earliest(new Date()));

  var rules = {
    name: function (v) { return v.trim() ? '' : 'Please tell us your name.'; },
    phone: function (v) {
      if (!v.trim()) return 'Please enter a phone number so we can reach you.';
      var digits = v.replace(/\D/g, '');
      return (/^[\d\s()+\-.]+$/.test(v.trim()) && digits.length >= 7) ? '' : 'That phone number looks too short or has odd characters. Try something like 555 0142.';
    },
    date: function (v) {
      if (!v) return 'Please choose a pick-up date.';
      var p = v.split('-').map(Number);
      var d = new Date(p[0], p[1] - 1, p[2]);
      if (isNaN(d) || p.length !== 3) return 'Please choose a valid date.';
      if (d.getDay() === 1) return 'We are closed on Mondays. Please pick Tuesday to Sunday.';
      var min = earliest(new Date());
      if (d < min) {
        return 'Pre-orders close at 18:00 the day before. The earliest date available now is ' +
          min.toLocaleDateString(undefined, { weekday: 'long', day: 'numeric', month: 'long' }) +
          (min.getDay() === 1 ? ' (a Monday, so please choose Tuesday or later).' : '.');
      }
      return '';
    },
    items: function (v) { return v.trim() ? '' : 'Please tell us what you would like to order.'; }
  };
  var labels = { name: 'Your name', phone: 'Phone number', date: 'Pick-up date', items: 'What would you like?' };

  function setError(id, msg) {
    var input = document.getElementById(id), p = document.getElementById(id + '-err');
    if (msg) { p.textContent = msg; p.hidden = false; input.setAttribute('aria-invalid', 'true'); }
    else { p.textContent = ''; p.hidden = true; input.removeAttribute('aria-invalid'); }
  }

  Object.keys(rules).forEach(function (id) {
    var el = document.getElementById(id);
    el.addEventListener('blur', function () { if (el.value !== '' || el.hasAttribute('aria-invalid')) setError(id, rules[id](el.value)); });
    el.addEventListener('input', function () { if (el.hasAttribute('aria-invalid')) setError(id, rules[id](el.value)); });
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    success.hidden = true;
    var errors = [];
    Object.keys(rules).forEach(function (id) {
      var msg = rules[id](document.getElementById(id).value);
      setError(id, msg);
      if (msg) errors.push({ id: id, msg: msg });
    });
    if (errors.length) {
      summary.innerHTML = '<strong>Please fix ' + (errors.length === 1 ? 'this' : 'these ' + errors.length) + ' before sending:</strong><ul></ul>';
      var ul = summary.querySelector('ul');
      errors.forEach(function (er) {
        var li = document.createElement('li'), a = document.createElement('a');
        a.href = '#' + er.id; a.textContent = labels[er.id] + ': ' + er.msg;
        a.addEventListener('click', function (ev) { ev.preventDefault(); document.getElementById(er.id).focus(); });
        li.appendChild(a); ul.appendChild(li);
      });
      summary.hidden = false;
      summary.focus();
      return;
    }
    summary.hidden = true;
    var name = document.getElementById('name').value.trim();
    var d = document.getElementById('date').value.split('-').map(Number);
    var nice = new Date(d[0], d[1] - 1, d[2]).toLocaleDateString(undefined, { weekday: 'long', day: 'numeric', month: 'long' });
    // Simulated: nothing is sent anywhere.
    success.textContent = 'Thank you, ' + name + '! Your pre-order for ' + nice + ' is noted. We will see you at 14 Mill Lane. (This is a demo: no order was actually sent. To be sure, call 555 0142.)';
    success.hidden = false;
    form.reset();
    success.focus();
  });
})();
