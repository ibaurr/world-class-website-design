(function () {
  'use strict';
  var DAYS = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
  // minutes since midnight [open, close] per getDay(); null = closed
  var HOURS = {0:[480,780],1:null,2:[450,960],3:[450,960],4:[450,960],5:[450,960],6:[480,900]};
  var LABEL = {0:'8:00',2:'7:30',3:'7:30',4:'7:30',5:'7:30',6:'8:00'};
  var pad = function (n) { return n < 10 ? '0' + n : '' + n; };
  var fmt = function (m) { return Math.floor(m / 60) + ':' + pad(m % 60); };

  /* ---- Opening status + today's row (uses the visitor's device clock) ---- */
  function updateStatus() {
    var now = new Date(), d = now.getDay(), mins = now.getHours() * 60 + now.getMinutes();
    var row = document.querySelector('.hours-table tr[data-day="' + d + '"]');
    document.querySelectorAll('.hours-table tr.today').forEach(function (r) { r.classList.remove('today'); });
    if (row) row.classList.add('today');
    var h = HOURS[d], text, sub;
    function nextOpen(from) {
      for (var i = from; i < from + 7; i++) {
        var nd = (d + i) % 7;
        if (HOURS[nd]) return (i === 1 ? 'tomorrow' : DAYS[nd]) + ' at ' + fmt(HOURS[nd][0]);
      }
    }
    if (h && mins >= h[0] && mins < h[1]) {
      text = 'Open now, until ' + fmt(h[1]);
      sub = '14 Mill Lane, Harbourtown · by your device’s clock';
    } else if (h && mins < h[0]) {
      text = 'Closed now. Opens today at ' + fmt(h[0]);
      sub = '14 Mill Lane, Harbourtown · by your device’s clock';
    } else {
      text = 'Closed now. Opens ' + nextOpen(1);
      sub = '14 Mill Lane, Harbourtown · by your device’s clock';
    }
    document.getElementById('status-text').textContent = text;
    document.getElementById('status-sub').textContent = sub;
  }
  updateStatus();
  setInterval(updateStatus, 60000);

  /* ---- Pre-order form ---- */
  var form = document.getElementById('order-form');
  var summary = document.getElementById('error-summary');
  var success = document.getElementById('success');
  var dateInput = document.getElementById('date');

  function iso(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  // Earliest pick-up: tomorrow, or the day after if it is already 18:00 or later.
  function earliest() {
    var n = new Date(), add = n.getHours() >= 18 ? 2 : 1;
    return new Date(n.getFullYear(), n.getMonth(), n.getDate() + add);
  }
  var min = earliest();
  dateInput.min = iso(min);

  function parseDate(v) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v);
    return m ? new Date(+m[1], +m[2] - 1, +m[3]) : null;
  }

  var rules = {
    name: function (v) { return v.trim() ? '' : 'Please enter your name.'; },
    phone: function (v) {
      v = v.trim();
      if (!v) return 'Please enter a phone number so we can reach you.';
      var digits = v.replace(/\D/g, '');
      if (!/^[\d\s()+\-.]+$/.test(v) || digits.length < 7) return 'That phone number looks too short. Please check it, for example 555 0142.';
      return '';
    },
    date: function (v) {
      if (!v) return 'Please choose a pick-up date.';
      var d = parseDate(v);
      if (!d) return 'Please enter the date as day, month and year.';
      if (d < min) return 'Pre-orders close at 18:00 the day before. The earliest date available is ' + DAYS[min.getDay()] + ' ' + min.getDate() + '/' + (min.getMonth() + 1) + '.';
      if (d.getDay() === 1) return 'We’re closed on Mondays. Please choose Tuesday to Sunday.';
      return '';
    },
    items: function (v) { return v.trim() ? '' : 'Please tell us what you’d like, for example “2 sourdough loaves”.'; }
  };
  var labels = { name: 'Your name', phone: 'Phone number', date: 'Pick-up date', items: 'What would you like?' };

  function setError(id, msg) {
    var input = document.getElementById(id), err = document.getElementById(id + '-err');
    var field = input.closest('.field');
    if (msg) {
      err.textContent = msg; err.hidden = false;
      field.classList.add('invalid'); input.setAttribute('aria-invalid', 'true');
    } else {
      err.textContent = ''; err.hidden = true;
      field.classList.remove('invalid'); input.removeAttribute('aria-invalid');
    }
  }

  function validate() {
    var errors = [];
    Object.keys(rules).forEach(function (id) {
      var msg = rules[id](document.getElementById(id).value);
      setError(id, msg);
      if (msg) errors.push({ id: id, msg: msg });
    });
    return errors;
  }

  function showSummary(errors) {
    if (!errors.length) { summary.hidden = true; summary.innerHTML = ''; return; }
    var html = '<p>' + (errors.length === 1 ? 'There is 1 thing to fix:' : 'There are ' + errors.length + ' things to fix:') + '</p><ul>';
    errors.forEach(function (e) {
      html += '<li><a href="#' + e.id + '">' + labels[e.id] + ': ' + e.msg.replace(/</g, '&lt;') + '</a></li>';
    });
    summary.innerHTML = html + '</ul>';
    summary.hidden = false;
  }

  // Re-validate a field once the user leaves it after an error was shown
  Object.keys(rules).forEach(function (id) {
    var el = document.getElementById(id);
    el.addEventListener('blur', function () {
      if (el.closest('.field').classList.contains('invalid')) setError(id, rules[id](el.value));
    });
    el.addEventListener('input', function () {
      if (el.closest('.field').classList.contains('invalid') && !rules[id](el.value)) setError(id, '');
    });
  });

  summary.addEventListener('click', function (e) {
    var a = e.target.closest('a');
    if (!a) return;
    e.preventDefault();
    var t = document.getElementById(a.getAttribute('href').slice(1));
    if (t) { t.focus(); t.scrollIntoView({ block: 'center' }); }
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var errors = validate();
    showSummary(errors);
    if (errors.length) {
      success.hidden = true;
      summary.focus({ preventScroll: true });
      summary.scrollIntoView({ block: 'center' });
      return;
    }
    var name = document.getElementById('name').value.trim();
    var d = parseDate(dateInput.value);
    var when = DAYS[d.getDay()] + ' ' + d.getDate() + '/' + (d.getMonth() + 1);
    success.innerHTML = '';
    var h = document.createElement('h3'); h.textContent = 'Thank you, ' + name + '.';
    var p1 = document.createElement('p'); p1.textContent = 'Your pre-order for pick-up on ' + when + ' is in.';
    var p2 = document.createElement('p'); p2.textContent = 'Demo only: this page isn’t connected to a server yet, so nothing has actually been sent. To place a real order, call 555 0142.';
    var b = document.createElement('button'); b.type = 'button'; b.className = 'btn btn-ghost'; b.textContent = 'Start another order';
    b.addEventListener('click', function () { success.hidden = true; form.hidden = false; document.getElementById('name').focus(); });
    success.append(h, p1, p2, b);
    success.hidden = false;
    form.reset();
    form.hidden = true;
    success.focus({ preventScroll: true });
    success.scrollIntoView({ block: 'center' });
  });
})();
