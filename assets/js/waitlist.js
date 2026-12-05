// Waitlist form: sends the answers to Spectrum Arch's Google Form.
// The Google Ads lead conversion is recorded only after the answers are sent.
(function () {
  var form = document.getElementById('waitlist-form');
  if (!form) return;
  var err = document.getElementById('wl-error');
  var done = document.getElementById('wl-done');
  var button = form.querySelector('button[type="submit"]');
  var FORM_URL = 'https://docs.google.com/forms/d/e/1FAIpQLScoBqrcrD-N_0Dlcu8279NkyjwIMmE_Z3_pduvF6tMeBJdBxw/formResponse';
  var FIELDS = {
    'wl-name': 'entry.372025402',
    'wl-email': 'entry.1670119674',
    'wl-phone': 'entry.505475038',
    'wl-role': 'entry.1686275599',
    'wl-county': 'entry.1493735203',
    'wl-age': 'entry.1031301355',
    'wl-eligible': 'entry.645804857',
    'wl-sd': 'entry.2067669947',
    'wl-when': 'entry.1064811888',
    'wl-contact': 'entry.51676493',
    'wl-lang': 'entry.636540142',
    'wl-notes': 'entry.1362868910'
  };
  var CONSENT_ENTRY = 'entry.1285842275';
  var sending = false;

  function val(id) { var el = document.getElementById(id); return el ? el.value.trim() : ''; }

  function showError(html) {
    err.innerHTML = html;
    err.hidden = false;
    err.focus && err.focus();
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (sending) return;
    var problems = [];
    if (!val('wl-name')) problems.push('your name');
    var email = val('wl-email');
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) problems.push('a valid email address');
    if (!val('wl-county')) problems.push('your county');
    if (!document.getElementById('wl-consent').checked) problems.push('the agreement checkbox');
    if (problems.length) {
      err.textContent = 'Please fill in: ' + problems.join(', ') + '.';
      err.hidden = false;
      err.focus && err.focus();
      return;
    }
    err.hidden = true;

    var data = new URLSearchParams();
    Object.keys(FIELDS).forEach(function (id) { data.append(FIELDS[id], val(id)); });
    data.append(CONSENT_ENTRY, 'Yes');

    sending = true;
    if (button) { button.disabled = true; button.textContent = 'Sending...'; }

    fetch(FORM_URL, {
      method: 'POST',
      mode: 'no-cors',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: data.toString()
    }).then(function () {
      if (window.saTrack) window.saTrack('waitlist_request', { county: val('wl-county') });
      form.reset();
      if (button) button.style.display = 'none';
      done.hidden = false;
      done.focus();
    }).catch(function () {
      sending = false;
      if (button) { button.disabled = false; button.textContent = 'Join the waitlist'; }
      showError('We couldn\'t send your request. Please try again, or email <a href="mailto:info@spectrumarch.org">info@spectrumarch.org</a> or call <a href="tel:+13179910361">317-991-0361</a>.');
    });
  });
})();
