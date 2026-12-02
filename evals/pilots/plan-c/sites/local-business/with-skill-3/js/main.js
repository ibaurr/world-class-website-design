(function () {
  'use strict';
  // Opening hours: [open, close] in minutes after midnight, keyed by Date#getDay() (0 = Sunday).
  var H = { 0: [480, 780], 1: null, 2: [450, 960], 3: [450, 960], 4: [450, 960], 5: [450, 960], 6: [480, 900] };
  var DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  function fmt(m) { var h = Math.floor(m / 60), mm = m % 60; return h + ':' + (mm < 10 ? '0' : '') + mm; }

  /* ---- Open / closed status (uses the visitor's device clock) ---- */
  function updateStatus() {
    var now = new Date(), d = now.getDay(), mins = now.getHours() * 60 + now.getMinutes();
    var el = document.getElementById('status'), msg, open = false, t = H[d];
    if (t && mins >= t[0] && mins < t[1]) { open = true; msg = 'Open now, until ' + fmt(t[1]); }
    else if (t && mins < t[0]) { msg = 'Opens today at ' + fmt(t[0]); }
    else {
      var n = 1, nd;
      for (; n <= 7; n++) { nd = (d + n) % 7; if (H[nd]) break; }
      msg = 'Closed now. Opens ' + (n === 1 ? 'tomorrow' : DAYS[nd]) + ' at ' + fmt(H[nd][0]);
    }
    el.className = 'status' + (open ? ' open' : '');
    el.textContent = '';
    var dot = document.createElement('span'); dot.className = 'dot'; dot.setAttribute('aria-hidden', 'true');
    el.appendChild(dot); el.appendChild(document.createTextNode(msg));
    Array.prototype.forEach.call(document.querySelectorAll('.hours tbody tr'), function (tr) {
      tr.classList.toggle('today-row', tr.getAttribute('data-days').split(',').indexOf(String(d)) > -1);
    });
    var note = document.getElementById('today-note');
    note.hidden = false;
    note.textContent = t ? 'Today, ' + DAYS[d] + ': ' + fmt(t[0]) + ' to ' + fmt(t[1]) + '.' : 'Today, Monday, we are closed.';
  }
  updateStatus(); setInterval(updateStatus, 60000);

  /* ---- Pre-order form (simulated: nothing is sent) ---- */
  var form = document.getElementById('preorder-form');
  var success = document.getElementById('success');
  var summary = document.getElementById('form-status');
  var dateInput = document.getElementById('date');
  form.noValidate = true; // we show our own messages; without JS the browser's native validation still applies

  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function iso(dt) { return dt.getFullYear() + '-' + pad(dt.getMonth() + 1) + '-' + pad(dt.getDate()); }
  function setMin() { var t = new Date(); t.setDate(t.getDate() + 1); dateInput.min = iso(t); }
  setMin();

  function parseISO(v) { var p = v.split('-'); return new Date(+p[0], +p[1] - 1, +p[2]); }

  var rules = {
    name: function (v) { return v.trim() ? '' : 'Please tell us your name so we know who to look out for.'; },
    phone: function (v) {
      if (!v.trim()) return 'Please give us a phone number in case we need to reach you.';
      return v.replace(/\D/g, '').length >= 7 ? '' : 'That phone number looks too short. Please check it.';
    },
    date: function (v) {
      if (!v) return 'Please choose your pick-up date.';
      var d = parseISO(v); if (isNaN(d)) return 'Please choose a valid date.';
      var now = new Date(), today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
      var diff = Math.round((d - today) / 864e5);
      if (diff < 0) return 'That date has already passed. Please choose today or a later date.';
      if (d.getDay() === 1) return 'We are closed on Mondays. Please choose Tuesday to Sunday.';
      if (diff === 0) return 'Pre-orders close at 18:00 the day before. Please choose tomorrow or later, or call us on 555 0142.';
      if (diff === 1 && now.getHours() >= 18) return 'Pre-orders for tomorrow closed at 18:00 today. Please pick a later day, or call us on 555 0142.';
      return '';
    },
    items: function (v) { return v.trim() ? '' : 'Please tell us what you would like, for example "one sourdough loaf".'; }
  };

  function setError(id, msg) {
    var input = document.getElementById(id), err = document.getElementById(id + '-err');
    if (msg) { err.textContent = msg; err.hidden = false; input.setAttribute('aria-invalid', 'true'); }
    else { err.textContent = ''; err.hidden = true; input.removeAttribute('aria-invalid'); }
    return !msg;
  }
  Object.keys(rules).forEach(function (id) {
    var input = document.getElementById(id);
    input.addEventListener('blur', function () { if (input.value || input.hasAttribute('aria-invalid')) setError(id, rules[id](input.value)); });
    input.addEventListener('input', function () { if (input.hasAttribute('aria-invalid')) setError(id, rules[id](input.value)); });
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault(); setMin();
    var first = null, count = 0;
    Object.keys(rules).forEach(function (id) {
      var ok = setError(id, rules[id](document.getElementById(id).value));
      if (!ok) { count++; if (!first) first = id; }
    });
    if (first) {
      summary.textContent = count === 1 ? 'One thing needs fixing before we can send this.' : count + ' things need fixing before we can send this.';
      document.getElementById(first).focus();
      return;
    }
    summary.textContent = '';
    var d = parseISO(dateInput.value);
    document.getElementById('s-name').textContent = document.getElementById('name').value.trim();
    document.getElementById('s-phone').textContent = document.getElementById('phone').value.trim();
    document.getElementById('s-items').textContent = document.getElementById('items').value.trim();
    document.getElementById('s-date').textContent = DAYS[d.getDay()] + ' ' + d.getDate() + '/' + (d.getMonth() + 1) + '/' + d.getFullYear();
    form.hidden = true; success.hidden = false; success.focus();
  });

  document.getElementById('again').addEventListener('click', function () {
    form.reset(); form.hidden = false; success.hidden = true;
    document.getElementById('name').focus();
  });
})();
