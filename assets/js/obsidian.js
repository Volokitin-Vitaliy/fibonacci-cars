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
  onView(root.querySelectorAll('.ob-growth, [data-ob-budget], [data-ob-timeline], [data-ob-compare]'), function (el) { el.classList.add('is-on'); }, { threshold: 0.4 });

  /* ---- Story: each line lights up in turn; the suit read-out follows ---- */
  var hud = root.querySelector('[data-ob-hud]');
  var lines = root.querySelectorAll('[data-story-line]');
  var shown = { pulse: 74, hands: 32, outside: -63, oxygen: 90 };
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
    var story = line.closest('section');
    if (story) story.dataset.storm = ['.35', '.6', '1', '.12'][idx] || '.3';  // read by the dust canvas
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
    var caps = systems.querySelectorAll('[data-system-cap]'), tabs = systems.querySelector('[data-ob-sys-tabs]');
    function select(i) {
      current = i;
      items.forEach(function (el) {
        var on = +el.dataset.system === i;
        el.classList.toggle('is-on', on);
        if (el.hasAttribute('aria-pressed')) el.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      caps.forEach(function (el) { el.classList.toggle('is-on', +el.dataset.systemCap === i); });
      // keep the chosen name visible in the scrollable row (horizontally only, the page stays put)
      var tab = tabs && tabs.querySelector('[data-system="' + i + '"]');
      if (tab && tabs.scrollWidth > tabs.clientWidth) {
        tabs.scrollTo({ left: Math.max(0, tab.offsetLeft - (tabs.clientWidth - tab.offsetWidth) / 2), behavior: reduce ? 'auto' : 'smooth' });
      }
    }
    items.forEach(function (el) {
      el.addEventListener('click', function () { clearInterval(timer); timer = null; select(+el.dataset.system); });
    });
    // On computers, while nobody has touched it, it walks through the systems by itself.
    // Not on phones: the row of names would slide away under the finger.
    if (!reduce && window.matchMedia('(min-width: 1024px)').matches) onView([systems], function () {
      timer = setInterval(function () { select((current + 1) % count); }, 3500);
    }, { threshold: 0.4 });
  }

  /* ---- Sections: the rail (computers) and the jump button (phones) follow the page ---- */
  var nav = root.querySelector('[data-ob-nav]');
  if (nav) {
    var navLinks = root.querySelectorAll('[data-ob-nav-link]');
    var order = Array.prototype.map.call(nav.querySelectorAll('[data-ob-nav-link]'), function (a) { return a.dataset.obNavLink; });
    var progress = nav.querySelector('[data-ob-progress]'), ring = root.querySelector('[data-ob-ring]');
    var jumpBtn = root.querySelector('[data-ob-jump-btn]'), jumpList = root.querySelector('[data-ob-jump-list]');
    var jumpLabel = root.querySelector('[data-ob-jump-label]');
    var sections = order.map(function (id) { return document.getElementById(id); }).filter(Boolean);
    function mark(id) {
      var idx = order.indexOf(id);
      navLinks.forEach(function (a) {
        var k = order.indexOf(a.dataset.obNavLink);
        a.classList.toggle('is-on', k === idx);
        a.classList.toggle('is-done', k < idx);
        if (k === idx) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
      });
      var current = nav.querySelector('[data-ob-nav-link="' + id + '"] .ob-rail-label');
      if (jumpLabel && current) jumpLabel.textContent = current.textContent;
    }
    onView(sections, function (s) { mark(s.id); }, { rootMargin: '-40% 0px -55% 0px', repeat: true });
    var ticking = false;
    function onScroll() {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () {
        var h = document.documentElement.scrollHeight - innerHeight, p = h > 0 ? Math.min(scrollY / h, 1) : 0;
        if (progress) progress.style.transform = 'scaleY(' + p.toFixed(4) + ')';
        if (ring) ring.style.strokeDashoffset = (97.4 * (1 - p)).toFixed(2);
        ticking = false;
      });
    }
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
    if (jumpBtn && jumpList) {
      function setOpen(open) { jumpList.hidden = !open; jumpBtn.setAttribute('aria-expanded', open ? 'true' : 'false'); }
      jumpBtn.addEventListener('click', function () { setOpen(jumpList.hidden); });
      jumpList.addEventListener('click', function (e) { if (e.target.closest('a')) setOpen(false); });
      document.addEventListener('click', function (e) { if (!e.target.closest('[data-ob-jump]')) setOpen(false); });
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setOpen(false); });
    }
  }

  /* ---- After the hero: the section rail / button appear ---- */
  var heroBox = root.querySelector('.ob-hero');
  if (heroBox) new IntersectionObserver(function (entries) {
    root.classList.toggle('is-past-hero', !entries[0].isIntersecting);
  }, { threshold: 0.15 }).observe(heroBox);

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

/* Hero sky: a flight through stars in 3D. On arrival the ship drops out of hyperspace (streaks that
   slow down in under two seconds), then drifts forward; scrolling gives a short push, and on computers
   near stars shift more than far ones under the pointer. Paused off screen; a still sky with "reduce motion". */
(function () {
  var canvas = document.querySelector('[data-ob-stars]');
  if (!canvas || !canvas.getContext) return;
  var ctx = canvas.getContext('2d');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var stars = [], w = 0, h = 0, dpr = 1, running = false, visible = true, raf = 0, last = 0;
  var start = performance.now(), WARP = 1800, CRUISE = 0.035;
  var px = 0, py = 0, tpx = 0, tpy = 0, boost = 0, lastY = window.scrollY;

  function seed(st, z) {
    st.x = (Math.random() * 2 - 1) * w * 0.7; st.y = (Math.random() * 2 - 1) * h * 0.7;
    st.z = z; st.phase = Math.random() * 6.28; st.tw = .5 + Math.random() * 1.5;
    st.tint = Math.random() < .2 ? '200,220,255' : (Math.random() < .06 ? '255,214,170' : '255,255,255');
  }
  function build() {
    var rect = canvas.getBoundingClientRect();
    w = rect.width; h = rect.height;
    dpr = Math.min(window.devicePixelRatio || 1, w > 1100 ? 1.25 : 2);  // tiny dots need no retina canvas on big screens
    canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    var count = Math.round(Math.min(360, Math.max(160, w * h / 3000)));
    stars = [];
    for (var i = 0; i < count; i++) { var st = {}; seed(st, .05 + Math.random() * .95); stars.push(st); }
  }
  function speed(now) {
    if (reduce) return 0;
    var e = (now - start) / WARP;
    var warp = e < 1 ? 2.4 * Math.pow(1 - e, 3) : 0;
    return CRUISE + warp + boost;
  }
  function draw(now) {
    var dt = last ? Math.min((now - last) / 1000, .05) : 0; last = now;
    var v = speed(now), cx = w / 2, cy = h * .46;
    px += (tpx - px) * .06; py += (tpy - py) * .06;
    boost *= .93;
    ctx.clearRect(0, 0, w, h);
    var e = (now - start) / WARP;
    if (!reduce && e < .5) {  // the flash of dropping out of hyperspace
      var g = ctx.createRadialGradient(cx, cy, 0, cx, cy, Math.max(w, h) * .6);
      g.addColorStop(0, 'rgba(190,215,255,' + (.35 * (1 - e * 2)).toFixed(3) + ')'); g.addColorStop(1, 'rgba(190,215,255,0)');
      ctx.globalAlpha = 1; ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    }
    var streak = v > .2, s = now / 1000;
    ctx.lineCap = 'round';
    var lit = streak ? null : [];
    for (var i = 0; i < stars.length; i++) {
      var st = stars[i];
      st.z -= v * dt;
      if (st.z < .03) { seed(st, 1); continue; }
      var k = 1 / st.z, sx = cx + (st.x + px) * k, sy = cy + (st.y + py) * k;
      if (sx < -50 || sx > w + 50 || sy < -50 || sy > h + 50) { seed(st, 1); continue; }
      var near = 1 - st.z, r = .3 + near * near * 1.8;
      var a = Math.min(1, .15 + near * 1.1) * (reduce ? 1 : .72 + .28 * Math.sin(s * st.tw + st.phase));
      if (streak) {  // only while dropping out of hyperspace
        var z2 = st.z + Math.min(v, 1.6) * .07, k2 = 1 / z2;
        ctx.globalAlpha = a; ctx.strokeStyle = 'rgb(' + st.tint + ')'; ctx.lineWidth = Math.max(.6, r);
        ctx.beginPath(); ctx.moveTo(cx + (st.x + px) * k2, cy + (st.y + py) * k2); ctx.lineTo(sx, sy); ctx.stroke();
      } else {
        lit.push(sx, sy, r, a, st.tint);
      }
    }
    if (lit) {
      // a few alpha levels per tint, each drawn in one go: far fewer canvas calls than one per star
      var groups = {};
      for (var j = 0; j < lit.length; j += 5) {
        var key = lit[j + 4] + '|' + Math.round(lit[j + 3] * 6);
        (groups[key] || (groups[key] = [])).push(j);
      }
      for (var key2 in groups) {
        var parts = key2.split('|'), list = groups[key2];
        ctx.fillStyle = 'rgb(' + parts[0] + ')'; ctx.globalAlpha = parts[1] / 6;
        ctx.beginPath();
        for (var q = 0; q < list.length; q++) {
          var m = list[q], R2 = lit[m + 2];
          if (R2 < 1.1) ctx.rect(lit[m] - R2, lit[m + 1] - R2, R2 * 2, R2 * 2);
          else { ctx.moveTo(lit[m] + R2, lit[m + 1]); ctx.arc(lit[m], lit[m + 1], R2, 0, 6.2832); }
        }
        ctx.fill();
        ctx.globalAlpha = parts[1] / 6 * .16; ctx.beginPath();  // soft halo for the nearest
        for (q = 0; q < list.length; q++) {
          m = list[q]; R2 = lit[m + 2];
          if (R2 >= 1.1) { ctx.moveTo(lit[m] + R2 * 3.4, lit[m + 1]); ctx.arc(lit[m], lit[m + 1], R2 * 3.4, 0, 6.2832); }
        }
        ctx.fill();
      }
    }
    ctx.globalAlpha = 1;
  }
  function loop(t) { draw(t); raf = running ? requestAnimationFrame(loop) : 0; }
  function update() {
    var go = visible && !document.hidden && !reduce;
    if (go && !running) { running = true; last = 0; raf = requestAnimationFrame(loop); }
    else if (!go) { running = false; if (raf) cancelAnimationFrame(raf); raf = 0; }
  }

  build(); draw(performance.now());
  if (reduce) { window.addEventListener('resize', function () { build(); draw(0); }); return; }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) { visible = entries[0].isIntersecting; update(); }).observe(canvas);
  }
  document.addEventListener('visibilitychange', update);
  window.addEventListener('scroll', function () {
    var y = window.scrollY, d = Math.abs(y - lastY); lastY = y;
    if (visible) boost = Math.min(.08, boost + d * .0004);
  }, { passive: true });
  if (fine) {
    var hero = canvas.closest('section');
    hero.addEventListener('pointermove', function (e) {
      var r = hero.getBoundingClientRect();
      tpx = -((e.clientX - r.left) / r.width - .5) * 26; tpy = -((e.clientY - r.top) / r.height - .5) * 18;
    });
    hero.addEventListener('pointerleave', function () { tpx = tpy = 0; });
  }
  var lastW = window.innerWidth, timer;
  window.addEventListener('resize', function () {
    clearTimeout(timer);
    timer = setTimeout(function () {
      if (Math.abs(window.innerWidth - lastW) < 2 && Math.abs(canvas.getBoundingClientRect().height - h) < 120) return;  // phone toolbar show/hide
      lastW = window.innerWidth; build();
    }, 150);
  });
  update();
})();

/* Mars behind the final goal: points on a Fibonacci lattice (the golden angle spreads them evenly),
   lit from one side, with polar caps, dark plains, a thin atmosphere and a ship on orbit. */
(function () {
  var canvas = document.querySelector('[data-ob-mars]');
  if (!canvas || !canvas.getContext) return;
  var ctx = canvas.getContext('2d');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var pts = [], w = 0, h = 0, dpr = 1, R = 0, running = false, visible = false, raf = 0, last = 0, rot = 0, orbit = 0;
  var TILT = .44, L = [-.62, .42, .66];  // axial tilt (Mars: 25°) and the light direction
  var ll = Math.hypot(L[0], L[1], L[2]); L = [L[0] / ll, L[1] / ll, L[2] / ll];

  function build() {
    var rect = canvas.getBoundingClientRect();
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    w = rect.width; h = rect.height; R = Math.min(w, h) * .3;
    canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    var n = w < 400 ? 900 : 1700, ga = Math.PI * (3 - Math.sqrt(5));
    pts = [];
    for (var i = 0; i < n; i++) {
      var y = 1 - 2 * (i + .5) / n, r = Math.sqrt(1 - y * y), th = i * ga;
      var x = Math.cos(th) * r, z = Math.sin(th) * r, lat = Math.asin(y), lon = Math.atan2(z, x);
      var alb = .5 + .3 * Math.sin(3 * lon + 1.3) * Math.cos(2 * lat) + .2 * Math.sin(5 * lon - 2 * lat + .7);
      pts.push({ x: x, y: y, z: z, cap: Math.abs(y) > .88, dark: alb < .42 });
    }
  }
  function orbitPoint(a) {  // a tilted ellipse around the planet
    var ox = Math.cos(a) * R * 1.45, oz = Math.sin(a) * R * 1.45, oy = Math.sin(a) * R * .3;
    return [w / 2 + ox, h / 2 - oy, oz];
  }
  function drawOrbit(front) {
    ctx.beginPath();
    for (var i = 0; i <= 120; i++) {
      var p = orbitPoint(i / 120 * 6.2832);
      if ((p[2] > 0) !== front) { ctx.moveTo(p[0], p[1]); continue; }
      ctx.lineTo(p[0], p[1]);
    }
    ctx.strokeStyle = 'rgba(200,220,255,' + (front ? .35 : .12) + ')'; ctx.lineWidth = 1; ctx.stroke();
  }
  function drawShip(front) {
    var p = orbitPoint(orbit);
    if ((p[2] > 0) !== front) return;
    for (var j = 1; j <= 14; j++) {  // the trail
      var q = orbitPoint(orbit - j * .028);
      ctx.globalAlpha = (1 - j / 14) * .55; ctx.fillStyle = '#cfe2ff';
      ctx.beginPath(); ctx.arc(q[0], q[1], 1.6 * (1 - j / 16), 0, 6.2832); ctx.fill();
    }
    ctx.globalAlpha = 1; ctx.fillStyle = '#fff';
    ctx.beginPath(); ctx.arc(p[0], p[1], 2.4, 0, 6.2832); ctx.fill();
    ctx.globalAlpha = .25; ctx.beginPath(); ctx.arc(p[0], p[1], 8, 0, 6.2832); ctx.fill();
    ctx.globalAlpha = 1;
  }
  function draw(now) {
    var dt = last ? Math.min((now - last) / 1000, .05) : 0; last = now;
    rot += dt * .11; orbit += dt * .42;
    var cx = w / 2, cy = h / 2, cr = Math.cos(rot), sr = Math.sin(rot), ct = Math.cos(TILT), stl = Math.sin(TILT);
    ctx.clearRect(0, 0, w, h);
    // atmosphere: a warm glow on the lit side
    var g = ctx.createRadialGradient(cx - R * .25, cy - R * .2, R * .9, cx, cy, R * 1.35);
    g.addColorStop(0, 'rgba(255,125,75,.28)'); g.addColorStop(1, 'rgba(255,120,70,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, R * 1.35, 0, 6.2832); ctx.fill();
    drawOrbit(false); drawShip(false);
    // the body: a dark red sphere lit from the upper left, so the points sit on a solid planet
    var body = ctx.createRadialGradient(cx + L[0] * R * .45, cy - L[1] * R * .45, R * .05, cx, cy, R);
    body.addColorStop(0, '#7a2e18'); body.addColorStop(.55, '#3a140b'); body.addColorStop(1, '#0d0504');
    ctx.fillStyle = body; ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.2832); ctx.fill();
    for (var i = 0; i < pts.length; i++) {
      var p = pts[i];
      var x = p.x * cr - p.z * sr, z1 = p.x * sr + p.z * cr;
      var y = p.y * ct - z1 * stl, z = p.y * stl + z1 * ct;
      if (z < -.05) continue;
      var lit = Math.max(0, x * L[0] + y * L[1] + z * L[2]);
      var b = .22 + .78 * lit, a = (.4 + .6 * z) * b * 1.25, size = (.8 + z * 1.1) * (R / 120);
      ctx.globalAlpha = Math.min(1, a);
      ctx.fillStyle = p.cap ? '#eef3ff' : (p.dark ? '#a8482a' : '#ff8a57');
      ctx.fillRect(cx + x * R - size / 2, cy - y * R - size / 2, size, size);
    }
    ctx.globalAlpha = 1;
    drawOrbit(true); drawShip(true);
  }
  function loop(t) { draw(t); raf = running ? requestAnimationFrame(loop) : 0; }
  function update() {
    var go = visible && !document.hidden && !reduce;
    if (go && !running) { running = true; last = 0; raf = requestAnimationFrame(loop); }
    else if (!go) { running = false; if (raf) cancelAnimationFrame(raf); raf = 0; }
  }
  build(); draw(performance.now());
  if (reduce) return;
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) { visible = entries[0].isIntersecting; update(); }).observe(canvas);
  }
  document.addEventListener('visibilitychange', update);
  var lastW = window.innerWidth;
  window.addEventListener('resize', function () {
    if (Math.abs(window.innerWidth - lastW) < 2) return;
    lastW = window.innerWidth; build(); draw(performance.now());
  });
})();

/* HUD touches: section captions decode, headings catch a beam of light, cards glow under the pointer.
   None of it changes sizes: the decoding copy lies over the real text, the beam is a background. */
(function () {
  var root = document.querySelector('[data-obsidian]');
  if (!root || !('IntersectionObserver' in window)) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var GLYPHS = 'ABCDEFGHJKLMNPQRSTUVWXYZ0123456789#/<>+*';

  function decode(el) {
    var text = el.textContent, color = getComputedStyle(el).color;
    var span = document.createElement('span');
    span.className = 'ob-decode'; span.setAttribute('aria-hidden', 'true'); span.style.color = color;
    el.classList.add('ob-decoding'); el.appendChild(span);
    var t0 = performance.now(), dur = 650 + text.length * 22, frame = 0;
    (function step(now) {
      var p = Math.min(1, (now - t0) / dur), shown = Math.floor(p * text.length * 1.15);
      if (frame++ % 2 === 0) {
        var out = '';
        for (var i = 0; i < text.length; i++) {
          var ch = text.charAt(i);
          out += (i < shown || ch === ' ' || ch === '·') ? ch : GLYPHS.charAt((Math.random() * GLYPHS.length) | 0);
        }
        span.textContent = out;
      }
      if (p < 1) requestAnimationFrame(step);
      else { span.remove(); el.classList.remove('ob-decoding'); }
    })(t0);
  }
  var caps = root.querySelectorAll('.ob-section p[class*="tracking-[0.3em]"]');
  var capIO = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { if (e.isIntersecting) { capIO.unobserve(e.target); decode(e.target); } });
  }, { threshold: 1, rootMargin: '0px 0px -12% 0px' });
  caps.forEach(function (el) { capIO.observe(el); });

  var heads = root.querySelectorAll('h2.font-brand:not(.ob-metal-text)');
  var headIO = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { if (e.isIntersecting) { headIO.unobserve(e.target); e.target.classList.add('is-shone'); } });
  }, { threshold: .9, rootMargin: '0px 0px -15% 0px' });
  heads.forEach(function (h) { h.classList.add('ob-shine'); headIO.observe(h); });

  if (window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    root.addEventListener('pointermove', function (e) {
      var card = e.target.closest && e.target.closest('.ob-card');
      if (!card) return;
      var r = card.getBoundingClientRect();
      card.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      card.style.setProperty('--my', (e.clientY - r.top) + 'px');
    }, { passive: true });
  }
})();

/* Martian dust storm behind the story. Wind streaks and slow clouds of rust-coloured dust; how thick it is
   comes from the story line on screen (data-storm on the section). One canvas the size of the screen that
   sticks while the story scrolls; paused off screen; nothing at all with "reduce motion". */
(function () {
  var canvas = document.querySelector('[data-ob-dust]');
  if (!canvas || !canvas.getContext) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) { canvas.style.display = 'none'; return; }
  var ctx = canvas.getContext('2d'), story = canvas.closest('section');
  var w = 0, h = 0, dpr = 1, motes = [], clouds = [], level = .3, running = false, visible = false, raf = 0, last = 0;

  function mote(m, anywhere) {
    m.x = anywhere ? Math.random() * w : w + Math.random() * 80;
    m.y = Math.random() * h; m.d = .3 + Math.random() * .7;  // depth: nearer motes are faster, longer, brighter
    m.ph = Math.random() * 6.28; return m;
  }
  function build() {
    var r = canvas.getBoundingClientRect();
    w = r.width; h = r.height;
    dpr = Math.min(window.devicePixelRatio || 1, w > 1100 ? 1.25 : 1.5);
    canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    var n = Math.round(Math.min(320, Math.max(120, w * h / 3500)));
    motes = []; for (var i = 0; i < n; i++) motes.push(mote({}, true));
    clouds = []; for (var k = 0; k < 4; k++) clouds.push({ x: Math.random() * w, y: h * (.25 + Math.random() * .7), r: Math.max(w, h) * (.25 + Math.random() * .25), v: 12 + Math.random() * 18 });
  }
  function draw(now) {
    var dt = last ? Math.min((now - last) / 1000, .05) : 0; last = now;
    var target = parseFloat(story.dataset.storm || '.3');
    level += (target - level) * Math.min(1, dt * 1.2);  // the storm builds and settles over a second or two
    ctx.clearRect(0, 0, w, h);
    // haze: the air itself turns rust as the storm thickens
    ctx.globalAlpha = 1;
    ctx.fillStyle = 'rgba(140,62,30,' + (.12 * level).toFixed(3) + ')'; ctx.fillRect(0, 0, w, h);
    // slow clouds
    for (var k = 0; k < clouds.length; k++) {
      var c = clouds[k];
      c.x -= c.v * (.5 + level * 1.5) * dt;
      if (c.x < -c.r) { c.x = w + c.r; c.y = h * (.25 + Math.random() * .7); }
      var g = ctx.createRadialGradient(c.x, c.y, 0, c.x, c.y, c.r);
      g.addColorStop(0, 'rgba(196,104,58,' + (.13 * level).toFixed(3) + ')'); g.addColorStop(1, 'rgba(196,104,58,0)');
      ctx.fillStyle = g; ctx.fillRect(c.x - c.r, c.y - c.r, c.r * 2, c.r * 2);
    }
    // wind streaks, in three brightness bands, each drawn as one path
    var t = now / 1000, wind = 70 + 330 * level, bands = [[], [], []];
    for (var i = 0; i < motes.length; i++) {
      var m = motes[i];
      m.x -= wind * m.d * dt; m.y += Math.sin(t * 1.3 + m.ph) * 8 * dt;
      if (m.x < -60) mote(m, false);
      bands[m.d > .75 ? 2 : (m.d > .5 ? 1 : 0)].push(m);
    }
    ctx.strokeStyle = 'rgb(232,160,112)'; ctx.lineCap = 'round';
    for (var b = 0; b < 3; b++) {
      var list = bands[b]; if (!list.length) continue;
      ctx.globalAlpha = (.1 + b * .12) * (.35 + level * .9);
      ctx.lineWidth = .7 + b * .5;
      ctx.beginPath();
      for (var q = 0; q < list.length; q++) {
        var s = list[q], len = 3 + wind * s.d * .045;
        ctx.moveTo(s.x, s.y); ctx.lineTo(s.x + len, s.y - len * .06);
      }
      ctx.stroke();
    }
    ctx.globalAlpha = 1;
  }
  function loop(t) { draw(t); raf = running ? requestAnimationFrame(loop) : 0; }
  function update() {
    var go = visible && !document.hidden;
    if (go && !running) { running = true; last = 0; raf = requestAnimationFrame(loop); }
    else if (!go) { running = false; if (raf) cancelAnimationFrame(raf); raf = 0; }
  }
  build();
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (e) { visible = e[0].isIntersecting; update(); }).observe(story);
  }
  document.addEventListener('visibilitychange', update);
  var lastW = window.innerWidth;
  window.addEventListener('resize', function () { if (Math.abs(window.innerWidth - lastW) < 2) return; lastW = window.innerWidth; build(); });
})();

/* Film. While the section scrolls past, its frame opens from a card to the whole screen (--p 0 → 1, transform
   only, so it stays smooth). A silent 7-second loop plays inside while it is on screen; the poster stays when motion
   is reduced or the visitor saves data. Upright screens get the 9:16 cut, wide screens the 16:9 cut. */
(function () {
  var cine = document.querySelector('[data-ob-cine]');
  if (!cine) return;
  var frame = cine.querySelector('[data-ob-cine-frame]');
  var loop = cine.querySelector('[data-ob-cine-loop]');
  var info = cine.querySelector('[data-ob-cine-info]');
  var tall = window.matchMedia('(max-aspect-ratio: 1/1)');
  var still = window.matchMedia('(prefers-reduced-motion: reduce)');
  var saveData = navigator.connection && navigator.connection.saveData;
  // Touch screens: no scroll-linked scaling (iOS updates it in steps while the page coasts, so the frame jumps);
  // the frame opens once, on its own, when it comes into view.
  var touch = window.matchMedia('(pointer: coarse)').matches;
  var near = false, ticking = false, lastP = -1;
  if (touch) cine.classList.add('is-touch');

  function startScale() { return tall.matches ? .78 : (window.innerWidth >= 1024 ? .58 : .7); }
  function render() {
    ticking = false;
    var p = 1;
    if (touch) { cine.style.setProperty('--p', '1'); info.classList.add('is-on'); return; }
    if (!still.matches) {
      var r = cine.getBoundingClientRect(), vh = window.innerHeight;
      // 0 when the section's top reaches the bottom of the screen, 1 once it has opened
      var run = tall.matches ? vh : Math.max(1, r.height - vh * .35);
      p = Math.min(1, Math.max(0, (vh - r.top) / run));
      p = p * p * (3 - 2 * p);
    }
    if (Math.abs(p - lastP) < .0015) return;
    lastP = p;
    var s0 = startScale(), sc = s0 + (1 - s0) * p;
    var radius = 28 * (1 - p);
    frame.style.transform = sc < .9995 ? 'scale(' + sc.toFixed(4) + ')' : 'none';
    frame.style.borderRadius = (radius / sc).toFixed(2) + 'px';
    cine.style.setProperty('--p', p.toFixed(3));
    info.classList.toggle('is-on', p > .85);
  }
  function onScroll() { if (near && !ticking) { ticking = true; requestAnimationFrame(render); } }

  function loopSrc() { return cine.getAttribute(tall.matches ? 'data-preview-tall' : 'data-preview-wide'); }
  function playLoop() {
    if (still.matches || saveData || document.hidden || !near || document.documentElement.classList.contains('ob-noscroll')) return;
    var src = loopSrc();
    if (loop.getAttribute('src') !== src) loop.setAttribute('src', src);
    var pr = loop.play();
    if (pr && pr.catch) pr.catch(function () {});
  }
  function pauseLoop() { if (!loop.paused) loop.pause(); }
  loop.addEventListener('playing', function () { loop.classList.add('is-playing'); });

  new IntersectionObserver(function (es) {
    near = es[0].isIntersecting;
    if (near && touch) cine.classList.add('is-in');
    if (near) { lastP = -1; render(); playLoop(); } else pauseLoop();
  }, { rootMargin: '25% 0px' }).observe(cine);
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', function () { lastP = -1; onScroll(); if (near && loop.getAttribute('src') && loop.getAttribute('src') !== loopSrc()) { loop.classList.remove('is-playing'); playLoop(); } });
  document.addEventListener('visibilitychange', function () { document.hidden ? pauseLoop() : playLoop(); });
  cine.addEventListener('ob:player', function (e) { e.detail ? pauseLoop() : playLoop(); });
  render();
})();

/* Trailer player: an upright screen plays the 9:16 cut, a wide one the 16:9 cut, each in the page language.
   It grows out of the film frame and shrinks back into it. Closes with ✕, Esc, a tap beside the video or a swipe
   down; scroll is locked while it plays. */
(function () {
  var player = document.querySelector('[data-ob-player]');
  if (!player) return;
  var video = player.querySelector('video');
  var closeBtn = player.querySelector('[data-ob-player-close]');
  var cine = document.querySelector('[data-ob-cine]');
  var frame = document.querySelector('[data-ob-cine-frame]');
  var tall = window.matchMedia('(max-aspect-ratio: 1/1)');
  var still = window.matchMedia('(prefers-reduced-motion: reduce)');
  var opener = null;

  // The film frame as a clip-path inset of the screen, so the player can grow out of it
  function frameClip() {
    if (!frame || still.matches || !player.animate) return null;
    var r = frame.getBoundingClientRect(), w = window.innerWidth, h = window.innerHeight;
    if (r.bottom < 0 || r.top > h || r.width < 10) return null;
    var rad = parseFloat(frame.style.borderRadius) || 0;
    var sc = r.width / frame.offsetWidth || 1;
    return 'inset(' + Math.max(0, r.top) + 'px ' + Math.max(0, w - r.right) + 'px ' + Math.max(0, h - r.bottom) + 'px ' + Math.max(0, r.left) + 'px round ' + (rad * sc).toFixed(1) + 'px)';
  }
  function tell(open) { if (cine) cine.dispatchEvent(new CustomEvent('ob:player', { detail: open })); }

  function open(e) {
    opener = e.currentTarget;
    var t = tall.matches;
    video.poster = player.getAttribute(t ? 'data-poster-tall' : 'data-poster-wide');
    video.src = player.getAttribute(t ? 'data-src-tall' : 'data-src-wide');
    var from = frameClip();
    player.hidden = false;
    document.documentElement.classList.add('ob-noscroll');
    tell(true);
    var p = video.play();
    if (p && p.catch) p.catch(function () {});
    if (from) {
      player.animate([{ clipPath: from }, { clipPath: 'inset(0px 0px 0px 0px round 0px)' }],
        { duration: 650, easing: 'cubic-bezier(.7,0,.2,1)' });
    } else if (player.animate && !still.matches) {
      player.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 250 });
    }
    closeBtn.focus({ preventScroll: true });
  }
  function finish() {
    video.removeAttribute('src');
    video.load();
    player.hidden = true;
    tell(false);
    if (opener) opener.focus({ preventScroll: true });
  }
  function close() {
    if (player.hidden || player.dataset.closing) return;
    video.pause();
    document.documentElement.classList.remove('ob-noscroll');
    var to = frameClip();
    if (to || (player.animate && !still.matches)) {
      player.dataset.closing = '1';
      var a = to
        ? player.animate([{ clipPath: 'inset(0px 0px 0px 0px round 0px)' }, { clipPath: to }], { duration: 500, easing: 'cubic-bezier(.7,0,.2,1)' })
        : player.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 200 });
      a.onfinish = function () { delete player.dataset.closing; finish(); };
    } else finish();
  }
  document.querySelectorAll('[data-ob-play]').forEach(function (b) { b.addEventListener('click', open); });
  closeBtn.addEventListener('click', close);
  player.addEventListener('click', function (e) { if (e.target === player) close(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
  video.addEventListener('ended', close);
  var y0 = null;
  player.addEventListener('touchstart', function (e) { y0 = e.touches.length === 1 ? e.touches[0].clientY : null; }, { passive: true });
  player.addEventListener('touchend', function (e) {
    if (y0 !== null && e.changedTouches[0].clientY - y0 > 120) close();
    y0 = null;
  }, { passive: true });
})();
