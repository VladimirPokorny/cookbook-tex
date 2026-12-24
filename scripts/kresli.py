#!/usr/bin/env python3
"""Nakreslí ilustrace k technologickým postupům do složky obrazky/ (SVG pro web, PDF pro LaTeX).

Spouští se jen při změně obrázků, výsledky jsou v repozitáři:
  pip install cairocffi && python3 scripts/kresli.py
V obrázcích jsou jen čísla a značky, proto slouží české i anglické verzi.
"""
import math
import random
from pathlib import Path

import cairocffi as cairo

OUT = Path(__file__).resolve().parent.parent / "obrazky"


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


OBRYS, TESTO, SVETLO, TAH, TAH_SV = map(rgb, ("#8a5a2b", "#f2dcae", "#fbf0d3", "#d9773f", "#f0a878"))
KURKA, KURKA_SV, KURKA_OB = map(rgb, ("#d2934a", "#ecbf7d", "#74431a"))
TEXT, SEDA = map(rgb, ("#2b2420", "#9a928a"))
SUROVE = (TESTO, SVETLO, OBRYS)
VYBRANY = (TAH, TAH_SV, OBRYS)
PECENE = (KURKA, KURKA_SV, KURKA_OB)


def obrazek(name, w, h, draw):
    OUT.mkdir(exist_ok=True)
    for ext, S in (("svg", cairo.SVGSurface), ("pdf", cairo.PDFSurface)):
        s = S(str(OUT / f"{name}.{ext}"), w, h)
        c = cairo.Context(s)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        draw(c)
        s.finish()


def text(c, s, x, y, size=26, col=TEXT):
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    e = c.text_extents(s)
    c.move_to(x - e[2] / 2 - e[0], y - e[3] / 2 - e[1])
    c.set_source_rgb(*col)
    c.show_text(s)
    c.new_path()


def cislo(c, s, x, y, col=TEXT):
    c.new_path()
    c.arc(x, y, 19, 0, 7)
    c.set_source_rgb(1, 1, 1)
    c.fill_preserve()
    c.set_source_rgb(*col)
    c.set_line_width(2.5)
    c.stroke()
    text(c, s, x, y, 22, col)


def sipka(c, pts, col=TEXT, w=5):
    c.set_source_rgb(*col)
    c.set_line_width(w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(*pts[0])
    if len(pts) == 4:
        c.curve_to(*pts[1], *pts[2], *pts[3])
    else:
        c.line_to(*pts[1])
    c.stroke()
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    a = math.atan2(y1 - y0, x1 - x0)
    for d in (2.55, -2.55):
        c.move_to(x1, y1)
        c.line_to(x1 + 17 * math.cos(a + d), y1 + 17 * math.sin(a + d))
        c.stroke()


# ------------------------------------------------------------------ prameny
def pramen(c, pts, sirky, barvy):
    """Kus pramene: body osy, poloviční šířky v nich a barvy (výplň, odlesk, obrys)."""
    n = len(pts)
    L, R, H = [], [], []
    for i, (x, y) in enumerate(pts):
        (x0, y0), (x1, y1) = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        r = sirky[i]
        L.append((x + nx * r, y + ny * r))
        R.append((x - nx * r, y - ny * r))
        H.append((x + (nx * .3 if nx < 0 or (nx == 0 and ny < 0) else -nx * .3) * r,
                  y + (ny * .3 if nx < 0 or (nx == 0 and ny < 0) else -ny * .3) * r, r))
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.move_to(*L[0])
    for p in L[1:] + R[::-1]:
        c.line_to(*p)
    c.close_path()
    c.set_source_rgb(*barvy[0])
    c.fill_preserve()
    c.set_line_width(.8)
    c.stroke()
    for i in range(n - 1):
        c.set_source_rgb(*barvy[1])
        c.set_line_width(H[i][2] * .5)
        c.move_to(*H[i][:2])
        c.line_to(*H[i + 1][:2])
        c.stroke()
    c.set_source_rgb(*barvy[2])
    c.set_line_width(2.4)
    for side in (L, R):
        c.move_to(*side[0])
        for p in side[1:]:
            c.line_to(*p)
        c.stroke()


# ------------------------------------------------------------------ copy
def tahy(n, vzor, pocet):
    """Krajní pravý pramen jde doleva; vzor po jednom prameni: O = přes, U = pod.
    Vrací křížení (čas, levá pozice, zda je pramen jdoucí zprava nahoře)."""
    return [(2 * k + i, n - 2 - i, v == "O") for k in range(pocet) for i, v in enumerate(vzor)]


def cop3(pocet):
    return [(t, 1 - t % 2, t % 2 == 0) for t in range(pocet)]


def spirala(pocet):
    return [(t, 0, True) for t in range(pocet)]


def drahy(n, krizeni):
    """Pozice každého pramene v celých časech a vrstva v každém kroku."""
    T = max(t for t, _, _ in krizeni) + 1
    poradi = list(range(n))
    X = [[i] for i in range(n)]
    Z = [[] for _ in range(n)]
    for t in range(T):
        z = [1] * n
        obsazeno = set()
        for _, p, prava in (k for k in krizeni if k[0] == t):
            assert not {p, p + 1} & obsazeno
            obsazeno |= {p, p + 1}
            a, b = poradi[p], poradi[p + 1]
            z[b], z[a] = (2, 0) if prava else (0, 2)
            poradi[p], poradi[p + 1] = b, a
        for s in range(n):
            X[s].append(poradi.index(s))
            Z[s].append(z[s])
    return X, Z, T


def spline(P, u):
    i = min(int(u), len(P) - 2)
    f = u - i
    p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
    return .5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f
                 + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)


def cop(c, n, krizeni, bod, sirka, barva):
    """bod(v, u) → souřadnice; v je pozice napříč vůči středu, u podíl délky 0–1."""
    X, Z, T = drahy(n, krizeni)
    kraj = n - 2                      # začátek a konec, kde se ještě nekříží všechny prameny
    X = [x[kraj:T + 1 - kraj] for x in X]
    Z = [z[kraj:T - kraj] for z in Z]
    T -= 2 * kraj
    M = 10
    for t in range(T):
        for s in sorted(range(n), key=lambda s: Z[s][t]):
            us = [min(T, max(0, t + (j - .6) / (M - 1.2))) for j in range(M + 1)]
            pts = [bod(spline(X[s], u) - (n - 1) / 2, u / T) for u in us]
            pramen(c, pts, [sirka(u / T) for u in us], barva(s))


def bochanek(c, n, krizeni, cx, cy, delka, rozestup, svisle=False, barvy=PECENE, w=.56):
    """Hotový cop se zúženými konci."""
    def tvar(u):
        return max(.05, math.sin(math.pi * min(1, max(0, .004 + u * .992))) ** .55)

    def bod(v, u):
        a, b = (u - .5) * delka, v * rozestup * tvar(u)
        return (cx + b, cy + a) if svisle else (cx + a, cy - b)
    cop(c, n, krizeni, bod, lambda u: rozestup * w * tvar(u), lambda s: barvy)


# ------------------------------------------------------------------ návod na pletení
def vejir(n, W, H):
    """Prameny nahoře spojené, dole rozložené vedle sebe."""
    dx = min(78, (W - 130) / (n - 1))
    r = min(19, dx * .3)

    def osa(i, konec=H - 62):
        v = i - (n - 1) / 2
        return [(W / 2 + v * (r * 1.15 + (dx - r * 1.15) * (lambda q: q * q * (3 - 2 * q))(min(1, (k / 24) * 1.12))), 34 + (konec - 34) * k / 24)
                for k in range(25)]
    return osa, r


def spoj(c, n, W, r):
    c.new_path()
    c.save()
    c.translate(W / 2, 32)
    c.scale(1, .3)
    c.arc(0, 0, n * r * .62 + 8, 0, 7)
    c.restore()
    c.set_source_rgb(*TESTO)
    c.fill_preserve()
    c.set_source_rgb(*OBRYS)
    c.set_line_width(2.4)
    c.stroke()


def zacatek(n):
    W, H = 560, 380

    def draw(c):
        osa, r = vejir(n, W, H)
        for i in range(n):
            pramen(c, osa(i), [r] * 25, SUROVE)
            cislo(c, str(i + 1), osa(i)[-1][0], H - 28)
        spoj(c, n, W, r)
    return W, H, draw


def prvni_tah(n, vzor):
    W, H = 560, 380

    def draw(c):
        osa, r = vejir(n, W, H)
        # původní místo pramene
        duch = osa(n - 1)
        c.set_dash([7, 7])
        c.set_source_rgb(*SEDA)
        c.set_line_width(2)
        for d in (-r, r):
            c.move_to(duch[9][0] + d, duch[9][1])
            for x, y in duch[10:]:
                c.line_to(x + d, y)
            c.stroke()
        c.set_dash([])
        for i in range(n - 1):
            pramen(c, osa(i), [r] * 25, SUROVE)
        # krajní pravý pramen jde přes ostatní doleva
        a, b = osa(n - 1)[6], (osa(0)[17][0] - r * 2.6, 250)
        cesta = osa(n - 1)[:7]
        k1, k2 = (a[0] + 30, a[1] + 62), (b[0] + 175, b[1] - 62)
        for j in range(1, 41):
            t = j / 40
            cesta.append(tuple((1 - t) ** 3 * a[m] + 3 * (1 - t) ** 2 * t * k1[m] + 3 * (1 - t) * t * t * k2[m] + t ** 3 * b[m]
                               for m in (0, 1)))
        pramen(c, cesta, [r] * len(cesta), VYBRANY)
        for krok, v in enumerate(vzor):
            i = n - 2 - krok
            o = osa(i)
            y = min(((x - p) ** 2 + (yy - q) ** 2, yy) for x, yy in o for p, q in cesta[7:])[1]
            if v == "U":
                c.save()
                c.rectangle(0, y - r * 2.7, W, r * 5.4)
                c.clip()
                pramen(c, o, [r] * 25, SUROVE)
                c.restore()
        for i in range(n - 1):
            cislo(c, str(i + 1), osa(i)[-1][0], H - 28)
        cislo(c, str(n), b[0] - 4, b[1] + 30, TAH)
        spoj(c, n, W, r)
        x = duch[-1][0]
        cislo(c, str(n), x, H - 28, SEDA)
    return W, H, draw


def rozpleteno(n, vzor, tahu):
    W, H = 560, 470
    volne = 6

    def draw(c):
        kr = tahy(n, vzor, tahu)
        T = max(t for t, _, _ in kr) + 1
        # za posledním křížením pokračují volné konce
        X, Z, _ = drahy(n, kr)
        posledni = max(range(n), key=lambda s: X[s][-1])
        for s in range(n):
            X[s] += [X[s][-1]] * volne
            Z[s] += [1] * volne
        L = T + volne
        uzke, siroke, r = 36, 74, 19

        def bod(v, t):
            k = min(1, max(0, (t - T + .6) / (volne - .6)))
            k = k * k * (3 - 2 * k)
            zac = min(1, .62 + t * .12)
            return W / 2 + v * (uzke + (siroke - uzke) * k) * zac, 40 + (H - 105) * t / L
        M = 10
        for t in range(L):
            for s in sorted(range(n), key=lambda s: Z[s][t]):
                us = [min(L, max(0, t + (j - .6) / (M - 1.2))) for j in range(M + 1)]
                pramen(c, [bod(spline(X[s], u) - (n - 1) / 2, u) for u in us],
                       [r * (1 if u > 1 else .85 + .15 * u) for u in us], VYBRANY if s == posledni else SUROVE)
        spoj(c, n, W, 15)
        for s in range(n):
            x, y = bod(X[s][-1] - (n - 1) / 2, L)
            cislo(c, str(X[s][-1] + 1), x, y + 34, TAH if s == posledni else TEXT)
    return W, H, draw


# ------------------------------------------------------------------ ostatní obrázky
def patra(c):
    for x, n, kr, roz in ((95, 4, tahy(4, "OUO", 10), 30), (275, 3, cop3(17), 30), (420, 2, spirala(11), 30)):
        bochanek(c, n, kr, x, 175, 310, roz, True, SUROVE)
        text(c, str(n), x, 360, 28)


def na_sebe(c):
    c.set_source_rgba(0, 0, 0, .10)
    c.save()
    c.translate(280, 214)
    c.scale(1, .11)
    c.arc(0, 0, 262, 0, 7)
    c.restore()
    c.fill()
    bochanek(c, 4, tahy(4, "OUO", 12), 280, 128, 500, 41)
    bochanek(c, 3, cop3(21), 280, 116, 425, 31)
    bochanek(c, 2, spirala(14), 280, 107, 345, 24)


def hotova6(c):
    c.set_source_rgba(0, 0, 0, .10)
    c.save()
    c.translate(280, 212)
    c.scale(1, .11)
    c.arc(0, 0, 262, 0, 7)
    c.restore()
    c.fill()
    bochanek(c, 6, tahy(6, "OOUOO", 14), 280, 115, 510, 32, w=.6)


def sklenice(c, x, y, hladina, bublin, den):
    w, h = 84, 150
    top = y + h - hladina
    c.save()
    c.rectangle(x - w / 2 + 3, y, w - 6, h - 3)
    c.clip()
    c.set_source_rgb(*rgb("#dcc39a"))
    c.move_to(x - w / 2, y + h)
    c.line_to(x - w / 2, top)
    c.curve_to(x - w / 4, top - bublin * .45, x + w / 4, top - bublin * .45, x + w / 2, top)
    c.line_to(x + w / 2, y + h)
    c.fill()
    rnd = random.Random(den * 7)
    for _ in range(bublin):
        r = rnd.uniform(2, 2.5 + bublin * .14)
        c.arc(x + rnd.uniform(-w / 2 + 9, w / 2 - 9), rnd.uniform(top + 8, y + h - 8), r, 0, 7)
        c.set_source_rgb(*rgb("#f6ead0"))
        c.fill_preserve()
        c.set_source_rgb(*rgb("#b89562"))
        c.set_line_width(1)
        c.stroke()
    c.restore()
    c.set_source_rgb(*rgb("#7f8f98"))
    c.set_line_width(3)
    c.move_to(x - w / 2, y - 6)
    c.line_to(x - w / 2, y + h - 8)
    c.curve_to(x - w / 2, y + h, x - w / 2, y + h, x - w / 2 + 8, y + h)
    c.line_to(x + w / 2 - 8, y + h)
    c.curve_to(x + w / 2, y + h, x + w / 2, y + h, x + w / 2, y + h - 8)
    c.line_to(x + w / 2, y - 6)
    c.stroke()
    c.rectangle(x - w / 2 - 5, y - 16, w + 10, 11)
    c.set_source_rgb(*rgb("#c9b28f"))
    c.fill()
    # gumička označuje hladinu po přikrmení
    c.set_source_rgb(*TAH)
    c.set_line_width(5)
    c.move_to(x - w / 2 - 2, y + h - 58)
    c.line_to(x + w / 2 + 2, y + h - 58)
    c.stroke()
    cislo(c, str(den), x, y + h + 32)


def kvasek(c):
    for i, (hl, b) in enumerate(((58, 2), (72, 9), (66, 12), (92, 22), (122, 34))):
        sklenice(c, 62 + i * 109, 34, hl, b, i + 1)


def miska(c, x, y, pena):
    if pena:
        rnd = random.Random(4)
        c.save()
        c.rectangle(0, 0, 600, y + 4)
        c.clip()
        for _ in range(130):
            a = rnd.uniform(-1, 1)
            r = rnd.uniform(6, 13)
            c.arc(x + a * 84, y - rnd.uniform(0, 1) * 44 * math.sqrt(1 - a * a) + 4, r, 0, 7)
            c.set_source_rgb(*rgb(rnd.choice(("#ead2a4", "#f3e2be", "#e0c28c"))))
            c.fill_preserve()
            c.set_source_rgb(*rgb("#b98f57"))
            c.set_line_width(1)
            c.stroke()
        c.restore()
    else:
        c.save()
        c.translate(x, y + 2)
        c.scale(1, .16)
        c.arc(0, 0, 96, 0, 7)
        c.restore()
        c.set_source_rgb(*rgb("#efe0c2"))
        c.fill()
    c.move_to(x - 112, y)
    c.curve_to(x - 100, y + 108, x - 50, y + 112, x, y + 112)
    c.curve_to(x + 50, y + 112, x + 100, y + 108, x + 112, y)
    c.close_path()
    c.set_source_rgb(*rgb("#dfe6e8"))
    c.fill_preserve()
    c.set_source_rgb(*rgb("#7f8f98"))
    c.set_line_width(3)
    c.stroke()


def drozdi(c):
    miska(c, 130, 82, False)
    sipka(c, [(258, 120), (312, 120)])
    text(c, "10 min", 285, 92, 20)
    miska(c, 440, 82, True)


def jiska(c):
    for i, (col, t) in enumerate((("#f3dfa6", "1–2 min"), ("#dca858", "3–5 min"), ("#8a5427", "8–10 min"))):
        x, y = 98 + i * 182, 88
        c.set_source_rgb(*rgb("#4c5257"))
        c.set_line_width(17)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x + 50, y + 50)
        c.line_to(x + 82, y + 82)
        c.stroke()
        c.arc(x, y, 72, 0, 7)
        c.fill()
        c.arc(x, y, 59, 0, 7)
        c.set_source_rgb(*rgb(col))
        c.fill()
        c.set_source_rgba(1, 1, 1, .35)
        c.set_line_width(5)
        for r in (18, 34, 48):
            c.arc(x, y, r, 3.4 + r / 30, 4.6 + r / 30)
            c.stroke()
        text(c, t, x, 188, 20)


def trojobal(c):
    rnd = random.Random(2)
    for i in range(3):
        x, y = 98 + i * 182, 84
        for r, col in ((74, "#c4ccd0"), (71, "#ffffff"), (53, ("#f7f3ea", "#f3c440", "#c98f4a")[i])):
            c.arc(x, y, r, 0, 7)
            c.set_source_rgb(*rgb(col))
            c.fill()
        for _ in range((60, 5, 230)[i]):
            a, d = rnd.uniform(0, 7), 49 * math.sqrt(rnd.random())
            c.arc(x + d * math.cos(a), y + d * math.sin(a), rnd.uniform(1, 2.6) if i != 1 else rnd.uniform(3, 7), 0, 7)
            c.set_source_rgb(*rgb(rnd.choice((("#e6dfd0", "#ffffff"), ("#fbe08a", "#f9d566"), ("#a96f30", "#dfae6d", "#8c5722"))[i])))
            c.fill()
        cislo(c, str(i + 1), x, 186)
        if i < 2:
            sipka(c, [(x + 80, y), (x + 101, y)], TAH)


if __name__ == "__main__":
    obrazek("pleteni6-1", *zacatek(6))
    obrazek("pleteni6-2", *prvni_tah(6, "OOUOO"))
    obrazek("pleteni6-3", *rozpleteno(6, "OOUOO", 5))
    obrazek("pleteni6-4", 560, 250, hotova6)
    obrazek("pleteni4-1", *prvni_tah(4, "OUO"))
    obrazek("patra-1", 520, 385, patra)
    obrazek("patra-2", 560, 250, na_sebe)
    obrazek("kvasek", 560, 240, kvasek)
    obrazek("drozdi", 570, 205, drozdi)
    obrazek("jiska", 560, 208, jiska)
    obrazek("trojobal", 560, 212, trojobal)
    print("Hotovo:", ", ".join(sorted(p.stem for p in OUT.glob("*.svg"))))
