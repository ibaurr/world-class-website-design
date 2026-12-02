(function () {
  'use strict';
  // Business hours by JS day (0=Sun). Minutes from midnight; null = closed.
  var HOURS = {
    0: [8 * 60, 13 * 60], 1: null,
    2: [450, 960], 3: [450, 960], 4: [450, 960], 5: [450, 960],
    6: [8 * 60, 15 * 60]
  };
  var MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  function long(d) { return DAYS[d.getDay()] + ' ' + d.getDate() + ' ' + MONTHS[d.getMonth()]; }
  var DAYS = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
  var CUTOFF_HOUR = 18;

  function fmt(m) { var h = Math.floor(m / 60), mm = m % 60; return h + ':' + (mm < 10 ? '0' : '') + mm; }
  function pad(n) { return n < 10 ? '0' + n : '' + n; }
  function iso(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }

  // --- Today's status (uses the visitor's device clock) ---
  var now = new Date(), day = now.getDay(), mins = now.getHours() * 60 + now.getMinutes();
  var row = document.querySelector('.hours tr[data-day="' + day + '"]');
  if (row) row.classList.add('now');
  var t = document.getElementById('today'), h = HOURS[day], msg;
  if (!h) msg = 'Closed today (Monday). Back on Tuesday at 7:30.';
  else if (mins < h[0]) msg = 'Opens today at ' + fmt(h[0]) + ' · closes ' + fmt(h[1]);
  else if (mins < h[1]) msg = 'Open now · closes at ' + fmt(h[1]);
  else msg = 'Closed for today. See opening hours below.';
  t.textContent = msg; t.hidden = false;

  // --- Earliest pick-up: order by 18:00 the day before, and never a Monday ---
  function earliest() {
    var d = new Date(); d.setHours(0, 0, 0, 0);
    d.setDate(d.getDate() + (new Date().getHours() >= CUTOFF_HOUR ? 2 : 1));
    if (d.getDay() === 1) d.setDate(d.getDate() + 1);
    return d;
  }
  var min = earliest();
  var dateEl = document.getElementById('date');
  dateEl.min = iso(min);
  document.getElementById('date-hint').textContent =
    'Tuesday to Sunday only. Earliest pick-up: ' + long(min) + '.';

  // --- Form ---
  var form = document.getElementById('order');
  var summary = document.getElementById('summary');
  var success = document.getElementById('success');

  function validate() {
    var f = form.elements, errs = [];
    if (!f.name.value.trim()) errs.push(['name', 'Please tell us your name.']);
    var p = f.phone.value.trim();
    if (!p) errs.push(['phone', 'Please enter a phone number.']);
    else if (!/^[0-9 +().-]+$/.test(p) || p.replace(/\D/g, '').length < 7)
      errs.push(['phone', 'That phone number doesn’t look right. Use digits only, for example 555 0142.']);
    var dv = f.date.value;
    if (!dv) errs.push(['date', 'Please choose a pick-up date.']);
    else {
      var parts = dv.split('-'), d = new Date(+parts[0], +parts[1] - 1, +parts[2]);
      if (isNaN(d) || parts.length !== 3) errs.push(['date', 'Please enter a valid date.']);
      else if (d < min) errs.push(['date', 'Too soon: orders close at 18:00 the day before. The earliest pick-up is ' + long(min) + '.']);
      else if (d.getDay() === 1) errs.push(['date', 'We’re closed on Mondays. Please pick Tuesday to Sunday.']);
    }
    if (!f.items.value.trim()) errs.push(['items', 'Please tell us what you’d like to order.']);
    return errs;
  }

  function clearErrors() {
    ['name', 'phone', 'date', 'items'].forEach(function (id) {
      var el = document.getElementById(id), e = document.getElementById(id + '-err');
      el.removeAttribute('aria-invalid'); e.hidden = true; e.textContent = '';
    });
    summary.hidden = true; summary.textContent = '';
  }

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    clearErrors(); success.hidden = true;
    var errs = validate();
    if (errs.length) {
      var p = document.createElement('p');
      p.textContent = errs.length === 1 ? 'There is 1 thing to fix:' : 'There are ' + errs.length + ' things to fix:';
      var ul = document.createElement('ul');
      errs.forEach(function (e) {
        var el = document.getElementById(e[0]), er = document.getElementById(e[0] + '-err');
        el.setAttribute('aria-invalid', 'true'); er.textContent = e[1]; er.hidden = false;
        var li = document.createElement('li'), a = document.createElement('a');
        a.href = '#' + e[0]; a.textContent = e[1];
        a.addEventListener('click', function (c) { c.preventDefault(); el.focus(); });
        li.appendChild(a); ul.appendChild(li);
      });
      summary.appendChild(p); summary.appendChild(ul); summary.hidden = false;
      summary.focus();
      return;
    }
    // Simulated submission: nothing is sent anywhere.
    var f = form.elements, parts = f.date.value.split('-');
    var d = new Date(+parts[0], +parts[1] - 1, +parts[2]);
    success.textContent = 'Thank you, ' + f.name.value.trim() + '! Your pre-order is in for ' +
      long(d) +
      '. We’ll ring you on ' + f.phone.value.trim() + ' if we need to check anything. (Demo only: this form doesn’t send anything yet.)';
    success.hidden = false;
    form.reset();
    success.focus();
    success.scrollIntoView({ block: 'center' });
  });

  // Clear a field's error as soon as the user edits it
  ['name', 'phone', 'date', 'items'].forEach(function (id) {
    document.getElementById(id).addEventListener('input', function () {
      this.removeAttribute('aria-invalid');
      var e = document.getElementById(id + '-err'); e.hidden = true;
    });
  });
})();
