#!/usr/bin/env python3
"""Nakreslí modrotiskové vzory webu do web/modrotisk/ (látky kategorií, kytice, bordura).

Vlastní kresba v duchu modrotisku: bílá rezerva na indigu, plné siluety, proužky a perličky.
Spouští se jen při změně:  python3 scripts/kresli_modrotisk.py
"""
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "web" / "modrotisk"
B, I, L = "#fbfaf5", "#1a2456", "#9dbdec"      # bílá rezerva, indigo, světlý druhý tisk


def f(d, c=B):
    return f'<path d="{d}" fill="{c}"/>'


def l(d, w=2.0, c=B):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def t(*pts, r=1.6, c=B):
    """Perličky: tečky, které v modrotisku dělají drátky v tiskařské formě."""
    return "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}"/>' for x, y in pts)


def kruh(r, n, x=0.0, y=0.0, od=0.0):
    return [(x + r * math.cos(od + 2 * math.pi * i / n), y + r * math.sin(od + 2 * math.pi * i / n)) for i in range(n)]


def g(inner, x=0.0, y=0.0, rot=0.0, s=1.0, sx=1):
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({s * sx:.3f} {s:.3f})">{inner}</g>'


def list_(n=15, w=4.4, c=B):
    return f(f"M0 0C{-w} {-n * .3} {-w} {-n * .75} 0 {-n}C{w} {-n * .75} {w} {-n * .3} 0 0Z", c) + l(f"M0 {-n * .16}V{-n * .7}", 1, I)


# ------------------------------------------------------------ motivy kategorií
def hrnec():
    return (f("M-19 -4H19V12C19 18 16 20 10 20H-10C-16 20 -19 18 -19 12Z") + f("M-21 -8C-20 -14 -10 -16 0 -16S20 -14 21 -8Z") + t((0, -19), r=2.8)
            + l("M-19 1H-25V7H-19M19 1H25V7H19", 2.6) + t(*kruh(5, 6, 0, 8), r=1.7, c=I) + t((0, 8), r=1.9, c=I) + t((-13, 8), (13, 8), r=1.4, c=I))


def vejce():
    return (f("M-10 0C-10 -13 -5 -22 0 -22S10 -13 10 0Z") + f("M-15 3H15C15 11 8 14 3 14.5V18C5 19 8 20 9 22H-9C-8 20 -5 19 -3 18V14.5C-8 14 -15 11 -15 3Z")
            + t((-9, 7), (-4.5, 8.4), (0, 8.8), (4.5, 8.4), (9, 7), r=1.2, c=I) + t((-3, -13), (3, -8), (-3, -4), r=1.4, c=I))


def jednohubka():
    return (f("M-19 9C-19 3 -10 1 0 1S19 3 19 9V13C19 19 -19 19 -19 13Z") + f("M-16 -2C-10 -6 10 -6 16 -2C10 2 -10 2 -16 -2Z", L) + f("M-8 -15H8V-6H-8Z") + l("M0 -14V-24", 2)
            + t((0, -25), r=3) + t((-12, 11), (-6, 13), (0, 13.6), (6, 13), (12, 11), r=1.2, c=I) + t((-3, -11), (3, -10), r=1.5, c=I))


def polevka():
    return (f("M-22 0H22C21 13 13 19 6 20V22H-6V20C-13 19 -21 13 -22 0Z") + l("M-9 -5C-12 -9 -6 -12 -9 -17M0 -5C-3 -9 3 -12 0 -17M9 -5C6 -9 12 -12 9 -17", 2.2, L)
            + t(*[(x, 5) for x in range(-16, 17, 4)], r=1.2, c=I) + t((0, 12), (-5, 11), (5, 11), r=1.5, c=I))


def ryba():
    return (f("M-24 0C-15 -12 4 -13 13 -3L24 -11C21 -3 21 4 24 12L13 4C4 13 -15 12 -24 0Z") + t((-16.5, -2), r=1.8, c=I) + l("M-11 -8C-8 -3 -8 3 -11 8", 1.5, I)
            + "".join(l(f"M{x} {y}a2.7 2.7 0 0 1 0 5", 1.3, I) for x, y in ((-5, -7), (-5, -1), (1, -8), (1, -3), (1, 3), (7, -5), (7, 0))))


def rajce():
    return (f("M0 18C-16 19 -21 9 -19 0C-17 -8 -7 -10 0 -6C7 -10 17 -8 19 0C21 9 16 19 0 18Z") + "".join(g(f("M0 0C-3 -3 -2 -9 0 -12C2 -9 3 -3 0 0Z", L), 0, -5, r) for r in (-75, -38, 0, 38, 75))
            + t(*[(12 * math.cos(a), 6 + 7 * math.sin(a)) for a in (.3, .9, 1.57, 2.2, 2.8)], r=1.3, c=I))


def nudle():
    return (f("M-21 1H21C20 13 13 19 7 20V23H-7V20C-13 19 -20 13 -21 1Z") + "".join(l(f"M{x} -1C{x} -7 {x + 6} -7 {x + 6} -1", 1.7) for x in range(-18, 13, 6))
            + l("M-4 -7L13 -25M2 -7L20 -22", 2.1, L) + l("M-15 7L-11 11L-7 7L-3 11L1 7L5 11L9 7L13 11", 1.4, I))


def brambory():
    def b(x, y, r):
        return g(f("M-12 1C-12 -7 -5 -9 2 -8C10 -7 13 -2 12 3C10 9 3 10 -4 9C-9 8 -12 6 -12 1Z") + t((-5, -2), (3, 3), (6, -3), (-3, 5), r=1.2, c=I), x, y, r)
    return b(-10, 5, -15) + b(11, 4, 20) + f("M-13 14C-13 5 13 5 13 14C13 25 -13 25 -13 14Z", I) + b(0, 15, 0) + g(list_(15, 3.6, L), -2, -5, -22) + g(list_(16, 3.6, L), 2, -5, 18)


def salat():
    return "".join(g(f("M0 0C-9 -4 -10 -12 -7 -16C-8 -21 -4 -25 0 -26C4 -25 8 -21 7 -16C10 -12 9 -4 0 0Z", c) + l("M0 -3V-20M0 -8L-4 -12M0 -8L4 -12M0 -14L-3.5 -18M0 -14L3.5 -18", 1.2, I), 0, 17, r, s)
                   for r, c, s in ((-70, L, .95), (70, L, .95), (-37, B, 1.05), (37, B, 1.05), (0, B, 1.32))) + t((0, 20), r=2.4)


def babovka():
    return (f("M-21 14C-22 -2 -13 -15 0 -15S22 -2 21 14C13 19 -13 19 -21 14Z") + l("M-13 16C-15 3 -11 -8 -4 -13M13 16C15 3 11 -8 4 -13M-4.5 17C-5.5 5 -4 -6 -1 -13M4.5 17C5.5 5 4 -6 1 -13", 1.6, I)
            + t(*[(x, -20 - abs(x) * -.35) for x in (-15, -9, -3, 3, 9, 15)], r=1.5, c=L) + l("M-25 20C-13 24 13 24 25 20", 2.2))


def linecke():
    return (f"".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="{B}"/>' for x, y in kruh(11.5, 6, od=.52)) + f'<circle r="12" fill="{B}"/><circle r="6.6" fill="{I}"/><circle r="4.2" fill="{L}"/>'
            + t(*kruh(10, 12), r=1.05, c=I) + t(*kruh(16, 6, od=.52), r=1.7, c=I))


def klas():
    o = l("M0 24V-14", 1.8)
    for i, y in enumerate((10, 3, -4, -11)):
        o += g(list_(12, 3.8), 0, y, 34) + g(list_(12, 3.8), 0, y, -34)
    return o + g(list_(12, 3.8), 0, -14) + "".join(l(f"M{x} {y}L{x * 1.9} {y - 10}", 1, L) for x, y in ((6, -20), (-6, -20), (0, -25))) + g(list_(15, 3, L), 0, 23, 58) + g(list_(15, 3, L), 0, 23, -58)


def dzban():
    return (f("M-11 21C-17 11 -15 1 -8 -5C-6 -9 -7 -14 -9 -19H8C10 -14 7 -9 9 -5C15 1 17 11 11 21Z") + l("M10 -14C21 -17 23 0 14 4", 2.6) + l("M-9 -5C-3 -2.6 3 -2.6 9 -5", 1.4, I)
            + t(*kruh(4.8, 6, 0, 8), r=1.7, c=I) + t((0, 8), r=1.9, c=I) + t((-3, -12), (3, -12), r=1.2, c=I))


def nacini():
    m = l("M0 0C-10 -6 -9 -19 0 -23C9 -19 10 -6 0 0M0 0C-4 -7 -4 -17 0 -23C4 -17 4 -7 0 0", 1.7) + l("M0 1V20", 3.2)
    v = f("M0 1C-8 -2 -8 -15 0 -20C8 -15 8 -2 0 1Z") + l("M0 1V21", 3.2) + t((0, -13), (0, -8), r=1.3, c=I)
    return g(m, -4, 3, -30) + g(v, 4, 3, 30)


MOTIVY = [hrnec, vejce, jednohubka, polevka, ryba, rajce, nudle, brambory, salat, babovka, linecke, klas, dzban, nacini]


def ruzicka(n=6):
    return t(*kruh(5.2, n), r=1.9) + t((0, 0), r=1.9, c=L)


def snitka():
    return l("M0 9C-1 4 1 0 0 -5", 1.4) + g(list_(9, 2.6), 0, 5, 48) + g(list_(9, 2.6), 0, 3, -48) + t((0, -8), (-3, -6), (3, -6), r=1.7)


# drobný tisk mezi hlavními motivy, u každé látky trochu jiný
MEZI = [
    lambda: ruzicka(), lambda: t(*[(x, y) for x in (-4, 0, 4) for y in (-4, 0, 4) if (x + y) % 8 == 0], r=1.5),
    lambda: l("M-6 0H6M0 -6V6", 1.6) + t((-4, -4), (4, -4), (4, 4), (-4, 4), r=1.3), lambda: snitka(), lambda: t(*kruh(6, 8), r=1.4) + t((0, 0), r=2.2),
    lambda: snitka(), lambda: g(ruzicka(5), s=.9), lambda: t((0, -5), (5, 0), (0, 5), (-5, 0), r=1.9), lambda: ruzicka(8), lambda: snitka(),
    lambda: g(f("M0 6C-8 0 -7 -6 -3 -6C-1 -6 0 -4 0 -3C0 -4 1 -6 3 -6C7 -6 8 0 0 6Z")), lambda: ruzicka(), lambda: t((0, -5), (0, 0), (0, 5), (-5, 0), (5, 0), r=1.6), lambda: t(*kruh(5, 5, od=-1.57), r=1.8)]


def latka(i):
    """Dlaždice 100 × 100 s posunutým opakováním: motiv, mezi nimi drobný tisk a perličky."""
    m, d = MOTIVY[i](), MEZI[i]()
    o = f'<rect width="100" height="100" fill="{I}"/>' + g(m, 25, 26, 0, .82) + g(m, 75, 76, 0, .82)
    for x, y in ((75, 26), (25, 76)):
        o += g(d, x, y, 0, 1.15)
    return o + t(*[(x, y) for x in (0, 50, 100) for y in (0, 50, 100)], r=1.5) + t((50, 13), (50, 37), (50, 63), (50, 87), (0, 25), (100, 25), (0, 75), (100, 75), r=.9, c=L)


# ------------------------------------------------------------ kytice a bordura
def karafiat(s=1.0):
    o = ""
    for a in range(-72, 73, 24):
        o += g(f("M0 0C-7 -14 -9 -27 -8 -37L-4.6 -33L-2.4 -40L0 -35L2.4 -40L4.6 -33L8 -37C9 -27 7 -14 0 0Z", L if a % 48 else B) + t((0, -26), (0, -20.5), (0, -15.5), r=1.25, c=I), rot=a)
    return g(o + f("M-7 3C-9 -6 -5 -11 0 -11S9 -6 7 3C4 8 -4 8 -7 3Z") + t((-3.4, -4), (3.4, -4), (0, 0), r=1.3, c=I) + t(*[(46 * math.sin(math.radians(a)), -46 * math.cos(math.radians(a))) for a in range(-84, 85, 12)], r=1.6), s=s)


def tulipan():
    return (f("M0 0C-15 -3 -17 -18 -13 -32C-9 -28 -7 -25 -5 -22C-4 -28 -2 -33 0 -37C2 -33 4 -28 5 -22C7 -25 9 -28 13 -32C17 -18 15 -3 0 0Z") + l("M-5 -21C-8 -13 -6 -6 0 -2C6 -6 8 -13 5 -21", 1.6, I)
            + t((0, -29), (0, -23), (0, -17), (0, -11), r=1.4, c=I) + t((-13, -37), (13, -37), (0, -42), r=1.8, c=L))


def makovice():
    return (f("M0 0C-11 -1 -14 -12 -9 -19C-6 -22 6 -22 9 -19C14 -12 11 -1 0 0Z") + f("M-12 -22L-8 -27L-5 -23L-2 -28L0 -24L2 -28L5 -23L8 -27L12 -22C8 -19 -8 -19 -12 -22Z", L)
            + l("M0 -2C-3 -7 -3 -14 0 -18C3 -14 3 -7 0 -2", 1.3, I) + t((-7, -8), (-7, -13), (7, -8), (7, -13), r=1.2, c=I))


def kytice():
    pul = l("M12 96C20 60 46 44 60 14", 2.8) + l("M22 98C50 84 86 84 108 58", 2.8) + l("M26 104C60 104 92 116 124 106", 2.8)
    pul += g(tulipan(), 62, 14, 18, 1.12) + g(makovice(), 110, 58, 44, 1.15) + g(g(klas(), 0, -24), 124, 106, 96, 1.12)
    for x, y, r, n, c in ((21, 72, -30, 20, B), (31, 59, 80, 22, L), (46, 42, -38, 19, B), (54, 88, -12, 19, L), (72, 82, 140, 21, B), (88, 75, 0, 18, B), (58, 105, 160, 17, B), (74, 107, 25, 19, L), (96, 111, 155, 17, B)):
        pul += g(list_(n, 5.2, c), x, y, r)
    pul += t((86, 8), (94, 18), (100, 28), (36, 2), (30, 14), (134, 74), (140, 84), (76, 60), (84, 52), (150, 128), (140, 134), (128, 138), r=1.9) + g(ruzicka(), 92, 128, 0, 1.3) + g(ruzicka(), 100, 2, 0, 1.2)
    o = g(pul) + g(pul, sx=-1) + l("M0 96V-6", 3) + g(list_(22, 5.4), 0, 60, 40) + g(list_(22, 5.4), 0, 60, -40) + g(list_(20, 5, L), 0, 36, 44) + g(list_(20, 5, L), 0, 36, -44)
    o += g(karafiat(1.18), 0, -4) + t((-9, 104), (0, 101), (9, 104), r=2)
    hr = (f("M-52 116H52V152C52 166 44 172 30 172H-30C-44 172 -52 166 -52 152Z") + f("M-57 106H57V114H-57Z") + l("M-52 126H-68V140H-52M52 126H68V140H52", 5)
          + t(*[(x, 124) for x in range(-45, 46, 6)], r=1.7, c=I) + t(*[(x, 165) for x in range(-33, 34, 6)], r=1.7, c=I))
    hr += g(f("M0 14C-19 0 -16 -13 -7 -13C-3 -13 0 -9 0 -6C0 -9 3 -13 7 -13C16 -13 19 0 0 14Z", I) + t((0, 1), (-5, -4), (5, -4), (0, 7), r=1.6), 0, 144)
    for s in (-1, 1):
        hr += g(l("M0 6C0 -2 2 -6 0 -12", 1.6, I) + g(f("M0 0C-4 -3 -4 -9 0 -12C4 -9 4 -3 0 0Z", I), 0, 3, 50) + g(f("M0 0C-4 -3 -4 -9 0 -12C4 -9 4 -3 0 0Z", I), 0, 3, -50) + t((0, -14), r=2.6, c=I), s * 31, 147)
    return o + hr


def bordura():
    """Pruh 60 × 54: perličky, oblouky a v každém tulipánek."""
    o = t(*[(x, 3) for x in range(0, 61, 6)], r=1.7) + l("M0 9.5H60", 2.4)
    o += l("M0 14C4 36 24 44 30 44S56 36 60 14", 2.2) + t(*[(30 + 25 * math.cos(a), 19 + 19 * math.sin(a)) for a in [math.pi * k / 8 for k in range(1, 8)]], r=1.3, c=L)
    o += g(tulipan(), 30, 14, 180, .5) + g(list_(11, 3), 0, 38, 38) + g(list_(11, 3), 0, 38, -38) + g(list_(11, 3), 60, 38, 38) + g(list_(11, 3), 60, 38, -38)
    return o + t((0, 43), (60, 43), r=2.6) + t((0, 50), (60, 50), (30, 50), r=1.8)


def svg(name, body, vb):
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{body}</svg>\n')


if __name__ == "__main__":
    for i in range(len(MOTIVY)):
        svg(f"latka-{i}", latka(i), "0 0 100 100")
    svg("kytice", kytice(), "-206 -66 412 242")
    svg("bordura", bordura(), "0 0 60 54")
    svg("puntik", t((10, 10), (30, 30), r=1.1, c=L), "0 0 40 40")
    print("Hotovo:", len(list(OUT.glob("*.svg"))), "obrázků,", sum(x.stat().st_size for x in OUT.glob("*.svg")) // 1024, "kB")
