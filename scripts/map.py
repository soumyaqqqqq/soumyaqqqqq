"""Draws assets/map.svg and assets/map-mobile.svg: the contribution graph on parchment, with
footprints that walk from one contribution to the next and clear each square they step on.

Hidden in it: P. Pettigrew scurries across a corner once per loop; a golden snitch hovers on 15 July; lightning
strikes the busiest day; a 7-day streak brings a companion; a week without contributions turns the
footprints into paw prints; and the map ends with "Mischief Managed".

In GitHub Actions it reads the repository owner's public contributions.
Locally: python scripts/map.py            -> an empty graph
         python scripts/map.py data.json  -> a saved GraphQL response
"""
import datetime as dt, json, math, os, sys, time, urllib.request
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from svgkit import ROOT, Simplify, font, width

QUERY = """query($login:String!){user(login:$login){
  contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount contributionLevel}}}}
}}"""
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
INK, PAPER, WINE = "#3A2212", "#DCC596", "#7A1C2C"
SHADES = [(INK, .1), (INK, .32), (INK, .55), (INK, .8), (WINE, 1)]
CELL, PITCH, STRIDE, TRAIL = 11, 14, 15, 10       # square, spacing, distance between prints, prints visible at once


def fetch():
    """Weeks of (date, weekday, level, count)."""
    if len(sys.argv) > 1:
        out = json.load(open(sys.argv[1]))
    else:
        token, login = os.getenv("GITHUB_TOKEN"), os.getenv("GITHUB_REPOSITORY_OWNER")
        if not (token and login):
            today = dt.date.today()
            start = today - dt.timedelta(days=364 + (today.weekday() + 1) % 7)
            days = [start + dt.timedelta(days=i) for i in range((today - start).days + 1)]
            return [[(d, (d.weekday() + 1) % 7, 0, 0) for d in days[i:i + 7]] for i in range(0, len(days), 7)]
        req = urllib.request.Request("https://api.github.com/graphql",
            json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
            {"Authorization": f"Bearer {token}", "User-Agent": "profile-map"})
        for wait in (5, 20, 60, None):      # GitHub is sometimes busy
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    out = json.load(r)
                if out.get("data"):
                    break
                problem = out.get("errors") or out
            except (OSError, ValueError) as e:
                problem = e
            if wait is None:
                sys.exit(f"GitHub didn't answer properly, so the old map stays: {problem}")
            time.sleep(wait)
    if out.get("errors") or not out["data"]["user"]:
        sys.exit(f"GitHub API error: {out.get('errors')}")
    weeks = out["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    parse = dt.date.fromisoformat
    return [[(parse(d["date"]), (parse(d["date"]).weekday() + 1) % 7, LEVELS.index(d["contributionLevel"]), d["contributionCount"]) for d in w["contributionDays"]] for w in weeks]


def tour(points, start, end):
    """A short walk through every point: nearest neighbour first, then untangle crossings (2-opt)."""
    left, path = set(points), [start]
    while left:
        path.append(min(left, key=lambda p: (math.dist(p, path[-1]), p)))
        left.remove(path[-1])
    path.append(end)
    d = math.dist
    for _ in range(12):
        better = False
        for i in range(1, len(path) - 2):
            for j in range(i + 1, len(path) - 1):
                a, b, c, e = path[i - 1], path[i], path[j], path[j + 1]
                if d(a, c) + d(b, e) < d(a, b) + d(c, e) - 1e-6:
                    path[i:j + 1] = reversed(path[i:j + 1])
                    better = True
        if not better:
            break
    return path


FOOT = '<ellipse cx="3" rx="5.2" ry="3"/><ellipse cx="-5.6" rx="2.5" ry="2.2"/>'
PAW = ('<ellipse cx="-2" rx="3.6" ry="3.4"/><ellipse cx="2.6" cy="-3.6" rx="1.9" ry="1.4"/><ellipse cx="4.6" cy="-1.3" rx="2" ry="1.4"/>'
       '<ellipse cx="4.6" cy="1.3" rx="2" ry="1.4"/><ellipse cx="2.6" cy="3.6" rx="1.9" ry="1.4"/>')
WING = '<path class="wing" d="M3 -1C7 -8 13 -10 20 -9C17 -7.5 16 -6.5 14.5 -5.5C16 -5.5 17 -5 18 -4.5C13 -1.5 8 0 3 1.5Z" fill="#FFF3CF" stroke="#7A4E12" stroke-width=".9" stroke-linejoin="round"/>'
SNITCH = (f'{WING}<g transform="scale(-1 1)">{WING}</g><circle r="5" fill="#E5A823" stroke="#7A4E12" stroke-width="1"/>'
          '<path d="M-4.6 -1.2Q0 2 4.6 -1.2" fill="none" stroke="#7A4E12" stroke-width=".9"/><circle cx="-1.6" cy="-2.4" r="1" fill="#FFF3CF"/>')
BOLT = '<path d="M3 -34L-9 -14H-1L-5 0L10 -21H2L8 -34Z" fill="#F2B632" stroke="#3A2212" stroke-width="1.6" stroke-linejoin="round"/>'


class Ink:
    """Text as outlines, storing each letter once."""

    def __init__(self):
        self.letters = {}

    def write(self, s, x, y, size, key="fell", anchor=0):
        """anchor: 0 starts at x, .5 centres on it, 1 ends there."""
        gs, cmap, upm = font(key)
        x -= width(s, size, key) * anchor
        o = ""
        for c in s:
            g = gs[cmap[ord(c)]]
            if c != " ":
                name = f"{key}{size}-{ord(c)}"
                if name not in self.letters:
                    pen, k = SVGPathPen(gs, lambda v: f"{v:.1f}".removesuffix(".0")), size / upm
                    g.draw(TransformPen(Simplify(pen, .4), (k, 0, 0, -k, 0, 0)))
                    self.letters[name] = f'<path id="{name}" d="{pen.getCommands()}"/>'
                o += f'<use href="#{name}" x="{x:.1f}" y="{y:.1f}"/>'
            x += g.width * size / upm
        return o


def pace(path, side=3.6, stride=STRIDE):
    """Footprints along a path as (x, y, degrees, distance), and the distance at which each point is reached."""
    prints, reached, along, carry = [], {}, 0, 0
    for a, b in zip(path, path[1:]):
        seg, angle = math.dist(a, b), math.atan2(b[1] - a[1], b[0] - a[0])
        while carry <= seg:
            t, off = carry / seg if seg else 0, side if len(prints) % 2 else -side
            prints.append((a[0] + (b[0] - a[0]) * t - math.sin(angle) * off, a[1] + (b[1] - a[1]) * t + math.cos(angle) * off, math.degrees(angle), along + carry))
            carry += stride
        carry -= seg
        along += seg
        reached[b] = along
    return prints, reached, along


def draw(weeks, across, file):
    """across: weeks per row. The phone version folds the year into two rows."""
    X, TOP, ROW, FOOTER = 24, 46, 7 * PITCH + 44, 34
    rows = math.ceil(len(weeks) / across)
    full, tall = X * 2 + across * PITCH - (PITCH - CELL), TOP + rows * ROW - 44 + FOOTER
    corner = lambda w, d: (X + w % across * PITCH, TOP + w // across * ROW + d * PITCH)
    centre = lambda w, d: tuple(v + CELL / 2 for v in corner(w, d))
    days = sorted((date, count, w, d, level) for w, week in enumerate(weeks) for date, d, level, count in week)

    # what kind of week has it been?
    counts = [c for _, c, *_ in days]
    recent = counts[:-1] if counts[-1] == 0 else counts      # today isn't over yet
    streak = next((i for i, c in enumerate(reversed(recent)) if not c), len(recent))
    active = any(counts)
    paws, company = active and not any(counts[-7:]), streak >= 7
    best = max((x for x in days if x[4]), key=lambda x: (x[1], x[0]), default=None)

    ink, labels = Ink(), ""
    for w, week in enumerate(weeks):
        first = next((day[0] for day in week if day[0].day == 1), None)
        x, y = corner(w, 0)
        if first and x + width(first.strftime("%b"), 17, "fell") <= full - 10:
            labels += ink.write(first.strftime("%b"), x, y - 11, 17)

    # the walk, entering at the left edge and leaving at the right
    start, end = (-20, TOP + 45), (full + 20, tall - FOOTER - 42)
    spots = [centre(w, d) for _, _, w, d, level in days if level]
    if spots:
        path = tour(spots, start, end)
    else:
        path = [start] + [(x, TOP + r * ROW + 45 + 26 * math.sin(x / 58 + r)) for r in range(rows) for x in list(range(20, full, 12))[::1 if r % 2 == 0 else -1]] + [end if rows % 2 else (-20, end[1])]
    prints, reached, length = pace(path)

    # the clock, in seconds: walk (with a stop at the busiest day), then the ending
    PAUSE, ENDING = 1.8 if best else 0, 6.5
    moving = min(55, max(14, len(prints) * .14))
    strike = reached[centre(best[2], best[3])] if best else length + 1
    clock = lambda dist: dist / length * moving + (PAUSE if dist > strike else 0)
    walked = moving + PAUSE
    loop = walked + ENDING
    pc = lambda sec: f"{max(0, min(100, sec / loop * 100)):.2f}%"
    show = lambda name, a, b, fade=.35: f"@keyframes {name}{{0%,{pc(a)}{{opacity:0}}{pc(a+fade)},{pc(b-fade)}{{opacity:1}}{pc(b)},100%{{opacity:0}}}}.{name}{{opacity:0;animation:{name} {loop:.2f}s linear infinite}}"
    step = moving / len(prints)

    def trail(marks, kind, when, scale=1):
        return "".join(f'<use href="#{kind[0]}" class="{kind[1]}" style="animation-delay:{when(s)-loop:.2f}s" transform="translate({x:.1f} {y:.1f}) rotate({r:.0f}){f" scale({scale})" if scale != 1 else ""}"/>' for x, y, r, s in marks)

    grid, eaten, frames = "", "", set()
    for _, _, w, d, level in days:
        x, y = corner(w, d)
        square = f"M{x} {y}h{CELL}v{CELL}h-{CELL}z"
        grid += square
        if level:
            at = round(clock(reached[centre(w, d)]) / loop * 400)       # quarter-percent steps
            frames.add(at)
            eaten += f'<path class="c{level}" style="animation-name:e{at}" d="{square}"/>'
    gone = pc(walked + 1.2)                                             # hidden by now, so the squares can return unseen

    css = f".f,.r,.c1,.c2,.c3,.c4,.map{{animation:f {loop:.2f}s linear infinite}}.f,.r{{opacity:0}}.r{{animation-name:r}}.map{{animation-name:map}}"
    css += "".join(f".c{i}{{fill:{c};fill-opacity:{a}}}" for i, (c, a) in enumerate(SHADES) if i)
    life = lambda name, sec: f"@keyframes {name}{{0%{{opacity:0}}.15%,{pc(sec*.5)}{{opacity:1}}{pc(sec)},100%{{opacity:0}}}}"
    css += life("f", TRAIL * step) + life("r", .7)
    css += "".join(f"@keyframes e{n}{{0%,{n/4:g}%{{opacity:1}}{n/4+.4:g}%,{gone}{{opacity:0}}{pc(walked+1.4)},100%{{opacity:1}}}}" for n in sorted(frames))
    css += f"@keyframes map{{0%,{pc(walked+.1)}{{opacity:1}}{pc(walked+1)},{pc(loop-1.1)}{{opacity:0}}100%{{opacity:1}}}}"
    css += show("end", walked + 1.1, loop - 1.2, .6)

    shoe = ("paw" if paws else "foot", "f")
    walk = trail(prints, shoe, clock)
    if company:                                                         # a friend keeps up, one step to the side
        beside = [(x - math.sin(math.radians(r)) * 13, y + math.cos(math.radians(r)) * 13, r, s) for x, y, r, s in prints]
        walk += f'<g opacity=".72">{trail(beside, shoe, lambda s: clock(s) + step * .5, .86)}</g>'
    if best:                                                            # stand still while the lightning strikes
        hit, (bx, by) = clock(strike), centre(best[2], best[3])
        flip = -1 if by < 60 else 1                                     # near the top edge the bolt comes from below
        css += show("stand", hit - .05, hit + PAUSE + .3, .1)
        a, b, c, e, g = (pc(hit + v) for v in (.35, .42, .6, .78, 1.5))
        css += f"@keyframes bolt{{0%,{a}{{opacity:0}}{b}{{opacity:1}}{c}{{opacity:.1}}{pc(hit+.68)},{e}{{opacity:1}}{g},100%{{opacity:0}}}}.bolt{{opacity:0;animation:bolt {loop:.2f}s linear infinite}}"
        walk += f'<g class="stand"><use href="#{shoe[0]}" transform="translate({bx} {by-3.8}) rotate(0)"/><use href="#{shoe[0]}" transform="translate({bx} {by+3.8}) rotate(0)"/></g>'
        walk += f'<g class="bolt"><circle cx="{bx}" cy="{by}" r="13" fill="#F2B632" fill-opacity=".45"/><g transform="translate({bx} {by-5*flip}) scale(1 {flip})">{BOLT}</g></g>'

    # P. Pettigrew crosses the bottom right corner while the others are furthest away
    rat = [(full - 178, tall + 8), (full - 160, tall - 30), (full - 122, tall - 58), (full - 84, tall - 62), (full - 44, tall - 88), (full + 10, tall - 96)]
    tiny, _, run = pace(rat, 2, 9)
    away = lambda t: min((math.dist((full - 90, tall - 60), p[:2]) for p in prints if abs(clock(p[3]) - t) < 1.6), default=0)
    sneak = max((moving * k / 40 for k in range(6, 31)), key=away)
    css += show("rat", sneak + .5, sneak + 2.3)
    walk += trail(tiny, ("foot", "r"), lambda s: sneak + s / run * 1.7, .5)
    walk += f'<g class="rat" fill="{WINE}">{ink.write("P. Pettigrew", full - X, tall - 11, 16, "felli", 1)}</g>'

    snitch = next((centre(w, d) for date, _, w, d, _ in days if (date.month, date.day) == (7, 15)), None)
    seeker = f'<g transform="translate({snitch[0]} {snitch[1]})"><g class="hover">{SNITCH}</g></g>' if snitch else ""
    size = 54 if across > 40 else 46
    farewell = f'<g class="end" fill="{INK}">{ink.write("Mischief Managed", full / 2, tall / 2 + size * .3, size, "felli", .5)}</g>'
    css += "@keyframes fl{50%{transform:scaleY(.45)}}.wing{animation:fl .3s ease-in-out infinite;transform-origin:0 0}@keyframes hover{50%{transform:translateY(-2px)}}.hover{animation:hover 2.4s ease-in-out infinite}@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    shapes = "".join(f'<g id="{n}" fill="{INK}" stroke="{PAPER}" stroke-width="1.6" paint-order="stroke">{art}</g>' for n, art in (("foot", FOOT), ("paw", PAW)))
    (ROOT / "assets" / file).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {full} {tall}" width="{full}" height="{tall}" role="img"><title>GitHub contributions, with footprints walking across them</title>'
        f'<style>{css}</style><defs>{shapes}{"".join(ink.letters.values())}</defs><rect width="{full}" height="{tall}" rx="6" fill="{PAPER}"/>'
        f'<g class="map"><path d="{grid}" fill="{INK}" fill-opacity="{SHADES[0][1]}"/>{eaten}<g fill="{INK}">{labels}</g>{seeker}</g>{walk}{farewell}</svg>\n')
    return {"loop": round(loop, 1), "pettigrew": round(sneak + 1, 1), "bolt": round(clock(strike) + .72, 1) if best else None, "end": round(walked + 3, 1), "paws": paws, "company": company}


if __name__ == "__main__":
    year = fetch()
    for weeks_across, name in ((len(year), "map.svg"), (27, "map-mobile.svg")):
        print(name, draw(year, weeks_across, name))
