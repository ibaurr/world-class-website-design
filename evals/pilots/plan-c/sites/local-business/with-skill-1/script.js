(function () {
  'use strict';

  /* Reveal on scroll (content is visible without JS or with reduced motion) */
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('in'); });
  }

  /* Pre-order form (simulated: nothing is sent anywhere) */
  var form = document.getElementById('preorder-form');
  var summary = document.getElementById('error-summary');
  var list = document.getElementById('error-list');
  var success = document.getElementById('success');
  var dateInput = document.getElementById('date');

  function iso(d) {
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  }
  /* Orders close 18:00 the day before. Uses the visitor's clock. */
  function earliest() {
    var now = new Date();
    var d = new Date(now.getFullYear(), now.getMonth(), now.getDate() + (now.getHours() >= 18 ? 2 : 1));
    return d;
  }
  function parseISO(v) { var p = v.split('-'); return new Date(+p[0], +p[1] - 1, +p[2]); }
  function pretty(d) { return d.toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' }); }
  dateInput.min = iso(earliest());

  var rules = {
    name: function (v) { return v.trim() ? '' : 'Please tell us your name, so we know who to hand the bread to.'; },
    phone: function (v) {
      if (!v.trim()) return 'Please add a phone number we can reach you on.';
      if (v.replace(/\D/g, '').length < 7) return 'That phone number looks too short. Try something like 555 0142.';
      return '';
    },
    date: function (v) {
      if (!v) return 'Please choose a pick-up date.';
      var d = parseISO(v);
      if (isNaN(d)) return 'Please choose a pick-up date, for example by tapping the calendar.';
      if (d.getDay() === 1) return 'We’re closed on Mondays. Please pick a day from Tuesday to Sunday.';
      var e = earliest();
      if (d < e) return 'Pre-orders close at 18:00 the day before. The earliest date available now is ' + pretty(e) + '.';
      return '';
    },
    items: function (v) { return v.trim() ? '' : 'Please tell us what you’d like, for example: 1 sourdough loaf, 2 cardamom buns.'; }
  };
  var labels = { name: 'Your name', phone: 'Phone number', date: 'Pick-up date', items: 'What would you like?' };

  function setError(id, msg) {
    var input = document.getElementById(id), out = document.getElementById(id + '-err');
    if (msg) { out.textContent = msg; out.hidden = false; input.setAttribute('aria-invalid', 'true'); }
    else { out.textContent = ''; out.hidden = true; input.removeAttribute('aria-invalid'); }
  }

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var problems = [];
    Object.keys(rules).forEach(function (id) {
      var msg = rules[id](document.getElementById(id).value);
      setError(id, msg);
      if (msg) problems.push({ id: id, msg: msg });
    });
    if (problems.length) {
      list.textContent = '';
      problems.forEach(function (p) {
        var li = document.createElement('li'), a = document.createElement('a');
        a.href = '#' + p.id; a.textContent = labels[p.id] + ': ' + p.msg;
        a.addEventListener('click', function (e) { e.preventDefault(); document.getElementById(p.id).focus(); });
        li.appendChild(a); list.appendChild(li);
      });
      summary.hidden = false;
      summary.focus();
      summary.scrollIntoView({ block: 'center' });
      return;
    }
    summary.hidden = true;
    document.getElementById('s-name').textContent = form.name.value.trim();
    document.getElementById('s-date').textContent = pretty(parseISO(form.date.value));
    var note = form.note.value.trim();
    document.getElementById('s-items').textContent = form.items.value.trim() + (note ? '\n\nNote: ' + note : '');
    form.hidden = true;
    success.hidden = false;
    success.focus();
    success.scrollIntoView({ block: 'center' });
  });

  /* Clear an error as soon as the field becomes valid */
  Object.keys(rules).forEach(function (id) {
    var el = document.getElementById(id);
    el.addEventListener('input', function () {
      if (el.getAttribute('aria-invalid') === 'true' && !rules[id](el.value)) setError(id, '');
    });
    el.addEventListener('change', function () {
      if (el.getAttribute('aria-invalid') === 'true') setError(id, rules[id](el.value));
    });
  });

  document.getElementById('again').addEventListener('click', function () {
    form.reset(); dateInput.min = iso(earliest());
    success.hidden = true; form.hidden = false;
    document.getElementById('name').focus();
  });
})();
