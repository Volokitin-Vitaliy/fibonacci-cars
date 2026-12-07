// Obsidian investor form: the contact field hint follows the chosen contact method.
(function () {
  var form = document.querySelector('[data-obsidian-form]');
  if (!form) return;
  var contact = form.querySelector('[name="contact"]');
  var types = { email: ['email', 'email'], phone: ['tel', 'tel'], whatsapp: ['tel', 'tel'], signal: ['tel', 'tel'] };
  function sync(radio) {
    contact.placeholder = radio.getAttribute('data-placeholder') || '';
    var t = types[radio.value] || ['text', 'text'];
    contact.type = t[0];
    contact.setAttribute('inputmode', t[1]);
  }
  form.querySelectorAll('[name="method"]').forEach(function (radio) {
    radio.addEventListener('change', function () { sync(radio); contact.focus(); });
    if (radio.checked) sync(radio);
  });
})();
