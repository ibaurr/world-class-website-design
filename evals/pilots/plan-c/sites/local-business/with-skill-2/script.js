(() => {
  'use strict';
  // Hours: [openHour, closeHour] in decimal hours; null = closed. Keys are Date#getDay().
  const HOURS = {0:[8,13],1:null,2:[7.5,16],3:[7.5,16],4:[7.5,16],5:[7.5,16],6:[8,15]};
  const DAYS = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
  const CUTOFF_HOUR = 18;
  const $ = (s, r = document) => r.querySelector(s);
  const fmtTime = h => { const m = Math.round((h % 1) * 60); return Math.floor(h) + ':' + String(m).padStart(2, '0'); };
  const fmtDate = d => d.toLocaleDateString('en-GB', {weekday:'long', day:'numeric', month:'long'});
  const pad = n => String(n).padStart(2, '0');
  const iso = d => `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`;

  /* ---------- Open / closed status (uses the visitor's device clock) ---------- */
  function updateStatus() {
    const now = new Date(), day = now.getDay(), h = now.getHours() + now.getMinutes() / 60;
    const status = $('#status'), text = $('#status-text'), note = $('#status-note');
    const today = HOURS[day];
    let open = false, msg;
    if (today && h >= today[0] && h < today[1]) { open = true; msg = `Open now, until ${fmtTime(today[1])}`; }
    else if (today && h < today[0]) msg = `Closed now, opens today at ${fmtTime(today[0])}`;
    else {
      let n = 1; while (!HOURS[(day + n) % 7]) n++;
      const nd = (day + n) % 7;
      msg = `Closed now, opens ${n === 1 ? 'tomorrow' : DAYS[nd]} at ${fmtTime(HOURS[nd][0])}`;
    }
    status.classList.toggle('is-open', open);
    text.textContent = msg;
    note.textContent = 'Based on your device clock. Full hours are below.';
    document.querySelectorAll('.hours tr').forEach(r => r.classList.toggle('today-row', r.dataset.day === String(day)));
  }
  updateStatus(); setInterval(updateStatus, 60000);

  /* ---------- Earliest pick-up date ---------- */
  function earliestDate() {
    const d = new Date(); d.setHours(0,0,0,0);
    d.setDate(d.getDate() + (new Date().getHours() >= CUTOFF_HOUR ? 2 : 1));
    while (!HOURS[d.getDay()]) d.setDate(d.getDate() + 1);
    return d;
  }
  const dateInput = $('#date');
  dateInput.min = iso(earliestDate());

  /* ---------- Menu "Add" buttons ---------- */
  const items = $('#items'), live = $('#live');
  document.querySelectorAll('.add').forEach(btn => btn.addEventListener('click', () => {
    const name = btn.dataset.item;
    const lines = items.value.split('\n').filter(l => l.trim());
    const re = new RegExp('^(\\d+)\\s*x\\s*' + name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '$', 'i');
    let found = false, qty = 1;
    const out = lines.map(l => { const m = l.trim().match(re); if (m) { found = true; qty = +m[1] + 1; return `${qty} x ${name}`; } return l; });
    if (!found) out.push(`1 x ${name}`);
    items.value = out.join('\n');
    clearError('items');
    live.textContent = `${name} added to your pre-order list. Quantity ${qty}.`;
    btn.classList.add('added'); btn.textContent = 'Added';
    setTimeout(() => { btn.classList.remove('added'); btn.textContent = 'Add'; }, 1500);
  }));

  /* ---------- Form validation ---------- */
  const form = $('#preorder-form'), summary = $('#form-summary'), success = $('#form-success');
  const fields = {
    name:  { el: $('#name'),  check: v => v.trim() ? '' : 'Enter your name so we know who the order is for.' },
    phone: { el: $('#phone'), check: v => {
      if (!v.trim()) return 'Enter a phone number so we can reach you about your order.';
      if (!/^[+\d][\d\s()+-]*$/.test(v.trim()) || v.replace(/\D/g, '').length < 7) return 'That phone number looks incomplete. Use digits only, at least 7 of them.';
      return ''; } },
    date:  { el: dateInput, check: v => {
      if (!v) return 'Choose a pick-up date.';
      const [y, m, dd] = v.split('-').map(Number), d = new Date(y, m - 1, dd);
      if (isNaN(d) || !y) return 'That date is not valid. Choose a pick-up date from the calendar.';
      if (!HOURS[d.getDay()]) return 'We are closed on Mondays. Choose a Tuesday to Sunday.';
      const e = earliestDate();
      if (d < e) return `Pre-orders close at 18:00 the day before. The earliest pick-up date available now is ${fmtDate(e)}.`;
      return ''; } },
    items: { el: items, check: v => v.trim() ? '' : 'Tell us what you would like, for example 2 x Sourdough loaf.' }
  };
  function showError(key, msg) {
    const f = fields[key], p = $('#' + key + '-error');
    p.textContent = msg; p.hidden = false; f.el.setAttribute('aria-invalid', 'true');
  }
  function clearError(key) {
    const f = fields[key], p = $('#' + key + '-error');
    p.hidden = true; p.textContent = ''; f.el.removeAttribute('aria-invalid');
  }
  Object.entries(fields).forEach(([k, f]) => {
    f.el.addEventListener('blur', () => { if (f.el.value || f.el.getAttribute('aria-invalid')) { const m = f.check(f.el.value); m ? showError(k, m) : clearError(k); } });
    f.el.addEventListener('input', () => { if (f.el.getAttribute('aria-invalid') && !f.check(f.el.value)) clearError(k); });
  });

  form.addEventListener('submit', e => {
    e.preventDefault();
    const errors = [];
    Object.entries(fields).forEach(([k, f]) => { const m = f.check(f.el.value); if (m) { showError(k, m); errors.push([k, m]); } else clearError(k); });
    if (errors.length) {
      const labels = {name:'Your name', phone:'Phone number', date:'Pick-up date', items:'What would you like?'};
      summary.innerHTML = `<h3>${errors.length === 1 ? '1 thing needs' : errors.length + ' things need'} fixing</h3><ul>` +
        errors.map(([k, m]) => `<li><a href="#${k}">${labels[k]}</a>: ${m}</li>`).join('') + '</ul>';
      summary.hidden = false; summary.focus();
      summary.querySelectorAll('a').forEach(a => a.addEventListener('click', ev => { ev.preventDefault(); $(a.getAttribute('href')).focus(); }));
      return;
    }
    summary.hidden = true; summary.innerHTML = '';
    const d = fields.date.el.value.split('-').map(Number), when = fmtDate(new Date(d[0], d[1] - 1, d[2]));
    const note = $('#note').value.trim();
    const esc = s => s.replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    success.innerHTML = `<h3>Thank you, ${esc(fields.name.el.value.trim())}.</h3>
      <p>Your pre-order is noted for pick-up on <strong>${when}</strong> at 14 Mill Lane.</p>
      <dl><dt>Your order</dt><dd>${esc(items.value.trim())}</dd>
      <dt>We have your number as</dt><dd>${esc(fields.phone.el.value.trim())}</dd>${note ? `<dt>Your note</dt><dd>${esc(note)}</dd>` : ''}</dl>
      <p class="small muted">Demo only: this page does not send anything anywhere yet. To really order, call <a href="tel:5550142">555 0142</a>.</p>
      <button type="button" class="btn btn-ghost" id="again">Make another pre-order</button>`;
    form.hidden = true; success.hidden = false; success.focus();
    $('#again').addEventListener('click', () => { form.reset(); form.hidden = false; success.hidden = true; $('#name').focus(); });
  });
})();
