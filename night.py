"""Draw the past year of public GitHub contributions as stars over a lake.

usage: python night.py USER OUTPUT.svg
"""
import math
import random
import re
import sys
import urllib.request

W, H, HORIZON = 1200, 460, 318
NAVY, WHITE, ORANGE, SKY = "#141B3A", "#FBF3EA", "#F79A55", "#8DB8EE"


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


def wave(y, amp, length, phase):
    xs = range(-length, W + length + 1, 12)
    line = "L".join(f"{x} {y + amp * math.sin(2 * math.pi * x / length + phase):.1f}" for x in xs)
    return f"M{line}V{H}H{-length}z"


def draw(days):
    top = max(n for _, n in days) or 1
    css, sky, glow, placed = [], [], [], []
    body = [f'<rect width="{W}" height="{H}" fill="{NAVY}"/>']
    # flat sky bands, lighter towards the horizon
    for y, amp, c in ((120, 16, "#182247"), (196, 13, "#1C2A57"), (250, 9, "#213468"), (288, 6, "#28407D")):
        body.append(f'<path d="{wave(y, amp, 1200, y / 40)}" fill="{c}"/>')
    for i, (date, n) in enumerate(days):
        rnd = random.Random(date)  # a date always keeps its own height
        x = 40 + i * (W - 80) / (len(days) - 1)
        y = 40 + rnd.random() * (HORIZON - 100)
        if not n:
            sky.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{.7 + rnd.random() * .6:.1f}"/>')
            continue
        s = math.sqrt(n / top)
        r = 2.2 + 25 * s ** 1.25
        for _ in range(40):  # keep neighbouring days apart
            if all(math.hypot(x - a, y - b) > r + q + 16 for a, b, q in placed):
                break
            y = 40 + rnd.random() * (HORIZON - 100)
        placed.append((x, y, r))
        c = ORANGE if n == top else WHITE
        tw = f'style="animation-duration:{3 + rnd.random() * 4:.1f}s;animation-delay:-{rnd.random() * 7:.1f}s"'
        glow.append(f'<circle class="t" {tw} cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{c}"/>')
        # broken reflection on the water
        bars, yy, w = "", HORIZON + 9 + (HORIZON - y) * .08, 1.5 + 22 * s
        for k in range(2 + round(8 * s)):
            ww = w * (.55 + .45 * rnd.random()) * (1 + k * .07)
            bars += f"M{x - ww + rnd.uniform(-2, 2):.1f} {yy:.1f}h{2 * ww:.1f}"
            yy += 7 + k * 1.1
        glow.append(f'<path class="t" {tw} d="{bars}" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-opacity=".62"/>')
    body.append(f'<g fill="{SKY}" opacity=".5">{"".join(sky)}</g>')
    # far shore
    shore = " ".join(f"L{x} {HORIZON - 17 - 9 * math.sin(x / 131) - 4 * math.sin(x / 47 + 1):.1f}"
                     for x in range(0, W + 1, 10))
    body.append(f'<path d="M0 {HORIZON + 4}{shore}V{HORIZON + 4}z" fill="{NAVY}"/>')
    for k, (y, amp, length, c) in enumerate(((HORIZON, 1, 200, "#3659A6"), (HORIZON + 20, 2, 240, "#2F4E95"),
                                             (HORIZON + 46, 3.2, 300, "#284282"), (HORIZON + 78, 4.5, 400, "#1F3063"),
                                             (HORIZON + 114, 6, 600, NAVY))):
        body.append(f'<path class="w{k}" d="{wave(y, amp, length, k * 1.7)}" fill="{c}"/>')
        css.append(f".w{k}{{animation:w{k} {30 + k * 7}s linear infinite}}"
                   f"@keyframes w{k}{{to{{transform:translateX({length if k % 2 else -length}px)}}}}")
    body += glow
    css.append(".t{animation:t 5s ease-in-out infinite alternate}@keyframes t{from{opacity:1}to{opacity:.62}}"
               "@media(prefers-reduced-motion:reduce){*{animation:none!important}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Stars over a lake">'
            f'<title>Stars over a lake</title><style>{"".join(css)}</style>{"".join(body)}</svg>')


if __name__ == "__main__":
    svg = draw(load(sys.argv[1]))
    with open(sys.argv[2], "w", encoding="utf8") as f:
        f.write(svg)
