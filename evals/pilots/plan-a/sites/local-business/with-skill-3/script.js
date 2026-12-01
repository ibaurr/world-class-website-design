(function () {
  'use strict';
  var DAYS = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
  // opening [open, close] in minutes since midnight, indexed by JS getDay()
  var HOURS = {0:[480,780],1:null,2:[450,960],3:[450,960],4:[450,960],5:[450,960],6:[480,900]};
  var LABEL = {0:'8:00',2:'7:30',3:'7:30',4:'7:30',5:'7:30',6:'8:00'};
  var CLOSE = {0:'13:00',2:'16:00',3:'16:00',4:'16:00',5:'16:00',6:'15:00'};

  /* ---------- Live open/closed status (uses the visitor's device clock) ---------- */
  function updateStatus() {
    var now = new Date(), d = now.getDay(), m = now.getHours() * 60 + now.getMinutes();
    var el = document.getElementById('status'), txt = document.getElementById('status-text');
    var today = document.getElementById('today'), h = HOURS[d], msg, state;
    if (h && m >= h[0] && m < h[1]) { state = 'open'; msg = 'Open now, until ' + CLOSE[d] + ' today.'; }
    else if (h && m < h[0]) { state = 'closed'; msg = 'Closed right now. Opens today at ' + LABEL[d] + '.'; }
    else {
      state = 'closed';
      var n = 1; while (!HOURS[(d + n) % 7]) n++;
      var nd = (d + n) % 7;
      msg = 'Closed right now. Opens ' + (n === 1 ? 'tomorrow' : DAYS[nd]) + ' at ' + LABEL[nd] + '.';
    }
    el.setAttribute('data-state', state);
    txt.textContent = msg;
    today.hidden = false;
    today.textContent = 'Today is ' + DAYS[d] + '. Status is based on your device clock.';
    var rows = document.querySelectorAll('.hours tr[data-days]');
    for (var i = 0; i < rows.length; i++) {
      var on = rows[i].getAttribute('data-days').split(',').indexOf(String(d)) > -1;
      rows[i].classList.toggle('is-today', on);
      if (on) rows[i].setAttribute('aria-current', 'date'); else rows[i].removeAttribute('aria-current');
    }
  }
  updateStatus();
  setInterval(updateStatus, 60000);

  /* ---------- Pre-order form (simulated: nothing is sent anywhere) ---------- */
  var form = document.getElementById('order-form');
  var summary = document.getElementById('error-summary');
  var success = document.getElementById('success');
  var dateInput = document.getElementById('date');

  function iso(dt) {
    var p = function (n) { return (n < 10 ? '0' : '') + n; };
    return dt.getFullYear() + '-' + p(dt.getMonth() + 1) + '-' + p(dt.getDate());
  }
  function setMin() {
    var t = new Date(); t.setDate(t.getDate() + 1);
    dateInput.min = iso(t);
  }
  setMin();

  var checks = {
    name: function (v) { return v.trim() ? '' : 'Please enter your name.'; },
    phone: function (v) {
      v = v.trim();
      if (!v) return 'Please enter a phone number.';
      if (!/^[+()\d\s.-]+$/.test(v) || v.replace(/\D/g, '').length < 7) return 'That phone number doesn’t look right. Use digits only, at least 7 of them.';
      return '';
    },
    date: function (v) {
      if (!v) return 'Please choose a pick-up date.';
      var p = v.split('-'); var dt = new Date(+p[0], +p[1] - 1, +p[2]);
      if (isNaN(dt) || p.length !== 3) return 'Please choose a valid date.';
      var now = new Date(), today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
      if (dt <= today) return 'Pre-orders need to be in by 18:00 the day before, so please pick tomorrow or later.';
      var tomorrow = new Date(today); tomorrow.setDate(tomorrow.getDate() + 1);
      if (+dt === +tomorrow && now.getHours() >= 18) return 'Today’s 18:00 cut-off for tomorrow has passed. Please choose a later day.';
      if (dt.getDay() === 1) return 'We’re closed on Mondays. Please choose another day.';
      return '';
    },
    items: function (v) { return v.trim() ? '' : 'Please tell us what you’d like to order.'; }
  };
  var LABELS = { name: 'Your name', phone: 'Phone number', date: 'Pick-up date', items: 'What would you like?' };

  function showErr(id, msg) {
    var input = document.getElementById(id), err = document.getElementById(id + '-err');
    if (msg) { err.textContent = msg; err.hidden = false; input.setAttribute('aria-invalid', 'true'); }
    else { err.textContent = ''; err.hidden = true; input.removeAttribute('aria-invalid'); }
  }
  Object.keys(checks).forEach(function (id) {
    var input = document.getElementById(id);
    input.addEventListener('blur', function () { if (input.value !== '') showErr(id, checks[id](input.value)); });
    input.addEventListener('input', function () { if (input.hasAttribute('aria-invalid')) showErr(id, checks[id](input.value)); });
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    setMin();
    var problems = [];
    Object.keys(checks).forEach(function (id) {
      var msg = checks[id](document.getElementById(id).value);
      showErr(id, msg);
      if (msg) problems.push({ id: id, msg: msg });
    });
    if (problems.length) {
      summary.innerHTML = '<p>' + (problems.length === 1 ? 'One thing needs fixing:' : problems.length + ' things need fixing:') + '</p><ul></ul>';
      var ul = summary.querySelector('ul');
      problems.forEach(function (p) {
        var li = document.createElement('li'), a = document.createElement('a');
        a.href = '#' + p.id; a.textContent = LABELS[p.id] + ': ' + p.msg;
        a.addEventListener('click', function (ev) { ev.preventDefault(); document.getElementById(p.id).focus(); });
        li.appendChild(a); ul.appendChild(li);
      });
      summary.hidden = false;
      summary.focus();
      return;
    }
    summary.hidden = true;
    var p = dateInput.value.split('-');
    var nice = new Date(+p[0], +p[1] - 1, +p[2]).toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' });
    document.getElementById('s-name').textContent = document.getElementById('name').value.trim();
    document.getElementById('s-body').textContent = 'Your pre-order request for pick-up on ' + nice + ' is in. We’ll call you on ' + document.getElementById('phone').value.trim() + ' if we need to check anything.';
    form.hidden = true; success.hidden = false; success.focus();
  });

  document.getElementById('again').addEventListener('click', function () {
    form.reset();
    Object.keys(checks).forEach(function (id) { showErr(id, ''); });
    success.hidden = true; form.hidden = false;
    document.getElementById('name').focus();
  });
})();
