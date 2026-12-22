"""Draws the banner on my profile.

A palace wall with a plaque and two windows. The left one is about my project
Poisoned Sources, the right one is about Surabaya. Both change every day.

    python banner.py                     # today's banner
    python banner.py --day 2027-01-08    # the banner of another day
"""
import argparse
import datetime
import json
from pathlib import Path

from bamboo import poisoned_sources
from drawing import DARK_GOLD, WINDOW_HEIGHT, WINDOW_WIDTH, gradient, window
from suro_boyo import suro_and_boyo

HERE = Path(__file__).parent
WIDTH, HEIGHT = 1200, 360
SURABAYA = datetime.timezone(datetime.timedelta(hours=7))
TITLE = ("Hafizd Dharma, Informatics, Universitas Ciputra Surabaya. The plaque reads 格物致知: "
         "study things closely to understand them.")
STYLE = """
.sea{animation:drift 5s ease-in-out infinite alternate}
.tongue{animation:flick 4s steps(1) infinite}
@keyframes drift{from{transform:translateX(-4px)}to{transform:translateX(4px)}}
@keyframes flick{0%,80%{opacity:1}85%{opacity:0}90%{opacity:1}95%{opacity:0}}
@media (prefers-reduced-motion:reduce){.sea,.tongue{animation:none}}
"""


def colours():
    return "<defs>" + "".join([
        gradient("gold", "#fbe6a0", "#e2b04a", "#a86f1f"),
        gradient("gilt", "#fbe6a0", "#e2b04a", "#b57a24", height=WINDOW_HEIGHT),
        gradient("jade", "#2f8a6c", "#0b4a3c"),
        gradient("navy", "#16386d", "#0b2145"),
        gradient("wall", "#5c0404", "#800000", "#800000", "#6a0202"),
        gradient("tile", "#8a5614", "#f0c45c", "#8a5614", across=True),
    ]) + (
        '<radialGradient id="knob" cx=".38" cy=".3" r=".75"><stop offset="0" stop-color="#fff0bd"/>'
        '<stop offset=".45" stop-color="#e2b04a"/><stop offset="1" stop-color="#8a5614"/></radialGradient>'
        f'<clipPath id="pane"><rect width="{WINDOW_WIDTH}" height="{WINDOW_HEIGHT}"/></clipPath></defs>'
    )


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


def draw(day):
    text = json.loads((HERE / "lettering.json").read_text(encoding="utf-8"))
    number = day.toordinal()
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="t">
<title id="t">{TITLE}</title><style>{STYLE}</style>{colours()}
<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#wall)"/>
{window(48, 84, poisoned_sources(number, text["classic"], text["glyphs"]))}
{window(852, 84, suro_and_boyo(number))}
{eave()}
{plaque(text["motto"])}
<path d="{text["name"]}" fill="#f8dc95"/><path d="{text["line"]}" fill="#e3c69a"/>
</svg>'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--day", type=datetime.date.fromisoformat, default=datetime.datetime.now(SURABAYA).date())
    (HERE / "banner.svg").write_text(draw(parser.parse_args().day), encoding="utf-8")
