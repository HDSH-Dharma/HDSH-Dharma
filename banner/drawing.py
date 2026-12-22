"""Small helpers shared by the banner and its two windows."""

GOLD, DARK_GOLD, INK = "#e2b04a", "#7d4c0e", "#4a0404"
WINDOW_WIDTH, WINDOW_HEIGHT = 300, 236


def line(points, close=False):
    """SVG path data through a list of points."""
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + ("Z" if close else "")


def gradient(name, *stops, across=False, height=None):
    x2, y2 = (1, 0) if across else (0, height or 1)
    units = ' gradientUnits="userSpaceOnUse"' if height else ""
    colours = "".join(f'<stop offset="{i / (len(stops) - 1)}" stop-color="{c}"/>' for i, c in enumerate(stops))
    return f'<linearGradient id="{name}"{units} x1="0" y1="0" x2="{x2}" y2="{y2}">{colours}</linearGradient>'


def window(x, y, picture):
    size = f'width="{WINDOW_WIDTH}" height="{WINDOW_HEIGHT}"'
    return (f'<g transform="translate({x} {y})"><rect {size} fill="{INK}"/><g clip-path="url(#pane)">{picture}</g>'
            f'<rect {size} fill="none" stroke="url(#gilt)" stroke-width="6"/></g>')
