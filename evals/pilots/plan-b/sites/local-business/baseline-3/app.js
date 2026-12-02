(function () {
  var form = document.getElementById('order');
  var summary = document.getElementById('summary');
  var success = document.getElementById('success');
  var dateEl = document.getElementById('date');
  var fields = ['name', 'phone', 'date', 'items'];

  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  // Orders close 18:00 the day before: before 18:00 earliest is tomorrow, after it the day after.
  function earliest() {
    var d = new Date();
    d.setDate(d.getDate() + (d.getHours() >= 18 ? 2 : 1));
    return d;
  }
  dateEl.min = iso(earliest());

  function check(id, v) {
    v = v.trim();
    if (id === 'name') return v ? '' : 'Please enter your name.';
    if (id === 'phone') {
      if (!v) return 'Please enter a phone number.';
      return /^[0-9+()\s.-]+$/.test(v) && v.replace(/\D/g, '').length >= 7 ? '' : 'That phone number doesn’t look right. Please use digits, for example 555 0142.';
    }
    if (id === 'date') {
      if (!v) return 'Please choose a pick-up date.';
      var p = v.split('-'), d = new Date(+p[0], +p[1] - 1, +p[2]);
      if (isNaN(d) || p.length !== 3) return 'Please choose a valid date.';
      if (d.getDay() === 1) return 'We’re closed on Mondays. Please choose another day.';
      if (iso(d) < iso(earliest())) return 'Pre-orders close at 18:00 the day before. The earliest pick-up date now is ' + earliest().toDateString() + '.';
      return '';
    }
    if (id === 'items') return v ? '' : 'Please tell us what you’d like to order.';
    return '';
  }

  function show(id, msg) {
    var el = document.getElementById(id), err = document.getElementById(id + '-err');
    err.textContent = msg; err.hidden = !msg;
    if (msg) el.setAttribute('aria-invalid', 'true'); else el.removeAttribute('aria-invalid');
  }

  fields.forEach(function (id) {
    var el = document.getElementById(id);
    el.addEventListener('blur', function () { if (el.value !== '' || el.hasAttribute('aria-invalid')) show(id, check(id, el.value)); });
    el.addEventListener('input', function () { if (el.hasAttribute('aria-invalid')) show(id, check(id, el.value)); });
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    success.hidden = true;
    var errors = [];
    fields.forEach(function (id) {
      var m = check(id, document.getElementById(id).value);
      show(id, m);
      if (m) errors.push({ id: id, m: m });
    });
    if (errors.length) {
      summary.innerHTML = '<p>Please fix ' + (errors.length === 1 ? 'this' : 'these ' + errors.length + ' things') + ' before sending:</p><ul></ul>';
      var ul = summary.querySelector('ul');
      errors.forEach(function (x) {
        var li = document.createElement('li'), a = document.createElement('a');
        a.href = '#' + x.id; a.textContent = x.m;
        a.addEventListener('click', function (ev) { ev.preventDefault(); document.getElementById(x.id).focus(); });
        li.appendChild(a); ul.appendChild(li);
      });
      summary.hidden = false; summary.focus();
      return;
    }
    summary.hidden = true;
    var name = document.getElementById('name').value.trim();
    var p = document.getElementById('date').value.split('-');
    var when = new Date(+p[0], +p[1] - 1, +p[2]).toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' });
    // Simulated: nothing is sent anywhere.
    success.textContent = 'Thank you, ' + name + '! Your pre-order for pick-up on ' + when + ' is noted. (This is a demo: no order has actually been sent, so please call 555 0142 to confirm.)';
    success.hidden = false;
    form.reset();
    success.focus();
  });
})();
