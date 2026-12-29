"""The pictures of Learning Photography, drawn as SVG from a spec in course.json (a unit's `figures`). Where a picture shows
a size, a blur or a shadow, photo.py computes it, so the drawing holds the chapter's own numbers. The kinds:

  balls     one ball lit from the front, the side and behind, seen by the camera
  edges     a small light and a large one, and the edge of the shadow each makes
  tiles     brightness in stops, each tile with its share of the light
  openings  lens openings drawn to scale, each half the area of the last
  cone      the light from a far point through a wide opening and a narrow one, and the disc it makes at the subject
  standing  the same two things from two places, drawn at the sizes the camera would see
  frames    small sketched frames: a subject, thirds, clutter at the edge
  hbars     horizontal bars with a label and a value
  plan      a room from above: window, person, camera, white card
  sun       the sun at several heights and the shadow of one post
  layers    a landscape in three depths
  kelvin    the colour of light from warm to cool, with marks
  tones     how many parts of a picture sit at each brightness, before and after a change
  five      the five pictures of a story and the job each does

Every drawing sits on a white card, so it reads in light and dark mode.
"""
import html
import math

import photo

W = 640
INK, MUTED, GRID = "#1f2937", "#6b7280", "#e5e7eb"
COLOURS = ["#2563eb", "#059669", "#d97706", "#7c3aed", "#dc2626", "#0891b2"]
FONT = 'font-family="-apple-system, Helvetica, Arial, sans-serif"'


def text(x, y, s, size=15, anchor="middle", colour=INK, weight="normal"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{colour}" '
            f'font-weight="{weight}">{html.escape(str(s))}</text>')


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


def arrow(x1, y1, x2, y2, colour=MUTED, width=2.5):
    a = math.atan2(y2 - y1, x2 - x1)
    tip = " ".join(f"{x2 - 10 * math.cos(a + d):.1f},{y2 - 10 * math.sin(a + d):.1f}" for d in (0.45, -0.45))
    return line(x1, y1, x2 - 6 * math.cos(a), y2 - 6 * math.sin(a), colour, width) + f'<polygon points="{x2:.1f},{y2:.1f} {tip}" fill="{colour}"/>'



def circle(x, y, r, fill, stroke="none", width=1.5, opacity=1.0):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" fill-opacity="{opacity}" stroke="{stroke}" stroke-width="{width}"/>'


def poly(points, fill, opacity=1.0):
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in points)}" fill="{fill}" fill-opacity="{opacity}"/>'


def lamp(x, y, r=11):
    rays = [line(x + (r + 4) * math.cos(a), y + (r + 4) * math.sin(a), x + (r + 10) * math.cos(a), y + (r + 10) * math.sin(a), "#d97706", 2)
            for a in (k * math.pi / 4 for k in range(8))]
    return circle(x, y, r, "#fbbf24", "#d97706") + "".join(rays)


def balls(s):
    out = []
    for i, b in enumerate(s["balls"]):
        cx, cy, r, a = 110 + 210 * i, 95, 58, math.radians(b["angle"])         # 0 = light beside the camera, 90 = side, 180 = behind
        out.append(f'<clipPath id="b{i}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath><g clip-path="url(#b{i})">')
        for k in range(58):                                                    # strips of the ball, shaded by the angle to the light
            x0 = -1 + k / 29
            x = x0 + 1 / 58
            half = math.sqrt(max(0, 1 - x * x))
            facing = -x * math.sin(a) + half * math.cos(a)
            shade = int(38 + 205 * max(0, facing))
            out.append(rect(cx + x0 * r, cy - r, r / 29 + 0.6, 2 * r, f"rgb({shade},{shade},{shade})", 1, 0))
        out.append("</g>")
        if b["angle"] == 180:
            out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#fbbf24" stroke-width="4"/>')
        px, py = cx, 262                                                       # the plan below: ball, camera and lamp from above
        out += [circle(px, py, 13, "#9ca3af"), rect(px - 9, py + 50, 18, 12, INK), poly([(px - 5, py + 50), (px + 5, py + 50), (px, py + 42)], INK),
                lamp(px - 62 * math.sin(a) - (40 if b["angle"] == 0 else 0), py + 52 * math.cos(a)), text(cx, 176, b["name"], 15, weight="bold"),
                wrapped(cx, 350, b["note"], 190, 13, colour=MUTED)]
    return 380, out


def edges(s):
    out = []
    for i, e in enumerate(s["edges"]):
        y0, half = 26 + i * 165, e["light"] / 2
        lx, ox, wx, mid = 60, 330, 520, y0 + 62
        out += [rect(lx - 9, mid - half, 9, 2 * half, "#fbbf24", 1, 3, "#d97706"), rect(ox, mid, 8, 62, INK), rect(wx, y0, 6, 126, MUTED)]
        far = lambda ly: ly + (mid - ly) * (wx - lx) / (ox - lx)
        top, bottom = far(mid + half), far(mid - half)
        out += [line(lx, mid - half, wx, bottom, "#d97706", 1.2, "5 4"), line(lx, mid + half, wx, top, "#d97706", 1.2, "5 4")]
        for k in range(20):
            shade = int(235 - 190 * (k + .5) / 20)
            out.append(rect(wx + 6, top + (bottom - top) * k / 20, 26, (bottom - top) / 20 + .5, f"rgb({shade},{shade},{shade})", 1, 0))
        out += [rect(wx + 6, y0, 26, max(0, top - y0), "#ebebeb", 1, 0), rect(wx + 6, bottom, 26, y0 + 126 - bottom, "#2d2d2d", 1, 0),
                text(lx - 10, y0 + 144, e["name"], 14, "start", weight="bold"), text(wx + 34, y0 + 144, e["edge"], 13, "end", MUTED)]
    return 345, out


def tiles(s):
    out, n = [], len(s["stops"])
    wide = (W - 40) / n
    for i, k in enumerate(s["stops"]):
        x, shade = 20 + wide * i, max(18, min(250, int(22 + 228 * (k - s["stops"][0]) / (len(s["stops"]) - 1))))
        out += [rect(x + 3, 20, wide - 6, 90, f"rgb({shade},{shade},{shade})", 1, 6, MUTED),
                text(x + wide / 2, 134, "start" if k == 0 else f"{k:+d}".replace("-", "−") + f" stop{'s' if abs(k) > 1 else ''}", 15, weight="bold"),
                text(x + wide / 2, 156, f"{2 ** k} times" if k > 0 else "the light now" if k == 0 else f"1/{2 ** -k}", 13, colour=MUTED)]
    return 172, out


def openings(s):
    out, x = [], 20
    r0 = 62
    first = float(s["marks"][0])
    for m in s["marks"]:
        r = r0 * first / float(m)
        out += [circle(x + r, 78, r, "#fbbf24", INK), text(x + r, 164, f"f/{m}", 15, weight="bold")]
        x += 2 * r + 24
    return 208, out + [text(20, 192, s["note"], 13, "start", MUTED)]


def cone(s):
    """Drawn to scale sideways within one picture: opening, disc and distances; the opening is enlarged by `zoom`."""
    out = []
    for i, c in enumerate(s["rows"]):
        mid, left, right = 82 + i * 160, 70, 600
        x = lambda d: left + (right - left) * d / (c["subject"] + c["behind"])
        h = c["opening"] * s["zoom"]
        d = photo.disc(c["opening"], c["subject"], c["behind"]) * s["zoom"]
        xs = x(c["subject"])
        out += [poly([(left, mid - h / 2), (left, mid + h / 2), (right, mid)], "#fbbf24", .28), line(left, mid - h / 2, right, mid, "#d97706", 1.4),
                line(left, mid + h / 2, right, mid, "#d97706", 1.4), line(left, mid - h / 2, left, mid + h / 2, COLOURS[0], 5),
                line(xs, mid - 52, xs, mid + 52, MUTED, 1.2, "4 4"), line(xs, mid - d / 2, xs, mid + d / 2, COLOURS[4], 5), circle(right, mid, 5, "#d97706"),
                text(20, mid - 58, c["name"], 14, "start", weight="bold"), text(xs, mid + 70, f"disc at the face: {c['prints']}", 13, colour=COLOURS[4], weight="bold"),
                text(right, mid + 26, "far lamp", 12, colour=MUTED), text(left, mid + max(h / 2, 12) + 18, "lens", 12, colour=COLOURS[0])]
    return 330, out


def figure_person(x, base, h, colour):
    return circle(x, base - h * 0.9, h * 0.1, colour) + rect(x - h * .11, base - h * .78, h * .22, h * .44, colour, 1, h * .05) \
        + rect(x - h * .1, base - h * .36, h * .085, h * .36, colour, 1, 2) + rect(x + h * .015, base - h * .36, h * .085, h * .36, colour, 1, 2)


def tree(x, base, h, colour="#059669"):
    return rect(x - h * .04, base - h * .4, h * .08, h * .4, "#92400e", 1, 1) + circle(x, base - h * .66, h * .34, colour, opacity=.9)


def standing(s):
    """Two frames. Each thing is height ÷ distance; each frame is scaled so the person is the same size in both."""
    out = []
    for i, v in enumerate(s["views"]):
        x0, base = 20 + 310 * i, 230
        k = s["person_px"] * v["person"] / s["person_m"]
        out += [rect(x0, 30, 290, 212, "#eff6ff", 1, 4, MUTED), rect(x0 + 1, base, 288, 11, "#d6d3d1", 1, 0),
                tree(x0 + 205, base, k * s["tree_m"] / (v["person"] + s["gap"])), figure_person(x0 + 85, base, s["person_px"], COLOURS[0]),
                text(x0 + 145, 20, v["name"], 14, weight="bold"), wrapped(x0 + 145, 262, v["note"], 280, 13, colour=MUTED)]
    return 300, out


def frames(s):
    out, n = [], len(s["frames"])
    w = (W - 20 * (n + 1)) / n
    h = w * 3 / 4
    for i, f in enumerate(s["frames"]):
        x, y = 20 + i * (w + 20), 18
        out.append(rect(x, y, w, h, "#f3f4f6", 1, 3, INK))
        if f.get("thirds"):
            out += [line(x + w * k / 3, y, x + w * k / 3, y + h, "#9ca3af", 1, "4 4") + line(x, y + h * k / 3, x + w, y + h * k / 3, "#9ca3af", 1, "4 4") for k in (1, 2)]
        out.append(f'<clipPath id="c{i}"><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"/></clipPath><g clip-path="url(#c{i})">')
        for kind, *at in f["things"]:
            px, py, size = x + at[0] * w, y + at[1] * h, (at[2] if len(at) > 2 else 0) * h
            if kind == "person":
                out.append(figure_person(px, py, size, COLOURS[0]))
            elif kind == "tree":
                out.append(tree(px, py, size))
            elif kind == "bin":
                out.append(rect(px - size * .35, py - size, size * .7, size, COLOURS[4], .9, 3))
            elif kind == "pole":
                out.append(rect(px - 3, y + 1, 6, py - y, "#6b7280", 1, 0))
            elif kind == "path":
                out.append(poly([(x + w * .1, y + h - 1), (x + w * .55, y + h - 1), (px + 4, py), (px - 2, py)], "#d6d3d1"))
        out += ["</g>", text(x + w / 2, y + h + 22, f["name"], 14, weight="bold"), wrapped(x + w / 2, y + h + 41, f["note"], w, 12, colour=MUTED, gap=15)]
    return int(h + 100), out


def hbars(s):
    out, left, top = [], s.get("left", 150), 16
    most = max(b["v"] for b in s["bars"])
    for i, b in enumerate(s["bars"]):
        y = top + i * 40
        wide = max(2, (W - left - 130) * b["v"] / most)
        out += [text(left - 10, y + 19, b["name"], 14, "end"), rect(left, y, wide, 28, COLOURS[b.get("colour", 0)], .9, 3),
                text(left + wide + 8, y + 19, b["prints"], 14, "start", weight="bold")]
    return top + 40 * len(s["bars"]) + 14, out


def plan(s):
    """From above: the window on the left wall, the person beside it, the camera below, a white card on the dark side."""
    out = [rect(70, 20, 500, 290, "#f9fafb", 1, 2, INK), rect(64, 70, 12, 130, "#93c5fd", 1, 0, COLOURS[0]), text(84, 62, "window", 14, "start", COLOURS[0], "bold")]
    for y in (85, 110, 135, 160, 185):
        out.append(arrow(80, y, 200, 135 + (y - 135) * .4, "#d97706", 1.6))
    out += [circle(240, 135, 30, "#fcd9b6", INK), poly([(240 - 9, 163), (240 + 9, 163), (240, 180)], "#fcd9b6"), text(240, 92, "person", 14, weight="bold"),
            rect(228, 258, 24, 16, INK), poly([(233, 258), (247, 258), (240, 246)], INK), text(240, 296, "your phone", 14),
            line(330, 85, 330, 185, INK, 1), rect(326, 85, 9, 100, "#ffffff", 1, 1, INK), text(346, 130, "white card", 14, "start", weight="bold"),
            wrapped(425, 150, "gives light back to the dark side", 160, 12, colour=MUTED), arrow(322, 140, 280, 137, "#d97706", 1.6),
            line(120, 222, 210, 222, MUTED, 1.2), text(165, 240, s["distance"], 13, colour=MUTED), line(76, 222, 120, 222, MUTED, 1.2)]
    return 326, out


def sun(s):
    base, k, x0 = 50, s["scale"], 60
    out = []
    for i, a in enumerate(s["angles"]):
        y = base + 62 * (i + 1) + 8 * i
        length = photo.shadow(1, a)
        out += [line(x0 - 30, y, W - 20, y, GRID, 2), rect(x0 - 3, y - k, 6, k, INK, 1, 1), line(x0, y - 1, x0 + k * length, y - 1, "#475569", 6),
                line(x0 + k * length, y - 1, x0, y - k, "#d97706", 1.2, "4 4"), text(x0 + k * length + 12, y - 8, s["prints"][i], 13, "start", weight="bold"),
                text(x0 - 34, y - k - 8, f"sun {a}° up", 13, "start", MUTED)]
    return base + 70 * len(s["angles"]) + 6, out + [text(20, 24, "A post and its shadow", 15, "start", weight="bold")]


def layers(s):
    x, y, w, h = 20, 14, 600, 260
    out = [rect(x, y, w, h, "#dbeafe", 1, 4), poly([(x, 130), (120, 74), (210, 120), (330, 60), (470, 118), (560, 86), (620, 120), (620, 160), (x, 160)], "#94a3b8"),
           rect(x, 156, w, 60, "#86a77b", 1, 0), tree(455, 200, 62), tree(505, 198, 48), rect(x, 208, w, 66, "#6b7f4f", 1, 0),
           poly([(40, 274), (330, 274), (452, 200), (446, 200)], "#d6c7a1")]
    out += [rect(150, 226, 120, 34, "#78350f", 1, 3), text(210, 248, "near", 14, colour="#ffffff", weight="bold"), text(395, 186, "middle", 14, weight="bold"), text(330, 100, "far", 14, weight="bold")]
    return 288, out


def kelvin(s):
    left, wide, lo, hi = 30, 580, 1500, 8500
    x = lambda t: left + wide * (t - lo) / (hi - lo)
    stopsof = [(0, "#ff9329"), (.2, "#ffc58f"), (.5, "#fff4e5"), (.62, "#ffffff"), (.8, "#dce9ff"), (1, "#b9d2ff")]
    grad = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stopsof)
    out = [f'<defs><linearGradient id="k">{grad}</linearGradient></defs>', f'<rect x="{left}" y="80" width="{wide}" height="46" rx="6" fill="url(#k)" stroke="{MUTED}"/>',
           text(left + 8, 108, "warm: more orange", 13, "start"), text(left + wide - 8, 108, "cool: more blue", 13, "end")]
    for i, m in enumerate(s["marks"]):
        up = i % 2 == 0
        out += [line(x(m["at"]), 66 if up else 126, x(m["at"]), 80 if up else 160, INK, 1.6), text(x(m["at"]), 40 if up else 178, m["name"], 13, weight="bold"),
                text(x(m["at"]), 57 if up else 195, m["prints"], 12, colour=MUTED)]
    return 210, out


def tones(s):
    out = []
    for i, p in enumerate(s["plots"]):
        x0, base, wide = 24 + 310 * i, 160, 270
        slot = wide / len(p["counts"])
        most = max(max(q["counts"]) for q in s["plots"])
        for j, c in enumerate(p["counts"]):
            clipped = p.get("clipped") and j == len(p["counts"]) - 1
            out.append(rect(x0 + j * slot, base - 118 * c / most, slot - 2, 118 * c / most, COLOURS[4] if clipped else "#6b7280", .95, 1))
        out += [line(x0, base + 1, x0 + wide, base + 1, INK, 1.6), text(x0, base + 18, "black", 12, "start", MUTED), text(x0 + wide, base + 18, "white", 12, "end", MUTED),
                text(x0 + wide / 2, 22, p["name"], 14, weight="bold"), wrapped(x0 + wide / 2, base + 40, p["note"], wide, 13, colour=MUTED)]
    return 236, out


def five(s):
    out = []
    for i, p in enumerate(s["pictures"]):
        x = 14 + i * 124
        out += [rect(x, 20, 114, 86, COLOURS[i], .14, 4, COLOURS[i]), text(x + 57, 72, i + 1, 30, colour=COLOURS[i], weight="bold"),
                wrapped(x + 57, 126, p["job"], 112, 13), wrapped(x + 57, 166, p["shows"], 112, 12, colour=MUTED, gap=15)]
        if i < 4:
            out.append(arrow(x + 114, 63, x + 124, 63))
    return 230, out


KINDS = {"balls": balls, "edges": edges, "tiles": tiles, "openings": openings, "cone": cone, "standing": standing, "frames": frames,
         "hbars": hbars, "plan": plan, "sun": sun, "layers": layers, "kelvin": kelvin, "tones": tones, "five": five}


def draw(spec):
    h, parts = KINDS[spec["kind"]](spec)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" '
            f'aria-label="{html.escape(spec["caption"], quote=True)}"><rect width="{W}" height="{h}" rx="12" fill="#ffffff"/>'
            + "".join(parts) + "</svg>\n")
