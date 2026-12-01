(function () {
  'use strict';

  // Highlight today's row using the visitor's device clock.
  var row = document.querySelector('tr[data-day="' + new Date().getDay() + '"]');
  if (row) row.classList.add('today');

  var form = document.getElementById('order-form');
  var success = document.getElementById('success');
  var summary = document.getElementById('error-summary');
  var dateInput = document.getElementById('date');

  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }

  // Earliest pick-up: tomorrow, or the day after if it's already past 18:00.
  function earliest(now) {
    var d = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1);
    if (now.getHours() >= 18) d.setDate(d.getDate() + 1);
    return d;
  }
  dateInput.min = iso(earliest(new Date()));

  function parseDate(v) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v);
    return m ? new Date(+m[1], +m[2] - 1, +m[3]) : null;
  }

  var checks = [
    { id: 'name', label: 'Your name', test: function (v) {
        return v.trim() ? '' : 'Please tell us your name so we know whose order it is.'; } },
    { id: 'phone', label: 'Phone number', test: function (v) {
        if (!v.trim()) return 'Please enter a phone number so we can reach you about your order.';
        var digits = v.replace(/\D/g, '');
        if (!/^[\d\s()+\-.]+$/.test(v.trim()) || digits.length < 7) return 'That phone number looks too short or has odd characters. Please check it.';
        return ''; } },
    { id: 'date', label: 'Pick-up date', test: function (v) {
        if (!v) return 'Please choose a pick-up date.';
        var d = parseDate(v);
        if (!d) return 'Please enter a valid date.';
        if (d.getDay() === 1) return 'We are closed on Mondays. Please pick another day.';
        if (d < earliest(new Date())) return 'Pre-orders close at 18:00 the day before. Please choose a later date.';
        return ''; } },
    { id: 'items', label: 'What would you like?', test: function (v) {
        return v.trim() ? '' : 'Please tell us what you would like to order.'; } }
  ];

  function setError(id, msg) {
    var input = document.getElementById(id);
    var p = document.getElementById(id + '-err');
    if (msg) {
      p.textContent = msg; p.hidden = false;
      input.setAttribute('aria-invalid', 'true');
    } else {
      p.textContent = ''; p.hidden = true;
      input.removeAttribute('aria-invalid');
    }
  }

  checks.forEach(function (c) {
    document.getElementById(c.id).addEventListener('blur', function () {
      if (this.value || this.hasAttribute('aria-invalid')) setError(c.id, c.test(this.value));
    });
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    success.hidden = true;
    var failed = [];
    checks.forEach(function (c) {
      var msg = c.test(document.getElementById(c.id).value);
      setError(c.id, msg);
      if (msg) failed.push(c);
    });
    if (failed.length) {
      summary.textContent = failed.length === 1
        ? 'Almost there: 1 thing needs fixing – ' + failed[0].label + '.'
        : 'Almost there: ' + failed.length + ' things need fixing – ' + failed.map(function (c) { return c.label; }).join(', ') + '.';
      summary.hidden = false;
      summary.focus();
      document.getElementById(failed[0].id).focus();
      return;
    }
    summary.hidden = true;
    var d = parseDate(dateInput.value);
    var pretty = d.toLocaleDateString(undefined, { weekday: 'long', day: 'numeric', month: 'long' });
    var name = document.getElementById('name').value.trim();
    // Simulated: nothing is sent anywhere.
    success.textContent = 'Thank you, ' + name + '! Your pre-order for ' + pretty + ' is in. We will have it ready at 14 Mill Lane. (This is a demo, so nothing was actually sent. Please call 555 0142 to confirm.)';
    success.hidden = false;
    form.reset();
    success.focus();
  });
})();
