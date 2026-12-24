// Tlačítka pro počet porcí a displej, který při vaření nezhasne
(() => {
  const porce = document.getElementById('porce');
  document.querySelectorAll('.pocet button').forEach(b => b.addEventListener('click', () => {
    const krok = +b.dataset.krok, n = parseFloat(porce.value) || +porce.dataset.base;
    porce.value = n + krok >= 1 ? Math.round((n + krok) * 10) / 10 : krok < 0 ? 0.5 : 1;
    porce.dispatchEvent(new Event('input', { bubbles: true }));
  }));

  const displej = document.querySelector('.displej');
  if (!displej || !('wakeLock' in navigator)) return;
  let zamek = null, chci = false;
  const ukaz = () => {
    displej.setAttribute('aria-pressed', String(chci));
    displej.textContent = chci ? displej.dataset.zap : displej.dataset.vyp;
  };
  async function zamkni() {
    try { zamek = await navigator.wakeLock.request('screen'); } catch { chci = false; }
    ukaz();
  }
  displej.hidden = false;
  displej.addEventListener('click', () => {
    chci = !chci;
    if (chci) zamkni(); else { zamek?.release(); zamek = null; ukaz(); }
  });
  // po návratu na stránku je potřeba o zámek požádat znovu
  document.addEventListener('visibilitychange', () => { if (chci && document.visibilityState === 'visible') zamkni(); });
})();
