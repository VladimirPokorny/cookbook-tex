// Přepočet surovin podle počtu porcí
(() => {
  const input = document.getElementById('porce');
  if (!input) return;
  const base = parseFloat(input.dataset.base);
  if (!base) return;
  const frac = { '½': 0.5, '¼': 0.25, '¾': 0.75, '⅓': 1 / 3, '⅔': 2 / 3 };
  const fmt = n => {
    const r = Math.round(n * 100) / 100;
    for (const [k, v] of Object.entries(frac)) if (Math.abs(r - v) < 0.01) return k;
    return String(r).replace('.', ',');
  };
  const scale = (text, f) =>
    text.replace(/\d+(?:[.,]\d+)?|[½¼¾⅓⅔]/g, m =>
      fmt((frac[m] ?? parseFloat(m.replace(',', '.'))) * f));
  input.addEventListener('input', () => {
    const f = (parseFloat(input.value) || base) / base;
    document.querySelectorAll('.amt').forEach(el => {
      el.textContent = f === 1 ? el.dataset.orig : scale(el.dataset.orig, f);
    });
  });
})();
