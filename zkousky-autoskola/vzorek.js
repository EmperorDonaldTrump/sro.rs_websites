// "Zkus si 10 otázek" — 10 of the 30 sample questions in otazky.json (copied unchanged from studio/zadani/weby/podklady/zkousky-autoskola, web task 016).
// No cookies, no storage, no third-party requests: the page loads one JSON file from the same site.
(function () {
  var box = document.getElementById('kviz');
  if (!box) return;
  var POCET = 10;
  var data, otazky, i = 0, spravne = 0;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function zamichej(a) {
    for (var k = a.length - 1; k > 0; k--) { var j = Math.floor(Math.random() * (k + 1)); var t = a[k]; a[k] = a[j]; a[j] = t; }
    return a;
  }
  function start() {
    otazky = zamichej(data.otazky.slice()).slice(0, POCET);
    i = 0; spravne = 0; ukaz();
  }
  function ukaz() {
    var q = otazky[i];
    box.innerHTML = '';
    var stav = el('div', 'kviz-stav');
    stav.appendChild(el('span', '', 'Otázka ' + (i + 1) + ' z ' + otazky.length));
    stav.appendChild(el('span', '', 'Skupina ' + data.skupina));
    box.appendChild(stav);
    var h = el('p', 'kviz-otazka', q.text);
    h.setAttribute('tabindex', '-1');
    box.appendChild(h);
    var ul = el('ul', 'kviz-odpovedi');
    var tlacitka = [];
    q.odpovedi.forEach(function (a, n) {
      var li = el('li');
      var b = el('button');
      b.type = 'button';
      b.appendChild(el('span', 'kviz-znacka', String.fromCharCode(97 + n) + ')'));
      b.appendChild(document.createTextNode(a.text));
      b.addEventListener('click', function () { odpovez(q, n, tlacitka); });
      tlacitka.push(b); li.appendChild(b); ul.appendChild(li);
    });
    box.appendChild(ul);
    if (i > 0) h.focus();
  }
  function odpovez(q, n, tlacitka) {
    var dobre = q.odpovedi[n].spravna;
    if (dobre) spravne++;
    tlacitka.forEach(function (b, k) {
      b.disabled = true;
      if (q.odpovedi[k].spravna) { b.classList.add('ok'); b.setAttribute('aria-label', b.textContent + ' (správná odpověď)'); }
      else if (k === n) b.classList.add('chyba');
    });
    var v = el('div', 'kviz-vysvetleni');
    v.setAttribute('role', 'status');
    v.appendChild(el('p', '', dobre ? 'Správně.' : 'Správná odpověď je označená zeleně.'));
    // The ministry publishes no explanations: the sentence shown is the law itself, so it is titled as such.
    if (q.oduvodneni) {
      v.appendChild(el('p', 'kviz-zakon', 'Co říká zákon'));
      v.appendChild(el('p', '', q.oduvodneni));
      if (q.zdroj) v.appendChild(el('p', 'kviz-zdroj', q.zdroj));
    }
    box.appendChild(v);
    var dalsi = el('button', 'btn btn-primary kviz-dalsi', i + 1 < otazky.length ? 'Další otázka' : 'Výsledek');
    dalsi.type = 'button';
    dalsi.addEventListener('click', function () { i++; if (i < otazky.length) ukaz(); else konec(); });
    box.appendChild(dalsi);
  }
  function konec() {
    box.innerHTML = '';
    var h = el('p', 'kviz-vysledek', spravne + ' z ' + otazky.length);
    h.setAttribute('tabindex', '-1');
    box.appendChild(h);
    var sablona = document.getElementById('kviz-konec');
    if (sablona) box.appendChild(sablona.content.cloneNode(true));
    var znovu = el('button', 'btn btn-outline', 'Zkusit jiných 10 otázek');
    znovu.type = 'button';
    znovu.addEventListener('click', start);
    var akce = box.querySelector('.actions');
    (akce || box).appendChild(znovu);
    h.focus();
  }
  fetch('/zkousky-autoskola/otazky.json', { cache: 'no-cache' })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (d) { data = d; start(); })
    .catch(function () { box.innerHTML = ''; box.appendChild(el('p', '', 'Otázky se teď nepodařilo načíst. Zkuste stránku obnovit.')); });
})();
