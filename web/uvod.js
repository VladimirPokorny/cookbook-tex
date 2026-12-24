// Hledání, filtr rychlých receptů a náhodný výběr na úvodní stránce
(() => {
  const q = document.getElementById('hledat');
  const rychle = document.getElementById('rychle');
  const norm = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const polozky = [...document.querySelectorAll('.list li')].map(li => ({ li, text: norm(li.dataset.q) }));
  const zapnuto = () => rychle.getAttribute('aria-pressed') === 'true';

  function filtruj() {
    // bez koncové samohlásky, aby „smetana“ našla i „smetany“
    const slova = norm(q.value).split(/\s+/).filter(Boolean).map(s => s.length > 4 ? s.replace(/[aeiouy]$/, '') : s);
    const jenRychle = zapnuto();
    let kolik = 0;
    for (const { li, text } of polozky) {
      li.hidden = !slova.every(s => text.includes(s)) || (jenRychle && !(+li.dataset.m <= 30));
      if (!li.hidden) kolik++;
    }
    document.querySelectorAll('.catgrp').forEach(g => { g.hidden = !g.querySelector('li:not([hidden])'); });
    const hleda = slova.length > 0 || jenRychle;
    document.body.classList.toggle('hleda', hleda);
    document.querySelector('.vesak').hidden = hleda;
    document.querySelector('.prazdno').hidden = kolik > 0;
  }
  q.addEventListener('input', filtruj);
  rychle.addEventListener('click', () => { rychle.setAttribute('aria-pressed', String(!zapnuto())); filtruj(); });
  document.getElementById('nahodne').addEventListener('click', () => {
    const v = polozky.filter(({ li }) => !li.hidden && !li.closest('#techniky'));
    if (v.length) location.href = v[Math.floor(Math.random() * v.length)].li.querySelector('a').href;
  });
  filtruj(); // prohlížeč mohl po návratu obnovit hledaný text
})();
