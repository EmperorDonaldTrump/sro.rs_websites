// RS s.r.o. — přepínání jazyka a menu (sdílené pro všechny stránky)
(function () {
  var root = document.documentElement;
  function lang() { return root.getAttribute('data-lang') === 'en' ? 'en' : 'cs'; }
  function apply(l) {
    root.setAttribute('data-lang', l);
    root.lang = l;
    var t = root.getAttribute('data-title-' + l);
    if (t) document.title = t;
    var b = document.getElementById('langBtn');
    if (b) {
      b.textContent = l === 'cs' ? 'EN' : 'CZ';
      b.setAttribute('aria-label', l === 'cs' ? 'Switch to English' : 'Přepnout do češtiny');
    }
  }
  window.toggleLang = function () {
    var l = lang() === 'cs' ? 'en' : 'cs';
    try { localStorage.setItem('lang', l); } catch (e) {}
    apply(l);
  };
  apply(lang());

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
  var y = document.getElementById('year');
  if (y) y.textContent = new Date().getFullYear();
})();
