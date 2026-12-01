(function () {
  var form = document.getElementById('order-form');
  var summary = document.getElementById('error-summary');
  var success = document.getElementById('success');
  var dateInput = document.getElementById('date');

  function iso(d) {
    var m = String(d.getMonth() + 1).padStart(2, '0');
    var day = String(d.getDate()).padStart(2, '0');
    return d.getFullYear() + '-' + m + '-' + day;
  }
  // Earliest date: tomorrow, or the day after once it is past 18:00 (device clock).
  function earliest() {
    var now = new Date();
    var d = new Date(now.getFullYear(), now.getMonth(), now.getDate() + (now.getHours() >= 18 ? 2 : 1));
    return d;
  }
  dateInput.min = iso(earliest());

  function parseDate(v) {
    var p = v.split('-');
    return new Date(+p[0], +p[1] - 1, +p[2]);
  }

  var checks = [
    { id: 'name', label: 'Your name', test: function (v) {
        return v.trim() ? '' : 'Please tell us your name.'; } },
    { id: 'phone', label: 'Phone number', test: function (v) {
        if (!v.trim()) return 'Please enter a phone number so we can reach you.';
        var digits = v.replace(/\D/g, '');
        if (digits.length < 7 || /[^\d\s+()\-.]/.test(v)) return 'That phone number does not look right. Please use digits only, for example 555 0142.';
        return ''; } },
    { id: 'date', label: 'Pick-up date', test: function (v) {
        if (!v) return 'Please choose a pick-up date.';
        var d = parseDate(v);
        if (isNaN(d)) return 'Please choose a valid date.';
        if (d.getDay() === 1) return 'We are closed on Mondays. Please choose Tuesday to Sunday.';
        if (d < earliest()) return 'Pre-orders close at 18:00 the day before. Please choose a later date.';
        return ''; } },
    { id: 'items', label: 'What would you like', test: function (v) {
        return v.trim() ? '' : 'Please tell us what you would like, for example 1 sourdough loaf.'; } }
  ];

  function setError(id, msg) {
    var input = document.getElementById(id);
    var out = document.getElementById(id + '-err');
    if (msg) {
      out.textContent = msg; out.hidden = false;
      input.setAttribute('aria-invalid', 'true');
    } else {
      out.textContent = ''; out.hidden = true;
      input.removeAttribute('aria-invalid');
    }
  }

  checks.forEach(function (c) {
    document.getElementById(c.id).addEventListener('blur', function () {
      if (this.value || this.hasAttribute('aria-invalid')) setError(c.id, c.test(this.value));
    });
    document.getElementById(c.id).addEventListener('input', function () {
      if (this.hasAttribute('aria-invalid') && !c.test(this.value)) setError(c.id, '');
    });
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    success.hidden = true;
    var problems = [];
    checks.forEach(function (c) {
      var msg = c.test(document.getElementById(c.id).value);
      setError(c.id, msg);
      if (msg) problems.push({ id: c.id, text: c.label + ': ' + msg });
    });

    if (problems.length) {
      summary.innerHTML = '';
      var p = document.createElement('p');
      p.style.margin = '0 0 .5rem';
      p.textContent = problems.length === 1 ? 'One thing to fix before sending:' : problems.length + ' things to fix before sending:';
      var ul = document.createElement('ul');
      problems.forEach(function (pr) {
        var li = document.createElement('li');
        var a = document.createElement('a');
        a.href = '#' + pr.id; a.textContent = pr.text;
        a.addEventListener('click', function (ev) { ev.preventDefault(); document.getElementById(pr.id).focus(); });
        li.appendChild(a); ul.appendChild(li);
      });
      summary.appendChild(p); summary.appendChild(ul);
      summary.hidden = false;
      document.getElementById(problems[0].id).focus();
      return;
    }

    summary.hidden = true;
    var name = document.getElementById('name').value.trim();
    var d = parseDate(dateInput.value);
    var nice = d.toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' });
    success.innerHTML = '';
    var h = document.createElement('h3'); h.textContent = 'Thank you, ' + name + '!';
    var p1 = document.createElement('p'); p1.textContent = 'Your pre-order for pick-up on ' + nice + ' has been received (demonstration only: nothing was sent).';
    var p2 = document.createElement('p'); p2.textContent = 'Need to change something? Call us on 555 0142.';
    success.appendChild(h); success.appendChild(p1); success.appendChild(p2);
    success.hidden = false;
    form.reset();
    success.focus();
    success.scrollIntoView({ block: 'center' });
  });
})();
