"""Right window: Suro and Boyo, the shark and the crocodile of Surabaya.

Drawn like a Chinese paper cut (jianzhi): solid shapes with small pieces cut out.
"""
import math
import random

from drawing import INK, WINDOW_WIDTH, line


def ease(table, t):
    """Read a value from a table of (position, value), smoothly."""
    for (a, u), (b, v) in zip(table, table[1:]):
        if a <= t <= b:
            k = (t - a) / (b - a)
            return u + (v - u) * k * k * (3 - 2 * k)
    return table[-1][1]


class Body:
    """An animal's body: a curved spine, and how thick it is above and below."""

    def __init__(self, spine, above, below):
        self.spine, self.above, self.below = spine, above, below

    def at(self, t, height=0):
        """The point at t (0 is the tail, 1 the head), some height above the spine."""
        (x0, y0), (x1, y1), (x, y) = self.spine(max(0, t - .001)), self.spine(min(1, t + .001)), self.spine(t)
        length = math.dist((x0, y0), (x1, y1))
        up_x, up_y = (y1 - y0) / length, -(x1 - x0) / length
        if up_y > 0:
            up_x, up_y = -up_x, -up_y
        return x + up_x * height, y + up_y * height

    def outline(self):
        steps = [i / 90 for i in range(91)]
        back = [self.at(t, ease(self.above, t)) for t in steps]
        belly = [self.at(t, -ease(self.below, t)) for t in reversed(steps)]
        return line(back + belly, close=True)


def cut_moon(x, y, r):
    return (f'<path transform="translate({x:.1f} {y:.1f}) rotate(13)" fill="{INK}" '
            f'd="M0 {-r}Q{r * .95:.1f} 0 0 {r}Q{r * .32:.1f} 0 0 {-r}Z"/>')


def cut_diamond(x, y, r):
    return f'<path transform="translate({x:.1f} {y:.1f})" fill="{INK}" d="M0 {-r:.1f}L{r * .8:.1f} 0L0 {r:.1f}L{-r * .8:.1f} 0Z"/>'


def shark():
    body = Body(lambda t: (44 + 212 * t, 74 - 20 * math.sin(math.pi * t) + 10 * t),
                [(0, 3), (.25, 9), (.55, 22), (.8, 17), (.95, 8), (1, 2)],
                [(0, 3), (.25, 8), (.55, 18), (.8, 15), (.95, 6), (1, 2)])
    (ax, ay), (bx, by) = body.at(.44, 17), body.at(.62, 20)
    (cx, cy), (dx, dy) = body.at(.60, -14), body.at(.72, -13)
    shape = (
        '<path d="M52 73Q34 60 20 34Q44 42 60 66ZM46 72Q38 84 28 102Q50 94 62 78Z"/>'
        f'<path d="M{ax:.1f} {ay:.1f}Q{ax + 4:.1f} {ay - 20:.1f} {ax - 10:.1f} {ay - 31:.1f}Q{bx - 8:.1f} {by - 26:.1f} {bx:.1f} {by + 2:.1f}Z"/>'
        f'<path d="M{cx:.1f} {cy:.1f}Q{cx - 6:.1f} {cy + 20:.1f} {cx - 24:.1f} {cy + 31:.1f}Q{dx - 2:.1f} {dy + 26:.1f} {dx:.1f} {dy:.1f}Z"/>'
        f'<path d="{body.outline()}"/>'
    )
    marks = [(.2, 1, 4), (.28, 2, 5.5), (.36, 4, 7), (.44, 6, 7.5), (.52, 7, 8), (.60, 7, 8), (.68, 6, 7.5),
             (.40, -7, 4.5), (.48, -8, 5), (.56, -8, 5), (.64, -7, 4.5), (.76, -1, 8), (.79, -1, 7), (.82, -1, 6)]
    cuts = "".join(cut_moon(*body.at(t, height), r) for t, height, r in marks)
    ex, ey = body.at(.905, 5)
    mouth = line([body.at(t, -ease([(.84, 9), (.95, 3.5), (1, 1)], t)) for t in (.85, .88, .91, .94, .965)])
    return (f'<g fill="url(#gilt)">{shape}</g>{cuts}<circle cx="{ex:.1f}" cy="{ey:.1f}" r="3" fill="{INK}"/>'
            f'<circle cx="{ex + .8:.1f}" cy="{ey - .8:.1f}" r="1" fill="#f0cb70"/>'
            f'<path d="{mouth}" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>')


def crocodile():
    body = Body(lambda t: (276 - 190 * t, 178 + 9 * math.sin(math.pi * 1.8 * t + .4) - 16 * (1 - t) ** 3),
                [(0, .8), (.35, 9), (.6, 15), (.82, 12), (1, 11)],
                [(0, .8), (.35, 8), (.6, 13), (.82, 11), (1, 9)])
    shape = f'<path d="{body.outline()}"/>'
    for i in range(17):  # the ridge on its back
        t = .08 + i * .052
        top = ease(body.above, t)
        spike = 4 + 6 * math.sin(math.pi * min(1, t * 1.05))
        shape += f'<path d="{line([body.at(t - .02, top - 1), body.at(t + .02, top - 1), body.at(t - .006, top + spike)], True)}"/>'
    for t in (.42, .8):
        x, y = body.at(t, -7)
        shape += (f'<path d="M{x + 9:.1f} {y - 3:.1f}q4 16-6 23l-18 4l1-4l-6 1l3-5l-5-1'
                  f'Q{x - 6:.1f} {y + 13:.1f} {x - 7:.1f} {y - 2:.1f}Z"/>')
    x, y = body.at(1)
    shape += (  # upper jaw, lower jaw, teeth
        f'<path d="M{x + 6:.1f} {y - 12:.1f}q-10-8-20-5q-8 2-16-1l-24-9q-10-5-13 3q1 7 11 9l42 14l20 5z"/>'
        f'<path d="M{x + 6:.1f} {y + 10:.1f}q-20 3-40-1l-24-5q-6-3 0-5l44 2l20-3z"/>'
    )
    for i in range(6):
        along = i / 6
        shape += f'<path d="M{x - 56 + along * 40:.1f} {y - 16 + along * 13.5:.1f}l5 1.6l-3.6 5z"/>'
        if i < 5:
            shape += f'<path d="M{x - 53 + along * 40:.1f} {y - .5 + along * 1.5:.1f}l5 .2l-1.8-5.4z"/>'
    cuts = "".join(cut_diamond(*body.at(t, 2), 2 + 4.5 * math.sin(math.pi * min(1, t * .95)))
                   for t in (.2 + i * .07 for i in range(11)))
    return (f'<g fill="url(#gilt)">{shape}</g>{cuts}<circle cx="{x - 12:.1f}" cy="{y - 12:.1f}" r="2.8" fill="{INK}"/>'
            f'<circle cx="{x - 62:.1f}" cy="{y - 25:.1f}" r="1.5" fill="{INK}"/>')


def sea(y, direction, rng):
    """A row of curling waves. Their size and rhythm change every day."""
    waves, x = "", -24.0
    while x < WINDOW_WIDTH + 30:
        r = rng.uniform(10, 15)
        waves += (f'<path transform="translate({x:.1f} {y + rng.uniform(-2, 4):.1f}) scale({direction * r / 13:.2f} {r / 13:.2f})" '
                  'd="M-24.7 0Q-13-1.3-9-9Q0-22 10.4-10.4Q14.3-1.3 5.2 0Q-1.3 0-.7-6.5Q1.3-10.4 5.2-7.2"/>')
        x += r * 2.6
    return f'<g class="sea" fill="none" stroke="url(#gilt)" stroke-width="2.2" stroke-linecap="round">{waves}</g>'


def place(animal, down, rng):
    """Move an animal down to its row, a little off centre, facing left or right."""
    x, y = rng.uniform(-10, 10), down + rng.uniform(-3, 3)
    flip = f" translate({WINDOW_WIDTH} 0) scale(-1 1)" if rng.random() < .5 else ""
    return f'<g transform="translate({x:.1f} {y:.1f}){flip}">{animal}</g>'


def suro_and_boyo(day):
    """Suro and Boyo trade places every day, so two days in a row never look the same."""
    rng = random.Random(day)
    shark_down, crocodile_down = (0, 0) if day % 2 else (108, -98)
    return (f'<g transform="translate(9 9) scale(.94)">{sea(124, 1, rng)}{place(shark(), shark_down, rng)}'
            f'{place(crocodile(), crocodile_down, rng)}{sea(226, -1, rng)}</g>')
