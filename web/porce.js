// Přepočet receptu podle počtu porcí (suroviny i množství v postupu)
(() => {
  const input = document.getElementById('porce');
  if (!input) return;
  const base = parseFloat(input.dataset.base);
  if (!base) return;
  const { prepocti, NOM } = Sklonovani;
  const uloz = el => (el.dataset.orig ??= el.textContent);

  // Suroviny: „2“ + „žloutky“ i „2 lžíce“ + „sádla“
  const suroviny = [...document.querySelectorAll('.amt')].map(amt => {
    const co = amt.parentElement.querySelector('.co');
    return { amt, co, a: amt.textContent, t: co.firstChild?.nodeType === 3 ? co.firstChild.data : '' };
  });
  const vPostupu = [...document.querySelectorAll('.mn')];
  vPostupu.forEach(uloz);
  const jednotka = document.querySelector('.jedn');
  if (jednotka) uloz(jednotka);

  function prekresli() {
    const f = (parseFloat(input.value.replace(',', '.')) || base) / base;
    for (const s of suroviny) {
      if (/\p{L}/u.test(s.a) || !s.t) { s.amt.textContent = prepocti(s.a, f, [NOM]); continue; }
      const novy = prepocti(`${s.a}\u2003${s.t}`, f, [NOM]).split('\u2003');
      s.amt.textContent = novy[0];
      s.co.firstChild.data = novy[1];
    }
    for (const el of vPostupu) el.textContent = prepocti(el.dataset.orig, f);
    if (jednotka)
      jednotka.textContent = prepocti(`${base}\u2003${jednotka.dataset.orig}`, f, [NOM]).split('\u2003')[1];
  }
  input.addEventListener('input', prekresli);
  prekresli();
})();
