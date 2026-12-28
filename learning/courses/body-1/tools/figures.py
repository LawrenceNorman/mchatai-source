"""The pictures of Learning Health and Fitness, drawn as SVG from a spec in course.json (a unit's `figures`), so a
drawing holds the unit's own numbers. A spec has `kind`, `caption`, and the kind's own fields:

  bars      labelled bars, each a list of parts (and a `colour`); `lines` across them (a guideline), `unit`, `max`
  scale     a 0 to 10 line with named bands and a note under each
  hrband    heart rate by age: the moderate range as a band, with one person marked
  moves     stick figures: the start and the end of each movement
  feet      footprints seen from above: the balance ladder
  week      seven day boxes, each with what it holds
  timeline  a stretch of the clock with named spans and marks
  label     a Nutrition Facts panel, with rows pointed at
  grid      a table drawn as a plan: columns of weeks, rows of habits

Every drawing sits on a white card, so it reads in light and dark mode.
"""
import html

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
        inside = y(0) - y(low) > 26
        out += [text(x + w / 2, y(low) + 18 if inside else y(low) - 7, b.get("value", f"{low:,}"), 14,
                     colour="#ffffff" if inside else INK, weight="bold"),
                wrapped(x + w / 2, base + 22, b["label"], slot * 0.98, 13)]
    for l in s.get("lines", []):
        out += [line(left, y(l["at"]), W - right, y(l["at"]), "#dc2626", 2, "7 5"),
                text(left + 4, y(l["at"]) - 6, l["label"], 13, "start", "#dc2626")]
    out.append(text(left - 40, 22, s["unit"], 13, "start", MUTED))
    return H, out


def scale(s):
    H, left, wide = 200, 40, 560
    x = lambda v: left + wide * v / 10
    out = []
    for i, b in enumerate(s["bands"]):
        a, z = x(b["from"]), x(b["to"])
        out += [rect(a + 1, 70, z - a - 2, 46, COLOURS[b["colour"]], 0.85), text((a + z) / 2, 99, b["name"], 15, colour="#ffffff", weight="bold"),
                wrapped((a + z) / 2, 162, b["note"], max(z - a - 8, 90), 13)]
    out += [text(x(v), 136, v, 13, colour=MUTED) for v in range(11)]
    out += [text(left, 48, s["left"], 13, "start", MUTED), text(left + wide, 48, s["right"], 13, "end", MUTED)]
    return H, out


def hrband(s):
    H, left, right, top, base, a0, a1, b0, b1 = 370, 60, 20, 30, 310, 20, 80, 60, 180
    x = lambda a: left + (W - left - right) * (a - a0) / (a1 - a0)
    y = lambda b: base - (base - top) * (b - b0) / (b1 - b0)
    out = []
    for b in range(b0, b1 + 1, 20):
        out += [line(left, y(b), W - right, y(b), GRID, 1), text(left - 8, y(b) + 5, b, 13, "end", MUTED)]
    for a in range(a0, a1 + 1, 10):
        out.append(text(x(a), base + 20, a, 13, colour=MUTED))
    for band in s["bands"]:
        pts = [(a, (220 - a) * band["to"]) for a in (a0, a1)] + [(a, (220 - a) * band["from"]) for a in (a1, a0)]
        out.append('<polygon points="' + " ".join(f"{x(a):.1f},{y(v):.1f}" for a, v in pts)
                   + f'" fill="{COLOURS[band["colour"]]}" fill-opacity="0.35"/>')
        mid = (220 - 27) * (band["from"] + band["to"]) / 2
        out.append(wrapped(x(28), y(mid) + band.get("dy", 0), band["name"], 200, 13))
    lo, hi = ((220 - s["age"]) * p for p in s["mark"])
    out += [line(x(s["age"]), y(lo), x(s["age"]), y(hi), INK, 4),
            text(x(s["age"]) + 10, y(hi) - 4, f"{hi:.0f}", 14, "start", weight="bold"),
            text(x(s["age"]) + 10, y(lo) + 14, f"{lo:.0f}", 14, "start", weight="bold"),
            text(x(s["age"]), y(hi) - 24, s["who"], 14, weight="bold"),
            text((left + W) / 2, base + 44, "age in years", 13, colour=MUTED), text(20, 18, "beats a minute", 13, "start", MUTED)]
    return H, out


# Each pose is a side view facing right, in units of about a head: joints on a 0..10 (across) by 0..10 (up) stage.
# h head, n neck, p hips, k knee, a ankle, t toe, e elbow, w wrist. `prop` draws what the movement uses.
POSES = {
    "push": [dict(h=(5.6, 8.1), n=(5.2, 7.2), p=(3.9, 4.7), k=(2.9, 2.5), a=(1.9, .3), t=(2.6, .1), e=(6.7, 6.8), w=(8.4, 6.7)),
             dict(h=(7.5, 7.6), n=(6.9, 6.9), p=(4.9, 4.6), k=(3.4, 2.4), a=(1.9, .3), t=(2.6, .1), e=(6.7, 5.4), w=(8.4, 6.3))],
    "pull": [dict(h=(6.6, 6.7), n=(5.9, 6.3), p=(3.2, 5.0), k=(3.9, 2.6), a=(3.2, .3), t=(4.0, .1), e=(6.0, 4.6), w=(6.1, 2.9)),
             dict(h=(6.6, 6.7), n=(5.9, 6.3), p=(3.2, 5.0), k=(3.9, 2.6), a=(3.2, .3), t=(4.0, .1), e=(4.4, 6.5), w=(4.9, 4.8))],
    "squat": [dict(h=(4.4, 8.8), n=(4.3, 7.8), p=(4.2, 4.9), k=(4.5, 2.6), a=(4.3, .3), t=(5.1, .1), e=(5.4, 7.0), w=(6.9, 7.1)),
              dict(h=(4.9, 6.4), n=(4.3, 5.6), p=(2.7, 2.9), k=(4.9, 2.7), a=(4.3, .3), t=(5.1, .1), e=(5.6, 5.0), w=(7.0, 5.3))],
    "hinge": [dict(h=(4.4, 8.8), n=(4.3, 7.8), p=(4.2, 4.9), k=(4.4, 2.6), a=(4.3, .3), t=(5.1, .1), e=(4.5, 6.2), w=(4.8, 4.7)),
              dict(h=(6.8, 6.4), n=(6.0, 6.1), p=(3.1, 4.9), k=(4.3, 2.6), a=(4.3, .3), t=(5.1, .1), e=(5.8, 4.5), w=(5.7, 2.9))],
    "carry": [dict(h=(4.4, 8.8), n=(4.3, 7.8), p=(4.2, 4.9), k=(3.6, 2.6), a=(2.7, .5), t=(3.5, .1), e=(4.2, 6.2), w=(4.3, 4.6), k2=(5.1, 2.7), a2=(5.4, .3), t2=(6.2, .1)),
              dict(h=(6.0, 8.8), n=(5.9, 7.8), p=(5.8, 4.9), k=(5.2, 2.6), a=(4.3, .5), t=(5.1, .1), e=(5.8, 6.2), w=(5.9, 4.6), k2=(6.7, 2.7), a2=(7.0, .3), t2=(7.8, .1))],
}


def figure_at(pose, ox, oy, u, colour):
    p = {k: (ox + x * u, oy - y * u) for k, (x, y) in pose.items()}
    out = [f'<circle cx="{p["h"][0]:.1f}" cy="{p["h"][1]:.1f}" r="{u * .75:.1f}" fill="{colour}"/>']
    limbs = [("n", "p"), ("p", "k"), ("k", "a"), ("a", "t"), ("n", "e"), ("e", "w")]
    if "k2" in p:
        limbs += [("p", "k2"), ("k2", "a2"), ("a2", "t2")]
    return out + [line(*p[a], *p[b], colour, u * .42) for a, b in limbs], p


def moves(s):
    u, cell, out = 9.6, W / 3, []
    for i, m in enumerate(s["moves"]):
        ox, oy = (i % 3) * cell + (cell / 2 if i >= 3 else 0), 130 + (i // 3) * 175
        for j, pose in enumerate(POSES[m["pose"]]):
            x0 = ox + 8 + j * 98
            body, p = figure_at(pose, x0, oy, u, COLOURS[0] if j else "#93b4f5")
            out += body
            wx, wy = p["w"]
            if m["pose"] == "push":
                out.append(line(x0 + 8.7 * u, oy, x0 + 8.7 * u, oy - 9.4 * u, MUTED, 4))
            if m["pose"] in ("pull", "hinge", "carry"):
                out.append(rect(wx - 8, wy, 16, 20, COLOURS[2], 1, 3))
            if m["pose"] == "squat":
                out.append(line(x0 + .6 * u, oy - 2.2 * u, x0 + 3 * u, oy - 2.2 * u, MUTED, 4) + line(x0 + .6 * u, oy, x0 + .6 * u, oy - 5 * u, MUTED, 4)
                           + line(x0 + 2.8 * u, oy, x0 + 2.8 * u, oy - 2.2 * u, MUTED, 3))
        out += [line(ox + 8, oy + 3, ox + cell - 8, oy + 3, GRID, 2), text(ox + cell / 2, oy + 22, m["name"], 14, weight="bold")]
    return 340, out


def feet(s):
    def foot(cx, cy, side):
        return (f'<ellipse cx="{cx:.1f}" cy="{cy - 16:.1f}" rx="12" ry="19" fill="{COLOURS[side]}" fill-opacity=".85"/>'
                f'<ellipse cx="{cx:.1f}" cy="{cy + 16:.1f}" rx="9" ry="14" fill="{COLOURS[side]}" fill-opacity=".85"/>')
    where = {"together": [(-14, 0), (14, 0)], "half": [(-13, 18), (13, -14)], "line": [(0, 36), (0, -34)], "one": [(0, 0)]}
    out, slot = [], W / len(s["stances"])
    for i, st in enumerate(s["stances"]):
        cx = slot * (i + .5)
        out += [foot(cx + dx, 105 + dy, j) for j, (dx, dy) in enumerate(where[st["feet"]])]
        out += [text(cx, 205, f"{i + 1}. {st['name']}", 14, weight="bold"), wrapped(cx, 225, st["note"], slot - 14, 12, colour=MUTED, gap=15)]
    return 265, out


def week(s):
    out, slot = [], (W - 20) / 7
    for i, d in enumerate(s["days"]):
        x = 10 + slot * i
        out += [text(x + slot / 2, 30, d["day"], 14, weight="bold"), rect(x + 3, 42, slot - 6, 54, "#f9fafb", 1, 6, GRID)]
        for j, (name, colour) in enumerate(d["holds"]):
            out += [rect(x + 7, 48 + j * 47, slot - 14, 42, COLOURS[colour] if colour >= 0 else "#d1d5db", .88, 5),
                    wrapped(x + slot / 2, 66 + j * 47, name, slot - 16, 11.5, colour="#ffffff" if colour >= 0 else INK, gap=13)]
    for i, (name, colour) in enumerate(s["key"]):
        out += [rect(20 + i * 205, 114, 14, 14, COLOURS[colour] if colour >= 0 else "#d1d5db"), text(40 + i * 205, 126, name, 13, "start")]
    return 146, out


def timeline(s):
    left, wide, y0 = 40, 560, 78
    start, end = s["from"], s["to"]                     # hours; past midnight is above 24
    x = lambda h: left + wide * (h - start) / (end - start)
    say = lambda h: f"{int(h - 1) % 12 + 1} {'am' if int(h) % 24 < 12 else 'pm'}"
    out = [line(left, y0 + 44, left + wide, y0 + 44, INK, 2)]
    h = start
    while h <= end:
        out += [line(x(h), y0 + 44, x(h), y0 + 50, INK, 1.5), text(x(h), y0 + 66, say(h), 12, colour=MUTED)]
        h += s.get("step", 1)
    for sp in s["spans"]:
        a, z = x(sp["from"]), x(sp["to"])
        out += [rect(a, y0, z - a, 40, COLOURS[sp["colour"]], .85), wrapped((a + z) / 2, y0 + 25, sp["name"], z - a, 13, colour="#ffffff")]
    for i, m in enumerate(s["marks"]):
        up = m.get("up", True)
        out += [line(x(m["at"]), y0 - 10 if up else y0 + 74, x(m["at"]), y0 + 44, "#dc2626", 2, "4 4"),
                text(x(m["at"]), y0 - 16 if up else y0 + 90, m["name"], 13, m.get("anchor", "middle"), "#dc2626", "bold")]
    return 165, out


def label(s):
    out, x, w, y = [rect(60, 14, 250, 40 + 27 * len(s["rows"]), "#ffffff", 1, 0, INK), text(72, 42, "Nutrition Facts", 23, "start", weight="bold")], 60, 250, 50
    for i, r in enumerate(s["rows"]):
        yy = y + 27 * i
        out += [line(x, yy, x + w, yy, INK, 5 if r.get("thick") else 1), text(x + 10, yy + 19, r["name"], 14, "start", weight="bold" if r.get("bold") else "normal"),
                text(x + w - 10, yy + 19, r["value"], 14, "end", weight="bold")]
        if r.get("note"):
            out += [line(x + w + 6, yy + 14, x + w + 34, yy + 14, "#dc2626", 2), text(x + w + 42, yy + 19, r["note"], 14, "start", "#dc2626")]
    return 70 + 27 * len(s["rows"]), out


def grid(s):
    cols, rows = s["columns"], s["rows"]
    left, slot = 130, (W - 145) / len(cols)
    out = [text(left + slot * (i + .5), 28, c, 14, weight="bold") for i, c in enumerate(cols)]
    for j, r in enumerate(rows):
        yy = 40 + j * 52
        out.append(wrapped(10, yy + 21, r["name"], 118, 13, "start"))
        for i, cell in enumerate(r["cells"]):
            new = cell.startswith("*")
            out += [rect(left + slot * i + 3, yy, slot - 6, 46, COLOURS[1] if new else "#e5e7eb", .9),
                    wrapped(left + slot * (i + .5), yy + 20, cell.lstrip("*"), slot - 14, 12.5, colour="#ffffff" if new else INK, gap=15)]
    out += [rect(left, 48 + 52 * len(rows), 14, 14, COLOURS[1]), text(left + 20, 60 + 52 * len(rows), s["key"], 13, "start")]
    return 74 + 52 * len(rows), out


KINDS = {"bars": bars, "scale": scale, "hrband": hrband, "moves": moves, "feet": feet, "week": week, "timeline": timeline,
         "label": label, "grid": grid}


def draw(spec):
    h, parts = KINDS[spec["kind"]](spec)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" '
            f'aria-label="{html.escape(spec["caption"], quote=True)}"><rect width="{W}" height="{h}" rx="12" fill="#ffffff"/>'
            + "".join(parts) + "</svg>\n")
