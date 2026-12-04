// RS s.r.o. — menu, přepínač jazyka a zvětšování snímků (sdílené pro všechny stránky)
(function () {
  var root = document.documentElement;
  function lang() { return root.lang === 'en' ? 'en' : 'cs'; }

  // Přepínač jazyka je odkaz na stejnou stránku v druhém jazyce; volbu si zapamatujeme v cookie,
  // aby ji middleware respektoval při dalších návštěvách.
  document.querySelectorAll('[data-setlang]').forEach(function (a) {
    a.addEventListener('click', function () {
      document.cookie = 'lang=' + a.getAttribute('data-setlang') + '; Path=/; Max-Age=31536000; SameSite=Lax; Secure';
    });
  });

  var menu = document.getElementById('menu');
  var menuBtn = document.querySelector('.menu-btn');
  if (menuBtn && menu) {
    menuBtn.addEventListener('click', function () {
      var open = menu.classList.toggle('open');
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }
  document.querySelectorAll('.has-drop').forEach(function (li) {
    var btn = li.querySelector('.drop-btn');
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      document.querySelectorAll('.has-drop.open').forEach(function (o) {
        if (o !== li) { o.classList.remove('open'); o.querySelector('.drop-btn').setAttribute('aria-expanded', 'false'); }
      });
      var open = li.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  });
  document.addEventListener('click', function (e) {
    document.querySelectorAll('.has-drop.open').forEach(function (li) {
      if (!li.contains(e.target)) { li.classList.remove('open'); li.querySelector('.drop-btn').setAttribute('aria-expanded', 'false'); }
    });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') document.querySelectorAll('.has-drop.open').forEach(function (li) {
      li.classList.remove('open'); var b = li.querySelector('.drop-btn'); b.setAttribute('aria-expanded', 'false'); b.focus();
    });
  });

  // Zvětšení snímků: klik / Enter otevře celou obrazovku, další klik na obrázek = plná velikost
  var frames = document.querySelectorAll('.frame');
  if (frames.length) {
    var lb = document.createElement('div');
    lb.className = 'lightbox';
    lb.setAttribute('role', 'dialog');
    lb.setAttribute('aria-modal', 'true');
    lb.innerHTML = '<div class="lb-bar"><p class="lb-cap"></p><button class="lb-close" type="button">&times;</button></div>' +
      '<div class="lb-stage"><img alt=""></div>';
    document.body.appendChild(lb);
    var lbImg = lb.querySelector('img'), lbStage = lb.querySelector('.lb-stage'), lbCap = lb.querySelector('.lb-cap'),
        lbClose = lb.querySelector('.lb-close'), lastFocus = null;
    var closeLb = function () {
      lb.classList.remove('open'); lbStage.classList.remove('full'); document.body.classList.remove('lb-open');
      lbImg.removeAttribute('src');
      if (lastFocus) lastFocus.focus();
    };
    var openLb = function (frame) {
      var img = frame.querySelector('img');
      if (!img) return;
      var fig = frame.closest('figure'), cap = fig && fig.querySelector('figcaption');
      lastFocus = document.activeElement;
      lbImg.src = img.getAttribute('src').replace('-sm.webp', '.webp');
      lbImg.alt = img.alt;
      lbCap.textContent = cap ? cap.textContent : img.alt;
      lbClose.setAttribute('aria-label', lang() === 'cs' ? 'Zavřít' : 'Close');
      lb.classList.add('open'); document.body.classList.add('lb-open');
      lbClose.focus();
    };
    lbClose.addEventListener('click', closeLb);
    lbStage.addEventListener('click', function (e) {
      if (e.target === lbImg) {
        var rect = lbImg.getBoundingClientRect();
        var fx = (e.clientX - rect.left) / rect.width, fy = (e.clientY - rect.top) / rect.height;
        var full = lbStage.classList.toggle('full');
        if (full) {
          lbStage.scrollLeft = Math.max(0, lbImg.offsetWidth * fx - lbStage.clientWidth / 2);
          lbStage.scrollTop = Math.max(0, lbImg.offsetHeight * fy - lbStage.clientHeight / 2);
        }
      } else { closeLb(); }
    });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && lb.classList.contains('open')) closeLb(); });
    var hint = '<span class="zoom-hint" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24"><path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></span>';
    frames.forEach(function (f) {
      if (f.closest('a')) return;
      f.classList.add('zoomable');
      f.setAttribute('tabindex', '0');
      f.setAttribute('role', 'button');
      f.setAttribute('aria-label', lang() === 'en' ? 'Enlarge screenshot' : 'Zvětšit snímek');
      f.insertAdjacentHTML('beforeend', hint);
      f.addEventListener('click', function () { openLb(f); });
      f.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openLb(f); } });
    });
  }

  var y = document.getElementById('year');
  if (y) y.textContent = new Date().getFullYear();
})();
