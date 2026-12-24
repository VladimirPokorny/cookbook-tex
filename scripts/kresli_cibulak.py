#!/usr/bin/env python3
"""Nakreslí cibulákový dekor webu do web/cibulak/ (talíře kategorií, velký talíř a pás).

Vlastní kresba inspirovaná tradičním modrotiskem na porcelánu. Spouští se jen při změně:
  python3 scripts/kresli_cibulak.py
"""
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "web" / "cibulak"
T, S, M, V = "#1b3a8c", "#3f68b9", "#8fabdc", "#d3e0f4"   # tahy, stín, mytí, nejsvětlejší


def p(d, fill="none", w=0.0, stroke=T, extra=""):
    st = f' stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"' if w else ""
    return f'<path d="{d}" fill="{fill}"{st}{extra}/>'


def g(inner, x=0.0, y=0.0, rot=0.0, s=1.0, sx=1):
    t = f"translate({x:.2f} {y:.2f}) rotate({rot:.1f}) scale({s * sx:.3f} {s:.3f})"
    return f'<g transform="{t}">{inner}</g>'


def list_(l=14.0, w=4.0, fill=S, ohyb=2.0):
    """Lístek vyrůstající z počátku směrem nahoru."""
    return (p(f"M0 0C{-w} {-l * .3} {-w + ohyb} {-l * .75} {ohyb} {-l}C{w + ohyb} {-l * .65} {w} {-l * .25} 0 0Z", fill, .7)
            + p(f"M0 -1C{ohyb * .1} {-l * .4} {ohyb * .5} {-l * .7} {ohyb * .9} {-l * .86}", w=.6, stroke=V))


def cibule():
    """Hlavní motiv okraje: granátové jablko, kterému se odjakživa říká cibule."""
    o = g(list_(13, 3.6, S, -3), -1, -1, -62) + g(list_(13, 3.6, S, 3), 1, -1, 62)
    o += p("M-3.2 -20C-4 -25 -7.5 -26 -8 -30C-5 -29.4 -3.6 -28 -2.6 -26.4C-2.4 -29.6 -1 -32 0 -34.5C1 -32 2.4 -29.6 2.6 -26.4"
           "C3.6 -28 5 -29.4 8 -30C7.5 -26 4 -25 3.2 -20Z", M, .9)
    o += p("M0 0C-12 -1.5 -14.5 -13 -7.4 -18.6C-5.4 -20.2 -3.8 -20.6 -3.2 -21.4H3.2C3.8 -20.6 5.4 -20.2 7.4 -18.6C14.5 -13 12 -1.5 0 0Z", V, 1.15)
    o += p("M-1 -.6C-10.5 -3 -11.5 -12.5 -5.6 -17.6C-8.2 -12 -6.6 -5 -1 -.6Z", S) + p("M1 -.6C10.5 -3 11.5 -12.5 5.6 -17.6C8.2 -12 6.6 -5 1 -.6Z", M)
    o += p("M0 -1.4C-4.4 -6 -4.4 -14 -1.6 -20.4M0 -1.4C4.4 -6 4.4 -14 1.6 -20.4M0 -1.4V-20.4", w=.75)
    o += "".join(f'<circle cx="0" cy="{y}" r=".95" fill="{T}"/>' for y in (-6, -10, -14))
    return o


def kvet(n=11, r=10.5, stred=3.4):
    o = ""
    for i in range(n):
        o += g(p(f"M0 {-stred * .7}C-3.6 {-r * .62} -2.7 {-r * .98} 0 {-r}C2.7 {-r * .98} 3.6 {-r * .62} 0 {-stred * .7}Z", (V, M)[i % 2], .8)
               + p(f"M0 {-stred}V{-r * .72}", w=.6), rot=360 / n * i)
    o += f'<circle r="{stred}" fill="{S}" stroke="{T}" stroke-width=".9"/>'
    return o + p(f"M{-stred * .6} {-stred * .6}L{stred * .6} {stred * .6}M{stred * .6} {-stred * .6}L{-stred * .6} {stred * .6}", w=.6, stroke=V)


def pivonka():
    o = ""
    for r, n, f, z in ((17, 9, V, 0), (12.5, 7, M, 24), (8, 6, V, 8)):
        for i in range(n):
            o += g(p(f"M0 0C{-r * .62} {-r * .3} {-r * .5} {-r * .98} {-r * .16} {-r * .92}C{-r * .06} {-r * .84} {r * .06} {-r * .84} {r * .16} {-r * .92}"
                     f"C{r * .5} {-r * .98} {r * .62} {-r * .3} 0 0Z", f, .9) + p(f"M0 {-r * .3}V{-r * .66}", w=.55), rot=360 / n * i + z)
    return o + f'<circle r="3.4" fill="{S}" stroke="{T}" stroke-width=".9"/>' + "".join(
        f'<circle cx="{1.6 * math.cos(a):.2f}" cy="{1.6 * math.sin(a):.2f}" r=".6" fill="{V}"/>' for a in (0, 1.26, 2.5, 3.8, 5))


def polar(r, a):
    a = math.radians(a - 90)
    return r * math.cos(a), r * math.sin(a)


def okraj(n=6, k=1.0):
    """Okraj talíře o poloměru 100: střídavě cibule a květy, mezi nimi úponky."""
    o = f'<circle r="98.4" fill="none" stroke="{T}" stroke-width="2.6"/><circle r="94.6" fill="none" stroke="{T}" stroke-width=".8"/>'
    kr = 360 / n
    hotovo, o = o, ""
    for i in range(2):                # opakující se díl: jedna cibule a jeden květ
        a = i * kr
        b = a + kr
        A, B = polar(79, a + kr * .10), polar(79, b - kr * .10)
        c1, c2 = polar(97, a + kr * .36), polar(61, a + kr * .64)
        o += p(f"M{A[0]:.1f} {A[1]:.1f}C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {B[0]:.1f} {B[1]:.1f}", w=1.5)
        for f, r, rot, l, sx in ((.33, 86, 40, 12, 1), (.42, 83, 150, 13, 1), (.58, 75, -30, 13, 1), (.67, 72, 140, 11, -1)):
            x, y = polar(r, a + kr * f)
            o += g(list_(l * k, 3.6 * k, (S, M)[l == 13]), x, y, a + kr * f + rot, 1, sx)
        x, y = polar(88, a + kr * .52)
        o += g(p("M0 0C3 -3 7 -1 5.6 2.2C4.6 4.4 1.6 3.4 2.6 1.6", w=.9), x, y, a + kr * .5)
        if i % 2 == 0:
            x, y = polar(65.6, a)
            o += g(cibule(), x, y, a, .76 * k)
        else:
            x, y = polar(80, a)
            o += g(list_(13, 4), x, y, a + 112) + g(list_(13, 4, S, -2), x, y, a - 112) + g(kvet(), x, y, a, 1.16 * k)
    o = hotovo + f'<g id="dil">{o}</g>' + "".join(f'<use href="#dil" transform="rotate({kr * 2 * j:.0f})"/>' for j in range(1, n // 2))
    o += f'<circle r="62" fill="none" stroke="{T}" stroke-width="1.5"/>'
    return o + "".join(g(p("M-2.6 0A2.6 2.6 0 0 1 2.6 0", w=.8), *polar(59.6, j * 9), j * 9) for j in range(40))


# --------------------------------------------------- motivy uprostřed talířů
def para(x=0, y=0):
    return "".join(g(p("M0 0C-4 -4 4 -8 0 -13C-3 -17 2 -20 1 -23", w=1.9, stroke=S), x + d, y) for d in (-10, 0, 10))


def hrnec():
    return (p("M-28 -8V16C-28 25 -22 28 -14 28H14C22 28 28 25 28 16V-8Z", V, 2) + p("M-28 -8V16C-28 25 -22 28 -14 28H-6C-14 24 -16 16 -16 -8Z", M)
            + p("M-28 0H-37V7H-28M28 0H37V7H28", w=2.6) + p("M-32 -8H32C30 -17 18 -20 0 -20S-30 -17 -32 -8Z", M, 2) + p("M-5 -20C-6 -27 6 -27 5 -20", S, 1.8)
            + g(kvet(9, 10, 3.2), 6, 11, 0, .95))


def vejce():
    return (p("M-15 4C-15 -16 -7 -30 0 -30S15 -16 15 4Z", V, 2) + p("M-15 4C-15 -14 -9 -26 -3 -29C-8 -18 -9 -6 -7 4Z", M)
            + p("M-21 2H21C21 15 12 20 0 20S-21 15 -21 2Z", M, 2) + p("M-3 20C-3 26 -8 29 -14 31H14C8 29 3 26 3 20Z", S, 1.8)
            + p("M-14 8C-6 13 6 13 14 8", w=1.2, stroke=V) + g(list_(17, 5), -20, 27, -48) + g(list_(17, 5, S, -2), 20, 27, 48))


def chlebicek():
    return (p("M-34 14C-36 -2 -20 -14 0 -14S36 -2 34 14C24 22 -24 22 -34 14Z", V, 2) + p("M-34 14C-24 22 24 22 34 14L33 20C24 28 -24 28 -33 20Z", M, 1.8)
            + p("M-26 6C-22 -8 -8 -10 -4 0C-8 8 -20 12 -26 6Z", S, 1.4) + f'<ellipse cx="8" cy="1" rx="11" ry="8" fill="#fff" stroke="{T}" stroke-width="1.6"/><circle cx="8" cy="1" r="4.4" fill="{M}" stroke="{T}" stroke-width="1.2"/>'
            + g(list_(17, 4.5), 22, 8, 25) + g(list_(14, 4, M), 22, 8, 62) + p("M-16 -8L-13 -30", w=1.8) + f'<circle cx="-12.6" cy="-31" r="3.6" fill="{S}" stroke="{T}" stroke-width="1.3"/>')


def polevka():
    return (p("M-34 0H34C33 18 20 28 0 28S-33 18 -34 0Z", V, 2) + p("M-34 0C-33 18 -20 28 0 28C-14 24 -22 14 -23 0Z", M) + f'<ellipse rx="34" ry="8" fill="{M}" stroke="{T}" stroke-width="2"/>'
            + g(kvet(9, 9, 3), 3, 16, 0, .8) + para(-6, -10) + p("M12 0L34 -30", w=3.4) + p("M12 0L34 -30", w=1.2, stroke=V))


def ryba():
    o = p("M-36 0C-24 -18 4 -19 20 -4L36 -16C33 -4 33 6 37 17L20 5C4 19 -24 18 -36 0Z", V, 2) + p("M-14 -13.6C-6 -25 6 -24 12 -9.6Z", S, 1.6) + p("M-8 13.6C-4 22 4 22 6 11.4Z", S, 1.6)
    o += "".join(p(f"M{x} {y}A4.4 4.4 0 0 1 {x} {y + 7}", M if (x + y) % 2 else "none", 1) for x, y in ((-12, -10), (-12, -3), (-12, 4), (-5, -7), (-5, 0), (2, -10), (2, -3), (2, 4), (9, -7), (9, 0)))
    return o + p("M-20 -12.5C-14 -6 -14 6 -20 12.5", w=1.6) + f'<circle cx="-26.5" cy="-3" r="2.3" fill="{T}"/>' + p("M26 -7L31 -9M26 0H32M26 7L31 10", w=1) + g(list_(20, 5), -10, 30, 70) + g(list_(16, 4.5, M), -12, 30, -70)


def rajce():
    return (p("M0 28C-22 29 -32 14 -28 0C-25 -11 -12 -14 0 -9C12 -14 25 -11 28 0C32 14 22 29 0 28Z", V, 2) + p("M0 28C-22 29 -32 14 -28 0C-26 -8 -19 -12 -12 -12C-22 0 -18 20 0 28Z", M)
            + p("M12 -4C18 4 18 14 13 22M-2 -4C-1 6 -1 16 0 24", w=1) + "".join(g(list_(15, 3.8), 0, -9, r) for r in (-78, -38, 38, 78)) + p("M0 -9C0 -16 3 -20 6 -23", w=2.6)
            + g(list_(20, 7, M), 16, -14, 60))


def nudle():
    o = p("M-32 2H32C31 18 20 27 10 28V31H-10V28C-20 27 -31 18 -32 2Z", V, 2) + p("M-32 2C-31 18 -20 27 -10 28C-18 22 -22 12 -22 2Z", M)
    o += "".join(p(f"M{x} 2C{x} -8 {x + 10} -8 {x + 10} 2", w=1.7, stroke=(T, S)[i % 2]) for i, x in enumerate((-28, -21, -14, -7, 0, 7, 14)))
    return o + p("M-6 -4L22 -34M2 -4L32 -31", w=2.4) + g(kvet(9, 9, 3), 5, 15, 0, .85) + g(list_(15, 4), -20, -4, -35)


def brambory():
    def b(x, y, r, s):
        return g(p("M-17 2C-18 -9 -8 -13 2 -12C13 -11 19 -5 17 4C15 13 4 14 -5 13C-12 12 -16 9 -17 2Z", V, 1.9) + p("M-17 2C-18 -7 -11 -11 -5 -12C-12 -4 -10 8 -3 13C-12 12 -16 9 -17 2Z", M)
                 + "".join(p(f"M{a} {c}q1.6 -1.4 3.2 0", w=1.2) for a, c in ((1, -5), (8, 2), (-1, 5))), x, y, r, s)
    return b(-13, 4, -18, 1) + b(15, 3, 24, .95) + b(0, 18, 4, 1.08) + g(list_(19, 5), 0, -6, -24) + g(list_(21, 5, M), 0, -6, 8) + g(list_(17, 4.6), 0, -6, 40)


def salat():
    o = "".join(g(p("M0 0C-11 -6 -13 -16 -9 -22C-11 -27 -5 -33 0 -34C5 -33 11 -27 9 -22C13 -16 11 -6 0 0Z", f, 1.7) + p("M0 -2V-28M0 -10L-6 -16M0 -10L6 -16M0 -18L-5 -23M0 -18L5 -23", w=1), 0, 22, r, s)
                for r, f, s in ((-66, M, 1), (66, M, 1), (-34, V, 1.15), (34, V, 1.15), (0, V, 1.3)))
    return o + p("M-9 22C-5 28 5 28 9 22C4 18 -4 18 -9 22Z", S, 1.6)


def babovka():
    o = p("M-32 20C-34 -2 -20 -20 0 -20S34 -2 32 20C20 27 -20 27 -32 20Z", V, 2)
    o += "".join(p(d, f, 1.4) for d, f in (("M-23 23C-26 2 -18 -12 -5 -18C-12 -6 -14 10 -13 25Z", M), ("M-3 26C-6 8 -4 -8 0 -18C4 -8 6 8 3 26Z", M), ("M23 23C26 2 18 -12 5 -18C12 -6 14 10 13 25Z", M)))
    return o + f'<ellipse cy="-18" rx="9" ry="3.4" fill="{S}" stroke="{T}" stroke-width="1.6"/>' + "".join(f'<circle cx="{x}" cy="{y}" r="1.1" fill="{T}"/>' for x, y in ((-9, -4), (9, -2), (-8, 8), (9, 10), (-28, 10), (28, 8))) + p("M-38 27C-20 34 20 34 38 27", w=2)


def linecke():
    b = "".join(f'<circle cx="{polar(17, i * 60)[0]:.1f}" cy="{polar(17, i * 60)[1]:.1f}" r="12.5" fill="{V}" stroke="{T}" stroke-width="4"/>' for i in range(6))
    b += "".join(f'<circle cx="{polar(17, i * 60)[0]:.1f}" cy="{polar(17, i * 60)[1]:.1f}" r="12.4" fill="{V}"/>' for i in range(6)) + f'<circle r="18" fill="{V}"/>'
    b += "".join(p(f"M{polar(24, i * 60 - 14)[0]:.1f} {polar(24, i * 60 - 14)[1]:.1f}L{polar(24, i * 60 + 14)[0]:.1f} {polar(24, i * 60 + 14)[1]:.1f}", w=1.2, stroke=S) for i in range(6))
    return b + f'<circle r="10" fill="{S}" stroke="{T}" stroke-width="2"/>' + p("M-5 -3C-3 -6 1 -7 4 -5", w=1.6, stroke=V)


def vanocka():
    o = p("M-38 4C-30 -16 30 -16 38 4C30 22 -30 22 -38 4Z", M, 2)
    for i, x in enumerate(range(-27, 28, 9)):
        h = 13 * math.sqrt(max(.1, 1 - (x / 38) ** 2)) + 2
        o += p(f"M{x - 7} {4 + h * .5:.1f}C{x - 5} {4 - h:.1f} {x + 6} {4 - h * 1.05:.1f} {x + 8} {4 - h * .3:.1f}C{x + 5} {4 + h * .5:.1f} {x} {4 + h:.1f} {x - 7} {4 + h * .5:.1f}Z", (V, "#fff")[i % 2], 1.6)
        o += p(f"M{x - 2} {4 + h * .25:.1f}C{x} {4 - h * .5:.1f} {x + 3} {4 - h * .6:.1f} {x + 5} {4 - h * .5:.1f}", w=.9, stroke=S)
    return o + g(list_(17, 4.6), -8, 30, -72) + g(list_(17, 4.6, M), 8, 30, 72) + g(kvet(9, 8, 3), 0, 29, 0, .85)


def dzban():
    return (p("M-17 28C-26 14 -22 0 -13 -8C-10 -12 -11 -18 -14 -24H12C14 -18 10 -12 13 -8C22 0 26 14 17 28Z", V, 2) + p("M-17 28C-26 14 -22 0 -13 -8C-10 -12 -11 -18 -14 -24H-6C-4 -16 -5 -10 -7 -6C-15 4 -14 18 -7 28Z", M)
            + p("M15 -18C31 -22 34 2 20 8", w=3) + p("M-14 -24L-20 -28", w=2.4) + p("M-13 -8C-4 -4 4 -4 13 -8", w=1.3) + g(kvet(10, 10.5, 3.3), 3, 11, 0, 1))


def nacini():
    metla = "".join(p(f"M0 0C{x} -10 {x * 1.1} -26 0 -34", w=1.5) for x in (-15, -7, 7, 15)) + p("M0 0V-34", w=1.3) + p("M0 0V28", w=5) + p("M0 3V26", w=1.6, stroke=M)
    var = p("M0 6V34", w=4.6) + p("M0 7V32", w=1.5, stroke=M) + p("M0 8C-11 4 -12 -14 0 -22C12 -14 11 4 0 8Z", V, 2) + p("M0 4C-7 0 -7 -11 -1 -17C-4 -10 -4 -2 0 4Z", M)
    return g(metla, -5, 4, -32) + g(var, 5, 2, 32) + g(list_(14, 4), -3, 26, -60) + g(list_(14, 4), 3, 26, 60)


MOTIVY = [hrnec, vejce, chlebicek, polevka, ryba, rajce, nudle, brambory, salat, babovka, linecke, vanocka, dzban, nacini]


def kytice():
    """Střed velkého talíře se na webu překrývá textem, proto zůstává prázdný; kytice je do rohu stránky."""
    return (p("M-6 60C-14 30 8 10 -4 -20C-10 -36 4 -46 10 -58", w=5, stroke=S) + p("M-6 60C-14 30 8 10 -4 -20C-10 -36 4 -46 10 -58", w=1.4, stroke=V)
            + g(pivonka(), 14, -8, 0, 1.3) + g(kvet(12, 11, 3.6), -24, 14, 0, 1.2) + g(cibule(), 8, -44, 18, .95))


def svg(name, body, vb, defs=""):
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{defs}{body}</svg>\n')


def pas():
    """Rozvinutý okraj talíře jako opakovatelný pás 300 × 96."""
    def kus(dx):
        o = p(f"M{dx} 50C{dx + 40} 6 {dx + 62} 92 {dx + 100} 50", w=1.6) + p(f"M{dx + 100} 50C{dx + 138} 92 {dx + 160} 6 {dx + 200} 50", w=1.6)
        for x, y, r, l, f in ((32, 34, 40, 15, S), (44, 42, 165, 15, M), (62, 58, 20, 15, M), (74, 63, 140, 14, S), (126, 62, 150, 15, S), (140, 56, 15, 15, M), (158, 40, 165, 15, M), (170, 34, -40, 14, S)):
            o += g(list_(l * 1.25, 5.2, f), dx + x, y, r)
        o += g(p("M0 0C4 -4 9 -1 7 3C6 6 2 4.6 3.4 2", w=1), dx + 52, 26) + g(p("M0 0C4 -4 9 -1 7 3C6 6 2 4.6 3.4 2", w=1), dx + 146, 74, 180)
        return o + g(cibule(), dx, 72, 0, 1.5) + g(list_(27, 6), dx + 100, 48, 70) + g(list_(27, 6, S, -2), dx + 100, 48, -70) + g(kvet(12, 12, 3.8), dx + 100, 48, 0, 1.75)
    svg("pas", f'<rect width="200" height="96" fill="#fff"/>' + kus(-200) + kus(0) + kus(200)
        + p("M0 3H200", w=3.4, ) + p("M0 8.4H200", w=1) + p("M0 87.6H200", w=1) + p("M0 93H200", w=3.4), "0 0 200 96")


if __name__ == "__main__":
    for i, m in enumerate(MOTIVY):
        svg(f"talir-{i}", f'<circle r="99.6" fill="#fff"/>{okraj(6, 1.12)}{g(m(), s=1.42)}', "-100 -100 200 200")
    svg("velky", f'<circle r="99.6" fill="#fff"/>{okraj(12, .82)}', "-100 -100 200 200")
    svg("kytice", kytice(), "-60 -90 120 160")
    pas()
    print("Hotovo:", len(list(OUT.glob("*.svg"))), "obrázků,", sum(f.stat().st_size for f in OUT.glob("*.svg")) // 1024, "kB")
