#!/usr/bin/env python3
"""Sestaví kuchařku z receptů ve složce recepty/ (česky) a recepty/en/ (anglicky).

Vytvoří:
  build/seznam.tex, build/seznam-en.tex – seznamy receptů pro LaTeX podle kategorií
  site/, site/en/                       – statický web pro GitHub Pages

Použití:  python3 scripts/build.py
"""
from __future__ import annotations

import hashlib
import html
import json
import os
import re
import shutil
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
RECIPES = ROOT / "recepty"
BUILD = ROOT / "build"
SITE = ROOT / "site"
WEB = ROOT / "web"

REPO = os.environ.get("GITHUB_REPOSITORY", "VladimirPokorny/cookbook-tex")
BRANCH = os.environ.get("KUCHARKA_BRANCH", "master")


@dataclass(frozen=True)
class Lang:
    code: str
    src: Path            # složka s recepty
    out: str             # složka na webu ("" = kořen)
    list_file: str       # seznam pro LaTeX
    pdf: str
    scripts: tuple[str, ...]
    categories: tuple[str, ...]  # pořadí kategorií; ostatní následují abecedně
    t: dict[str, str]


CS = Lang(
    "cs", RECIPES, "", "seznam.tex", "kucharka.pdf",
    ("slovnik.js", "sklonovani.js", "porce.js"),
    ("Snídaně a pomazánky", "Občerstvení", "Polévky", "Hlavní jídla", "Italská kuchyně", "Vietnamská kuchyně", "Přílohy",
     "Saláty", "Moučníky", "Cukroví", "Pečivo", "Nápoje"),
    dict(title="Kuchařka", add="+ Přidat recept", new="novy-recept.tex", servings="Porce", time="Čas",
         ingredients="Suroviny", steps="Postup", note="Poznámka", source="Zdroj",
         edit="Upravit recept na GitHubu", count="receptů", download="Stáhnout celou kuchařku v PDF",
         search="Hledat recept nebo surovinu…", unit="porce", other="Ostatní", switch="English"),
)
EN = Lang(
    "en", RECIPES / "en", "en", "seznam-en.tex", "cookbook.pdf",
    ("english.js", "porce.js"),
    ("Breakfasts and Spreads", "Party Food", "Soups", "Main Courses", "Italian Cuisine", "Vietnamese Cuisine", "Side Dishes",
     "Salads", "Desserts", "Christmas Biscuits", "Breads and Yeast Bakes", "Drinks"),
    dict(title="Cookbook", add="+ Add recipe", new="new-recipe.tex", servings="Serves", time="Time",
         ingredients="Ingredients", steps="Method", note="Note", source="Source",
         edit="Edit this recipe on GitHub", count="recipes", download="Download the whole cookbook as a PDF",
         search="Search for a recipe or ingredient…", unit="servings", other="Other", switch="Česky"),
)


# ---------------------------------------------------------------- parsování
def strip_comments(tex: str) -> str:
    return re.sub(r"(?<!\\)%.*", "", tex)


def read_group(s: str, i: int) -> tuple[str, int]:
    """Na pozici i musí být '{'. Vrátí obsah skupiny a index za ní."""
    if i >= len(s) or s[i] != "{":
        raise ValueError(f"očekávána '{{' na pozici {i}")
    depth, j = 0, i
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return s[i + 1 : j], j + 1
        j += 1
    raise ValueError("neuzavřená závorka")


def skip_ws(s: str, i: int) -> int:
    while i < len(s) and s[i].isspace():
        i += 1
    return i


def command_args(s: str, name: str, n: int) -> list[list[str]]:
    """Najde všechny výskyty \\name{..}{..} (n argumentů) v pořadí."""
    out = []
    for m in re.finditer(r"\\" + name + r"(?![A-Za-z])", s):
        i, args = m.end(), []
        try:
            for _ in range(n):
                i = skip_ws(s, i)
                a, i = read_group(s, i)
                args.append(a)
        except ValueError:
            continue
        out.append(args)
    return out


def first_arg(s: str, name: str) -> str:
    found = command_args(s, name, 1)
    return found[0][0].strip() if found else ""


def env_body(s: str, name: str) -> str:
    m = re.search(r"\\begin\{" + name + r"\}(.*?)\\end\{" + name + r"\}", s, re.S)
    return m.group(1) if m else ""


@dataclass
class Recipe:
    file: str
    slug: str
    title: str
    category: str
    servings: str
    time: str
    note: str
    source: str
    ingredients: list[tuple[str, str, str]] = field(default_factory=list)  # (typ, množství, text)
    steps: list[str] = field(default_factory=list)


def parse_recipe(path: Path) -> Recipe:
    tex = strip_comments(path.read_text(encoding="utf-8"))
    m = re.search(r"\\begin\{recept\}\s*", tex)
    if not m:
        raise ValueError(f"{path.name}: chybí \\begin{{recept}}{{Název}}")
    title, _ = read_group(tex, m.end())

    ingr_body = env_body(tex, "suroviny")
    items = []
    for m2 in re.finditer(r"\\(surovina|skupina)(?![A-Za-z])", ingr_body):
        i = m2.end()
        if m2.group(1) == "skupina":
            a, _ = read_group(ingr_body, skip_ws(ingr_body, i))
            items.append(("skupina", "", a.strip()))
        else:
            a, i = read_group(ingr_body, skip_ws(ingr_body, i))
            b, _ = read_group(ingr_body, skip_ws(ingr_body, i))
            items.append(("surovina", a.strip(), b.strip()))

    steps_body = env_body(tex, "postup")
    steps = [" ".join(p.split()) for p in re.split(r"\\krok(?![A-Za-z])", steps_body)[1:]]

    return Recipe(
        file=path.name,
        slug=path.stem,
        title=title.strip(),
        category=first_arg(tex, "kategorie"),
        servings=first_arg(tex, "porce"),
        time=first_arg(tex, "cas"),
        note=" ".join(first_arg(tex, "poznamka").split()),
        source=first_arg(tex, "zdroj"),
        ingredients=items,
        steps=[s for s in steps if s],
    )


# ------------------------------------------------------------ LaTeX -> HTML
def tex_to_html(s: str) -> str:
    s = html.escape(s, quote=False)
    reps = [
        (r"\\mnozstvi\{([^}]*)\}", r'<span class="mn">\1</span>'),
        (r"\\url\{([^}]*)\}", r'<a href="\1">\1</a>'),
        (r"\\href\{([^}]*)\}\{([^}]*)\}", r'<a href="\1">\2</a>'),
        (r"\\textbf\{([^}]*)\}", r"<strong>\1</strong>"),
        (r"\\(?:textit|emph)\{([^}]*)\}", r"<em>\1</em>"),
        (r"\\uv\{([^}]*)\}", "„\\1“"),
        (r"---", "—"), (r"--", "–"),
        (r"\\,", "\u202f"), (r"~", "\u00a0"),
        (r"\\%", "%"), (r"\\&amp;", "&amp;"), (r"\\\$", "$"), (r"\\#", "#"),
        (r"\\textdegree\{\}\s*|\\textdegree\s*", "°"),
    ]
    for pat, rep in reps:
        s = re.sub(pat, rep, s)
    s = re.sub(r"\\[A-Za-z]+\*?", "", s)  # neznámé příkazy zahodit
    return s.replace("{", "").replace("}", "")


def sort_key(text: str) -> str:
    # jednoduché české řazení: bez diakritiky, ale „ch“ až za „h“
    t = text.lower().replace("ch", "h\uffff")
    return "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c))


def grouped(recipes: list[Recipe], lang: Lang) -> list[tuple[str, list[Recipe]]]:
    cats: dict[str, list[Recipe]] = {}
    for r in recipes:
        cats.setdefault(r.category or lang.t["other"], []).append(r)
    order = lang.categories

    def key(cat: str):
        return (order.index(cat), "") if cat in order else (len(order), sort_key(cat))

    return [(c, sorted(cats[c], key=lambda r: sort_key(r.title) if lang is CS else r.title.lower()))
            for c in sorted(cats, key=key)]


# ------------------------------------------------------------------ výstupy
def write_latex_list(groups, lang: Lang) -> None:
    BUILD.mkdir(exist_ok=True)
    folder = lang.src.relative_to(ROOT).as_posix()
    lines = ["% Vygenerováno skriptem scripts/build.py — neupravujte ručně."]
    for cat, rs in groups:
        lines.append(f"\\kapitola{{{cat}}}")
        lines += [f"\\input{{{folder}/{r.slug}}}" for r in rs]
    (BUILD / lang.list_file).write_text("\n".join(lines) + "\n", encoding="utf-8")


def asset(name: str) -> str:
    """Název souboru s otiskem obsahu, aby prohlížeč po změně nepoužil starou verzi."""
    return f"{name}?v={hashlib.sha256((WEB / name).read_bytes()).hexdigest()[:10]}"


def add_url(lang: Lang) -> str:
    tpl = (lang.src / "_sablona.tex").read_text(encoding="utf-8")
    tpl = "\n".join(l for l in tpl.splitlines() if not l.startswith("%")) + "\n"
    folder = lang.src.relative_to(ROOT).as_posix()
    return (f"https://github.com/{REPO}/new/{BRANCH}/{folder}"
            f"?filename={lang.t['new']}&value={quote(tpl)}")


def page(title: str, body: str, lang: Lang, other_url: str, in_recipe: bool = False) -> str:
    home = "../" if in_recipe else ""                     # úvodní stránka v tomto jazyce
    root = home + ("../" if lang.out else "")             # kořen webu (styly, skripty)
    other = EN if lang is CS else CS
    return f"""<!DOCTYPE html>
<html lang="{lang.code}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="alternate" hreflang="{other.code}" href="{root}{other_url}">
<link rel="stylesheet" href="{root}{asset('style.css')}">
</head>
<body>
<header class="top"><a href="{home}index.html" class="brand">{lang.t['title']}</a>
<nav><a href="{root}{other_url}" lang="{other.code}" hreflang="{other.code}">{lang.t['switch']}</a>
<a href="{home}{lang.pdf}">PDF</a><a href="{add_url(lang)}" class="btn">{lang.t['add']}</a></nav></header>
<main>
{body}
</main>
</body>
</html>
"""


def other_page(lang: Lang, slug: str, other_slugs: set[str]) -> str:
    """Adresa téhož receptu v druhém jazyce, nebo jeho úvodní stránka (od kořene webu)."""
    prefix = "en/" if lang is CS else ""
    return f"{prefix}recept/{slug}.html" if slug in other_slugs else f"{prefix}index.html"


def recipe_page(r: Recipe, lang: Lang, other_slugs: set[str]) -> str:
    t = lang.t
    parts = [f"<h1>{tex_to_html(r.title)}</h1>", '<p class="meta">']
    if r.servings:
        m = re.match(r"(\D*?)(\d+(?:[.,]\d+)?)(.*)", r.servings)
        if m:
            num = m.group(2).replace(",", ".")
            unit = tex_to_html(m.group(3).strip())
            label = t["servings"] if lang is CS or not unit else "Makes"
            parts.append(f'<span>{label}: {tex_to_html(m.group(1))}<input id="porce" type="number" '
                         f'min="0.5" step="any" value="{num}" data-base="{num}">'
                         f' <span class="jedn">{unit}</span></span>')
        else:
            parts.append(f"<span>{t['servings']}: {tex_to_html(r.servings)}</span>")
    if r.time:
        parts.append(f"<span>{t['time']}: {tex_to_html(r.time)}</span>")
    parts.append(f'<span class="cat">{html.escape(r.category or t["other"])}</span></p>')

    parts.append(f'<div class="cols"><section><h2>{t["ingredients"]}</h2><ul class="ingr">')
    for kind, amount, text in r.ingredients:
        if kind == "skupina":
            parts.append(f'<li class="grp">{tex_to_html(text)}</li>')
        else:
            a = tex_to_html(amount)
            amt = f'<b class="amt">{a}</b> ' if a else ""
            parts.append(f'<li>{amt}<span class="co">{tex_to_html(text)}</span></li>')
    parts.append(f'</ul></section><section><h2>{t["steps"]}</h2><ol class="steps">')
    parts += [f"<li>{tex_to_html(s)}</li>" for s in r.steps]
    parts.append("</ol>")
    if r.note:
        parts.append(f'<aside class="note"><b>{t["note"]}:</b> {tex_to_html(r.note)}</aside>')
    parts.append('</section></div><footer class="rfoot">')
    if r.source:
        parts.append(f'<span>{t["source"]}: <a href="{html.escape(r.source)}">{html.escape(r.source)}</a></span>')
    folder = lang.src.relative_to(ROOT).as_posix()
    parts.append(f'<a href="https://github.com/{REPO}/edit/{BRANCH}/{folder}/{r.file}">{t["edit"]}</a>')
    parts.append("</footer>")
    root = "../../" if lang.out else "../"
    parts.append("".join(f'<script src="{root}{asset(n)}"></script>' for n in lang.scripts))
    return page(f"{r.title} – {t['title']}", "\n".join(parts), lang,
                other_page(lang, r.slug, other_slugs), in_recipe=True)


def index_page(groups, lang: Lang) -> str:
    t = lang.t
    total = sum(len(rs) for _, rs in groups)
    parts = [
        f"<h1>{t['title']}</h1>",
        f'<p class="meta">{total} {t["count"]} · <a href="{lang.pdf}">{t["download"]}</a></p>',
        f'<input id="hledat" type="search" placeholder="{t["search"]}" autofocus>',
    ]
    for cat, rs in groups:
        parts.append(f'<section class="catgrp"><h2>{html.escape(cat)}</h2><ul class="list">')
        for r in rs:
            words = " ".join([r.title] + [x for _, _, x in r.ingredients]).lower()
            words = re.sub(r"\\mnozstvi\{([^}]*)\}", r"\1", words)
            serv = f"{r.servings} {t['unit']}" if r.servings.strip().isdigit() else r.servings
            extra = " · ".join(x for x in [r.time, serv] if x)
            parts.append(f'<li data-q="{html.escape(words)}"><a href="recept/{r.slug}.html">'
                         f'{tex_to_html(r.title)}</a> <small>{tex_to_html(extra)}</small></li>')
        parts.append("</ul></section>")
    parts.append("""<script>
const q = document.getElementById('hledat');
const norm = s => s.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase();
q.addEventListener('input', () => {
  const t = norm(q.value.trim());
  document.querySelectorAll('.list li').forEach(li =>
    li.hidden = t && !norm(li.dataset.q).includes(t));
  document.querySelectorAll('.catgrp').forEach(g =>
    g.hidden = !g.querySelector('li:not([hidden])'));
});
</script>""")
    return page(t["title"], "\n".join(parts), lang, "en/index.html" if lang is CS else "index.html")


def load(lang: Lang) -> list[Recipe]:
    return [parse_recipe(p) for p in sorted(lang.src.glob("*.tex")) if not p.name.startswith("_")]


def main() -> None:
    recipes = {lang.code: load(lang) for lang in (CS, EN)}
    slugs = {code: {r.slug for r in rs} for code, rs in recipes.items()}

    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir()
    for f in WEB.iterdir():
        shutil.copy(f, SITE / f.name)

    for lang, other in ((CS, EN), (EN, CS)):
        rs = recipes[lang.code]
        groups = grouped(rs, lang)
        write_latex_list(groups, lang)
        out = SITE / lang.out
        (out / "recept").mkdir(parents=True)
        (out / "index.html").write_text(index_page(groups, lang), encoding="utf-8")
        for r in rs:
            (out / "recept" / f"{r.slug}.html").write_text(
                recipe_page(r, lang, slugs[other.code]), encoding="utf-8")
        (out / "recepty.json").write_text(
            json.dumps([r.__dict__ for r in rs], ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"Hotovo ({lang.code}): {len(rs)} receptů → build/{lang.list_file}, {out.relative_to(ROOT)}/")

    missing = sorted(slugs["cs"] - slugs["en"])
    if missing:
        print("Bez anglického překladu:", ", ".join(missing))


if __name__ == "__main__":
    main()
