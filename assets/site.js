// Mobile menu
(function () {
  var btn = document.querySelector('.menu-btn');
  var nav = document.getElementById('nav');
  if (!btn || !nav) return;
  btn.addEventListener('click', function () {
    var open = nav.classList.toggle('open');
    btn.setAttribute('aria-expanded', open);
  });
})();

// Lead forms: send via Web3Forms when a key is configured, otherwise hand off to WhatsApp.
document.querySelectorAll('.lead-form').forEach(function (form) {
  var status = form.querySelector('.form-status');
  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var d = form.dataset;
    var data = Object.fromEntries(new FormData(form));
    if (data.botcheck) return;

    if (!d.key) {
      var lines = [d.waText, '', data.name, data.email, data.phone, data.subject, data.message]
        .filter(function (x) { return x !== undefined && x !== ''; });
      window.location.href = 'https://wa.me/' + d.wa + '?text=' + encodeURIComponent(lines.join('\n'));
      return;
    }

    var btn = form.querySelector('button[type=submit]');
    btn.disabled = true;
    status.textContent = d.sending;
    data.access_key = d.key;
    data.from_name = 'Website (' + d.source + ')';
    if (!data.subject) data.subject = 'New website enquiry (' + d.source + ')';
    fetch('https://api.web3forms.com/submit', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify(data)
    })
      .then(function (r) { return r.json(); })
      .then(function (r) {
        if (!r.success) throw new Error(r.message);
        form.reset();
        status.textContent = d.ok;
      })
      .catch(function () { status.textContent = d.err; })
      .finally(function () { btn.disabled = false; });
  });
});

// Services carousel arrows
document.querySelectorAll('.carousel').forEach(function (c) {
  var track = c.querySelector('.track');
  var prev = c.querySelector('.prev');
  var next = c.querySelector('.next');
  function step() { var s = track.querySelector('.slide'); return s ? s.offsetWidth + parseFloat(getComputedStyle(track).columnGap || 0) : 300; }
  function update() {
    prev.disabled = track.scrollLeft < 5;
    next.disabled = track.scrollLeft + track.clientWidth > track.scrollWidth - 5;
  }
  prev.addEventListener('click', function () { track.scrollBy({ left: -step(), behavior: 'smooth' }); });
  next.addEventListener('click', function () { track.scrollBy({ left: step(), behavior: 'smooth' }); });
  track.addEventListener('scroll', update, { passive: true });
  window.addEventListener('resize', update);
  update();
});
