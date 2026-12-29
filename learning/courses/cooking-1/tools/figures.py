"""The pictures of Learning Cooking, drawn as SVG from a spec in course.json (a unit's `figures`), so a drawing holds the
unit's own numbers. A spec has `kind`, `caption`, and the kind's own fields:

  bars   labelled bars, each a list of parts (and a `colour`); `lines` across them, `unit`, `max`
  strip  a ruler (degrees, minutes, or hours with `clock`) with named spans and marks
  onion  the three moves of dicing an onion
  pans   a crowded sheet pan beside one with room
  grid   a table drawn as a plan; a cell that begins with * is coloured

Every drawing sits on a white card, so it reads in light and dark mode. `bars`, `grid` and the helpers are body-1's.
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


def sp_named(s, v):
    """Is this mark over a span with its name written in it? Then the mark stops short of the name."""
    return any(sp["at"][0] <= v < sp["at"][1] and sp["name"] for sp in s["spans"])


def strip(s):
    """A straight ruler with named spans and marks: degrees, minutes or (with `clock`) hours of a day."""
    left, wide = 40, 560
    rows = max([m.get("row", 0) for m in s.get("marks", [])] + [0]) + 1
    y0 = 34 + 24 * rows
    x = lambda v: left + wide * (v - s["from"]) / (s["to"] - s["from"])
    say = (lambda h: f"{(int(h) - 1) % 12 + 1} {'am' if h % 24 < 12 else 'pm'}") if s.get("clock") else (lambda v: f"{v:g}")
    out = []
    for sp in s["spans"]:
        a, z = x(sp["at"][0]), x(sp["at"][1])
        out.append(rect(a + 1, y0, max(z - a - 2, 5), 46, COLOURS[sp["colour"]], .85))
        if sp["name"]:
            two = len(sp["name"]) * 13 * 0.52 > z - a - 8
            out.append(wrapped((a + z) / 2, y0 + (20 if two else 28), sp["name"], z - a - 8, 13, colour="#ffffff"))
    out.append(line(left, y0 + 54, left + wide, y0 + 54, INK, 1.5))
    for t in s["ticks"]:
        out += [line(x(t), y0 + 54, x(t), y0 + 60, INK, 1.5), text(x(t), y0 + 76, say(t), 13, colour=MUTED)]
    for m in s.get("marks", []):
        ty = 26 + 24 * m.get("row", 0)
        side = m.get("anchor", "middle")
        dx = {"start": 5, "end": -5, "middle": 0}[side]
        out += [line(x(m["at"]), ty + 5, x(m["at"]), y0 + (10 if sp_named(s, m["at"]) else 46), "#dc2626", 2, "4 4"), text(x(m["at"]) + dx, ty, m["name"], 13, side, "#dc2626", "bold")]
    if not s.get("clock"):
        out.append(text(left + wide, y0 + 94, s["unit"], 13, "end", MUTED))
    return y0 + (90 if s.get("clock") else 104), out


def onion(s):
    """Half an onion, flat side down, root on the left: the three moves."""
    out, slot = [], W / 3
    names = ["1. Halve it, root to stem", "2. Long cuts, not to the root", "3. Cut across"]
    for i, name in enumerate(names):
        ox, oy, rx, ry = slot * i + slot / 2, 120, 72, 58
        shape = f"M {ox - rx} {oy} C {ox - rx} {oy - ry * 1.25}, {ox + rx} {oy - ry * 1.25}, {ox + rx} {oy} C {ox + rx} {oy + ry * 1.25}, {ox - rx} {oy + ry * 1.25}, {ox - rx} {oy} Z"
        out.append(f'<path d="{shape}" fill="#f3e8ff" stroke="{COLOURS[3]}" stroke-width="2"/>')
        out += [line(ox - rx, oy, ox - rx - 10, oy - 7, COLOURS[2], 2), line(ox - rx, oy, ox - rx - 12, oy, COLOURS[2], 2), line(ox - rx, oy, ox - rx - 10, oy + 7, COLOURS[2], 2)]
        if i == 0:
            out.append(line(ox - rx - 16, oy, ox + rx + 12, oy, "#dc2626", 2.5, "7 5"))
            out.append(text(ox - rx - 4, oy + 40, "root", 12, colour=MUTED))
        else:
            for k in range(-3, 4):
                reach = (1 - (k / 4.2) ** 2) ** .5
                out.append(line(ox - rx * .55 * reach, oy + k * 12, ox + rx * .97 * reach, oy + k * 12, "#dc2626" if i == 1 else MUTED, 2 if i == 1 else 1))
        if i == 2:
            for k in range(6):
                px = ox + rx * (.85 - .24 * k)
                h = 52 * max(0.05, 1 - ((px - ox) / rx) ** 2) ** .5
                out.append(line(px, oy - h, px, oy + h, "#dc2626", 2))
        out.append(wrapped(ox, 212, name, slot - 16, 14))
    return 240, out


def pans(s):
    """Two sheet pans: one crowded, one with room."""
    out = []
    for i, (name, step, colour, note) in enumerate((("Crowded: they steam", 25, "#9ca3af", "pale and wet"), ("With room: they brown", 50, COLOURS[2], "brown and crisp"))):
        x0 = 30 + i * 305
        out += [rect(x0, 34, 275, 175, "#e5e7eb", 1, 10, MUTED)]
        yy = 34 + (25 if i == 0 else 37)
        while yy < 200:
            xx = x0 + (25 if i == 0 else 37)
            while xx < x0 + 262:
                out.append(rect(xx - 11, yy - 11, 22, 22, colour, .95, 5))
                xx += step
            yy += step
        out += [text(x0 + 137, 24, name, 15, weight="bold"), text(x0 + 137, 230, note, 13, colour=MUTED)]
    return 245, out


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


KINDS = {"bars": bars, "strip": strip, "onion": onion, "pans": pans, "grid": grid}


def draw(spec):
    h, parts = KINDS[spec["kind"]](spec)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" '
            f'aria-label="{html.escape(spec["caption"], quote=True)}"><rect width="{W}" height="{h}" rx="12" fill="#ffffff"/>'
            + "".join(parts) + "</svg>\n")
