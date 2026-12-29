"""The pictures of Learning Economics, drawn as SVG from a spec in course.json (a unit's `figures`), so a drawing holds
the unit's own numbers. A spec has `kind`, `caption`, and the kind's own fields:

  bars     labelled bars, each a list of parts (and a `colour`); `lines` across them, `unit`, `max`
  lines    a number over time, one line a series
  market   buyers' and sellers' lines, with the point where they meet, a gap or a tax marked
  sheets   balance sheets side by side
  steps    a chain of boxes with a note under each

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


def lines(s):
    """Lines over years or steps: `series` of {name, points [[x, y]…], colour, dash, anchor}, with x and y ranges."""
    H, left, right, top, base = 340, 64, 24, 44, 288
    (x0, x1), (y0, y1) = s["x"], s["y"]
    x = lambda v: left + (W - left - right) * (v - x0) / (x1 - x0)
    y = lambda v: base - (base - top) * (v - y0) / (y1 - y0)
    out = [text(16, 24, s["unit"], 13, "start", MUTED)]
    for t in s["yticks"]:
        out += [line(left, y(t), W - right, y(t), GRID, 1), text(left - 8, y(t) + 5, f"{t:,}", 13, "end", MUTED)]
    out += [text(x(t), base + 20, t, 13, colour=MUTED) for t in s["xticks"]] + [text((left + W - right) / 2, base + 42, s["xname"], 13, colour=MUTED)]
    for q in s["series"]:
        pts, c = q["points"], COLOURS[q["colour"]]
        out += [line(x(a), y(b), x(d), y(e), c, 3, q.get("dash")) for (a, b), (d, e) in zip(pts, pts[1:])]
        out += [f'<circle cx="{x(a):.1f}" cy="{y(b):.1f}" r="4" fill="{c}"/>' for a, b in pts]
        lx, ly = q["at"]
        out.append(text(x(lx), y(ly), q["name"], 14, q.get("anchor", "start"), c, "bold"))
    return H, out


def market(s):
    """Buyers' and sellers' lines: price up, loaves across. `lines` {name, from [q, p], to [q, p], colour, dash}; `marks` a
    point with its price and quantity dropped to the axes; `span` a labelled stretch at one price or one quantity."""
    H, left, right, top, base = 400, 64, 90, 34, 340
    (q0, q1), (p0, p1) = s["q"], s["p"]
    x = lambda v: left + (W - left - right) * (v - q0) / (q1 - q0)
    y = lambda v: base - (base - top) * (v - p0) / (p1 - p0)
    out = [line(left, top - 8, left, base, INK, 2), line(left, base, W - right + 10, base, INK, 2),
           text(16, 20, s.get("pname", "price of a loaf"), 13, "start", MUTED), text((left + W - right) / 2, base + 44, s.get("qname", "loaves a day"), 13, colour=MUTED)]
    out += [text(left - 8, y(v) + 5, f"${v:g}" if v == int(v) else f"${v:.2f}", 13, "end", MUTED) for v in s["pticks"]]
    out += [text(x(v), base + 20, v, 13, colour=MUTED) for v in s["qticks"]]
    for l in s["lines"]:
        (a, b), (c, d) = l["from"], l["to"]
        out += [line(x(a), y(b), x(c), y(d), COLOURS[l["colour"]], 3, l.get("dash")), text(x(c) + 6, y(d) + 5, l["name"], 14, "start", COLOURS[l["colour"]], "bold")]
    for m in s.get("marks", []):
        a, b = m["at"]
        out += [line(left, y(b), x(a), y(b), MUTED, 1.2, "4 4"), line(x(a), y(b), x(a), base, MUTED, 1.2, "4 4"),
                f'<circle cx="{x(a):.1f}" cy="{y(b):.1f}" r="6" fill="{INK}"/>', label(x(a) + m.get("dx", 0), y(b) + m.get("dy", -14), m["name"], 14, m.get("anchor", "middle"), weight="bold")]
    for g in s.get("spans", []):
        (a, b), (c, d) = g["from"], g["to"]
        out += [line(x(a), y(b), x(c), y(d), "#dc2626", 5), label(x((a + c) / 2) + g.get("dx", 0), y((b + d) / 2) + g.get("dy", 22), g["name"], 14, g.get("anchor", "middle"), "#dc2626", "bold")]
    return H, out


def sheets(s):
    """Balance sheets side by side: what a bank has, against what it owes and its own cushion."""
    out, slot, top, tall = [], (W - 20) / len(s["sheets"]), 58, 190
    for i, b in enumerate(s["sheets"]):
        x0, half = 10 + slot * i, (slot - 14) / 2
        out += [text(x0 + slot / 2 - 5, 24, b["title"], 14, weight="bold"), text(x0 + half / 2 + 2, 48, "has", 13, colour=MUTED), text(x0 + half * 1.5 + 2, 48, "owes", 13, colour=MUTED)]
        for j, side in enumerate((b["has"], b["owes"])):
            y, total = top, sum(v for _, v, _ in side)
            for name, v, colour in side:
                h = max(34, tall * v / s["max"])
                out += [rect(x0 + 2 + half * j, y, half - 4, h - 3, COLOURS[colour], .88, 4), text(x0 + half * (j + .5), y + h / 2 - 3, name, 12, colour="#ffffff"),
                        text(x0 + half * (j + .5), y + h / 2 + 12, v, 13, colour="#ffffff", weight="bold")]
                y += h
            out.append(text(x0 + half * (j + .5), top + tall + 46, f"{total:,}", 14, weight="bold"))
    out.append(text(W / 2, top + tall + 70, s["unit"], 13, colour=MUTED))
    return top + tall + 84, out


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


KINDS = {"bars": bars, "lines": lines, "market": market, "sheets": sheets, "steps": steps}


def draw(spec):
    h, parts = KINDS[spec["kind"]](spec)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" '
            f'aria-label="{html.escape(spec["caption"], quote=True)}"><rect width="{W}" height="{h}" rx="12" fill="#ffffff"/>'
            + "".join(parts) + "</svg>\n")
