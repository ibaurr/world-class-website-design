(function () {
  'use strict';
  var form = document.getElementById('preorder-form');
  var dateInput = document.getElementById('date');
  var summary = document.getElementById('error-summary');
  var success = document.getElementById('success');
  var CUTOFF_HOUR = 18; // pre-orders close 18:00 the day before (uses the visitor's device clock)

  function iso(d) {
    var m = String(d.getMonth() + 1).padStart(2, '0');
    var day = String(d.getDate()).padStart(2, '0');
    return d.getFullYear() + '-' + m + '-' + day;
  }
  function parse(s) {
    var p = s.split('-');
    return new Date(+p[0], +p[1] - 1, +p[2]);
  }
  function earliest() {
    var now = new Date();
    var d = new Date(now.getFullYear(), now.getMonth(), now.getDate() + (now.getHours() >= CUTOFF_HOUR ? 2 : 1));
    return d;
  }
  dateInput.min = iso(earliest());

  var rules = {
    name: function (v) { return v.trim() ? '' : 'Please enter your name.'; },
    phone: function (v) {
      if (!v.trim()) return 'Please enter a phone number.';
      if (v.replace(/\D/g, '').length < 7 || /[^\d\s+()\-.]/.test(v)) return 'That phone number doesn’t look right. Please use digits only, for example 555 0142.';
      return '';
    },
    date: function (v) {
      if (!v) return 'Please choose a pick-up date.';
      var d = parse(v);
      if (isNaN(d)) return 'That date doesn’t look right. Please choose a date from the calendar.';
      if (d < earliest()) return 'Pre-orders close at 18:00 the day before. Please choose ' + pretty(earliest()) + ' or later.';
      if (d.getDay() === 1) return 'We’re closed on Mondays. Please choose Tuesday to Sunday.';
      return '';
    },
    items: function (v) { return v.trim() ? '' : 'Please tell us what you’d like to order.'; }
  };
  var labels = { name: 'Your name', phone: 'Phone number', date: 'Pick-up date', items: 'What would you like?' };

  function pretty(d) {
    return d.toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' });
  }

  function setError(id, msg) {
    var input = document.getElementById(id);
    var err = document.getElementById(id + '-error');
    if (msg) {
      err.textContent = msg; err.hidden = false;
      input.setAttribute('aria-invalid', 'true');
    } else {
      err.textContent = ''; err.hidden = true;
      input.removeAttribute('aria-invalid');
    }
  }

  function validate() {
    var problems = [];
    Object.keys(rules).forEach(function (id) {
      var msg = rules[id](document.getElementById(id).value);
      setError(id, msg);
      if (msg) problems.push({ id: id, msg: msg });
    });
    return problems;
  }

  function showSummary(problems) {
    var ul = summary.querySelector('ul');
    ul.textContent = '';
    problems.forEach(function (p) {
      var li = document.createElement('li');
      var a = document.createElement('a');
      a.href = '#' + p.id;
      a.textContent = labels[p.id] + ': ' + p.msg;
      a.addEventListener('click', function (e) { e.preventDefault(); document.getElementById(p.id).focus(); });
      li.appendChild(a); ul.appendChild(li);
    });
    summary.hidden = problems.length === 0;
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    success.hidden = true;
    var problems = validate();
    showSummary(problems);
    if (problems.length) { summary.focus(); return; }

    // Demo only: nothing is sent anywhere. Success is simulated in the browser.
    var name = document.getElementById('name').value.trim();
    var when = pretty(parse(dateInput.value));
    success.textContent = '';
    var s = document.createElement('strong');
    s.textContent = 'Thank you, ' + name + '!';
    success.appendChild(s);
    success.appendChild(document.createTextNode(' Your pre-order for ' + when + ' is in. We’ll see you at 14 Mill Lane.'));
    success.hidden = false;
    form.reset();
    success.focus();
  });

  // Clear a field's error as soon as it becomes valid
  Object.keys(rules).forEach(function (id) {
    var el = document.getElementById(id);
    el.addEventListener('input', function () {
      if (el.getAttribute('aria-invalid') === 'true' && !rules[id](el.value)) setError(id, '');
    });
  });
})();
