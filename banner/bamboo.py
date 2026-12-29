"""Left window: Poisoned Sources.

Eight sources, written on bamboo slips like an old Chinese book. One of them is
poisoned: a snake is wrapped around it, and one word is forged. "First" became
"afterwards", which turns the order around but still reads like the real text.
The forged word is marked in red. The snake moves to another slip every day.
The text is from the Great Learning (Daxue), read from right to left. It ends
with the words that the plaque comes from.
"""
import random

from drawing import DARK_GOLD, INK, WINDOW_WIDTH

SLIPS, SLIP_WIDTH, GAP = 8, 30, 4
MARGIN = (WINDOW_WIDTH - SLIPS * SLIP_WIDTH - (SLIPS - 1) * GAP) / 2
ROWS = [33, 51, 84, 103, 122, 141, 186, 205]
CORDS = [67, 168]
# The snake skips the two outer slips, and never stays on a slip for two days.
POISONED_ORDER = [4, 1, 6, 3, 5, 2]
FIRST, AFTERWARDS = "先", "后"  # each slip the snake visits has the first word exactly once


def slip(index, words, glyphs, poisoned, shift):
    x = MARGIN + index * (SLIP_WIDTH + GAP)
    bamboo, ink = ("url(#jade)", "#f3e6b8") if poisoned else ("url(#gilt)", INK)
    writing = "".join(
        f'<path transform="translate({x + SLIP_WIDTH / 2:.1f} {y + shift:.1f})" d="{glyphs[word]}" fill="{ink}"/>'
        for word, y in zip(words, ROWS)
    )
    return f'<rect x="{x:.1f}" y="{20 + shift:.1f}" width="{SLIP_WIDTH}" height="196" rx="3" fill="{bamboo}"/>{writing}'


def cord(y):
    step = SLIP_WIDTH / 2 + GAP / 2
    twist = lambda bend: f"q{step / 2} {-bend} {step} 0t{step} 0" * SLIPS
    return (f'<path d="M{MARGIN - 2} {y - 2}{twist(4)}M{MARGIN - 2} {y + 3}{twist(-4)}" '
            'fill="none" stroke="#b3261d" stroke-width="2.6"/>')


def snake():
    """It climbs along the edges of the slip and crosses only at the cords, so it hides no writing."""
    x, y = -18, 36  # the head
    body = f"M{x} 212q-3-7 0-14t0-14C-18 158 18 170 18 144q3-10 0-20t0-20t0-20C18 64-18 74-18 54q-3-9 0-18"
    strokes = [("#2a0303", 8.5, ""), ("#f0cb70", 5.5, ""), (DARK_GOLD, 1.6, ' stroke-dasharray="2 5"')]
    return "".join(
        f'<path d="{body}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round"{dash}/>'
        for colour, width, dash in strokes
    ) + (
        f'<path d="M{x - 5} {y + 5}q-4-11 5-18q9 7 5 18z" fill="#f0cb70" stroke="#2a0303" stroke-width="1.4"/>'
        f'<circle cx="{x - 2.8}" cy="{y - 4}" r="1.3" fill="#2a0303"/><circle cx="{x + 2.8}" cy="{y - 4}" r="1.3" fill="#2a0303"/>'
        f'<path class="tongue" d="M{x} {y - 13}v-5l-3-4m3 4l3-4" fill="none" stroke="#e04a3a" stroke-width="1.5"/>'
    )


def forged_word(y, glyph):
    """The forged word, on a red mark."""
    return (f'<g transform="translate(0 {y})"><rect x="-11" y="-10" width="22" height="20" rx="3" '
            f'fill="#d3281c" stroke="#fff0bd" stroke-width="1.5"/><path d="{glyph}" fill="#fff0bd"/></g>')


def poisoned_sources(day, text, glyphs):
    rng = random.Random(day)
    poisoned = POISONED_ORDER[day % len(POISONED_ORDER)]
    slips = []
    for index in range(SLIPS):
        column = SLIPS - 1 - index  # the first column is on the right
        words = text[column * len(ROWS):(column + 1) * len(ROWS)]
        shift = rng.uniform(-3, 3)
        if index == poisoned:
            forged_y, slip_shift = ROWS[words.index(FIRST)], shift
            words = words.replace(FIRST, AFTERWARDS)
        slips.append(slip(index, words, glyphs, index == poisoned, shift))
    middle = MARGIN + poisoned * (SLIP_WIDTH + GAP) + SLIP_WIDTH / 2
    return ("".join(slips) + "".join(cord(y) for y in CORDS) + f'<g transform="translate({middle:.1f} {slip_shift:.1f})">'
            + snake() + forged_word(forged_y, glyphs[AFTERWARDS]) + "</g>")
