(function () {
  'use strict';
  var DAYS = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];

  // Highlight today's row (uses the visitor's device date; no "open now" claim).
  var now = new Date();
  var row = document.querySelector('.hours tr[data-day="' + now.getDay() + '"]');
  if (row) {
    row.classList.add('today');
    row.querySelector('th').insertAdjacentText('beforeend', ' (today)');
  }

  var form = document.getElementById('order');
  var dateInput = document.getElementById('date');
  var success = document.getElementById('success');
  var summary = document.getElementById('error-summary');

  function pad(n) { return n < 10 ? '0' + n : '' + n; }
  function iso(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  // Earliest bookable date: tomorrow, or the day after once it is past 18:00.
  function earliest() {
    var d = new Date();
    d.setDate(d.getDate() + (d.getHours() >= 18 ? 2 : 1));
    return d;
  }
  dateInput.min = iso(earliest());

  var checks = {
    name: function (v) { return v.trim() ? '' : 'Please tell us your name.'; },
    phone: function (v) {
      if (!v.trim()) return 'Please enter a phone number so we can reach you.';
      var digits = v.replace(/\D/g, '');
      return (/^[\d\s()+\-.]+$/.test(v.trim()) && digits.length >= 6) ? '' : 'That phone number doesn’t look right. Please use digits only, for example 555 0142.';
    },
    date: function (v) {
      if (!v) return 'Please choose a pick-up date.';
      var p = v.split('-');
      var d = new Date(+p[0], +p[1] - 1, +p[2]);
      if (isNaN(d) || p.length !== 3) return 'Please choose a valid date.';
      if (d.getDay() === 1) return 'We’re closed on Mondays. Please pick Tuesday to Sunday.';
      if (iso(d) < iso(earliest())) {
        return 'Pre-orders close at 18:00 the day before. Please choose ' + DAYS[earliest().getDay()] + ' ' + iso(earliest()) + ' or later.';
      }
      return '';
    },
    items: function (v) { return v.trim() ? '' : 'Please tell us what you’d like to order.'; }
  };
  var labels = { name: 'Your name', phone: 'Phone number', date: 'Pick-up date', items: 'What would you like?' };

  function show(id, msg) {
    var f = document.getElementById(id), e = document.getElementById(id + '-err');
    if (msg) { e.textContent = msg; e.hidden = false; f.setAttribute('aria-invalid', 'true'); }
    else { e.hidden = true; e.textContent = ''; f.removeAttribute('aria-invalid'); }
  }

  Object.keys(checks).forEach(function (id) {
    var f = document.getElementById(id);
    f.addEventListener('blur', function () { if (f.value) show(id, checks[id](f.value)); });
    f.addEventListener('input', function () { if (f.getAttribute('aria-invalid')) show(id, checks[id](f.value)); });
  });

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    success.hidden = true;
    dateInput.min = iso(earliest());
    var problems = [];
    Object.keys(checks).forEach(function (id) {
      var msg = checks[id](document.getElementById(id).value);
      show(id, msg);
      if (msg) problems.push({ id: id, msg: msg });
    });
    if (problems.length) {
      summary.innerHTML = '';
      var t = document.createElement('p');
      t.style.margin = '0';
      t.textContent = problems.length === 1 ? 'Please fix 1 thing:' : 'Please fix ' + problems.length + ' things:';
      var ul = document.createElement('ul');
      problems.forEach(function (p) {
        var li = document.createElement('li'), a = document.createElement('a');
        a.href = '#' + p.id; a.textContent = labels[p.id] + ': ' + p.msg;
        a.addEventListener('click', function (e) { e.preventDefault(); document.getElementById(p.id).focus(); });
        li.appendChild(a); ul.appendChild(li);
      });
      summary.appendChild(t); summary.appendChild(ul);
      summary.hidden = false;
      summary.focus();
      return;
    }
    summary.hidden = true;
    var name = document.getElementById('name').value.trim();
    var p = dateInput.value.split('-');
    var d = new Date(+p[0], +p[1] - 1, +p[2]);
    // Simulated: nothing is sent anywhere.
    success.textContent = 'Thank you, ' + name + '! Your pre-order for ' + DAYS[d.getDay()] + ' ' + dateInput.value +
      ' is noted. (This is a demo – nothing has been sent, so please call 555 0142 to confirm.)';
    success.hidden = false;
    form.reset();
    success.focus();
  });
})();
