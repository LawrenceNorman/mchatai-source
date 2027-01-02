"""A book's pictures, drawn as SVG from a spec in a unit's `figures`, so a drawing holds the unit's own numbers.
A spec has `kind`, `caption` (what the picture shows, in a full sentence: the audiobook reads it), and the kind's fields:

  bars      {"bars": [{"label", "parts": [["name", 120], ...], "colour"?, "value"?, "above"?}], "max", "ticks": [..],
             "unit", "lines"?: [{"at", "label"}]}
  lines     {"series": [{"name", "points": [[x, y], ...], "colour", "at": [x, y], "dash"?, "anchor"?}], "x": [lo, hi],
             "y": [lo, hi], "xticks", "yticks", "xname", "unit"}
  steps     {"steps": [{"name", "note"?, "colour"?}], "per"?: boxes in a row (4)}
  timeline  {"from", "to", "ticks": [..], "events": [{"at", "name", "to"?: end of a span, "row"?: 0..3, "colour"?}],
             "unit"?: words over the line, "plain"?: true when the numbers are not years (a tick below 0 is
             otherwise shown as a year BCE)}
  table     {"head": ["", "A", "B"], "rows": [["x", "1", "2"], ...], "widths"?: [..]}  a small grid, when a picture is a grid
  shapes    {"height", "items": [...]}   free drawing on a 640-wide card; each item is one of
              {"t": "rect", "x", "y", "w", "h", "fill"?, "opacity"?, "stroke"?, "r"?}
              {"t": "line", "x1", "y1", "x2", "y2", "colour"?, "width"?, "dash"?, "arrow"?: true}
              {"t": "circle", "x", "y", "r", "fill"?, "stroke"?, "opacity"?}
              {"t": "poly", "points": [[x, y], ...], "fill"?, "stroke"?, "opacity"?, "closed"?: true}
              {"t": "text", "x", "y", "s", "size"?, "anchor"?, "colour"?, "weight"?, "edge"?: true}
              {"t": "wrapped", "x", "y", "s", "width", "size"?, "anchor"?, "colour"?}
            A colour is a number 0-5 (blue, green, amber, violet, red, teal), "ink", "muted", "grid", "white" or a hex.

Every drawing sits on a white card, so it reads in light and dark mode. Keep words inside the card: about 80 letters
fit across at size 13.
"""
import html

W = 640
INK, MUTED, GRID = "#1f2937", "#6b7280", "#e5e7eb"
COLOURS = ["#2563eb", "#059669", "#d97706", "#7c3aed", "#dc2626", "#0891b2"]
NAMED = {"ink": INK, "muted": MUTED, "grid": GRID, "white": "#ffffff", "none": "none"}
FONT = 'font-family="-apple-system, Helvetica, Arial, sans-serif"'


def colour(c, default=INK):
    if c is None:
        return default
    if isinstance(c, int):
        return COLOURS[c % len(COLOURS)]
    return NAMED.get(c, c)


def text(x, y, s, size=15, anchor="middle", colour=INK, weight="normal"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{colour}" '
            f'font-weight="{weight}">{html.escape(str(s))}</text>')


def label(*args, **kw):
    """Text with a white edge, so it can be read where it crosses a line."""
    return text(*args, **kw).replace("<text ", '<text paint-order="stroke" stroke="#ffffff" stroke-width="5" stroke-linejoin="round" ', 1)


def wrapped(x, y, s, width, size=13, anchor="middle", colour=INK, gap=None):
    """Words broken into lines of about `width` pixels."""
    rows, row, gap = [], "", gap or size + 4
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


def arrow_head(x1, y1, x2, y2, colour, width):
    import math
    a, size = math.atan2(y2 - y1, x2 - x1), 5 + 2 * width
    return "".join(line(x2, y2, x2 - size * math.cos(a + s), y2 - size * math.sin(a + s), colour, width) for s in (0.45, -0.45))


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
            out.append(rect(x, y(low + v), w, y(low) - y(low + v), COLOURS[b.get("colour", j) % 6], 0.85, 2))
            if name and y(low) - y(low + v) > 16:
                out.append(text(x + w / 2, (y(low) + y(low + v)) / 2 + 5, name, 12, colour="#ffffff", weight="bold"))
            low += v
        inside = y(0) - y(low) > 26 and not b.get("above") and len(b["parts"]) == 1 and not b["parts"][0][0]
        out += [text(x + w / 2, y(low) + 18 if inside else y(low) - 7, b.get("value", f"{low:,}"), 14,
                     colour="#ffffff" if inside else INK, weight="bold"),
                wrapped(x + w / 2, base + 22, b["label"], slot * 0.98, 13)]
    for l in s.get("lines", []):
        out += [line(left, y(l["at"]), W - right, y(l["at"]), "#dc2626", 2, "7 5"),
                label(l.get("x", left + 4), y(l["at"]) - 6, l["label"], 13, "start", "#dc2626")]
    out.append(text(left - 40, 22, s["unit"], 13, "start", MUTED))
    return H, out


def lines(s):
    H, left, right, top, base = 340, 64, 24, 44, 288
    (x0, x1), (y0, y1) = s["x"], s["y"]
    x = lambda v: left + (W - left - right) * (v - x0) / (x1 - x0)
    y = lambda v: base - (base - top) * (v - y0) / (y1 - y0)
    out = [text(16, 24, s["unit"], 13, "start", MUTED)]
    for t in s["yticks"]:
        out += [line(left, y(t), W - right, y(t), GRID, 1), text(left - 8, y(t) + 5, f"{t:,}", 13, "end", MUTED)]
    out += [text(x(t), base + 20, t, 13, colour=MUTED) for t in s["xticks"]] + [text((left + W - right) / 2, base + 42, s["xname"], 13, colour=MUTED)]
    for q in s["series"]:
        pts, c = q["points"], COLOURS[q["colour"] % 6]
        out += [line(x(a), y(b), x(d), y(e), c, 3, q.get("dash")) for (a, b), (d, e) in zip(pts, pts[1:])]
        if len(pts) <= 16:
            out += [f'<circle cx="{x(a):.1f}" cy="{y(b):.1f}" r="4" fill="{c}"/>' for a, b in pts]
        lx, ly = q["at"]
        out.append(label(x(lx), y(ly), q["name"], 14, q.get("anchor", "start"), c, "bold"))
    return H, out


def steps(s):
    n, per = len(s["steps"]), s.get("per", 4)
    slot, out = (W - 20) / per, []
    for i, b in enumerate(s["steps"]):
        x0, y0 = 10 + slot * (i % per), 18 + 128 * (i // per)
        out += [rect(x0, y0, slot - 26, 62, COLOURS[b.get("colour", 0) % 6], .9, 8), wrapped(x0 + (slot - 26) / 2, y0 + (28 if len(b["name"]) > slot / 10 else 36), b["name"], slot - 34, 13.5, colour="#ffffff", gap=17),
                wrapped(x0 + (slot - 26) / 2, y0 + 80, b.get("note", ""), slot - 22, 12.5, colour=INK, gap=15)]
        if i < n - 1 and i % per < per - 1:
            out += [line(x0 + slot - 22, y0 + 31, x0 + slot - 6, y0 + 31, INK, 2.5), line(x0 + slot - 12, y0 + 25, x0 + slot - 6, y0 + 31, INK, 2.5), line(x0 + slot - 12, y0 + 37, x0 + slot - 6, y0 + 31, INK, 2.5)]
    return 18 + 128 * ((n - 1) // per + 1), out


def timeline(s):
    left, right, base = 30, 30, 62
    x = lambda v: left + (W - left - right) * (v - s["from"]) / (s["to"] - s["from"])
    out = [line(left, base, W - right, base, INK, 2.5)]
    for t in s["ticks"]:
        shown = f"{-t} BCE" if isinstance(t, (int, float)) and t < 0 and not s.get("plain") else t
        out += [line(x(t), base - 6, x(t), base + 6, INK, 2), text(x(t), base - 14, shown, 12.5, colour=MUTED)]
    rows = 0
    for i, e in enumerate(s["events"]):
        row = e.get("row", i % 3)
        rows = max(rows, row)
        y, c = base + 34 + row * 46, colour(e.get("colour", i))
        if "to" in e:
            out += [rect(x(e["at"]), y - 13, max(4, x(e["to"]) - x(e["at"])), 18, c, .85, 4)]
            out.append(label((x(e["at"]) + x(e["to"])) / 2, y + 22, e["name"], 12.5, colour=INK))
        else:
            out += [line(x(e["at"]), base, x(e["at"]), y - 12, c, 1.5, "3 3"), f'<circle cx="{x(e["at"]):.1f}" cy="{base:.1f}" r="5" fill="{c}"/>']
            anchor = "start" if x(e["at"]) < 110 else "end" if x(e["at"]) > W - 110 else "middle"
            out.append(label(x(e["at"]), y + 2, e["name"], 12.5, anchor, INK))
    if s.get("unit"):
        out.append(text(W / 2, 22, s["unit"], 13, colour=MUTED))
    return base + 34 + (rows + 1) * 46, out


def table(s):
    n, top, row_h = len(s["head"]), 16, 34
    widths = s.get("widths") or [1] * n
    total = sum(widths)
    edges = [12]
    for w in widths:
        edges.append(edges[-1] + (W - 24) * w / total)
    out = [rect(12, top, W - 24, row_h, COLOURS[0], .9, 6)]
    for j, h in enumerate(s["head"]):
        out.append(text((edges[j] + edges[j + 1]) / 2, top + 22, h, 13.5, colour="#ffffff", weight="bold"))
    for i, r in enumerate(s["rows"]):
        y = top + row_h * (i + 1)
        if i % 2:
            out.append(rect(12, y, W - 24, row_h, GRID, .6, 0))
        for j, cell in enumerate(r):
            out.append(text((edges[j] + edges[j + 1]) / 2, y + 22, cell, 13, weight="bold" if j == 0 else "normal"))
    return top + row_h * (len(s["rows"]) + 1) + 14, out


def shapes(s):
    out = []
    for it in s["items"]:
        t = it["t"]
        if t == "rect":
            out.append(rect(it["x"], it["y"], it["w"], it["h"], colour(it.get("fill"), GRID), it.get("opacity", 1.0), it.get("r", 4), colour(it.get("stroke"), "none")))
        elif t == "line":
            c, w = colour(it.get("colour")), it.get("width", 2.0)
            out.append(line(it["x1"], it["y1"], it["x2"], it["y2"], c, w, it.get("dash")))
            if it.get("arrow"):
                out.append(arrow_head(it["x1"], it["y1"], it["x2"], it["y2"], c, w))
        elif t == "circle":
            out.append(f'<circle cx="{it["x"]:.1f}" cy="{it["y"]:.1f}" r="{it["r"]:.1f}" fill="{colour(it.get("fill"), GRID)}" '
                       f'fill-opacity="{it.get("opacity", 1.0)}" stroke="{colour(it.get("stroke"), "none")}" stroke-width="2"/>')
        elif t == "poly":
            pts = " ".join(f"{a:.1f},{b:.1f}" for a, b in it["points"])
            tag = "polygon" if it.get("closed", True) else "polyline"
            out.append(f'<{tag} points="{pts}" fill="{colour(it.get("fill"), "none")}" fill-opacity="{it.get("opacity", 1.0)}" '
                       f'stroke="{colour(it.get("stroke"), "none")}" stroke-width="{it.get("width", 2)}" stroke-linejoin="round"/>')
        elif t == "text":
            f = label if it.get("edge") else text
            out.append(f(it["x"], it["y"], it["s"], it.get("size", 14), it.get("anchor", "middle"), colour(it.get("colour")), it.get("weight", "normal")))
        elif t == "wrapped":
            out.append(wrapped(it["x"], it["y"], it["s"], it["width"], it.get("size", 13), it.get("anchor", "middle"), colour(it.get("colour"))))
        else:
            raise ValueError(f"shape {t}")
    return s["height"], out


KINDS = {"bars": bars, "lines": lines, "steps": steps, "timeline": timeline, "table": table, "shapes": shapes}


def draw(spec):
    h, parts = KINDS[spec["kind"]](spec)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{int(h)}" role="img" '
            f'aria-label="{html.escape(spec["caption"], quote=True)}"><rect width="{W}" height="{h}" rx="12" fill="#ffffff"/>'
            + "".join(parts) + "</svg>\n")
