(function () {
  var HOURS = { 0:[8,0,13,0], 1:null, 2:[7,30,16,0], 3:[7,30,16,0], 4:[7,30,16,0], 5:[7,30,16,0], 6:[8,0,15,0] };
  var DAYS = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
  var pad = function (n) { return n < 10 ? '0' + n : '' + n; };
  var fmt = function (h, m) { return h + ':' + pad(m); };

  /* ---- open / closed status (uses the visitor's device clock) ---- */
  function updateStatus() {
    var now = new Date(), d = now.getDay(), mins = now.getHours() * 60 + now.getMinutes();
    var box = document.querySelector('.status'), txt = document.getElementById('status-text');
    var sub = document.getElementById('status-sub'), note = document.getElementById('today-note');
    document.querySelectorAll('.hours tr').forEach(function (r) {
      if (+r.dataset.day === d) r.setAttribute('data-today', ''); else r.removeAttribute('data-today');
    });
    var h = HOURS[d], state, line, detail;
    if (h && mins >= h[0] * 60 + h[1] && mins < h[2] * 60 + h[3]) {
      state = 'open'; line = 'Open now';
      detail = 'Today until ' + fmt(h[2], h[3]) + '. Come on in.';
    } else {
      state = 'closed'; line = 'Closed right now';
      if (h && mins < h[0] * 60 + h[1]) detail = 'Opens today at ' + fmt(h[0], h[1]) + '.';
      else {
        for (var i = 1; i <= 7; i++) {
          var nd = (d + i) % 7;
          if (HOURS[nd]) { detail = 'Opens ' + (i === 1 ? 'tomorrow' : DAYS[nd]) + ' at ' + fmt(HOURS[nd][0], HOURS[nd][1]) + '.'; break; }
        }
      }
    }
    box.dataset.state = state; txt.textContent = line; sub.textContent = detail;
    note.textContent = h ? 'Today (' + DAYS[d] + '): ' + fmt(h[0], h[1]) + ' to ' + fmt(h[2], h[3]) + '. Status is based on your device clock.' : 'We are closed on Mondays. Status is based on your device clock.';
  }
  updateStatus(); setInterval(updateStatus, 60000);

  /* ---- pre-order form (simulated, nothing is sent) ---- */
  var form = document.getElementById('order-form');
  var summary = document.getElementById('error-summary'), list = document.getElementById('summary-list');
  var success = document.getElementById('success'), dateEl = document.getElementById('date');

  function iso(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  // Earliest pick-up: tomorrow if before 18:00 today, otherwise the day after.
  function earliest() {
    var d = new Date(); d.setDate(d.getDate() + (d.getHours() >= 18 ? 2 : 1)); d.setHours(0,0,0,0); return d;
  }
  dateEl.min = iso(earliest());

  var rules = {
    name: function (v) { return v.trim() ? '' : 'Enter your name so we know who to hand the bag to.'; },
    phone: function (v) {
      if (!v.trim()) return 'Enter a phone number so we can reach you about your order.';
      var digits = v.replace(/\D/g, '');
      return (digits.length < 6 || /[^\d\s()+\-.]/.test(v)) ? 'Enter a phone number using digits only, for example 555 0142.' : '';
    },
    date: function (v) {
      if (!v) return 'Choose a pick-up date.';
      var p = v.split('-'); var d = new Date(+p[0], +p[1] - 1, +p[2]);
      if (isNaN(d) || p.length !== 3) return 'Enter the date as day, month and year.';
      if (d.getDay() === 1) return 'We are closed on Mondays. Please choose Tuesday to Sunday.';
      var e = earliest();
      if (d < e) return 'Pre-orders close at 18:00 the day before. The earliest date available now is ' + e.toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' }) + '.';
      return '';
    },
    items: function (v) { return v.trim() ? '' : 'Tell us what you would like, for example 2 sourdough loaves.'; }
  };
  var labels = { name: 'Your name', phone: 'Phone number', date: 'Pick-up date', items: 'What you would like' };

  function setError(id, msg) {
    var el = document.getElementById(id), err = document.getElementById(id + '-err');
    if (msg) { el.setAttribute('aria-invalid', 'true'); err.textContent = msg; err.hidden = false; }
    else { el.removeAttribute('aria-invalid'); err.hidden = true; err.textContent = ''; }
  }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var problems = [];
    Object.keys(rules).forEach(function (id) {
      var msg = rules[id](document.getElementById(id).value);
      setError(id, msg);
      if (msg) problems.push([id, msg]);
    });
    if (problems.length) {
      list.innerHTML = '';
      problems.forEach(function (p) {
        var li = document.createElement('li'), a = document.createElement('a');
        a.href = '#' + p[0]; a.textContent = labels[p[0]] + ': ' + p[1];
        a.addEventListener('click', function (ev) { ev.preventDefault(); document.getElementById(p[0]).focus(); });
        li.appendChild(a); list.appendChild(li);
      });
      summary.hidden = false; summary.focus();
      return;
    }
    summary.hidden = true;
    var d = dateEl.value.split('-'), when = new Date(+d[0], +d[1] - 1, +d[2]);
    document.getElementById('success-name').textContent = document.getElementById('name').value.trim();
    document.getElementById('success-detail').textContent = 'Pick-up: ' + when.toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' }) + '. We will call ' + document.getElementById('phone').value.trim() + ' if we have any questions.';
    form.hidden = true; success.hidden = false; success.focus();
  });
  // clear a field's error as soon as it becomes valid
  Object.keys(rules).forEach(function (id) {
    var el = document.getElementById(id);
    el.addEventListener('blur', function () { if (el.value !== '' || el.hasAttribute('aria-invalid')) setError(id, rules[id](el.value)); });
    el.addEventListener('input', function () { if (el.hasAttribute('aria-invalid') && !rules[id](el.value)) setError(id, ''); });
  });
  document.getElementById('again').addEventListener('click', function () {
    form.reset(); success.hidden = true; form.hidden = false; document.getElementById('name').focus();
  });
})();
