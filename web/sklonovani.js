// Přepočet a skloňování množství: „dva žloutky“ × 2,5 → „pět žloutků“.
// Pád se pozná z tvaru, ve kterém je text napsaný v receptu.
(function (root) {
  const NOM = 0, GEN = 1, DAT = 2, AKU = 3, LOK = 4, INS = 5;
  const ZLOMKY = { '⅛': 0.125, '½': 0.5, '¼': 0.25, '¾': 0.75, '⅓': 1 / 3, '⅔': 2 / 3 };
  const PET = (a, b) => [a, b, b, a, b, b];
  const CISLOVKY = {
    1: { m: ['jeden', 'jednoho', 'jednomu', 'jeden', 'jednom', 'jedním'],
         f: ['jedna', 'jedné', 'jedné', 'jednu', 'jedné', 'jednou'],
         n: ['jedno', 'jednoho', 'jednomu', 'jedno', 'jednom', 'jedním'] },
    2: { m: ['dva', 'dvou', 'dvěma', 'dva', 'dvou', 'dvěma'],
         f: ['dvě', 'dvou', 'dvěma', 'dvě', 'dvou', 'dvěma'],
         n: ['dvě', 'dvou', 'dvěma', 'dvě', 'dvou', 'dvěma'] },
    3: ['tři', 'tří', 'třem', 'tři', 'třech', 'třemi'],
    4: ['čtyři', 'čtyř', 'čtyřem', 'čtyři', 'čtyřech', 'čtyřmi'],
    5: PET('pět', 'pěti'), 6: PET('šest', 'šesti'), 7: PET('sedm', 'sedmi'),
    8: PET('osm', 'osmi'), 9: PET('devět', 'devíti'), 10: PET('deset', 'deseti'),
  };
  const cislovka = (n, pad, rod) => (CISLOVKY[n][rod] || CISLOVKY[n])[pad];
  const SLOVEM = {};
  for (const [n, t] of Object.entries(CISLOVKY))
    (Array.isArray(t) ? t : Object.values(t).flat()).forEach(s => { SLOVEM[s] = +n; });

  const PREDLOZKY = {
    k: [DAT], ke: [DAT], s: [INS], se: [INS], z: [GEN], ze: [GEN], do: [GEN], od: [GEN],
    bez: [GEN], v: [LOK], ve: [LOK], na: [AKU, LOK], o: [AKU, LOK], po: [LOK],
  };
  // První vyslovené slovo čísla rozhoduje o k/ke, s/se, v/ve, z/ze.
  function predlozka(p, n) {
    const zaklad = { ke: 'k', se: 's', ve: 'v', ze: 'z' }[p.toLowerCase()] || p.toLowerCase();
    if (!'ksvz'.includes(zaklad)) return p;
    let i = Math.floor(n), prvni;
    if (i >= 2000) i = Math.floor(i / 1000);
    if (i >= 1000) prvni = 'tisíc';
    else if (i >= 200) prvni = +String(i)[0];
    else if (i >= 100) prvni = 'sto';
    else if (i >= 20) prvni = +String(i)[0];
    else if (i > 10) prvni = i - 10 === 1 ? 1 : i - 10;
    else prvni = i;
    const e = [2, 3, 4, 'sto'].includes(prvni) || ('sz'.includes(zaklad) && [6, 7].includes(prvni));
    const out = zaklad + (e ? 'e' : '');
    return p[0] === p[0].toUpperCase() ? out[0].toUpperCase() + out.slice(1) : out;
  }

  function tvar(slovo, n, pad) {
    if (!Number.isInteger(n)) return slovo.sg[GEN];          // 1,5 žloutku
    if (n === 1) return slovo.sg[pad];
    if (pad === NOM || pad === AKU) return n >= 2 && n <= 4 ? slovo.pl[pad] : slovo.pl[GEN];
    return slovo.pl[pad];
  }

  const hodnota = s => ZLOMKY[s] ?? SLOVEM[s.toLowerCase()] ?? parseFloat(s.replace(',', '.'));
  const METRICKE = /^(g|kg|ml|l|(kilo)?gram\p{L}*|(mili)?lit(r|r\p{L}+))(?!\p{L})/u;
  // Gramy a litry přesně; kusy a lžíce na čtvrtky, od 3 na půlky, od 10 na celé.
  function zaokrouhli(n, metricke) {
    if (metricke) return n >= 20 ? Math.round(n) : Math.round(n * 100) / 100;
    if (n < 1 && Object.values(ZLOMKY).some(z => Math.abs(n - z) < 0.01)) return n;
    const krok = n < 0.2 ? 0.125 : n < 3 ? 0.25 : n < 10 ? 0.5 : 1;
    return Math.max(krok, Math.round(n / krok) * krok);
  }
  function cislo(n) {
    for (const [k, v] of Object.entries(ZLOMKY)) if (Math.abs(n - v) < 0.01) return k;
    return String(n).replace('.', ',');
  }

  function najdi(text) {
    let nej = null;
    for (const slovo of root.SLOVNIK) for (const f of [...slovo.sg, ...slovo.pl])
      if (text.startsWith(f) && !/^\p{L}/u.test(text.slice(f.length)) && (!nej || f.length >= nej.f.length)) {
        if (!nej || f.length > nej.f.length) nej = { f, slova: [] };
        if (!nej.slova.includes(slovo)) nej.slova.push(slovo);
      }
    return nej;
  }

  const C = '\\d+(?:[.,]\\d+)?|[⅛½¼¾⅓⅔]|' + Object.keys(SLOVEM).sort((a, b) => b.length - a.length).join('|');
  const VZOR = new RegExp(`^(?:(${Object.keys(PREDLOZKY).join('|')})(\\s+))?(${C})(?:(\\s*[–-]\\s*)(${C}))?(?!\\p{L})(\\s*)(.*)$`, 'isu');

  // pady: pořadí pádů, které zkoušet, když není předložka
  function rozbor(text, pady = [AKU, NOM, GEN, DAT, INS, LOK]) {
    const m = VZOR.exec(text);
    if (!m) return null;
    const [, predl, mezera0, a, pomlcka, b, mezera, zbytek] = m;
    const n = hodnota(b || a), slovne = (b || a).toLowerCase() in SLOVEM;
    const r = { predl, mezera0, a, pomlcka, b, mezera, zbytek, slovne, pad: null, slovo: null };
    const shoda = najdi(zbytek);
    if (shoda) {
      const zkus = predl ? PREDLOZKY[predl.toLowerCase()] : pady;
      hledani: for (const pad of zkus) for (const slovo of shoda.slova)
        if (tvar(slovo, n, pad) === shoda.f &&
            (!slovne || cislovka(n, pad, slovo.rod) === (b || a).toLowerCase())) {
          Object.assign(r, { pad, slovo, ocas: zbytek.slice(shoda.f.length) });
          break hledani;
        }
    }
    return r;
  }

  function prepocti(text, f, pady) {
    const r = rozbor(text, pady);
    if (!r || f === 1) return text;
    const metricke = METRICKE.test(r.zbytek);
    const x = zaokrouhli(hodnota(r.a) * f, metricke), y = r.b ? zaokrouhli(hodnota(r.b) * f, metricke) : null;
    const n = y ?? x;
    const zapis = k => {
      if (!(r.slovne && r.slovo && Number.isInteger(k) && k >= 1 && k <= 10)) return cislo(k);
      const s = cislovka(k, r.pad, r.slovo.rod);
      return r.a[0] !== r.a[0].toLowerCase() ? s[0].toUpperCase() + s.slice(1) : s;
    };
    return (r.predl ? predlozka(r.predl, x) + r.mezera0 : '') +
      zapis(x) + (y !== null ? r.pomlcka + zapis(y) : '') + r.mezera +
      (r.slovo ? tvar(r.slovo, n, r.pad) + r.ocas : r.zbytek);
  }

  root.Sklonovani = { prepocti, rozbor, NOM };
})(typeof window !== 'undefined' ? window : globalThis);
