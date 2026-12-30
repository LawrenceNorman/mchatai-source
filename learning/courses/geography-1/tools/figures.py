"""The pictures of Learning Geography, drawn as SVG from a spec in course.json (a unit's `figures`). Maps are drawn from
sources/map/ (Natural Earth, public domain; USGS earthquakes; WMO climate normals), never from anyone's map tiles. A spec has `kind`,
`caption`, and the kind's own fields:

  world      the world: `proj` flat | mercator | equal, `centre`, `route`, `points`, `parallels`, `bands`, `quakes`, `dateline`, `paths`
  region     a closer map: `box` or `area` (sources/map/regions.json), `rivers`, `points`, `labels`, `rings` (km), `paths`, `scale` (km)
  tilt       the Earth in sunlight on one date, with places on it
  noonsun    how high the noon sun stands at several places
  cells      rising and sinking air from the equator to 60 degrees north
  climate    climate graphs side by side: rain as bars, temperature as a line
  plates     three ways two plates can meet
  states     Mexico's states coloured by a number, one map or two
  bars       labelled bars, each a list of parts
  steps      a chain of boxes with a note under each

Every drawing sits on a white card, so it reads in light and dark mode.
"""
import hashlib
import html
import json
import math
import pathlib

W = 640
INK, MUTED, GRID = "#1f2937", "#6b7280", "#e5e7eb"
COLOURS = ["#2563eb", "#059669", "#d97706", "#7c3aed", "#dc2626", "#0891b2"]
FONT = 'font-family="-apple-system, Helvetica, Arial, sans-serif"'


def text(x, y, s, size=15, anchor="middle", colour=INK, weight="normal"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{colour}" '
            f'font-weight="{weight}">{html.escape(str(s))}</text>')


def label(*args, **kw):
    """Text with a white edge, so it can be read where it crosses a line."""
    return text(*args, **kw).replace("<text ", '<text paint-order="stroke" stroke="#ffffff" stroke-width="5" stroke-linejoin="round" ', 1)


def wrapped(x, y, s, width, size=13, anchor="middle", colour=INK, gap=17):
    """Words broken into lines of about `width` pixels."""
    rows, row = [], ""
    for word in str(s).split():
        if row and len(row + " " + word) * size * 0.52 > width:
            rows.append(row)
            row = word
        else:
            row = (row + " " + word).strip()
    rows.append(row)
    return "".join(text(x, y + i * gap, r, size, anchor, colour) for i, r in enumerate(rows))


def line(x1, y1, x2, y2, colour=INK, width=2.0, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{colour}" '
            f'stroke-width="{width}" stroke-linecap="round"{d}/>')


def rect(x, y, w, h, fill, opacity=1.0, r=4, stroke="none"):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" '
            f'fill-opacity="{opacity}" stroke="{stroke}"/>')


def bars(s):
    H, left, right, top, base = 350, 60, 20, 40, 300
    out, n = [], len(s["bars"])
    y = lambda v: base - (base - top) * v / s["max"]
    slot = (W - left - right) / n
    for t in s["ticks"]:
        out += [line(left, y(t), W - right, y(t), GRID, 1), text(left - 8, y(t) + 5, f"{t:,}", 13, "end", MUTED)]
    for i, b in enumerate(s["bars"]):
        x, w, low = left + slot * i + slot * 0.2, slot * 0.6, 0
        for j, (name, v) in enumerate(b["parts"]):
            out.append(rect(x, y(low + v), w, y(low) - y(low + v), COLOURS[b.get("colour", j)], 0.85, 2))
            if name and y(low) - y(low + v) > 16:
                out.append(text(x + w / 2, (y(low) + y(low + v)) / 2 + 5, name, 12, colour="#ffffff", weight="bold"))
            low += v
        inside = y(0) - y(low) > 26 and not b.get("above")
        out += [text(x + w / 2, y(low) + 18 if inside else y(low) - 7, b.get("value", f"{low:,}"), 14,
                     colour="#ffffff" if inside else INK, weight="bold"),
                wrapped(x + w / 2, base + 22, b["label"], slot * 0.98, 13)]
    for l in s.get("lines", []):
        out += [line(left, y(l["at"]), W - right, y(l["at"]), "#dc2626", 2, "7 5"),
                label(l.get("x", left + 4), y(l["at"]) - 6, l["label"], 13, "start", "#dc2626")]
    out.append(text(left - 40, 22, s["unit"], 13, "start", MUTED))
    return H, out


MAP = pathlib.Path(__file__).resolve().parent.parent / "sources" / "map"
SEA, LAND, SHORE, RED = "#e8f1f8", "#d6d3c4", "#a8a48f", "#dc2626"
EARTH = 6371.0088
SHADES = ["#e0ecf4", "#9ebcda", "#6b93c7", "#3f5fa8", "#1e2a6b"]


def data(name):
    return json.loads((MAP / f"{name}.json").read_text())


def place(name):
    """A named place, or a [lat, lon] pair."""
    return data("places")["places"][name] if isinstance(name, str) else name


def great_circle(a, b, n=48):
    """Points along the shortest way over the globe."""
    vec = lambda p: (math.cos(math.radians(p[0])) * math.cos(math.radians(p[1])), math.cos(math.radians(p[0])) * math.sin(math.radians(p[1])), math.sin(math.radians(p[0])))
    u, v = vec(a), vec(b)
    w = math.acos(max(-1, min(1, sum(i * j for i, j in zip(u, v)))))
    out = []
    for k in range(n + 1):
        f, g = math.sin((1 - k / n) * w) / math.sin(w), math.sin(k / n * w) / math.sin(w)
        x, y, z = (f * i + g * j for i, j in zip(u, v))
        out.append([math.degrees(math.asin(max(-1, min(1, z)))), math.degrees(math.atan2(y, x))])
    return out


def path(points, fill="none", stroke=SHORE, width=0.7, dash=None, close=True, opacity=1):
    d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + ("Z" if close else "")
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" '
            f'fill-opacity="{opacity}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")


def dot(x, y, r=4.5, fill=RED):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="#ffffff" stroke-width="1"/>'


def clipped(x, y, w, h, parts, name):
    return [f'<defs><clipPath id="{name}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs><g clip-path="url(#{name})">', *parts, "</g>"]


def world(s):
    proj, centre, top = s.get("proj", "flat"), s.get("centre", 0), 12
    south, north = s.get("lat", [-60, 82])
    k = W / 360
    f = {"flat": lambda a: a * k, "equal": lambda a: math.degrees(math.sin(math.radians(a))) * k * 2,
         "mercator": lambda a: math.degrees(math.log(math.tan(math.pi / 4 + math.radians(max(-84, min(84, a))) / 2))) * k}[proj]
    H = f(north) - f(south)
    x = lambda lon: W / 2 + ((lon - centre + 180) % 360 - 180) * k
    y = lambda lat: top + f(north) - f(lat)
    inner = [rect(0, top, W, H, SEA, 1, 0)]
    for b in s.get("bands", []):
        inner.append(rect(0, y(b["to"]), W, y(b["from"]) - y(b["to"]), COLOURS[b["colour"]], 0.28, 0))
    d = data("world")

    def pieces(points):
        """Cut a line where it crosses the edge of the map. points are [lat, lon]."""
        out, run = [], []
        for a, o in points:
            p = (x(o), y(a))
            if run and abs(p[0] - run[-1][0]) > W / 2:
                out.append(run)
                run = []
            run.append(p)
        return [r for r in out + [run] if len(r) > 1]

    for ring in d["land"]:
        base = [((o - centre + 180) % 360 - 180) for o, _ in ring]
        un = [base[0]]
        for b in base[1:]:
            un.append(b + 360 * round((un[-1] - b) / 360))
        lats = [a for _, a in ring]
        if abs(un[-1] - un[0]) > 180:                      # Antarctica goes round the pole
            continue
        for shift in (-360, 0, 360):
            pts = [(W / 2 + (o + shift) * k, y(a)) for o, a in zip(un, lats)]
            if max(p[0] for p in pts) > 0 and min(p[0] for p in pts) < W:
                inner.append(path(pts, LAND))
    for p in s.get("parallels", []):
        inner += [line(0, y(p["lat"]), W, y(p["lat"]), COLOURS[p.get("colour", 0)], 1.3, p.get("dash", "5 4")),
                  label(p.get("x", 6), y(p["lat"]) - 4, p["name"], 12, "start", COLOURS[p.get("colour", 0)])]
    for p in s.get("meridians", []):
        inner += [line(x(p["lon"]), top, x(p["lon"]), top + H, COLOURS[p.get("colour", 0)], 1.3, p.get("dash", "5 4")),
                  label(x(p["lon"]) + 4, top + p.get("at", 14), p["name"], 12, "start", COLOURS[p.get("colour", 0)])]
    if s.get("quakes"):
        inner += [f'<circle cx="{x(o):.1f}" cy="{y(a):.1f}" r="{1.6 + (m - 6.5) * 2.2:.1f}" fill="{RED}" fill-opacity="0.55"/>' for a, o, m in d["quakes"]]
    if s.get("dateline"):
        for l in d["dateline"]:
            inner += [path(r, "none", RED, 2, "6 4", False) for r in pieces([[a, o] for o, a in l])]
    for p in s.get("paths", []):
        pts = [place(q) for q in p["through"]]
        if p.get("curve"):
            pts = [q for a, b in zip(pts, pts[1:]) for q in great_circle(a, b)]
        elif p.get("straight"):
            pts = [pts[0], pts[-1]]
        inner += [path(r, "none", COLOURS[p.get("colour", 0)], p.get("width", 2.2), p.get("dash"), False) for r in pieces(pts)]
        for q in p.get("arrows", []):
            inner.append(arrowhead(*[c for i in (q, q + 1) for c in (x(pts[i][1]), y(pts[i][0]))], COLOURS[p.get("colour", 0)]))
    for p in s.get("points", []):
        a, o = place(p["at"])
        inner += [dot(x(o), y(a), p.get("r", 4.5)), label(x(o) + p.get("dx", 7), y(a) + p.get("dy", 4), p["name"], p.get("size", 13), p.get("anchor", "start"), weight="bold")]
    for p in s.get("labels", []):
        inner.append(label(x(p["lon"]), y(p["lat"]), p["name"], p.get("size", 13), p.get("anchor", "middle"), COLOURS[p["colour"]] if "colour" in p else INK))
    return top + H + 12, clipped(0, top, W, round(H, 1), inner, "m")


def arrowhead(x1, y1, x2, y2, colour, size=9):
    t = math.atan2(y2 - y1, x2 - x1)
    pts = [(x2, y2)] + [(x2 - size * math.cos(t + e), y2 - size * math.sin(t + e)) for e in (0.45, -0.45)]
    return path(pts, colour, colour, 1)


def region(s):
    r = data("regions").get(s.get("area"), {})
    x0, y0, x1, y1 = s.get("box") or r["box"]
    mid, top = math.radians((y0 + y1) / 2), 12
    k = W / ((x1 - x0) * math.cos(mid))
    H = (y1 - y0) * k
    x = lambda lon: (((lon - x0) % 360) * math.cos(mid)) * k
    y = lambda lat: top + (y1 - lat) * k
    inner = [rect(0, top, W, H, SEA, 1, 0)]
    for ring in r.get("land", []):
        inner.append(path([((o - x0) * math.cos(mid) * k, y(a)) for o, a in ring], LAND, SHORE, 1))
    for l in s.get("labels", []):
        inner.append(label(x(l["lon"]), y(l["lat"]), l["name"], l.get("size", 14), l.get("anchor", "middle"), COLOURS[l["colour"]] if "colour" in l else MUTED))
    if s.get("rivers"):
        inner += [path([((o - x0) * math.cos(mid) * k, y(a)) for o, a in l], "none", "#2563eb", 2.6, None, False) for n, l in r["rivers"] if n in s["rivers"]]
    if s.get("dateline"):
        inner += [path([(x(o), y(a)) for o, a in l if abs(a) < 60], "none", RED, 2.4, "7 5", False) for l in data("world")["dateline"] if len([1 for o, a in l if abs(a) < 60]) > 1]
    for m in s.get("meridians", []):
        inner += [line(x(m["lon"]), top, x(m["lon"]), top + H, MUTED, 1.2, "3 5"), label(x(m["lon"]) + 5, top + 16, m["name"], 12, "start", MUTED)]
    for m in s.get("parallels", []):
        inner += [line(0, y(m["lat"]), W, y(m["lat"]), MUTED, 1.2, "3 5"), label(6, y(m["lat"]) - 5, m["name"], 12, "start", MUTED)]
    for c in s.get("rings", []):
        a, o = place(c["at"])
        inner.append(f'<circle cx="{x(o):.1f}" cy="{y(a):.1f}" r="{c["km"] / (EARTH * math.pi / 180) * k:.1f}" fill="{COLOURS[c.get("colour", 0)]}" fill-opacity="0.16" stroke="{COLOURS[c.get("colour", 0)]}" stroke-width="1.6"/>')
    for p in s.get("paths", []):
        pts = [(x(q[1]), y(q[0])) for q in (place(q) for q in p["through"])]
        inner.append(path(pts, "none", COLOURS[p.get("colour", 0)], p.get("width", 2.6), p.get("dash"), False))
        if p.get("arrow"):
            inner.append(arrowhead(*pts[-2], *pts[-1], COLOURS[p.get("colour", 0)], 12))
    for p in s.get("points", []):
        a, o = place(p["at"])
        inner += [dot(x(o), y(a), 5), label(x(o) + p.get("dx", 9), y(a) + p.get("dy", 5), p["name"], 14, p.get("anchor", "start"), weight="bold")]
    if s.get("scale"):
        w = s["scale"] / (EARTH * math.pi / 180) * k
        inner += [line(16, top + H - 16, 16 + w, top + H - 16, INK, 3), label(16 + w / 2, top + H - 24, f"{s['scale']:,} km", 12)]
    return top + H + 12, clipped(0, top, W, round(H, 1), inner, "m")


def tilt(s):
    """The Earth from the side, sunlight coming from the right; `sun` is the latitude where the noon sun stands overhead."""
    cx, cy, R, H = 250, 172, 130, 344
    t = math.radians(-s["sun"])
    on = lambda lat, side: (cx + side * R * math.cos(math.radians(lat)) * 1.0, cy - R * math.sin(math.radians(lat)))
    turn = lambda p: (cx + (p[0] - cx) * math.cos(t) + (p[1] - cy) * math.sin(t) * 1.0, cy - (p[0] - cx) * math.sin(t) + (p[1] - cy) * math.cos(t))
    out = [f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="#fef3c7"/>', f'<path d="M{cx} {cy - R}A{R} {R} 0 0 0 {cx} {cy + R}Z" fill="#334155" fill-opacity="0.75"/>']
    for yy in range(-100, 101, 40):
        out += [line(620, cy + yy, 450, cy + yy, "#d97706", 2), arrowhead(470, cy + yy, 446, cy + yy, "#d97706")]
    out.append(label(535, cy - 112, "sunlight", 13, colour="#d97706"))
    # turn so that latitude `sun` faces right
    for lat, name, colour in s["circles"]:
        a, b = turn(on(lat, -1)), turn(on(lat, 1))
        out += [line(*a, *b, COLOURS[colour], 2, None if name else "4 4"), label(b[0] + (16 if lat > 60 else 8), b[1] + (-10 if lat > 60 else 5), name, 13, "start", COLOURS[colour])]
    n, z = turn((cx, cy - R - 26)), turn((cx, cy + R + 26))
    out += [line(*n, *z, INK, 2.4), text(n[0], n[1] - 6, "North Pole", 12), f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{INK}" stroke-width="1.6"/>']
    out.append(text(cx - 190, cy + 120, s["date"], 15, weight="bold"))
    return H, out


def noonsun(s):
    """How high the noon sun stands: one quarter circle, a ray for each place."""
    ox, oy, R, H = 110, 312, 262, 350
    out = [f'<path d="M{ox} {oy - R}A{R} {R} 0 0 1 {ox + R} {oy}" fill="none" stroke="{GRID}" stroke-width="2"/>', line(30, oy, 610, oy, INK, 2),
           text(ox, oy + 24, "you, facing the noon sun", 13), text(600, oy - 8, "horizon", 13, "end", MUTED), text(ox, oy - R - 12, "overhead, 90°", 13, colour=MUTED)]
    for i, p in enumerate(s["places"]):
        a, c = math.radians(p["height"]), COLOURS[i]
        x, y = ox + R * math.cos(a), oy - R * math.sin(a)
        out += [line(ox, oy, x, y, c, 2.4, "7 5" if p["height"] < 0 else None), f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10" fill="#fbbf24" stroke="{c}" stroke-width="2"/>',
                text(x + 18, y + p.get("dy", 5), p["name"], 14, "start", c, "bold")]
    return H + 20, out


def cells(s):
    """Air going round: up at the equator, down near 30 degrees, up again near 60."""
    H, base, top = 300, 226, 70
    x = lambda lat: 50 + lat * 9
    out = [rect(20, base, 600, 14, "#d6b370", 1, 3)]
    loop = lambda a, b, c: [line(x(a), base - 14, x(a), top, c, 3), line(x(a), top, x(b), top, c, 3), line(x(b), top, x(b), base - 14, c, 3), line(x(b), base - 14, x(a), base - 14, c, 3)]
    out += loop(1, 29, COLOURS[0]) + [arrowhead(x(1), 120, x(1), 104, COLOURS[0], 13), arrowhead(x(12), top, x(16), top, COLOURS[0], 13), arrowhead(x(29), 130, x(29), 156, COLOURS[0], 13), arrowhead(x(18), base - 14, x(14), base - 14, COLOURS[0], 13)]
    out += loop(60, 31, COLOURS[1]) + [arrowhead(x(60), 120, x(60), 104, COLOURS[1], 13), arrowhead(x(50), top, x(46), top, COLOURS[1], 13), arrowhead(x(31), 130, x(31), 156, COLOURS[1], 13), arrowhead(x(42), base - 14, x(46), base - 14, COLOURS[1], 13)]
    for lat, up, name in ((0, "rises and cools: rain", "equator"), (30, "sinks and warms: dry", "30° north"), (60, "rises again: rain", "60° north")):
        anchor = {0: "start", 30: "middle", 60: "end"}[lat]
        px = {0: 24, 30: x(30), 60: 618}[lat]
        out += [text(px, 46, up, 14, anchor, weight="bold"), text(px, base + 36, name, 14, anchor)]
    out += [text(x(15), base - 24, "trade winds", 13, colour=COLOURS[0]), text(x(45), base - 24, "westerlies", 13, colour=COLOURS[1]), text(x(15), 146, "Hadley cell", 14, colour=COLOURS[0], weight="bold"),
            text(x(30), base + 58, "Cairo stands here", 13, colour=RED, weight="bold")]
    return H, out


def climate(s):
    """Climate graphs side by side on the same scales."""
    H, top, base, n = 330, 62, 262, len(s["places"])
    slot = W / n
    rain, (t0, t1) = s["rain"], s["temp"]
    yr = lambda v: base - (base - top) * v / rain
    yt = lambda v: base - (base - top) * (v - t0) / (t1 - t0)
    out = []
    for i, name in enumerate(s["places"]):
        c = data("places")["climate"][name]
        left, right = slot * i + 40, slot * (i + 1) - 34
        w = (right - left) / 12
        out += [text((left + right) / 2, 22, name, 15, weight="bold"), text(left - 34, 46, "°C", 12, "start", RED), text(right + 30, 46, "mm", 12, "end", COLOURS[0])]
        for f in range(5):
            y = base - (base - top) * f / 4
            out += [line(left, y, right, y, GRID, 1), text(left - 6, y + 4, f"{t0 + (t1 - t0) * f / 4:g}", 12, "end", RED), text(right + 6, y + 4, f"{rain * f / 4:g}", 12, "start", COLOURS[0])]
        out += [rect(left + w * m + 2, yr(v), w - 4, base - yr(v), COLOURS[0], .6, 1) for m, v in enumerate(c["rain"])]
        pts = [(left + w * (m + .5), yt(v)) for m, v in enumerate(c["temp"])]
        out += [path(pts, "none", RED, 2.6, None, False)] + [dot(a, b, 3) for a, b in pts]
        out += [text(left + w * (m + .5), base + 18, ch, 12, colour=MUTED) for m, ch in enumerate("JFMAMJJASOND")]
        out.append(text((left + right) / 2, base + 42, f"{sum(c['rain']):,.0f} mm a year", 13))
    out.append(text(W / 2, H - 8, "line: average temperature · bars: rain in each month", 12.5, colour=MUTED))
    return H, out


def plates(s):
    """Three edges, seen from the side."""
    out, slot = [], W / 3
    for i, (name, note) in enumerate((("moving apart", "new rock wells up between"), ("moving together", "one dives, or both crumple"), ("sliding past", "seen from above: they catch, then jump"))):
        cx, y = slot * i + slot / 2, 90
        out += [text(cx, 28, name, 15, weight="bold"), wrapped(cx, 206, note, slot - 26, 13)]
        a, b = COLOURS[0], COLOURS[2]
        if i == 0:
            out += [path([(cx - 95, y), (cx - 8, y), (cx - 26, y + 40), (cx - 95, y + 40)], a, a, 1), path([(cx + 95, y), (cx + 8, y), (cx + 26, y + 40), (cx + 95, y + 40)], b, b, 1),
                    path([(cx, y - 8), (cx - 20, y + 62), (cx + 20, y + 62)], RED, RED, 1)]
            arrows = [(-40, -74), (40, 74)]
        elif i == 1:
            out += [path([(cx - 95, y + 6), (cx - 10, y + 6), (cx + 62, y + 78), (cx + 34, y + 84), (cx - 26, y + 40), (cx - 95, y + 40)], a, a, 1),
                    path([(cx + 95, y), (cx + 40, y), (cx + 22, y - 26), (cx + 8, y - 4), (cx - 4, y + 4), (cx + 34, y + 40), (cx + 95, y + 40)], b, b, 1)]
            arrows = [(-74, -40), (84, 56)]
        else:
            out += [rect(cx - 90, y - 22, 180, 38, a, 1, 2), rect(cx - 90, y + 20, 180, 38, b, 1, 2)]
            out += [line(cx - 34, y - 3, cx + 34, y - 3, "#ffffff", 3), arrowhead(cx, y - 3, cx + 36, y - 3, "#ffffff", 12), line(cx + 34, y + 39, cx - 34, y + 39, "#ffffff", 3), arrowhead(cx, y + 39, cx - 36, y + 39, "#ffffff", 12)]
            arrows = []
        for p, q in arrows:
            out += [line(cx + p, y + 24, cx + q, y + 24, "#ffffff", 3), arrowhead(cx + p, y + 24, cx + q, y + 24, "#ffffff", 12)]
    return 246, out


def states(s):
    """Mexico's states, one map for each entry of `maps`: `of` pop or density, `breaks` the edges between shades."""
    d, n = data("mexico"), len(s["maps"])
    slot, mid = W / n, math.radians(24)
    k = (slot - 16) / ((118.6 - 86.6) * math.cos(mid))
    H, out = (33 - 14.3) * k + 66 + 22 * 5, []
    for i, m in enumerate(s["maps"]):
        x = lambda o: slot * i + 8 + (o + 118.6) * math.cos(mid) * k
        y = lambda a: 40 + (33 - a) * k
        out.append(text(slot * i + slot / 2, 24, m["title"], 14, weight="bold"))
        count = [0] * (len(m["breaks"]) + 1)
        for st in d["states"]:
            v = st["pop"] if m["of"] == "pop" else st["pop"] / st["area"]
            g = sum(v >= b for b in m["breaks"])
            count[g] += 1
            out += [path([(x(o), y(a)) for o, a in ring], SHADES[g + (len(SHADES) - len(count)) * (g > 0)], "#ffffff", 0.7) for ring in d["shapes"][st["code"]]]
        y0 = 40 + (33 - 14.3) * k + 14
        for g, name in enumerate(m["names"]):
            out += [rect(slot * i + 24, y0 + 22 * g, 22, 15, SHADES[g + (len(SHADES) - len(count)) * (g > 0)], 1, 2), text(slot * i + 54, y0 + 22 * g + 13, f"{name} ({count[g]} state{'s' if count[g] != 1 else ''})", 13, "start")]
    return H, out


def steps(s):
    """A chain of boxes, left to right, wrapping to a second row; `note` sits under each."""
    n, per = len(s["steps"]), s.get("per", 4)
    slot, out = (W - 20) / per, []
    for i, b in enumerate(s["steps"]):
        x0, y0 = 10 + slot * (i % per), 18 + 128 * (i // per)
        out += [rect(x0, y0, slot - 26, 62, COLOURS[b.get("colour", 0)], .9, 8), wrapped(x0 + (slot - 26) / 2, y0 + (28 if len(b["name"]) > slot / 10 else 36), b["name"], slot - 34, 13.5, colour="#ffffff"),
                wrapped(x0 + (slot - 26) / 2, y0 + 80, b.get("note", ""), slot - 22, 12.5, colour=INK, gap=15)]
        if i < n - 1 and i % per < per - 1:
            out += [line(x0 + slot - 22, y0 + 31, x0 + slot - 6, y0 + 31, INK, 2.5), line(x0 + slot - 12, y0 + 25, x0 + slot - 6, y0 + 31, INK, 2.5), line(x0 + slot - 12, y0 + 37, x0 + slot - 6, y0 + 31, INK, 2.5)]
    return 18 + 128 * ((n - 1) // per + 1), out


KINDS = {f.__name__: f for f in (world, region, tilt, noonsun, cells, climate, plates, states, bars, steps)}


def draw(spec):
    h, parts = KINDS[spec["kind"]](spec)
    # A clip of its own name: with one name for all, drawings on the same page were all cut to the first one's height.
    own = "m" + hashlib.sha1(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:8]
    parts = [p.replace('id="m"', f'id="{own}"').replace("url(#m)", f"url(#{own})") for p in parts]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h:.0f}" width="{W}" height="{h:.0f}" role="img" '
            f'aria-label="{html.escape(spec["caption"], quote=True)}"><rect width="{W}" height="{h:.0f}" rx="12" fill="#ffffff"/>'
            + "".join(parts) + "</svg>\n")
