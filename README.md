# cookbook-tex — Kuchařka

Rodinná kuchařka v LaTeXu. Web: https://vladimirpokorny.github.io/cookbook-tex/ Každý recept je samostatný soubor ve složce `recepty/`.
Při každém pushi na `master` GitHub Action sestaví:

- **PDF** celé kuchařky (každý recept na vlastní straně, obsah podle kategorií i podle abecedy; šipky → jsou odkazy),
- **web na GitHub Pages** s vyhledáváním, přepočtem porcí a tlačítkem „Přidat recept“.

## Přidání receptu

**Z webu:** klikni na **+ Přidat recept**. Otevře se editor GitHubu s předvyplněnou šablonou,
přejmenuj soubor (např. `bramborak.tex`), vyplň recept a dej *Commit changes*.
Za minutu až dvě je recept na webu i v PDF.

**Lokálně:** zkopíruj `recepty/_sablona.tex`, vyplň, commitni a pushni.

### Formát receptu

```latex
\begin{recept}{Bramborák}
  \kategorie{Hlavní jídla}   % Úplné základy, Snídaně a pomazánky, Občerstvení, Polévky, Hlavní jídla, Italská kuchyně, Vietnamská kuchyně, Přílohy, Saláty, Moučníky, Pečivo, Nápoje… (lze i vlastní)
  \porce{4}
  \cas{40 minut}

  \begin{suroviny}
    \skupina{Těsto}                  % nepovinný mezinadpis
    \surovina{1 kg}{brambor}
    \surovina{2}{vejce}
    \surovina{}{sůl, majoránka}      % bez množství
  \end{suroviny}

  \begin{postup}
    \krok Brambory oloupej a nastrouhej.
    \krok …
  \end{postup}

  \poznamka{Nepovinná poznámka.}
  \zdroj{https://…}                 % nepovinné
\end{recept}
```

### Technologické postupy

Návody jako kvásek nebo pletení vánočky jsou ve složce `techniky/` (anglicky `techniky/en/`).
Soubor používá prostředí `technika`, úvod `\uvod{…}` a stejné `suroviny` a `postup` jako recepty.
Obrázek do kroku vloží `\obrazek{název}{popisek}`. Z receptu na postup odkážeš příkazem
`\viz{název-souboru}` před `\end{recept}`.

### Odkazy mezi recepty

`\priloha{houskovy-knedlik}` před `\end{recept}` přidá odkaz na přílohu (na webu nahoře u receptu, v PDF
s číslem stránky). U přílohy se pak samo ukáže, ke kterým jídlům se hodí. Názvy příloh a postupů v textu
(třeba „houskový knedlík“ nebo „jíška“) web prolinkuje sám podle seznamu `AUTOLINKS` ve `scripts/build.py`.

Ilustrace kreslí `scripts/kresli.py` do složky `obrazky/` (SVG pro web, PDF pro LaTeX).

### Anglická verze

Anglické recepty jsou ve složce `recepty/en/` a používají stejné příkazy. Když má anglický soubor
stejný název jako český (např. `recepty/gulas.tex` a `recepty/en/gulas.tex`), propojí je na webu
přepínač jazyka. Recept bez překladu zůstane jen v jednom jazyce. Změny v českém receptu se do
anglického nepřenášejí samy, uprav oba soubory. Množná čísla pro přepočet porcí jsou ve `web/english.js`.

### Množství v postupu

Množství v textu postupu zabal do `\mnozstvi{…}` a napiš ho normálně česky ve správném pádu:

```latex
\krok \mnozstvi{Ke 300 gramům hladké mouky} přidej \mnozstvi{dva žloutky}.
```

Při změně porcí ho web přepočítá a vyskloňuje: „K 600 gramům hladké mouky přidej čtyři žloutky“.
Předložku dej dovnitř závorek, aby se mohla změnit (k/ke, s/se). Slova, která se počítají
(žloutek, lžíce, stroužek…), jsou ve `web/slovnik.js`. Slovo, které tam chybí, se nevyskloňuje,
přepočítá se jen číslo; stačí ho do slovníku připsat.

Drobnosti: `--` je pomlčka (2--3), `\uv{text}` jsou české uvozovky, `\%` je procento,
`~\textdegree C` jsou stupně. Na webu se množství přepočítávají podle porcí,
proto piš čísla do prvního argumentu `\surovina`.

## Lokální sestavení

```bash
python3 scripts/build.py                 # vygeneruje build/seznam.tex a site/
latexmk -pdf kucharka.tex cookbook.tex   # česká a anglická PDF
cp kucharka.pdf site/ && cp cookbook.pdf site/en/ && python3 -m http.server -d site   # náhled webu na http://localhost:8000
```

## První nastavení na GitHubu

1. Settings → Pages → *Build and deployment* → Source: **GitHub Actions**.
2. Pushni na `master` (nebo spusť workflow ručně v záložce Actions).

## Struktura

| Soubor | Co dělá |
|---|---|
| `kucharka.tex`, `cookbook.tex` | hlavní dokumenty českého a anglického PDF |
| `kucharka.sty` | vzhled receptů v PDF |
| `recepty/*.tex` | recepty (soubory začínající `_` se přeskakují) |
| `techniky/*.tex`, `obrazky/` | technologické postupy a jejich ilustrace |
| `scripts/build.py` | seřadí recepty pro LaTeX a vygeneruje web |
| `web/` | vzhled a skripty webu; modrotiskové látky kreslí `scripts/kresli_modrotisk.py` do `web/modrotisk/`, písma ve `web/pisma/` (licence OFL) |
| `.github/workflows/kucharka.yml` | sestavení a nasazení na Pages |
