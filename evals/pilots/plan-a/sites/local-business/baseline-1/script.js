(function () {
  'use strict';
  var DAYS = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
  var HOURS = {0:'8:00 to 13:00',1:null,2:'7:30 to 16:00',3:'7:30 to 16:00',4:'7:30 to 16:00',5:'7:30 to 16:00',6:'8:00 to 15:00'};
  var CUTOFF_HOUR = 18;

  // Highlight today's row (uses the visitor's device clock).
  var now = new Date();
  var row = document.querySelector('tr[data-day="' + now.getDay() + '"]');
  var note = document.getElementById('today-note');
  if (row && note) {
    row.classList.add('today');
    row.querySelector('th').insertAdjacentHTML('beforeend', ' <span class="visually-hidden">(today)</span>');
    note.textContent = HOURS[now.getDay()]
      ? 'Today (' + DAYS[now.getDay()] + '): open ' + HOURS[now.getDay()] + '.'
      : 'Today (Monday): we’re closed. Back on Tuesday at 7:30.';
    note.hidden = false;
  }

  function iso(d) {
    var m = d.getMonth() + 1, day = d.getDate();
    return d.getFullYear() + '-' + (m < 10 ? '0' : '') + m + '-' + (day < 10 ? '0' : '') + day;
  }
  // Earliest pick-up: tomorrow, or the day after if it's already past 18:00.
  function earliest() {
    var d = new Date();
    d.setDate(d.getDate() + (d.getHours() >= CUTOFF_HOUR ? 2 : 1));
    return iso(d);
  }

  var form = document.getElementById('order-form');
  var success = document.getElementById('success');
  var dateEl = document.getElementById('date');
  var minDate = earliest();
  dateEl.min = minDate;
  var pretty = new Date(minDate + 'T12:00:00').toLocaleDateString('en-GB', {weekday:'long', day:'numeric', month:'long'});
  document.getElementById('date-hint').textContent =
    'Tuesday to Sunday (closed Monday). Earliest available: ' + pretty + '.';

  function setError(id, msg) {
    var input = document.getElementById(id), err = document.getElementById(id + '-err');
    if (msg) { err.textContent = msg; err.hidden = false; input.setAttribute('aria-invalid', 'true'); }
    else { err.hidden = true; err.textContent = ''; input.removeAttribute('aria-invalid'); }
    return !msg;
  }

  var checks = {
    name: function (v) { return v.trim() ? '' : 'Please tell us your name.'; },
    phone: function (v) {
      if (!v.trim()) return 'Please enter a phone number so we can reach you.';
      var digits = v.replace(/\D/g, '');
      return (/^[\d\s()+\-.]+$/.test(v.trim()) && digits.length >= 7) ? '' : 'That phone number doesn’t look right. Use digits only, like 555 0142.';
    },
    date: function (v) {
      if (!v) return 'Please choose a pick-up date.';
      var d = new Date(v + 'T12:00:00');
      if (isNaN(d)) return 'Please enter a valid date.';
      if (v < minDate) return 'Pre-orders close at 18:00 the day before. The earliest date is ' + pretty + '.';
      if (d.getDay() === 1) return 'We’re closed on Mondays. Please pick Tuesday to Sunday.';
      return '';
    },
    items: function (v) { return v.trim() ? '' : 'Please tell us what you’d like to order.'; }
  };

  Object.keys(checks).forEach(function (id) {
    var el = document.getElementById(id);
    el.addEventListener('blur', function () { if (el.value !== '' || el.hasAttribute('aria-invalid')) setError(id, checks[id](el.value)); });
    el.addEventListener('input', function () { if (el.hasAttribute('aria-invalid')) setError(id, checks[id](el.value)); });
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var firstBad = null;
    Object.keys(checks).forEach(function (id) {
      var el = document.getElementById(id);
      if (!setError(id, checks[id](el.value)) && !firstBad) firstBad = el;
    });
    if (firstBad) { success.hidden = true; firstBad.focus(); return; }
    var d = new Date(dateEl.value + 'T12:00:00').toLocaleDateString('en-GB', {weekday:'long', day:'numeric', month:'long'});
    // No backend: success is simulated in the browser; nothing is sent.
    success.textContent = 'Thank you, ' + document.getElementById('name').value.trim() +
      '! Your pre-order for ' + d + ' is noted. We’ll call you on ' +
      document.getElementById('phone').value.trim() + ' if we have any questions.';
    success.hidden = false;
    form.reset();
    success.focus();
    success.scrollIntoView({block: 'center'});
  });
})();
