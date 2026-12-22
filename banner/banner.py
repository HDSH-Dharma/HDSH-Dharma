"""Draws the banner on my profile.

The windows are ice-ray lattices (bing lie wen), a pattern from Chinese window
frames that looks like cracking ice. One rule makes the whole pattern: take a
pane, cut it with a straight line between two of its sides, repeat on each half.

The date is the seed, so the windows crack differently every day.

    python banner.py              # today's banner
    python banner.py --seed 88    # any other pattern
"""
import argparse
import datetime
import json
import math
import random
from pathlib import Path

HERE = Path(__file__).parent
WIDTH, HEIGHT = 1200, 360
MAROON, GOLD, DARK_GOLD = "#800000", "#e0b45c", "#7d4c0e"
SURABAYA = datetime.timezone(datetime.timedelta(hours=7))
SMALLEST_PANE = 1900


def area(pane):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pane, pane[1:] + pane[:1]))) / 2


def compactness(pane):
    """1 for a circle, close to 0 for a sliver."""
    perimeter = sum(math.dist(p, q) for p, q in zip(pane, pane[1:] + pane[:1]))
    return 4 * math.pi * area(pane) / perimeter ** 2


def point_on_side(pane, side, rng):
    (x1, y1), (x2, y2) = pane[side], pane[(side + 1) % len(pane)]
    t = rng.uniform(0.32, 0.68)
    return x1 + (x2 - x1) * t, y1 + (y2 - y1) * t


def cut(pane, rng):
    """Cut a pane in two. Of several random cuts, keep the one that leaves no slivers."""
    best = None
    for _ in range(9):
        a, b = sorted(rng.sample(range(len(pane)), 2))
        p, q = point_on_side(pane, a, rng), point_on_side(pane, b, rng)
        first = [p] + pane[a + 1:b + 1] + [q]
        second = [q] + pane[b + 1:] + pane[:a + 1] + [p]
        shape = min(compactness(first), compactness(second))
        if best is None or shape > best[0]:
            best = shape, (p, q), first, second
    return best[1:]


def ice_ray(pane, rng, depth=0):
    """Every cut in the pane, as (depth, start, end)."""
    if area(pane) < SMALLEST_PANE * rng.uniform(0.8, 1.6):
        return []
    line, first, second = cut(pane, rng)
    return [(depth, *line)] + ice_ray(first, rng, depth + 1) + ice_ray(second, rng, depth + 1)


def window(x, y, w, h, rng):
    corners = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    lines = "".join(
        f'<path pathLength="1" style="animation-delay:{depth * 0.28:.2f}s" d="M{p[0]:.1f} {p[1]:.1f}L{q[0]:.1f} {q[1]:.1f}"/>'
        for depth, p, q in ice_ray(corners, rng)
    )
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#shade)"/><g class="ice">{lines}</g>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="url(#gold)" stroke-width="6"/>')


def eave():
    """Glazed roof tiles: round tile ends with pointed drip tiles between them."""
    tiles = []
    for x in range(0, WIDTH + 1, 40):
        tiles.append(
            f'<path d="M{x + 7} 24h26v12q-8 3-13 14q-5-11-13-14z" fill="#b98330" stroke="{DARK_GOLD}"/>'
            f'<path d="M{x - 11} 0h22v28h-22z" fill="url(#tile)"/>'
            f'<circle cx="{x}" cy="31" r="12.5" fill="url(#knob)" stroke="{DARK_GOLD}" stroke-width="1.5"/>'
            f'<circle cx="{x}" cy="31" r="7.5" fill="none" stroke="{DARK_GOLD}" stroke-width="1.2"/>'
            f'<circle cx="{x}" cy="31" r="2.6" fill="{DARK_GOLD}"/>'
        )
    return f'<rect width="{WIDTH}" height="26" fill="#4a2f0c"/>' + "".join(tiles)


def carving(x, y, w, h):
    """A row of small carved waves around the plaque's frame."""
    waves = ""
    for i in range(21):
        cx = x + 16 + i * (w - 32) / 20
        for cy in (y + 10, y + h - 10):
            waves += f"M{cx - 6:.1f} {cy + 3}q6-11 12 0M{cx - 2.5:.1f} {cy + 3}q2.5-4 5 0"
    for i in range(7):
        cy = y + 28 + i * (h - 56) / 6
        for cx in (x + 10, x + w - 10):
            waves += f"M{cx + 3} {cy - 6:.1f}q-11 6 0 12M{cx + 3} {cy - 2.5:.1f}q-4 2.5 0 5"
    return f'<path d="{waves}" fill="none" stroke="{DARK_GOLD}" stroke-width="1.3"/>'


def plaque(motto):
    x, y, w, h = 396, 70, 408, 160
    return (
        f'<rect x="{x + 4}" y="{y + 8}" width="{w}" height="{h}" rx="4" fill="#2a0303" opacity=".5"/>'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="url(#gold)" stroke="{DARK_GOLD}"/>'
        + carving(x, y, w, h) +
        f'<rect x="{x + 19}" y="{y + 19}" width="{w - 38}" height="{h - 38}" fill="url(#navy)" stroke="{DARK_GOLD}" stroke-width="1.5"/>'
        f'<rect x="{x + 25}" y="{y + 25}" width="{w - 50}" height="{h - 50}" fill="none" stroke="#d9a840"/>'
        f'<path d="{motto}" fill="#050d1f" transform="translate(2.5 3)"/><path d="{motto}" fill="url(#gold)"/>'
    )


def gradient(name, *stops, across=False):
    x2, y2 = (1, 0) if across else (0, 1)
    colours = "".join(f'<stop offset="{i / (len(stops) - 1)}" stop-color="{c}"/>' for i, c in enumerate(stops))
    return f'<linearGradient id="{name}" x1="0" y1="0" x2="{x2}" y2="{y2}">{colours}</linearGradient>'


def draw(seed):
    rng = random.Random(seed)
    text = json.loads((HERE / "lettering.json").read_text())
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="t">
<title id="t">Hafizd Dharma, Informatics, Universitas Ciputra Surabaya. The plaque reads 格物致知: study things closely to understand them.</title>
<style>.ice path{{fill:none;stroke:{GOLD};stroke-width:2.6;stroke-linecap:round;stroke-dasharray:1;animation:grow .9s ease-out both}}
@keyframes grow{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
@media (prefers-reduced-motion:reduce){{.ice path{{animation:none}}}}</style>
<defs>{gradient("gold", "#fbe6a0", "#e2b04a", "#a86f1f")}{gradient("navy", "#16386d", "#0b2145")}{gradient("wall", "#5c0404", MAROON, MAROON, "#6a0202")}{gradient("shade", "#3a0202", "#650505")}{gradient("tile", "#8a5614", "#f0c45c", "#8a5614", across=True)}
<radialGradient id="knob" cx=".38" cy=".3" r=".75"><stop offset="0" stop-color="#fff0bd"/><stop offset=".45" stop-color="#e2b04a"/><stop offset="1" stop-color="#8a5614"/></radialGradient></defs>
<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#wall)"/>
{window(48, 84, 300, 236, rng)}
{window(852, 84, 300, 236, rng)}
{eave()}
{plaque(text["motto"])}
<path d="{text["name"]}" fill="#f8dc95"/><path d="{text["line"]}" fill="#e3c69a"/>
</svg>'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--seed", type=int, default=int(f"{datetime.datetime.now(SURABAYA):%Y%m%d}"))
    (HERE / "banner.svg").write_text(draw(parser.parse_args().seed), encoding="utf-8")
