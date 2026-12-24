#!/usr/bin/env python3
"""Sestaví kuchařku z receptů ve složce recepty/ (česky) a recepty/en/ (anglicky).

Vytvoří:
  build/seznam.tex, build/seznam-en.tex – seznamy receptů pro LaTeX podle kategorií
  build/obsah.tex, build/obsah-en.tex   – proklikávací obsah PDF podle kategorií a podle abecedy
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
TECHNIQUES = ROOT / "techniky"
IMAGES = ROOT / "obrazky"

REPO = os.environ.get("GITHUB_REPOSITORY", "VladimirPokorny/cookbook-tex")
BRANCH = os.environ.get("KUCHARKA_BRANCH", "master")


@dataclass(frozen=True)
class Lang:
    code: str
    src: Path            # složka s recepty
    tech: Path           # složka s technologickými postupy
    out: str             # složka na webu ("" = kořen)
    list_file: str       # seznam pro LaTeX
    pdf: str
    scripts: tuple[str, ...]
    categories: tuple[str, ...]  # pořadí kategorií; ostatní následují abecedně
    t: dict[str, str]


CS = Lang(
    "cs", RECIPES, TECHNIQUES, "", "seznam.tex", "kucharka.pdf",
    ("slovnik.js", "sklonovani.js", "porce.js", "recept.js"),
    ("Úplné základy", "Snídaně a pomazánky", "Občerstvení", "Polévky", "Hlavní jídla", "Italská kuchyně", "Vietnamská kuchyně", "Přílohy",
     "Saláty", "Moučníky", "Cukroví", "Pečivo", "Nápoje"),
    dict(title="Kuchařka", add="Přidat recept", new="novy-recept.tex", servings="Porce", time="Čas",
         ingredients="Suroviny", steps="Postup", note="Poznámka", source="Zdroj",
         edit="Upravit recept na GitHubu", count="receptů", download="Stáhnout celou kuchařku v PDF",
         search="Hledat recept nebo surovinu…", unit="porce", other="Ostatní", switch="English", techniques="Technologické postupy", see="Postupy",
         sides="Přílohy", goes_with="Hodí se k", used_in="Použiješ v receptech",
         lead="{n} receptů, od vařených brambor po vánočku ze šesti pramenů.",
         wait="+ čekání", quick="Do 30 minut", pick="Vyber za mě", less="Ubrat porce", more="Přidat porce",
         wake="Nechat displej svítit", waking="Displej zůstane svítit",
         empty="Takový recept tu zatím není. Zkus kratší slovo nebo jen jednu surovinu."),
)
EN = Lang(
    "en", RECIPES / "en", TECHNIQUES / "en", "en", "seznam-en.tex", "cookbook.pdf",
    ("english.js", "porce.js", "recept.js"),
    ("The Basics", "Breakfasts and Spreads", "Party Food", "Soups", "Main Courses", "Italian Cuisine", "Vietnamese Cuisine", "Side Dishes",
     "Salads", "Desserts", "Christmas Biscuits", "Breads and Yeast Bakes", "Drinks"),
    dict(title="Cookbook", add="Add recipe", new="new-recipe.tex", servings="Serves", time="Time",
         ingredients="Ingredients", steps="Method", note="Note", source="Source",
         edit="Edit this recipe on GitHub", count="recipes", download="Download the whole cookbook as a PDF",
         search="Search for a recipe or ingredient…", unit="servings", other="Other", switch="Česky", techniques="Techniques", see="Techniques",
         sides="Serve with", goes_with="Goes with", used_in="Used in",
         lead="{n} recipes, from boiled potatoes to a six-strand Christmas loaf.",
         wait="+ waiting", quick="Under 30 minutes", pick="Pick one for me", less="Fewer servings", more="More servings",
         wake="Keep the screen on", waking="Screen stays on",
         empty="There is no such recipe yet. Try a shorter word or just one ingredient."),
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
    intro: str = ""
    links: list[str] = field(default_factory=list)  # související postupy (\viz)
    sides: list[str] = field(default_factory=list)  # doporučené přílohy (\priloha)


def parse_recipe(path: Path) -> Recipe:
    tex = strip_comments(path.read_text(encoding="utf-8"))
    m = re.search(r"\\begin\{(?:recept|technika)\}\s*", tex)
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
        intro=" ".join(first_arg(tex, "uvod").split()),
        links=[a[0].strip() for a in command_args(tex, "viz", 1)],
        sides=[a[0].strip() for a in command_args(tex, "priloha", 1)],
    )


# ------------------------------------------------------------ LaTeX -> HTML
def tex_to_html(s: str) -> str:
    s = html.escape(s, quote=False)
    reps = [
        (r"\s*\\obrazek\{([^}]*)\}\{([^}]*)\}",
         r'<figure><img src="@ROOT@obrazky/\1.svg" alt="" loading="lazy"><figcaption>\2</figcaption></figure>'),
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


# Slova, ze kterých se na webu udělá odkaz (první výskyt na stránce).
# Cíl začínající "postup/" je technologický postup, jinak recept.
AUTOLINKS = {
    "cs": [
        (r"housk\w+ knedl\w+", "recept/houskovy-knedlik"),
        (r"brambor\w+ knedl\w+", "recept/bramborovy-knedlik"),
        (r"dušen\w+ zel\w+", "recept/dusene-zeli"),
        (r"brambor\w+ salát\w*", "recept/bramborovy-salat"),
        (r"brambor\w+ kaš\w+", "recept/bramborova-kase"),
        (r"řeck\w+ salát\w*", "recept/recky-salat"),
        (r"tzatziki", "recept/tzatziki"),
        (r"hummus\w*", "recept/hummus"),
        (r"(?:omáčk\w+ )?nuoc cham", "recept/nuoc-cham"),
        (r"(?:viz )?kynut\w+ těst\w+", "recept/kynute-testo"),
        (r"jíšk\w+", "postup/jiska"),
        (r"(?<=vzejít )kvásek", "postup/kvasek-z-drozdi"),
        (r"mouce, vejci a strouhance", "postup/trojobal"),
        (r"cop ze 4 pramenů", "postup/pleteni-vanocky-432"),
        (r"uplést i ze šesti", "postup/pleteni-vanocky-6"),
    ],
    "en": [
        (r"bread dumplings?", "recept/houskovy-knedlik"),
        (r"potato dumplings?", "recept/bramborovy-knedlik"),
        (r"braised cabbage", "recept/dusene-zeli"),
        (r"potato salad", "recept/bramborovy-salat"),
        (r"mashed potatoes", "recept/bramborova-kase"),
        (r"Greek salad", "recept/recky-salat"),
        (r"tzatziki", "recept/tzatziki"),
        (r"hummus", "recept/hummus"),
        (r"nuoc cham(?: sauce)?", "recept/nuoc-cham"),
        (r"Basic Sweet Yeast Dough", "recept/kynute-testo"),
        (r"roux", "postup/jiska"),
        (r"(?<=minutes )until foamy", "postup/kvasek-z-drozdi"),
        (r"flour,(?: then)? egg(?:,| and)(?: then)? breadcrumbs", "postup/trojobal"),
        (r"Plait 4 of them", "postup/pleteni-vanocky-432"),
        (r"plait it from six ropes", "postup/pleteni-vanocky-6"),
    ],
}


# Běžná slova, která se prolinkují jen tam, kde má recept danou \\priloha.
SIDE_AUTOLINKS = {
    "cs": [(r"rýže", "recept/dusena-ryze"), (r"(?:vařené )?brambory", "recept/varene-brambory"),
           (r"hranolky", "recept/domaci-hranolky")],
    "en": [(r"rice", "recept/dusena-ryze"), (r"(?:boiled )?potatoes", "recept/varene-brambory"),
           (r"chips", "recept/domaci-hranolky")],
}


def autolink(page_html: str, lang_code: str, own: str, targets: set[str], used: set[str], sides: set[str]) -> str:
    """Doplní odkazy do textu mimo značky, existující odkazy a přepočítávaná množství."""
    parts = re.split(r'(<span class="mn">.*?</span>|<a .*?</a>|<figure>.*?</figure>|<[^>]+>)', page_html)
    patterns = AUTOLINKS[lang_code] + [x for x in SIDE_AUTOLINKS[lang_code] if x[1] in sides]
    for pattern, target in patterns:
        if target == own or target in used or target not in targets:
            continue
        for i in range(0, len(parts), 2):
            m = re.search(rf"(?<!\w){pattern}(?!\w)", parts[i], re.I)
            if m:
                link = f'<a href="../{target}.html">{m.group(0)}</a>'
                parts[i:i + 1] = [parts[i][:m.start()], link, parts[i][m.end():]]
                used.add(target)
                break
    return "".join(parts)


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
def contents_item(kind: str, r: Recipe) -> str:
    """Položka obsahu v PDF; kind je předpona návěští (recept, technika)."""
    return f"\\polozka{{{kind}:{r.slug}}}{{{r.title}}}"


def category_page(kind: str, rs: list[Recipe]) -> list[str]:
    """Seznam receptů na úvodní straně kategorie."""
    return ["\\begin{sloupce}[\\normalsize]", *(contents_item(kind, r) for r in rs), "\\end{sloupce}"]


def write_latex_list(groups, techniques: list[Recipe], lang: Lang) -> None:
    BUILD.mkdir(exist_ok=True)
    folder = lang.src.relative_to(ROOT).as_posix()
    lines = ["% Vygenerováno skriptem scripts/build.py — neupravujte ručně."]
    every = sorted((r for _, rs in groups for r in rs), key=lambda r: sort_key(r.title))

    def back(slug: str, technique: bool) -> str:
        """Zpětné odkazy: kde se příloha nebo postup hodí (stejně jako dole na webu)."""
        users = [r.slug for r in every if slug in (r.links if technique else r.sides)]
        return f"\\{'pouzitiv' if technique else 'hodisek'}{{{','.join(users)}}}" if users else ""

    for i, (cat, rs) in enumerate(groups):
        lines += [f"\\kapitola{{{i}}}{{{cat}}}", *category_page("recept", rs)]
        lines += [f"\\receptid{{{r.slug}}}\\input{{{folder}/{r.slug}}}{back(r.slug, False)}" for r in rs]
    if techniques:
        folder = lang.tech.relative_to(ROOT).as_posix()
        lines += [f"\\kapitola{{{len(groups)}}}{{{lang.t['techniques']}}}", *category_page("technika", techniques)]
        lines += [f"\\technikaid{{{r.slug}}}\\input{{{folder}/{r.slug}}}{back(r.slug, True)}" for r in techniques]
    (BUILD / lang.list_file).write_text("\n".join(lines) + "\n", encoding="utf-8")


ALPHABET = {"cs": ["A", "B", "C", "Č", "D", "E", "F", "G", "H", "Ch", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "Ř",
                   "S", "Š", "T", "U", "V", "W", "X", "Y", "Z", "Ž"],
            "en": list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")}


def letter(title: str, lang: Lang) -> str:
    """Písmeno rejstříku: v češtině mají Č, Ch, Ř, Š a Ž vlastní oddíl, Ú patří pod U."""
    known = ALPHABET[lang.code]
    if title[:2].capitalize() in known:
        return title[:2].capitalize()
    first = title[0].upper()
    return first if first in known else unicodedata.normalize("NFD", first)[0]


def write_latex_contents(groups, techniques: list[Recipe], lang: Lang) -> None:
    """Obsah PDF: řádek kategorií a recepty podle nich, pak řádek písmen a abecední rejstřík."""
    sections = [(cat, [("recept", r) for r in rs]) for cat, rs in groups]
    if techniques:
        sections.append((lang.t["techniques"], [("technika", r) for r in techniques]))

    lines = ["% Vygenerováno skriptem scripts/build.py — neupravujte ručně.", "\\obsahkategorie",
             "\\begin{rozcestnik}"]
    lines += [f"\\skok{{obsah:{i}}}{{{cat}}}" for i, (cat, _) in enumerate(sections)]
    lines += ["\\end{rozcestnik}", "\\begin{sloupce}"]
    for i, (cat, items) in enumerate(sections):
        lines.append(f"\\oddil{{{i}}}{{{cat}}}")
        lines += [contents_item(*x) for x in items]
    lines += ["\\end{sloupce}", "\\obsahabeceda", "\\begin{rozcestnik}[.15em]"]

    order = ALPHABET[lang.code]
    letters: dict[str, list] = {}
    for x in sorted((x for _, items in sections for x in items), key=lambda x: sort_key(x[1].title)):
        letters.setdefault(letter(x[1].title, lang), []).append(x)
    used = [c for c in order if c in letters]
    if len(used) != len(letters):
        raise SystemExit(f"Rejstřík: neznámé počáteční písmeno {sorted(set(letters) - set(used))}")
    lines += [f"\\skok{{pismeno:{order.index(c)}}}{{{c}}}" for c in used]
    lines += ["\\end{rozcestnik}", "\\begin{sloupce}"]
    for c in used:
        lines.append(f"\\pismeno{{{order.index(c)}}}{{{c}}}")
        lines += [contents_item(*x) for x in letters[c]]
    lines.append("\\end{sloupce}")
    (BUILD / lang.list_file.replace("seznam", "obsah")).write_text("\n".join(lines) + "\n", encoding="utf-8")


def asset(name: str) -> str:
    """Název souboru s otiskem obsahu, aby prohlížeč po změně nepoužil starou verzi."""
    return f"{name}?v={hashlib.sha256((WEB / name).read_bytes()).hexdigest()[:10]}"


def add_url(lang: Lang) -> str:
    tpl = (lang.src / "_sablona.tex").read_text(encoding="utf-8")
    tpl = "\n".join(l for l in tpl.splitlines() if not l.startswith("%")) + "\n"
    folder = lang.src.relative_to(ROOT).as_posix()
    return (f"https://github.com/{REPO}/new/{BRANCH}/{folder}"
            f"?filename={lang.t['new']}&value={quote(tpl)}")


POT = ('<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M5 12h22v12a4 4 0 0 1-4 4H9a4 4 0 0 1-4-4z" fill="none" '
       'stroke="currentColor" stroke-width="2.4"/><path d="M3 11.5h26M12 7.5h8M2 17h3M27 17h3" stroke="currentColor" '
       'stroke-width="3.2" stroke-linecap="round"/></svg>')


def towel(lang: Lang, category: str) -> str:
    """Třída vzoru utěrky pro kategorii (vzory jsou ve web/style.css)."""
    if category == lang.t["techniques"]:
        return "uterka u13"
    return f"uterka u{lang.categories.index(category) if category in lang.categories else 0}"


def short_time(text: str) -> str:
    """„1 hodina 15 minut + namáčení“ → „1 h 15 min +“ (v seznamu se + doplní slovem „čekání“)."""
    s = re.sub(r"\s*\(.*?\)", "", text)
    s = re.sub(r"\bhodin[ay]?\b", "h", re.sub(r"\bminut(?:es)?\b", "min", s))
    s = s.split(",")[0] if not re.search(r"\d,\d", s) else s
    return re.sub(r"\s*\+.*", " +", s)


def minutes(text: str) -> int:
    """Čas přípravy v minutách; recepty s namáčením nebo odležením se za rychlé nepočítají."""
    s = short_time(text).replace(",", ".")
    if "+" in s or not re.search(r"\d", s):
        return 9999
    h = re.search(r"([\d.]+) h", s)
    m = re.search(r"(\d+) min", s)
    return round(float(h[1]) * 60 if h else 0) + (int(m[1]) if m else 0) or 9999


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
<link rel="icon" href="{root}ikona.svg" type="image/svg+xml">
<meta name="theme-color" content="#1a2456">
<link rel="preload" href="{root}pisma/rakkas-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}{asset('style.css')}">
</head>
<body{'' if in_recipe else ' class="home"'}>
<header class="top"><a href="{home}index.html" class="brand" aria-label="{lang.t['title']}">{POT}<span>{lang.t['title']}</span></a>
<nav><a href="{root}{other_url}" lang="{other.code}" hreflang="{other.code}">{lang.t['switch']}</a>
<a href="{home}{lang.pdf}">PDF</a><a href="{add_url(lang)}" >{lang.t['add']}</a></nav></header>
{body}
</body>
</html>
"""


def other_page(lang: Lang, slug: str, other_slugs: set[str], folder: str) -> str:
    """Adresa téhož receptu v druhém jazyce, nebo jeho úvodní stránka (od kořene webu)."""
    prefix = "en/" if lang is CS else ""
    return f"{prefix}{folder}/{slug}.html" if slug in other_slugs else f"{prefix}index.html"


def recipe_page(r: Recipe, lang: Lang, other_slugs: set[str], techniques: dict[str, Recipe],
                recipes: dict[str, Recipe], technique: bool = False) -> str:
    """Stránka receptu, nebo technologického postupu (technique=True)."""
    t = lang.t
    category = t["techniques"] if technique else r.category or t["other"]
    anchor = "techniky" if technique else towel(lang, category).split()[-1]
    parts = [f'<div class="pruh {towel(lang, category)}"></div><main class="recept">',
             f'<a class="zpet" href="../index.html#{anchor}">{html.escape(category)}</a>',
             f"<h1>{tex_to_html(r.title)}</h1>", '<div class="meta">']
    if r.servings:
        m = re.match(r"(\D*?)(\d+(?:[.,]\d+)?)(.*)", r.servings)
        if m:
            num = m.group(2).replace(",", ".")
            unit = tex_to_html(m.group(3).strip())
            label = t["servings"] if lang is CS or not unit else "Makes"
            step = 10 if float(num) >= 30 else 2 if float(num) >= 10 else 1
            parts.append(f'<div class="porce"><label for="porce">{label} {tex_to_html(m.group(1)).strip()}</label> '
                         f'<span class="pocet"><button type="button" data-krok="-{step}" aria-label="{t["less"]}">−</button>'
                         f'<input id="porce" type="number" inputmode="decimal" min="0.5" step="any" value="{num}" data-base="{num}">'
                         f'<button type="button" data-krok="{step}" aria-label="{t["more"]}">+</button></span>'
                         f' <span class="jedn">{unit}</span></div>')
        else:
            parts.append(f"<span>{t['servings']}: {tex_to_html(r.servings)}</span>")
    if r.time:
        parts.append(f"<span>{t['time']} {tex_to_html(r.time)}</span>")
    parts.append("</div>")
    folder = "postup" if technique else "recept"

    def chips(label: str, where: str, items: list[Recipe]) -> str:
        links = "".join(f'<a href="../{where}/{x.slug}.html">{tex_to_html(x.title)}</a>' for x in items)
        return f'<p class="chips"><b>{label}:</b> {links}</p>' if items else ""

    # nahoře: přílohy a postupy k tomuto receptu
    parts.append(chips(t["sides"], "recept", [recipes[s] for s in r.sides]))
    parts.append(chips(t["see"], "postup", [techniques[s] for s in r.links]))
    if r.intro:
        parts.append(f'<p class="intro">{tex_to_html(r.intro)}</p>')

    parts.append('<div class="cols">' if r.ingredients else '<div class="cols one">')
    if r.ingredients:
        parts.append(f'<section class="suroviny"><h2>{t["ingredients"]}</h2><ul class="ingr">')
    for kind, amount, text in r.ingredients:
        if kind == "skupina":
            parts.append(f'<li class="grp">{tex_to_html(text)}</li>')
        else:
            a = tex_to_html(amount)
            amt = f'<b class="amt">{a}</b> ' if a else ""
            parts.append(f'<li><label><input type="checkbox"><span>{amt}<span class="co">{tex_to_html(text)}</span></span></label></li>')
    if r.ingredients:
        parts.append("</ul></section>")
    parts.append(f'<section><h2>{t["steps"]}</h2><ol class="steps">')
    parts += [f"<li>{tex_to_html(s)}</li>" for s in r.steps]
    parts.append("</ol>")
    if r.note:
        parts.append(f'<aside class="note"><b>{t["note"]}:</b> {tex_to_html(r.note)}</aside>')
    if not technique:
        parts.insert(parts.index("</div>") , f'<button type="button" class="tl displej" aria-pressed="false" hidden '
                     f'data-vyp="{t["wake"]}" data-zap="{t["waking"]}">{t["wake"]}</button>')
    # dole: opačný směr, tedy kde se příloha nebo postup hodí
    back = [x for x in recipes.values() if r.slug in (x.links if technique else x.sides)]
    parts.append(chips(t["used_in"] if technique else t["goes_with"], "recept",
                       sorted(back, key=lambda x: sort_key(x.title))))
    parts.append('</section></div><footer class="rfoot">')
    if r.source:
        parts.append(f'<span>{t["source"]}: <a href="{html.escape(r.source)}">{html.escape(r.source)}</a></span>')
    src = (lang.tech if technique else lang.src).relative_to(ROOT).as_posix()
    parts.append(f'<a href="https://github.com/{REPO}/edit/{BRANCH}/{src}/{r.file}">{t["edit"]}</a>')
    parts.append("</footer></main>")
    root = "../../" if lang.out else "../"
    parts.append("".join(f'<script src="{root}{asset(n)}"></script>' for n in lang.scripts))
    targets = {f"recept/{s}" for s in recipes} | {f"postup/{s}" for s in techniques}
    body = "\n".join(p for p in parts if p)
    start = body.index('<div class="cols')
    body = body[:start] + autolink(body[start:], lang.code, f"{folder}/{r.slug}", targets, set(),
                                   {f"recept/{s}" for s in r.sides})
    return page(f"{r.title} – {t['title']}", body.replace("@ROOT@", root), lang,
                other_page(lang, r.slug, other_slugs, folder), in_recipe=True)


def index_page(groups, techniques: list[Recipe], lang: Lang) -> str:
    t = lang.t
    total = sum(len(rs) for _, rs in groups)
    sections = [(cat, towel(lang, cat).split()[-1], "recept", rs) for cat, rs in groups]
    if techniques:
        sections.append((t["techniques"], "techniky", "postup", techniques))

    parts = [
        '<main><div class="uvod">',
        f"<h1>{t['title']}</h1>",
        f'<p class="lead">{t["lead"].format(n=total)}</p>',
        f'<div class="hledani"><input id="hledat" type="search" aria-label="{t["search"]}" placeholder="{t["search"]}">',
        f'<button type="button" class="tl" id="rychle" aria-pressed="false">{t["quick"]}</button>',
        f'<button type="button" class="tl" id="nahodne">{t["pick"]}</button></div></div>',
        '<ul class="vesak">',
    ]
    for cat, anchor, _, rs in sections:
        parts.append(f'<li><a href="#{anchor}"><span class="{towel(lang, cat)}"></span>{html.escape(cat)}'
                     f"<small>{len(rs)}</small></a></li>")
    parts.append(f'</ul><div class="seznamy"><p class="prazdno" hidden>{t["empty"]}</p>')
    for cat, anchor, folder, rs in sections:
        parts.append(f'<section class="catgrp" id="{anchor}"><h2><span class="{towel(lang, cat)}"></span>'
                     f'{html.escape(cat)}</h2><ul class="list">')
        for r in rs:
            words = " ".join([r.title, cat, r.intro] + [x for _, _, x in r.ingredients]).lower()
            words = re.sub(r"\\[A-Za-z]+\{([^}]*)\}", r"\1", words)
            parts.append(f'<li data-q="{html.escape(words)}" data-m="{minutes(r.time)}"><a href="{folder}/{r.slug}.html">'
                         f"<span>{tex_to_html(r.title)}</span> <small>{tex_to_html(short_time(r.time).replace('+', t['wait']))}</small></a></li>")
        parts.append("</ul></section>")
    parts.append(f'</div></main><script src="{"../" if lang.out else ""}{asset("uvod.js")}"></script>')
    return page(t["title"], "\n".join(parts), lang, "en/index.html" if lang is CS else "index.html")


def load(folder: Path) -> list[Recipe]:
    return [parse_recipe(p) for p in sorted(folder.glob("*.tex")) if not p.name.startswith("_")]


def main() -> None:
    recipes = {lang.code: load(lang.src) for lang in (CS, EN)}
    techs = {lang.code: sorted(load(lang.tech), key=lambda r: sort_key(r.title)) for lang in (CS, EN)}
    slugs = {code: {r.slug for r in rs} for code, rs in recipes.items()}

    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir()
    shutil.copytree(WEB, SITE, dirs_exist_ok=True)
    (SITE / "obrazky").mkdir()
    for f in IMAGES.glob("*.svg"):
        shutil.copy(f, SITE / "obrazky" / f.name)

    for lang, other in ((CS, EN), (EN, CS)):
        rs = recipes[lang.code]
        groups = grouped(rs, lang)
        tech = {r.slug: r for r in techs[lang.code]}
        for r in rs:
            for s in r.links:
                if s not in tech:
                    raise SystemExit(f"{r.file}: neznámý postup \\viz{{{s}}}")
            for s in r.sides:
                if s not in slugs[lang.code]:
                    raise SystemExit(f"{r.file}: neznámá příloha \\priloha{{{s}}}")
        by_slug = {r.slug: r for r in rs}
        write_latex_list(groups, techs[lang.code], lang)
        write_latex_contents(groups, techs[lang.code], lang)
        out = SITE / lang.out
        (out / "recept").mkdir(parents=True)
        (out / "postup").mkdir()
        (out / "index.html").write_text(index_page(groups, techs[lang.code], lang), encoding="utf-8")
        for r in rs:
            (out / "recept" / f"{r.slug}.html").write_text(
                recipe_page(r, lang, slugs[other.code], tech, by_slug), encoding="utf-8")
        for r in tech.values():
            (out / "postup" / f"{r.slug}.html").write_text(
                recipe_page(r, lang, {x.slug for x in techs[other.code]}, tech, by_slug, technique=True), encoding="utf-8")
        (out / "recepty.json").write_text(
            json.dumps([r.__dict__ for r in rs], ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"Hotovo ({lang.code}): {len(rs)} receptů, {len(tech)} postupů → build/{lang.list_file}, {out.relative_to(ROOT)}/")

    missing = sorted(slugs["cs"] - slugs["en"])
    if missing:
        print("Bez anglického překladu:", ", ".join(missing))


if __name__ == "__main__":
    main()
