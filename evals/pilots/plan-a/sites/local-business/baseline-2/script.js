(function () {
  'use strict';

  // Highlight today's row (uses the visitor's device clock).
  var today = new Date().getDay();
  document.querySelectorAll('.hours tbody tr').forEach(function (tr) {
    if (tr.dataset.days.split(',').indexOf(String(today)) !== -1) {
      tr.classList.add('today');
      tr.querySelector('th').insertAdjacentHTML('beforeend', ' <span class="sr-only">(today)</span>');
      var note = document.getElementById('today-note');
      note.textContent = 'Today: ' + tr.querySelector('td').textContent.replace(/\s*–\s*/, ' to ').replace('Closed', 'we are closed');
      note.hidden = false;
    }
  });

  var form = document.getElementById('order-form');
  var dateInput = document.getElementById('date');
  var summary = document.getElementById('error-summary');
  var success = document.getElementById('success');

  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function tomorrow() { var d = new Date(); d.setDate(d.getDate() + 1); return d; }
  dateInput.min = iso(tomorrow());

  function parseLocal(v) { var p = v.split('-'); return new Date(+p[0], +p[1] - 1, +p[2]); }

  var checks = {
    name: function (v) { return v.trim() ? '' : 'Please enter your name.'; },
    phone: function (v) {
      if (!v.trim()) return 'Please enter a phone number so we can reach you.';
      var digits = v.replace(/\D/g, '');
      return (digits.length < 7 || !/^[\d\s()+\-.]+$/.test(v.trim())) ? 'That phone number doesn’t look right. Please use digits only, for example 555 0142.' : '';
    },
    date: function (v) {
      if (!v) return 'Please choose a pick-up date.';
      var d = parseLocal(v);
      if (isNaN(d)) return 'That date doesn’t look right. Please choose a pick-up date.';
      var now = new Date();
      var startToday = new Date(now.getFullYear(), now.getMonth(), now.getDate());
      if (d <= startToday) return 'Pre-orders need to be in by 18:00 the day before, so please choose tomorrow or later.';
      if (d.getDay() === 1) return 'We’re closed on Mondays. Please choose Tuesday to Sunday.';
      var cutoff = new Date(d.getFullYear(), d.getMonth(), d.getDate() - 1, 18, 0);
      if (now > cutoff) return 'The 18:00 cut-off for that day has passed. Please choose a later date.';
      return '';
    },
    items: function (v) { return v.trim() ? '' : 'Please tell us what you’d like to order.'; }
  };
  var labels = { name: 'Your name', phone: 'Phone number', date: 'Pick-up date', items: 'What would you like?' };

  function show(id, msg) {
    var input = document.getElementById(id), err = document.getElementById(id + '-err');
    if (msg) { err.textContent = msg; err.hidden = false; input.setAttribute('aria-invalid', 'true'); }
    else { err.textContent = ''; err.hidden = true; input.removeAttribute('aria-invalid'); }
  }

  Object.keys(checks).forEach(function (id) {
    var input = document.getElementById(id);
    input.addEventListener('blur', function () { if (input.value || input.hasAttribute('aria-invalid')) show(id, checks[id](input.value)); });
    input.addEventListener('input', function () { if (input.hasAttribute('aria-invalid')) show(id, checks[id](input.value)); });
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    success.hidden = true;
    var problems = [];
    Object.keys(checks).forEach(function (id) {
      var msg = checks[id](document.getElementById(id).value);
      show(id, msg);
      if (msg) problems.push({ id: id, msg: msg });
    });
    if (problems.length) {
      summary.innerHTML = '<strong>Please fix ' + (problems.length === 1 ? 'this' : 'these ' + problems.length) + ' before sending:</strong><ul></ul>';
      var ul = summary.querySelector('ul');
      problems.forEach(function (p) {
        var li = document.createElement('li'), a = document.createElement('a');
        a.href = '#' + p.id; a.textContent = labels[p.id] + ': ' + p.msg;
        a.addEventListener('click', function (ev) { ev.preventDefault(); document.getElementById(p.id).focus(); });
        li.appendChild(a); ul.appendChild(li);
      });
      summary.hidden = false;
      summary.focus();
      return;
    }
    summary.hidden = true;
    var nm = document.getElementById('name').value.trim();
    var when = parseLocal(dateInput.value).toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' });
    success.textContent = '';
    var h = document.createElement('strong'); h.textContent = 'Thank you, ' + nm + '! Your pre-order is in.';
    var p = document.createElement('p'); p.style.margin = '.4rem 0 0';
    p.textContent = 'We’ll have it ready for pick-up on ' + when + '. If anything changes, call us on 555 0142.';
    success.appendChild(h); success.appendChild(p);
    success.hidden = false;
    form.reset();
    success.focus();
    success.scrollIntoView({ block: 'center' });
  });
})();
