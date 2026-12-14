"""Float the past year of public GitHub contributions on the lake as lanterns.

Each day with contributions is one lantern: the more contributions, the bigger
it is. Recent days float close by, older ones have drifted towards the far shore.

usage: python night.py USER BACKGROUND.webp OUTPUT.svg
"""
import base64
import math
import random
import re
import sys
import urllib.request

W, H = 1280, 680
# open water: (y, right edge) down the left side of the boat and the reeds
SHORE = ((338, 900), (395, 880), (425, 620), (520, 600), (590, 540), (650, 500))


def load(user):
    req = urllib.request.Request(f"https://github.com/users/{user}/contributions",
                                 headers={"User-Agent": "Mozilla/5.0"})
    page = urllib.request.urlopen(req, timeout=60).read().decode()
    days = {}
    for tag in re.findall(r"<td[^>]*data-date=[^>]*>", page):
        days[re.search(r'\bid="([^"]+)"', tag)[1]] = re.search(r'data-date="([^"]+)"', tag)[1]
    counts = dict.fromkeys(days.values(), 0)
    for cell, n in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>\s*([\d,]+) contribution', page):
        if cell in days:
            counts[days[cell]] = int(n.replace(",", ""))
    if len(counts) < 300:
        raise SystemExit("contribution calendar not recognised; keeping the old picture")
    return sorted(counts.items())


def right_edge(y):
    for (y0, x0), (y1, x1) in zip(SHORE, SHORE[1:]):
        if y <= y1:
            return x0 + (x1 - x0) * max(0, y - y0) / (y1 - y0)
    return SHORE[-1][1]


def lantern(x, y, s, rnd, best):
    """A paper lantern on a small raft, with its glow and broken reflection."""
    paper, core = ("#FF8A4C", "#FFE2A0") if best else ("#FFB765", "#FFF0C4")
    w, h = 13 * s, 21 * s
    t = f"animation-duration:{rnd.uniform(4, 7):.1f}s;animation-delay:-{rnd.uniform(0, 7):.1f}s"
    bars, yy = "", y + 5 * s
    for k in range(5):
        b = w * (1 - k * .13) * rnd.uniform(.6, 1)
        bars += f"M{x - b + rnd.uniform(-2, 2) * s:.1f} {yy:.1f}h{2 * b:.1f}"
        yy += (4.2 + k * 1.1) * s
    return (f'<g class="r" style="{t}"><path d="{bars}" stroke="{paper}" stroke-width="{1.9 * s:.1f}" stroke-linecap="round" opacity=".75"/></g>'
            f'<g class="b" style="{t}"><circle cx="{x:.1f}" cy="{y - h / 2:.1f}" r="{44 * s:.1f}" fill="url(#glow)"/>'
            f'<path d="M{x - w * .78:.1f} {y:.1f}L{x - w:.1f} {y - h:.1f}Q{x:.1f} {y - h - 5 * s:.1f} {x + w:.1f} {y - h:.1f}L{x + w * .78:.1f} {y:.1f}z" '
            f'fill="{paper}" stroke="#3A1430" stroke-width="{1.5 * s:.1f}" stroke-linejoin="round"/>'
            f'<ellipse cx="{x:.1f}" cy="{y - h * .4:.1f}" rx="{w * .5:.1f}" ry="{h * .36:.1f}" fill="{core}"/>'
            f'<path d="M{x - w * .34:.1f} {y:.1f}L{x - w * .42:.1f} {y - h - 2 * s:.1f}M{x + w * .34:.1f} {y:.1f}L{x + w * .42:.1f} {y - h - 2 * s:.1f}" stroke="#A8452E" stroke-width="{.9 * s:.1f}" opacity=".7"/>'
            f'<path d="M{x - w * 1.15:.1f} {y:.1f}H{x + w * 1.15:.1f}" stroke="#3A1430" stroke-width="{3 * s:.1f}" stroke-linecap="round"/></g>')


def draw(days, plate):
    top = max(n for _, n in days) or 1
    lit, placed = [], []
    for age, (date, n) in enumerate(reversed(days)):
        if not n:
            continue
        rnd = random.Random(date)
        near = (1 - age / (len(days) - 1)) ** 1.5
        y = 352 + near * 285
        s = (.36 + .74 * near) * (.72 + .95 * math.sqrt(n / top))
        x, spot, room = 0, None, -1e9
        for _ in range(60):  # take the roomiest of a few spots on the open water
            yy = min(648, max(350, y + rnd.uniform(-26, 26) * (.4 + near)))
            x = rnd.uniform(24 + 16 * s, right_edge(yy) - 20 * s)
            gap = min((math.hypot(x - a, (yy - b) * 1.5) - 17 * (s + c) for a, b, c in placed), default=99)
            gap = min(gap, 34)
            if gap > room:
                room, spot = gap, (x, yy)
        placed.append((*spot, s))
        lit.append((spot[1], lantern(*spot, s, rnd, n == top)))
    rnd = random.Random(1)
    stars = "".join(f'<circle class="s" style="animation-duration:{rnd.uniform(2, 6):.1f}s;animation-delay:-{rnd.uniform(0, 6):.1f}s" '
                    f'cx="{rnd.uniform(10, 1270):.0f}" cy="{rnd.uniform(8, 205) ** 1:.0f}" r="{rnd.uniform(.8, 2):.1f}"/>' for _ in range(90))
    windows = "".join(f'<rect class="s" style="animation-duration:{rnd.uniform(6, 16):.1f}s;animation-delay:-{rnd.uniform(0, 16):.1f}s" '
                      f'x="{x}" y="{y}" width="2.4" height="3.2"/>' for x, y in WINDOWS)
    css = (".s{animation:s 4s ease-in-out infinite alternate}@keyframes s{from{opacity:.95}to{opacity:.25}}"
           ".b{animation:b 5s ease-in-out infinite alternate}@keyframes b{from{transform:translateY(-1.6px)}to{transform:translateY(1.6px)}}"
           ".r{animation:r 5s ease-in-out infinite alternate}@keyframes r{from{opacity:1}to{opacity:.45}}"
           "@media(prefers-reduced-motion:reduce){*{animation:none!important}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="夜晚的湖">'
            f'<title>夜晚的湖</title><style>{css}</style><defs><radialGradient id="glow"><stop offset="0" stop-color="#FFB45E" stop-opacity=".62"/>'
            f'<stop offset=".45" stop-color="#FF9A50" stop-opacity=".2"/><stop offset="1" stop-color="#FF9A50" stop-opacity="0"/></radialGradient></defs>'
            f'<image width="{W}" height="{H}" href="data:image/webp;base64,{plate}"/>'
            f'<g fill="#F3EBD2">{stars}</g><g fill="#FFD27A">{windows}</g>{"".join(g for _, g in sorted(lit))}</svg>')


WINDOWS = (
    (9, 294), (15, 285), (53, 289), (59, 288), (66, 298), (80, 298), (89, 285), (123, 294), (129,
    297), (140, 296), (150, 289), (161, 293), (213, 292), (240, 290), (259, 282), (277, 290), (299,
    286), (300, 294), (312, 289), (314, 298), (318, 284), (326, 295), (337, 293), (345, 290), (351,
    291), (359, 303), (385, 303), (392, 297), (407, 291), (407, 303), (413, 294), (424, 291), (430,
    278), (461, 274), (461, 290), (479, 286), (480, 277), (483, 270), (484, 299), (493, 290), (499,
    289), (506, 297), (529, 298), (532, 289), (539, 292), (539, 302), (548, 285), (567, 290), (599,
    291), (612, 293), (625, 281), (626, 295), (629, 288), (650, 287), (671, 267), (674, 285), (687,
    289), (693, 260), (697, 293), (700, 271), (713, 294), (715, 274), (715, 284), (726, 287), (727,
    271), (732, 278), (748, 289), (760, 293), (762, 279), (801, 290), (821, 295), (844, 292), (1020,
    293), (1027, 288), (1057, 300),
)

if __name__ == "__main__":
    user, background, output = sys.argv[1:4]
    with open(background, "rb") as f:
        plate = base64.b64encode(f.read()).decode()
    svg = draw(load(user), plate)
    with open(output, "w", encoding="utf8") as f:
        f.write(svg)
