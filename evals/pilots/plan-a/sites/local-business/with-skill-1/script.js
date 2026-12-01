(function () {
  'use strict';
  document.documentElement.classList.add('js');

  // Hours, 0 = Sunday. Minutes since midnight. Monday closed.
  var HOURS = {
    0: [8 * 60, 13 * 60], 1: null,
    2: [7 * 60 + 30, 16 * 60], 3: [7 * 60 + 30, 16 * 60], 4: [7 * 60 + 30, 16 * 60], 5: [7 * 60 + 30, 16 * 60],
    6: [8 * 60, 15 * 60]
  };
  var DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  var MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December'];

  function fmt(mins) { var h = Math.floor(mins / 60), m = mins % 60; return h + ':' + (m < 10 ? '0' : '') + m; }
  function $(id) { return document.getElementById(id); }

  // Open / closed status and today's row, from the visitor's device clock.
  function updateStatus(now) {
    var day = now.getDay(), mins = now.getHours() * 60 + now.getMinutes();
    var today = HOURS[day], text, open = false;
    if (today && mins >= today[0] && mins < today[1]) {
      open = true; text = 'Open now, until ' + fmt(today[1]);
    } else if (today && mins < today[0]) {
      text = 'Closed now. Opens today at ' + fmt(today[0]);
    } else {
      for (var i = 1; i <= 7; i++) {
        var d = (day + i) % 7;
        if (HOURS[d]) { text = 'Closed now. Opens ' + (i === 1 ? 'tomorrow' : DAYS[d]) + ' at ' + fmt(HOURS[d][0]); break; }
      }
    }
    var s = $('status'); s.hidden = false; s.classList.toggle('is-open', open);
    $('status-text').textContent = text;
    document.querySelectorAll('.hours-table tr[data-days]').forEach(function (tr) {
      var on = tr.getAttribute('data-days').split(',').indexOf(String(day)) > -1;
      tr.classList.toggle('today', on);
    });
  }
  updateStatus(new Date());
  setInterval(function () { updateStatus(new Date()); }, 60000);

  // Phone links on desktop shouldn't matter; tel: is kept as is.

  // Pre-order form
  var form = $('order-form');
  var dateInput = $('date');
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function parseISO(v) { var p = v.split('-'); return new Date(+p[0], +p[1] - 1, +p[2]); }
  function longDate(d) { return DAYS[d.getDay()] + ' ' + d.getDate() + ' ' + MONTHS[d.getMonth()]; }

  // Earliest date: tomorrow if before 18:00 now, else the day after.
  function earliest() {
    var n = new Date(), e = new Date(n.getFullYear(), n.getMonth(), n.getDate() + (n.getHours() >= 18 ? 2 : 1));
    return e;
  }
  dateInput.min = iso(earliest());

  var rules = {
    name: function (v) { return v.trim() ? '' : 'Please tell us your name.'; },
    phone: function (v) {
      if (!v.trim()) return 'Please give us a phone number.';
      var digits = v.replace(/\D/g, '');
      if (digits.length < 7 || /[^\d\s()+\-.]/.test(v)) return 'That phone number doesn’t look right. Use digits only, like 555 0142.';
      return '';
    },
    date: function (v) {
      if (!v) return 'Please choose a pick-up date.';
      var d = parseISO(v);
      if (isNaN(d)) return 'That date doesn’t look right. Please choose one from the calendar.';
      if (d < earliest()) {
        var t = new Date();
        return t.getHours() >= 18
          ? 'Pre-orders close at 18:00 the day before, and that has passed. The earliest pick-up is ' + longDate(earliest()) + '.'
          : 'Please choose a day from tomorrow onwards. Pre-orders close at 18:00 the day before.';
      }
      if (d.getDay() === 1) return 'We’re closed on Mondays. Please choose another day.';
      return '';
    },
    items: function (v) { return v.trim() ? '' : 'Please tell us what you’d like, for example “2 sourdough loaves”.'; }
  };
  var labels = { name: 'Your name', phone: 'Phone number', date: 'Pick-up date', items: 'What would you like?' };

  function setError(id, msg) {
    var el = $(id), p = $(id + '-err');
    if (msg) { p.textContent = msg; p.hidden = false; el.setAttribute('aria-invalid', 'true'); }
    else { p.textContent = ''; p.hidden = true; el.removeAttribute('aria-invalid'); }
  }

  // Clear a field's error as soon as it becomes valid; validate on leaving a field.
  Object.keys(rules).forEach(function (id) {
    var el = $(id);
    el.addEventListener('blur', function () { if (el.value !== '' || el.hasAttribute('aria-invalid')) setError(id, rules[id](el.value)); });
    el.addEventListener('input', function () { if (el.hasAttribute('aria-invalid') && !rules[id](el.value)) setError(id, ''); });
  });

  var errBox = $('form-errors'), okBox = $('form-success');

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    okBox.hidden = true;
    var problems = [];
    Object.keys(rules).forEach(function (id) {
      var msg = rules[id]($(id).value);
      setError(id, msg);
      if (msg) problems.push({ id: id, msg: msg });
    });
    if (problems.length) {
      errBox.innerHTML = '';
      var h = document.createElement('h3');
      h.textContent = problems.length === 1 ? 'One thing to fix' : problems.length + ' things to fix';
      var ul = document.createElement('ul');
      problems.forEach(function (p) {
        var li = document.createElement('li'), a = document.createElement('a');
        a.href = '#' + p.id; a.textContent = labels[p.id] + ': ' + p.msg;
        a.addEventListener('click', function (ev) { ev.preventDefault(); $(p.id).focus(); });
        li.appendChild(a); ul.appendChild(li);
      });
      errBox.appendChild(h); errBox.appendChild(ul);
      errBox.hidden = false;
      errBox.focus();
      errBox.scrollIntoView({ block: 'nearest' });
      return;
    }
    errBox.hidden = true;
    // Simulated: nothing is sent anywhere.
    var d = parseISO(dateInput.value), hrs = HOURS[d.getDay()];
    okBox.innerHTML = '';
    var h3 = document.createElement('h3'); h3.textContent = 'Thank you, ' + $('name').value.trim() + '.';
    var p1 = document.createElement('p');
    p1.textContent = 'Your pre-order for ' + longDate(d) + ' is noted. We’re open ' + fmt(hrs[0]) + ' to ' + fmt(hrs[1]) + ' that day.';
    var p2 = document.createElement('p'); p2.className = 'fine';
    p2.textContent = 'Demo only: this page simulates the order in your browser and sends nothing. To be sure, call 555 0142.';
    okBox.appendChild(h3); okBox.appendChild(p1); okBox.appendChild(p2);
    okBox.hidden = false;
    form.reset();
    okBox.focus();
    okBox.scrollIntoView({ block: 'center' });
  });
})();
