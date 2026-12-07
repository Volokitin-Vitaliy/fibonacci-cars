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

/* Obsidian page: motion and interactivity. Everything is optional: without JS the page
   reads as a normal document, and with "reduce motion" numbers are shown at once. */
(function () {
  'use strict';
  var root = document.querySelector('[data-obsidian]');
  if (!root || !('IntersectionObserver' in window)) return;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var finePointer = window.matchMedia('(hover: hover) and (pointer: fine)').matches;

  function onView(els, cb, options) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { cb(e.target); if (!(options && options.repeat)) io.unobserve(e.target); } });
    }, options || { threshold: 0.35 });
    Array.prototype.forEach.call(els, function (el) { io.observe(el); });
    return io;
  }

  /* ---- Logo leans towards the pointer (computers) ---- */
  var logo = root.querySelector('[data-ob-tilt]');
  if (logo && finePointer && !reduce) {
    var hero = logo.closest('section');
    hero.addEventListener('pointermove', function (e) {
      var r = hero.getBoundingClientRect();
      var x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
      logo.style.transform = 'perspective(900px) rotateY(' + (x * 10).toFixed(2) + 'deg) rotateX(' + (-y * 8).toFixed(2) + 'deg)';
    });
    hero.addEventListener('pointerleave', function () { logo.style.transform = ''; });
  }

  /* ---- Numbers count up: the first number in the text runs from 0, the rest stays ---- */
  var NUM = /\d[\d\s  ,.]*\d|\d/;
  function countUp(el) {
    var text = el.textContent, m = text.match(NUM);
    if (!m || reduce) return;
    var raw = m[0], before = text.slice(0, m.index), after = text.slice(m.index + raw.length);
    var dec = raw.match(/[.,](\d{1,2})$/), decimals = dec ? dec[1].length : 0, sep = dec ? raw.charAt(raw.length - decimals - 1) : '';
    var intPart = dec ? raw.slice(0, raw.length - decimals - 1) : raw;
    var group = (intPart.match(/[\s  ,.]/) || [''])[0];
    var value = parseFloat(intPart.replace(/[^\d]/g, '') + (dec ? '.' + dec[1] : ''));
    if (!isFinite(value) || value === 0) return;
    function fmt(v) {
      var s = v.toFixed(decimals), parts = s.split('.'), i = parts[0];
      if (group && i.length > 3) i = i.replace(/\B(?=(\d{3})+(?!\d))/g, group);
      return i + (decimals ? sep + parts[1] : '');
    }
    var start = null, dur = 1400;
    el.textContent = before + fmt(0) + after;
    function step(t) {
      if (start === null) start = t;
      var p = Math.min((t - start) / dur, 1), eased = 1 - Math.pow(1 - p, 3);
      el.textContent = before + fmt(value * eased) + after;
      if (p < 1) requestAnimationFrame(step); else el.textContent = text;
    }
    requestAnimationFrame(step);
  }
  onView(root.querySelectorAll('[data-countup]'), countUp, { threshold: 0.6 });

  /* ---- Market growth: two values and their years become two bars ---- */
  root.querySelectorAll('[data-growth]').forEach(function (el) {
    var text = el.textContent;
    if (text.indexOf('→') < 0) return;
    var nums = (text.match(/\d+(?:[.,]\d+)?/g) || []).map(function (n) { return parseFloat(n.replace(',', '.')); });
    var years = nums.filter(function (n) { return n >= 1990 && n <= 2100 && n % 1 === 0; });
    var values = nums.filter(function (n) { return !(n >= 1990 && n <= 2100 && n % 1 === 0); });
    if (values.length < 2 || years.length < 2) return;
    var a = values[0], b = values[1], max = Math.max(a, b);
    var box = document.createElement('div');
    box.className = 'ob-growth';
    box.setAttribute('aria-hidden', 'true');
    [[years[0], a], [years[1], b]].forEach(function (row) {
      box.insertAdjacentHTML('beforeend', '<div class="ob-growth-row"><span>' + row[0] + '</span><span class="ob-growth-bar"><span style="--v:' + (row[1] / max).toFixed(3) + '"></span></span></div>');
    });
    el.parentNode.insertBefore(box, el);
  });
  onView(root.querySelectorAll('.ob-growth, [data-ob-budget], [data-ob-timeline]'), function (el) { el.classList.add('is-on'); }, { threshold: 0.4 });

  /* ---- Story: each line lights up in turn; the suit read-out follows ---- */
  var hud = root.querySelector('[data-ob-hud]');
  var lines = root.querySelectorAll('[data-story-line]');
  var shown = { pulse: 74, hands: 32, outside: -63, oxygen: 40 };
  function tween(key, to) {
    var el = hud.querySelector('[data-hud="' + key + '"]'), from = shown[key];
    shown[key] = to;
    if (reduce) { el.textContent = String(to).replace('-', '−'); return; }
    var start = null;
    (function step(t) {
      if (start === null) start = t;
      var p = Math.min((t - start) / 900, 1), v = Math.round(from + (to - from) * (1 - Math.pow(1 - p, 3)));
      el.textContent = String(v).replace('-', '−');
      if (p < 1) requestAnimationFrame(step);
    })(performance.now());
  }
  function activate(line) {
    var idx = Array.prototype.indexOf.call(lines, line);
    lines.forEach(function (l, k) { l.classList.toggle('is-on', k === idx); l.classList.toggle('is-past', k < idx); });
    if (!hud) return;
    ['pulse', 'hands', 'outside', 'oxygen'].forEach(function (k) { tween(k, parseInt(line.dataset[k], 10)); });
    var alert = line.dataset.state === 'adjusting';
    hud.classList.toggle('is-alert', alert);
    hud.querySelector('[data-hud-state]').textContent = alert ? hud.dataset.labelAdjusting : hud.dataset.labelOk;
    var heart = hud.querySelector('[data-hud-heart]');
    if (heart) heart.style.setProperty('--beat', (60 / parseInt(line.dataset.pulse, 10)).toFixed(2) + 's');
  }
  if (lines.length) {
    onView(lines, activate, { rootMargin: '-45% 0px -45% 0px', repeat: true });
  }

  /* ---- Five systems: the list and the hotspots on the suit stay in sync ---- */
  var systems = root.querySelector('[data-ob-systems]');
  if (systems) {
    var items = systems.querySelectorAll('[data-system]'), count = systems.querySelectorAll('.ob-system').length, current = 0, timer = null;
    function select(i) {
      current = i;
      items.forEach(function (el) {
        var on = +el.dataset.system === i;
        el.classList.toggle('is-on', on);
        if (el.classList.contains('ob-system')) el.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
    }
    items.forEach(function (el) {
      el.addEventListener('click', function () { clearInterval(timer); timer = null; select(+el.dataset.system); });
    });
    // While nobody has touched it, it walks through the systems by itself.
    if (!reduce) onView([systems], function () {
      timer = setInterval(function () { select((current + 1) % count); }, 3500);
    }, { threshold: 0.4 });
  }

  /* ---- Section bar: highlights where you are, shows how far you have read ---- */
  var nav = root.querySelector('[data-ob-nav]');
  if (nav) {
    var links = nav.querySelectorAll('[data-ob-nav-link]'), inner = nav.querySelector('.ob-nav-inner');
    var progress = nav.querySelector('[data-ob-progress]');
    var sections = Array.prototype.map.call(links, function (a) { return document.getElementById(a.dataset.obNavLink); }).filter(Boolean);
    function mark(id) {
      links.forEach(function (a) {
        var on = a.dataset.obNavLink === id;
        if (on && !a.classList.contains('is-on')) {
          var left = a.offsetLeft - (inner.clientWidth - a.offsetWidth) / 2;
          inner.scrollTo({ left: left, behavior: reduce ? 'auto' : 'smooth' });
        }
        a.classList.toggle('is-on', on);
      });
    }
    onView(sections, function (s) { mark(s.id); }, { rootMargin: '-40% 0px -55% 0px', repeat: true });
    var ticking = false;
    function onScroll() {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () {
        var h = document.documentElement.scrollHeight - innerHeight;
        progress.style.transform = 'scaleX(' + (h > 0 ? Math.min(scrollY / h, 1) : 0).toFixed(4) + ')';
        ticking = false;
      });
    }
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  /* ---- Floating "Invest": after the hero, not while the form or the closing is on screen ---- */
  var fab = root.querySelector('[data-ob-fab]');
  if (fab) {
    var heroEl = root.querySelector('.ob-hero'), invest = document.getElementById('invest'), closing = root.querySelector('[data-ob-closing]');
    var state = { hero: true, invest: false, closing: false };
    function update() {
      var show = !state.hero && !state.invest && !state.closing;
      fab.classList.toggle('is-visible', show);
      fab.setAttribute('aria-hidden', show ? 'false' : 'true');
      fab.tabIndex = show ? 0 : -1;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.target === heroEl) state.hero = e.isIntersecting;
        if (e.target === invest) state.invest = e.isIntersecting;
        if (e.target === closing) state.closing = e.isIntersecting;
      });
      update();
    }, { threshold: 0.05 });
    [heroEl, invest, closing].forEach(function (el) { if (el) io.observe(el); });
  }
})();
