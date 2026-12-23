// node scripts/test_sklonovani.js
require('../web/slovnik.js'); require('../web/sklonovani.js');
const { prepocti, rozbor, NOM } = Sklonovani;
const fs = require('fs'), path = require('path');
let chyby = 0;
for (const s of SLOVNIK) if (s.sg.length !== 6 || s.pl.length !== 6 || !'mfn'.includes(s.rod)) { chyby++; console.log('Slovník:', s); }
const T = [
  ['dva žloutky', .5, 'jeden žloutek'], ['dva žloutky', 2, 'čtyři žloutky'], ['dva žloutky', 2.5, 'pět žloutků'],
  ['dva žloutky', .75, '1,5 žloutku'], ['dva žloutky', 6, '12 žloutků'], ['dvěma žloutky', .5, 'jedním žloutkem'],
  ['se dvěma žloutky', 2.5, 's pěti žloutky'], ['Ke 300 gramům hladké mouky', 2, 'K 600 gramům hladké mouky'],
  ['Ke 300 gramům hladké mouky', .5, 'Ke 150 gramům hladké mouky'], ['Ke 300 gramům hladké mouky', 3, 'K 900 gramům hladké mouky'],
  ['z ½ citronu', 2, 'z 1 citronu'], ['z ½ citronu', 4, 'ze 2 citronů'], ['150 gramy marmelády', 2, '300 gramy marmelády'],
  ['jednu cibuli', 2, 'dvě cibule'], ['jednu cibuli', 5, 'pět cibulí'], ['dvě lžíce cukru', .5, 'jednu lžíci cukru'],
  ['tři vejce', 2, 'šest vajec'], ['2–3 mrkve', 2, '4–6 mrkví'], ['jednu cibuli', 20/6, '3,5 cibule'], ['pět kuliček pepře', 20/6, '17 kuliček pepře'], ['jeden kilogram masa', 20/6, '3,33 kilogramu masa'],
  ['500 gramů masa', 20/6, '1667 gramů masa'], ['jeden vanilkový cukr', 2, 'dva vanilkové cukry'],
];
for (const [t, f, ok] of T) { const v = prepocti(t, f); if (v !== ok) { chyby++; console.log(`${t} × ${f}: ${v} (má být ${ok})`); } }
if (prepocti('2 cibule', .5, [NOM]) !== '1 cibule') { chyby++; console.log('1. pád'); }
// Kontrola receptů: slova, která slovník nezná
const dir = path.join(__dirname, '../recepty');
for (const file of fs.readdirSync(dir).filter(f => f.endsWith('.tex') && f[0] !== '_')) {
  const s = fs.readFileSync(path.join(dir, file), 'utf8').replace(/--/g, '–');
  const kontrola = (t, p) => { const r = rozbor(t.replace(/\s+/g, ' '), p); if (!r || !r.slovo && !/^(g|kg|ml|l|)( |$)/.test(r.zbytek)) { console.log(`Nevyskloňuji: ${file}: ${t}`); } };
  for (const m of s.matchAll(/\\mnozstvi\{([^}]*)\}/g)) kontrola(m[1]);
  for (const m of s.matchAll(/\\surovina\{([^}]+)\}\{([^}]*)/g)) kontrola(`${m[1]} ${m[2]}`, [NOM]);
}
console.log(chyby ? `CHYBY: ${chyby}` : 'Testy skloňování v pořádku'); process.exit(chyby ? 1 : 0);
