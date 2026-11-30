// Panawan Frozen: menu, open/closed status, copy address, current year
(function () {
  var isEn = document.documentElement.lang === 'en';
  var T = isEn
    ? { open: 'Open menu', close: 'Close menu', closeShort: 'Close', nowOpen: 'Open now · closes 7:00 pm', nowClosed: 'Closed now · opens ', tomorrow: 'tomorrow 8:00 am', today: 'today 8:00 am', monday: 'Monday 8:00 am', copied: 'Address copied' }
    : { open: 'Buka menu', close: 'Tutup menu', closeShort: 'Tutup', nowOpen: 'Buka sekarang · tutup 7:00 malam', nowClosed: 'Tutup sekarang · buka ', tomorrow: 'esok 8:00 pagi', today: 'hari ini 8:00 pagi', monday: 'Isnin 8:00 pagi', copied: 'Alamat disalin' };

  /* ---------- Mobile menu ---------- */
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('menu');

  function setMenu(open) {
    nav.classList.toggle('open', open);
    toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    toggle.setAttribute('aria-label', open ? T.close : T.open);
    var lbl = toggle.querySelector('.nav-toggle-label');
    if (lbl) lbl.textContent = open ? T.closeShort : 'Menu';
  }

  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      setMenu(!nav.classList.contains('open'));
    });
    nav.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', function () { setMenu(false); });
    });
    // Escape closes the menu and returns focus to the button (keyboard users)
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) {
        setMenu(false);
        toggle.focus();
      }
    });
  }

  /* ---------- Open / closed status (Malaysia time, UTC+8) ---------- */
  // Every element with data-status (hero + store card) shows the same live status
  var now = new Date(Date.now() + (new Date().getTimezoneOffset() + 480) * 60000);
  var day = now.getDay();            // 0 = Sunday
  var mins = now.getHours() * 60 + now.getMinutes();
  var OPEN = 8 * 60, CLOSE = 19 * 60;
  var openDay = day >= 1 && day <= 6;
  var isOpen = openDay && mins >= OPEN && mins < CLOSE;
  var next = (openDay && mins < OPEN) ? T.today : (day === 6 || day === 0) ? T.monday : T.tomorrow;

  document.querySelectorAll('[data-status]').forEach(function (el) {
    el.textContent = isOpen ? T.nowOpen : T.nowClosed + next;
    el.classList.add(isOpen ? 'is-open' : 'is-closed');
    el.hidden = false;
  });

  // Highlight today's row in the opening hours
  document.querySelectorAll('.hours [data-days]').forEach(function (row) {
    if (row.getAttribute('data-days').split(',').indexOf(String(day)) !== -1) {
      row.classList.add('is-today');
    }
  });

  /* ---------- Copy address ---------- */
  var copyBtn = document.getElementById('copy-address');
  if (copyBtn && navigator.clipboard) {
    var label = copyBtn.textContent;
    copyBtn.addEventListener('click', function () {
      navigator.clipboard.writeText(copyBtn.getAttribute('data-text')).then(function () {
        copyBtn.textContent = T.copied + ' ✓';
        setTimeout(function () { copyBtn.textContent = label; }, 2500);
      });
    });
  } else if (copyBtn) {
    copyBtn.hidden = true; // no clipboard support: hide rather than show a broken button
  }

  /* ---------- Year ---------- */
  var year = document.getElementById('tahun');
  if (year) year.textContent = now.getFullYear();
})();

/* ---------- Product photo viewer ---------- */
(function () {
  var dlg = document.getElementById('lightbox');
  var tiles = Array.prototype.slice.call(document.querySelectorAll('.tile-btn'));
  if (!dlg || !tiles.length || typeof dlg.showModal !== 'function') return; // very old browsers: tiles simply stay as photos
  var img = document.getElementById('lb-img'), cap = document.getElementById('lb-cap');
  var current = 0;

  function show(i) {
    current = (i + tiles.length) % tiles.length;
    var t = tiles[current];
    img.src = t.getAttribute('data-full');
    img.alt = t.getAttribute('data-caption');
    cap.textContent = t.getAttribute('data-caption');
  }

  tiles.forEach(function (t, i) {
    t.addEventListener('click', function () { show(i); dlg.showModal(); });
  });
  dlg.querySelector('.lb-close').addEventListener('click', function () { dlg.close(); });
  dlg.querySelector('.lb-prev').addEventListener('click', function () { show(current - 1); });
  dlg.querySelector('.lb-next').addEventListener('click', function () { show(current + 1); });
  dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); }); // tap outside the photo closes
  dlg.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft') show(current - 1);
    if (e.key === 'ArrowRight') show(current + 1);
  });
  dlg.addEventListener('close', function () { tiles[current].focus(); });
})();

/* ---------- Fade sections in as they scroll into view ---------- */
(function () {
  var items = document.querySelectorAll('.reveal');
  if (!items.length || !('IntersectionObserver' in window)) return;
  document.documentElement.classList.add('js');
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add('is-visible'); io.unobserve(e.target); }
    });
  }, { rootMargin: '0px 0px -10% 0px', threshold: 0.05 });
  items.forEach(function (el) { io.observe(el); });
})();
