#!/usr/bin/env python3
"""Draw the landing page's isometric SVG artwork into site/art/.

All the art is original and made here from a few projected primitives, so it can
be changed and re-run: ``python tools/make_landing_art.py``.
"""

from __future__ import annotations

import math
import random
import re
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "site" / "art"
C30 = math.cos(math.radians(30))

CYAN = "#5ef0ff"
PINK = "#ff5fa2"
VIOLET = "#c86bff"


def iso(x: float, y: float, z: float = 0.0) -> tuple[float, float]:
    """x runs down to the right, y down to the left, z up."""
    return ((x - y) * C30, (x + y) * 0.5 - z)


def pts(points) -> str:
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in points)


def poly(points3, fill, extra: str = "") -> str:
    return f'<polygon points="{pts(iso(*p) for p in points3)}" fill="{fill}" {extra}/>'


def line(points3, stroke, width=2.0, extra: str = "") -> str:
    return (
        f'<polyline points="{pts(iso(*p) for p in points3)}" fill="none" stroke="{stroke}" '
        f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
    )


def box(x, y, z, dx, dy, dz, top="url(#top)", left="url(#left)", right="url(#right)", extra=""):
    """A block: its top and the two faces toward the viewer."""
    return (
        poly([(x, y + dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + dz), (x, y + dy, z + dz)], left, extra)
        + poly([(x + dx, y, z), (x + dx, y + dy, z), (x + dx, y + dy, z + dz), (x + dx, y, z + dz)], right, extra)
        + poly([(x, y, z + dz), (x + dx, y, z + dz), (x + dx, y + dy, z + dz), (x, y + dy, z + dz)], top, extra)
    )


def hull(points):
    """Convex hull of 2D points (monotone chain)."""
    points = sorted(set(points))

    def half(seq):
        out = []
        for p in seq:
            while len(out) > 1 and (
                (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1])
                - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])
            ) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]

    return half(points) + half(reversed(points))


def ring(centre, r, axis, n=40):
    """A circle of radius r about an axis ('x', 'y' or 'z'), as 3D points."""
    cx, cy, cz = centre
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = r * math.cos(a), r * math.sin(a)
        out.append({"x": (cx, cy + c, cz + s), "y": (cx + c, cy, cz + s), "z": (cx + c, cy + s, cz)}[axis])
    return out


def cylinder(start, length, r, axis, side="url(#metal)", face="url(#top)", extra=""):
    end = list(start)
    end["xyz".index(axis)] += length
    a, b = ring(start, r, axis), ring(tuple(end), r, axis)
    body = f'<polygon points="{pts(hull([iso(*p) for p in a + b]))}" fill="{side}" {extra}/>'
    return body + poly(b, face, extra)


def platform(w, d, h=16):
    """A floating slab, its shadow and its lit edge."""
    x, y = -w / 2, -d / 2
    shadow = poly(
        [(x + 40, y + 15, -70), (x + w + 40, y + 15, -70), (x + w + 40, y + d + 15, -70), (x + 40, y + d + 15, -70)],
        "#070a2a", 'opacity="0.28"',
    )
    return (
        shadow
        + box(x, y, -h, w, d, h, "url(#deck)", "url(#edgeL)", "url(#edgeR)")
        + line([(x, y + d, 0), (x + w, y + d, 0), (x + w, y, 0)], CYAN, 1.4, 'opacity="0.7"')
    )


def beam(points3, colour, width=3.0, dur=1.2):
    """A light path: a glow, a core and a travelling dash."""
    return (
        line(points3, colour, width * 3.2, 'opacity="0.18"')
        + line(points3, colour, width)
        + (
            f'<polyline points="{pts(iso(*p) for p in points3)}" fill="none" stroke="#fff" '
            f'stroke-width="{width * 0.7:.1f}" stroke-linecap="round" stroke-dasharray="6 34">'
            f'<animate attributeName="stroke-dashoffset" values="40;0" dur="{dur}s" repeatCount="indefinite"/></polyline>'
        )
    )


def person(x, y, z=0.0, shirt="#e9f3ff", legs="#20207c", hair="#1a1f5c", face=1, seated=False, scale=1.0):
    """A small standing or seated figure with its feet at (x, y, z)."""
    sx, sy = iso(x, y, z)
    f = face
    head = '<circle cx="1" cy="-86" r="9" fill="#f3b294"/>'
    top = f'<path d="M-8 -89 q1 -13 13 -11 q10 2 6 12 q-6 -7 -19 -1z" fill="{hair}"/>'
    torso = f'<path d="M-11 -73 q11 -8 22 0 l-2 32 q-9 5 -18 0z" fill="{shirt}"/>'
    arm = (
        f'<path d="M7 -69 q9 10 13 17 l12 -7" fill="none" stroke="{shirt}" stroke-width="6" '
        'stroke-linecap="round" stroke-linejoin="round"/><circle cx="34" cy="-61" r="3.4" fill="#f3b294"/>'
    )
    if seated:
        low = (
            f'<path d="M-4 -40 l22 6 l1 28" fill="none" stroke="{legs}" stroke-width="10" '
            'stroke-linecap="round" stroke-linejoin="round"/>'
            '<path d="M17 -5 l11 2" stroke="#e9f3ff" stroke-width="6" stroke-linecap="round"/>'
        )
    else:
        low = (
            f'<path d="M-5 -42 l-2 38 M5 -42 l5 36" stroke="{legs}" stroke-width="9" stroke-linecap="round"/>'
            '<path d="M-9 -1 l9 1 M9 -3 l9 2" stroke="#e9f3ff" stroke-width="5" stroke-linecap="round"/>'
        )
    return (
        f'<g transform="translate({sx:.1f} {sy:.1f}) scale({f * scale:.2f} {scale:.2f})">'
        f'<ellipse cx="4" cy="0" rx="20" ry="7" fill="#070a2a" opacity="0.3"/>{low}{torso}{arm}{head}{top}</g>'
    )


def screen(x, y, z, w, h, content, depth=8, plane="y"):
    """A standing panel. content(P) draws on it, P(u, v) with u, v in 0..1, v up."""
    if plane == "y":
        def P(u, v):
            return (x + u * w, y + depth, z + v * h)
        body = box(x, y, z, w, depth, h, "url(#top)", "url(#glass)", "url(#right)")
    else:  # faces +x; u runs toward the viewer's right (falling y)
        def P(u, v):
            return (x + depth, y + (1 - u) * w, z + v * h)
        body = box(x, y, z, depth, w, h, "url(#top)", "url(#left)", "url(#glass)")
    return body + content(P)


def curve(P, fn, colour, width=2.4, n=40):
    return line([P(i / (n - 1), fn(i / (n - 1))) for i in range(n)], colour, width)


def mtf_chart(P):
    out = [line([P(0.08, 0.88), P(0.08, 0.14), P(0.94, 0.14)], "#dff8ff", 1.6)]
    for k in (0.32, 0.5, 0.68):
        out.append(line([P(0.08, k), P(0.94, k)], "#dff8ff", 0.6, 'opacity="0.35"'))
    for fall, colour in ((0.55, "#fff"), (1.0, PINK), (1.7, "#ffd166")):
        out.append(curve(P, lambda t, f=fall: 0.14 + 0.72 * math.exp(-f * t * 1.6) * 1.0 if t else 0.86, colour))
    return "".join(out)


def spot_diagram(P):
    rng = random.Random(7)
    out = [line([P(0.5, 0.1), P(0.5, 0.9)], "#dff8ff", 0.8, 'opacity="0.5"'),
           line([P(0.1, 0.5), P(0.9, 0.5)], "#dff8ff", 0.8, 'opacity="0.5"')]
    for colour, r in (("#ffd166", 0.30), (PINK, 0.2), ("#fff", 0.11)):
        for _ in range(34):
            a, q = rng.uniform(0, 2 * math.pi), r * math.sqrt(rng.random())
            px, py = iso(*P(0.5 + q * math.cos(a), 0.5 + q * math.sin(a)))
            out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="1.9" fill="{colour}"/>')
    return "".join(out)


def fringes(P):
    out = []
    px, py = iso(*P(0.5, 0.5))
    for i, r in enumerate((0.42, 0.34, 0.27, 0.2, 0.12, 0.05)):
        circle = [P(0.5 + r * math.cos(a / 40 * 2 * math.pi), 0.5 + r * math.sin(a / 40 * 2 * math.pi)) for a in range(41)]
        out.append(line(circle, PINK if i % 2 else "#fff", 3.2 - i * 0.3))
    return "".join(out) + f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.5" fill="#fff"/>'


def scope(P):
    out = [line([P(0.05, v), P(0.95, v)], "#dff8ff", 0.6, 'opacity="0.3"') for v in (0.2, 0.4, 0.6, 0.8)]
    out.append(curve(P, lambda t: 0.66 + 0.18 * math.sin(t * 6 * math.pi), "#fff", n=90))
    out.append(curve(P, lambda t: 0.28 + (0.18 if (t * 4) % 1 < 0.5 else 0.0), PINK, n=120))
    return "".join(out)


def stack(x, y, z=0.0, n=3, s=46):
    """The little striped blocks that dot the scene."""
    out = []
    for i in range(n):
        zz = z + i * 15
        out.append(box(x, y, zz, s, s, 10))
        out.append(box(x, y, zz + 10, s, s, 5, "#ff6fae", "#d9488c", "#b23a86"))
    out.append(box(x, y, z + n * 15, s, s, 7))
    return "".join(out)


# ---- the five stations -----------------------------------------------------

def station_imaging():
    """A camera and lens on a rail, imaging a test chart."""
    g = [platform(330, 210)]
    g.append(box(-140, -18, 0, 260, 36, 10, "url(#metal)", "#26306f", "#1b2258"))
    # the chart it looks at
    def chart(P):
        out = []
        for i in range(5):
            for j in range(5):
                if (i + j) % 2 == 0:
                    out.append(poly([P(0.1 + i * 0.16, 0.1 + j * 0.16), P(0.26 + i * 0.16, 0.1 + j * 0.16),
                                     P(0.26 + i * 0.16, 0.26 + j * 0.16), P(0.1 + i * 0.16, 0.26 + j * 0.16)], "#10206e"))
        return "".join(out)
    g.append(box(-132, -8, 10, 14, 16, 30))
    g.append(screen(-132, -55, 40, 110, 110, chart, depth=7, plane="x"))
    # rays from the chart to the lens
    for dy, dz in ((-42, 40), (42, 40), (-42, -40), (42, -40)):
        g.append(line([(-124, dy, 95 + dz), (0, dy * 0.45, 95 + dz * 0.45)], CYAN, 1.5, 'opacity="0.75"'))
    g.append(beam([(-124, 0, 95), (0, 0, 95)], CYAN, 2.2))
    g.append(box(20, -10, 10, 20, 20, 55))
    g.append(box(74, -10, 10, 20, 20, 55))
    g.append(cylinder((0, 0, 95), 24, 30, "x"))
    g.append(cylinder((24, 0, 95), 34, 23, "x"))
    g.append(cylinder((58, 0, 95), 8, 27, "x", face="url(#glass)"))
    g.append(box(66, -30, 62, 62, 60, 66))
    g.append(box(128, -12, 84, 8, 24, 22, "#ff6fae", "#d9488c", "#b23a86"))
    g.append(person(40, 76, 0, shirt="#ff5fa2", hair="#c2306f", face=-1))
    return "".join(g)


def station_laser():
    """A breadboard with a laser folded through mirrors and a beamsplitter."""
    g = [platform(400, 280)]
    g.append(box(-165, -110, 0, 330, 220, 14, "url(#metal)", "#26306f", "#1b2258"))
    for i in range(15):
        for j in range(10):
            px, py = iso(-154 + i * 22, -99 + j * 22, 14)
            g.append(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="2.6" ry="1.5" fill="#0d1350" opacity="0.7"/>')
    z = 52
    # far things first
    g.append(box(94, -82, 14, 12, 12, 24))
    g.append(cylinder((100, -76, z), 7, 19, "y", face="url(#glass)"))
    g.append(box(-150, -92, 14, 100, 40, 56))
    g.append(box(-132, -92, 70, 40, 40, 4, "#ff6fae", "#d9488c", "#b23a86"))
    g.append(cylinder((-50, -72, z), 10, 9, "x", face="#ff9ac4"))
    g.append(beam([(-40, -72, z), (100, -72, z), (100, 60, z), (-70, 60, z)], PINK))
    g.append(box(30, -82, 14, 20, 20, 22))
    g.append(box(26, -86, 36, 30, 30, 32, "url(#glassTop)", "url(#glass)", "url(#glass)", 'opacity="0.72"'))
    g.append(beam([(41, -72, z), (41, 20, z)], VIOLET, 2.4, 1.0))
    g.append(box(32, 20, 14, 18, 18, 24))
    g.append(box(22, 20, 38, 40, 26, 30))
    g.append(box(94, 54, 14, 12, 12, 24))
    g.append(cylinder((96, 60, z), 8, 19, "x", face="url(#glass)"))
    g.append(box(-106, 40, 14, 36, 40, 56))
    g.append(cylinder((-72, 60, z), 5, 12, "x", face="#ff9ac4"))
    g.append(person(-20, 128, 0, shirt="#e9f3ff"))
    g.append(person(170, -40, 0, shirt="#8c7bff", hair="#3a1459", face=-1))
    return "".join(g)


def station_analysis():
    """Wall screens with the numbers read back, two people discussing."""
    g = [platform(340, 250)]
    g.append(screen(-150, -112, 26, 150, 118, mtf_chart))
    g.append(screen(14, -112, 44, 112, 112, spot_diagram))
    g.append(screen(-162, -60, 30, 108, 100, fringes, plane="x"))
    g.append(box(-40, 0, 0, 90, 56, 34))
    g.append(box(-20, 12, 34, 40, 26, 3, "#dff8ff", "#8fc9ea", "#6fa9d9"))
    g.append(person(-70, 56, 0, shirt="#ff5fa2", hair="#4a1a6b"))
    g.append(person(92, 34, 0, shirt="#5ec8ff", face=-1))
    g.append(stack(100, 66, 0, n=1, s=36))
    return "".join(g)


def station_waveguide():
    """A 1 x 8 PLC splitter chip, lit, with its fibre blocks."""
    g = [platform(390, 240)]
    g.append(box(-120, -70, 0, 240, 140, 18, "url(#chip)", "#141b63", "#101650"))
    z = 19
    starts = [(-118.0, 0.0)]
    paths = []
    level = [(-118.0, 0.0, [(-118.0, 0.0, z), (-70.0, 0.0, z)])]
    for x0, x1, offset in ((-70, -18, 32), (-18, 36, 16), (36, 90, 8)):
        nxt = []
        for _, y0, path in level:
            for sign in (-1, 1):
                y1 = y0 + sign * offset
                bend = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * (1 - math.cos(math.pi * t)) / 2, z)
                        for t in (i / 14 for i in range(15))]
                nxt.append((x1, y1, path + bend))
        level = nxt
    paths = [path + [(118.0, y1, z)] for _, y1, path in level]
    for i, path in enumerate(paths):
        g.append(line(path, CYAN, 6, 'opacity="0.14"'))
        g.append(line(path, CYAN, 1.8))
    g.append(beam(paths[2], PINK, 1.8))
    g.append(beam(paths[5], "#ffd166", 1.8, 1.5))
    del starts
    # fibre blocks and fibres at both ends
    g.append(box(-158, -16, 0, 38, 32, 30))
    g.append(beam([(-190, 0, 20), (-158, 0, 20)], PINK, 2.6))
    g.append(box(120, -68, 0, 34, 136, 30, "url(#glassTop)", "url(#left)", "url(#right)"))
    for i in range(8):
        y = -56 + i * 16
        g.append(line([(154, y, 18), (186, y, 8)], CYAN if i != 2 else PINK, 2.0))
    g.append(person(-60, 112, 0, shirt="#5ec8ff", hair="#14104a"))
    g.append(person(80, 108, 0, shirt="#ff5fa2", hair="#c2306f", face=-1))
    return "".join(g)


def station_electronics():
    """The detector's board and a scope, someone seated at the desk."""
    g = [platform(330, 240)]
    g.append(screen(-110, -104, 62, 160, 100, scope))
    g.append(box(-40, -102, 34, 16, 10, 28))
    g.append(box(-130, -70, 0, 14, 80, 46))
    g.append(box(86, -70, 0, 14, 80, 46))
    g.append(box(-140, -80, 46, 250, 100, 10))
    g.append(box(-100, -52, 56, 90, 60, 5, "#2fd3b5", "#17907f", "#127064"))
    for dx, dy, s in ((10, 8, 22), (44, 30, 14), (60, 6, 10), (20, 40, 9)):
        g.append(box(-100 + dx, -52 + dy, 61, s, s, 7, "#1b2163", "#0f1347", "#0b0f3a"))
    g.append(line([(-10, -20, 59), (26, -20, 59), (26, -40, 59), (70, -40, 59)], PINK, 2.2))
    g.append(cylinder((70, -40, 56), 16, 15, "z", face="url(#glass)"))
    g.append(beam([(70, -40, 170), (70, -40, 74)], PINK, 2.4))
    g.append(stack(-42, 46, 0, n=1, s=44))
    g.append(person(-18, 68, 22, shirt="#ff5fa2", hair="#c2306f", seated=True))
    g.append(person(132, 52, 0, shirt="#e9f3ff", face=-1))
    return "".join(g)


DEFS = """<defs>
<linearGradient id="deck" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1e6fd6"/><stop offset="1" stop-color="#1c3f9e"/></linearGradient>
<linearGradient id="edgeL" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#19b6e8"/><stop offset="1" stop-color="#1a63c4"/></linearGradient>
<linearGradient id="edgeR" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#14287a"/><stop offset="1" stop-color="#232f8c"/></linearGradient>
<linearGradient id="top" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3a8ff0"/><stop offset="1" stop-color="#2453c4"/></linearGradient>
<linearGradient id="left" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a63cf"/><stop offset="1" stop-color="#1b2f8c"/></linearGradient>
<linearGradient id="right" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b2f8c"/><stop offset="1" stop-color="#2a1570"/></linearGradient>
<linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7ff0ff"/><stop offset="0.45" stop-color="#2b9be8"/><stop offset="1" stop-color="#3b3fc0"/></linearGradient>
<linearGradient id="glassTop" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#c9fbff"/><stop offset="1" stop-color="#4fb6f5"/></linearGradient>
<linearGradient id="metal" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5d7ce0"/><stop offset="0.5" stop-color="#34429f"/><stop offset="1" stop-color="#222a70"/></linearGradient>
<linearGradient id="chip" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1d2a86"/><stop offset="1" stop-color="#2b1a72"/></linearGradient>
</defs>"""


def svg(body, view, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}" role="img" aria-label="{title}">\n'
        f"<title>{title}</title>\n{DEFS}\n{body}\n</svg>\n"
    )


def at(x, y, body, delay=0.0, scale=1.0):
    """Place a station and let it float gently."""
    return (
        f'<g transform="translate({x} {y}) scale({scale})"><g>'
        f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -9;0 0" '
        f'dur="7s" begin="-{delay}s" repeatCount="indefinite" calcMode="spline" '
        f'keySplines="0.4 0 0.6 1;0.4 0 0.6 1"/>{body}</g></g>'
    )


def link(path, colour):
    return (
        f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="7" opacity="0.12"/>'
        f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="1.6" opacity="0.65"/>'
        f'<path d="{path}" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-dasharray="4 90">'
        '<animate attributeName="stroke-dashoffset" values="94;0" dur="2.2s" repeatCount="indefinite"/></path>'
    )


def cube(x, y, s=1.0, n=3):
    return f'<g transform="translate({x} {y}) scale({s})">{stack(0, 0, 0, n=n)}</g>'


def hero():
    body = "".join([
        link("M250 330 L400 417 L520 348", CYAN),
        link("M690 330 L850 422 L1010 336", PINK),
        link("M330 690 L470 771 L610 690", VIOLET),
        link("M760 690 L900 771 L1030 696", CYAN),
        link("M560 450 L640 496 L560 542", PINK),
        cube(520, 90, 1.1),
        cube(1160, 520, 0.8, 2),
        cube(90, 545, 0.8, 2),
        cube(650, 850, 1.0),
        at(230, 265, station_imaging(), 0.0),
        at(670, 260, station_laser(), 2.0),
        at(1115, 285, station_analysis(), 4.0),
        at(345, 690, station_waveguide(), 3.0),
        at(900, 690, station_electronics(), 1.0),
    ])
    return svg(body, "0 0 1420 990", "Isometric optics lab: camera and lens, laser breadboard, "
               "analysis screens, a PLC splitter chip and detector electronics")


# ---- one small scene per workbench card -------------------------------------

def card(body, title):
    return svg(platform(190, 150, 12) + body, "-170 -185 340 380", title)


def icon_imaging():
    g = [line([(-80, dy, 60 + dz), (-10, dy * 0.4, 60 + dz * 0.4)], CYAN, 1.4)
         for dy, dz in ((-30, 30), (30, 30), (-30, -30), (30, -30))]
    g.append(box(0, -8, 0, 16, 16, 40))
    g.append(cylinder((-10, 0, 60), 30, 24, "x", face="url(#glass)"))
    g.append(box(20, -24, 36, 50, 48, 48))
    return card("".join(g), "Camera and lens")


def icon_fibre():
    g = [box(-60, -40, 0, 120, 80, 14, "url(#chip)", "#141b63", "#101650")]
    for dy, colour in ((-24, CYAN), (-8, CYAN), (8, PINK), (24, CYAN)):
        path = [(-60 + 120 * t, dy * (1 - math.cos(math.pi * t)) / 2, 15) for t in (i / 20 for i in range(21))]
        g.append(beam(path, colour, 2.2))
    g.append(beam([(-92, 0, 14), (-60, 0, 15)], PINK, 2.6))
    return card("".join(g), "Waveguide splitter chip")


def icon_coherent():
    g = [box(-80, -30, 0, 70, 46, 44), box(-64, -30, 44, 30, 46, 4, "#ff6fae", "#d9488c", "#b23a86")]
    g.append(beam([(-10, -8, 26), (60, -8, 26), (60, 60, 26)], PINK, 3))
    g.append(cylinder((60, -12, 26), 7, 20, "x", face="url(#glass)"))
    g.append(screen(-30, -74, 44, 76, 72, fringes))
    return card("".join(g), "Laser and interference fringes")


def icon_network():
    nodes = [(-55, -35), (55, -40), (0, 10), (-45, 48), (55, 40)]
    g = [beam([(nodes[a][0], nodes[a][1], 14), (nodes[b][0], nodes[b][1], 14)], c, 1.8)
         for a, b, c in ((0, 2, CYAN), (1, 2, PINK), (2, 3, VIOLET), (2, 4, CYAN))]
    for x, y in sorted(nodes, key=sum):
        tall = 46 if (x, y) == (0, 10) else 22
        g.append(box(x - 14, y - 14, 0, 28, 28, tall))
        g.append(box(x - 14, y - 14, tall, 28, 28, 4, "url(#glassTop)", "url(#glass)", "url(#glass)"))
    return card("".join(g), "Network of switches")


def icon_mechanical():
    g = [box(-60, -40, 0, 120, 80, 12, "url(#metal)", "#26306f", "#1b2258")]
    g.append(cylinder((0, 0, 12), 46, 12, "z"))
    g.append(box(-12, -30, 58, 24, 60, 14))
    g.append(cylinder((-8, 0, 104), 16, 34, "x", face="url(#metal)"))
    g.append(cylinder((8, 0, 104), 2, 23, "x", face="url(#glass)"))
    g.append(line([(-60, 58, 0), (60, 58, 0)], "#fff", 1.2))
    g.append(line([(-60, 50, 0), (-60, 66, 0)], "#fff", 1.2) + line([(60, 50, 0), (60, 66, 0)], "#fff", 1.2))
    return card("".join(g), "Lens mount on a post, dimensioned")


def icon_electronics():
    g = [box(-70, -30, 0, 100, 80, 8, "#2fd3b5", "#17907f", "#127064")]
    for x, y, s in ((-54, -14, 28), (-14, 20, 18), (-52, 28, 12)):
        g.append(box(x, y, 8, s, s, 9, "#1b2163", "#0f1347", "#0b0f3a"))
    g.append(line([(-26, 0, 9), (10, 0, 9), (10, -18, 9), (26, -18, 9)], PINK, 2.2))
    g.append(screen(-28, -66, 40, 96, 68, scope))
    return card("".join(g), "Circuit board and oscilloscope")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    art = {
        "hero": hero(),
        "imaging": icon_imaging(),
        "fibre": icon_fibre(),
        "coherent": icon_coherent(),
        "network": icon_network(),
        "mechanical": icon_mechanical(),
        "electronics": icon_electronics(),
    }
    # for readers who ask for reduced motion
    art["hero-still"] = re.sub(r"<animate(Transform)?\b[^>]*/>", "", art["hero"])
    for name, text in art.items():
        (OUT / f"{name}.svg").write_text(text)
        print(f"site/art/{name}.svg  {len(text) // 1024} KB")


if __name__ == "__main__":
    main()
