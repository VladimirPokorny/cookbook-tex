// Scaling and plurals for the English version: "2 egg yolks" × 0.5 → "1 egg yolk".
// Same interface as sklonovani.js, so porce.js works with both.
(function (root) {
  const NOUNS = {
    'egg yolk': 'egg yolks', 'egg white': 'egg whites', egg: 'eggs', clove: 'cloves', slice: 'slices',
    stalk: 'stalks', stick: 'sticks', sachet: 'sachets', packet: 'packets', batch: 'batches', bunch: 'bunches',
    portion: 'portions', piece: 'pieces', half: 'halves', onion: 'onions', shallot: 'shallots', carrot: 'carrots',
    root: 'roots', potato: 'potatoes', tomato: 'tomatoes', pepper: 'peppers', chilli: 'chillies', cucumber: 'cucumbers',
    gherkin: 'gherkins', courgette: 'courgettes', aubergine: 'aubergines', cauliflower: 'cauliflowers',
    lemon: 'lemons', lime: 'limes', apple: 'apples', plum: 'plums', peppercorn: 'peppercorns', berry: 'berries',
    leaf: 'leaves', pod: 'pods', 'bread roll': 'bread rolls', baguette: 'baguettes', biscuit: 'biscuits',
    wrapper: 'wrappers', prawn: 'prawns', 'chicken leg': 'chicken legs', chicken: 'chickens', duck: 'ducks',
    dumpling: 'dumplings', loaf: 'loaves', cake: 'cakes', tart: 'tarts', pizza: 'pizzas', strudel: 'strudels',
    tray: 'trays', bun: 'buns', tortilla: 'tortillas', avocado: 'avocados', orange: 'oranges',
    skewer: 'skewers', fillet: 'fillets', pie: 'pies', stollen: 'stollen',
  };
  const SINGULAR = {}, FORMS = [];
  for (const [s, p] of Object.entries(NOUNS)) { SINGULAR[s] = SINGULAR[p] = s; FORMS.push(s, p); }
  const NOUN = new RegExp(`(?<![\\w-])(${FORMS.sort((a, b) => b.length - a.length).join('|')})(?![\\w-])`);
  const FRACTIONS = { '⅛': 0.125, '¼': 0.25, '⅓': 1 / 3, '½': 0.5, '⅔': 2 / 3, '¾': 0.75 };
  const PATTERN = /^(\d+(?:\.\d+)?|[⅛¼⅓½⅔¾])(?:(\s*[–-]\s*)(\d+(?:\.\d+)?|[⅛¼⅓½⅔¾]))?(\s*)(.*)$/s;
  const METRIC = /^(g|kg|ml|l)(?!\w)/, UNIT = /^(g|kg|ml|l|tbsp|tsp)(?!\w)/;

  const value = s => FRACTIONS[s] ?? parseFloat(s);
  function round(n, metric) {
    if (metric) return n >= 20 ? Math.round(n) : Math.round(n * 100) / 100;
    if (n < 1 && Object.values(FRACTIONS).some(z => Math.abs(n - z) < 0.01)) return n;
    const step = n < 0.2 ? 0.125 : n < 3 ? 0.25 : n < 10 ? 0.5 : 1;
    return Math.max(step, Math.round(n / step) * step);
  }
  function write(n, metric) {
    if (metric) return String(n);
    const whole = Math.floor(n), rest = n - whole;
    for (const [k, v] of Object.entries(FRACTIONS)) if (Math.abs(rest - v) < 0.01) return (whole || '') + k;
    return String(n);
  }
  function prepocti(text, f) {
    const m = PATTERN.exec(text);
    if (!m || f === 1) return text;
    const [, a, dash, b, space, rest] = m, metric = METRIC.test(rest);
    const x = round(value(a) * f, metric), y = b ? round(value(b) * f, metric) : null, n = y ?? x;
    const words = UNIT.test(rest) ? rest
      : rest.replace(NOUN, w => n > 1 ? NOUNS[SINGULAR[w]] : SINGULAR[w]);
    return write(x, metric) + (b ? dash + write(y, metric) : '') + space + words;
  }
  root.Sklonovani = { prepocti, NOM: 0 };
})(typeof window !== 'undefined' ? window : globalThis);
