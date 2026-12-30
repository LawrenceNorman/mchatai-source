"""The pictures of Learning Biology, drawn as SVG from a spec in course.json (a unit's `figures`), so a drawing holds
the unit's own numbers. A spec has `kind`, `caption`, and the kind's own fields:

  bars      labelled bars, each a list of parts (and a `colour`); `unit`, `max`, `ticks`, `key`
  scale     a line where each step is ten times the last, with named marks
  cubes     one cube beside the same space cut into eight
  codons    a stretch of DNA, its message and its chain (computed by calc.py)
  flow      boxes in a row with arrows; `rows` for more than one path
  loop      boxes round a ring with arrows, and words in the middle
  curve     a population doubling, with one time marked
  lever     the forearm: the elbow, the muscle's pull and the loads
  sarcomere thick and thin filaments, at rest and shortened
  punnett   the four boxes of a cross (computed by calc.py)

Every drawing sits on a white card, so it reads in light and dark mode.
"""
import html
import math

import calc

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
    for i, name in enumerate(s.get("key", [])):
        out += [rect(330 + i * 155, 11, 13, 13, COLOURS[i]), text(348 + i * 155, 22, name, 13, "start")]
    return H, out


def arrow(x1, y1, x2, y2, colour=MUTED, width=2.5):
    a = math.atan2(y2 - y1, x2 - x1)
    tip = " ".join(f"{x2 - 10 * math.cos(a + d):.1f},{y2 - 10 * math.sin(a + d):.1f}" for d in (0.45, -0.45))
    return line(x1, y1, x2 - 6 * math.cos(a), y2 - 6 * math.sin(a), colour, width) + f'<polygon points="{x2:.1f},{y2:.1f} {tip}" fill="{colour}"/>'


def scale(s):
    left, wide, y0 = 40, 560, 110
    x = lambda v: left + wide * (math.log10(v) - s["from"]) / (s["to"] - s["from"])
    out = [line(left, y0, left + wide, y0, INK, 2.5)]
    for p in range(s["from"], s["to"] + 1):
        v = 10.0 ** p
        out += [line(x(v), y0 - 5, x(v), y0 + 5, INK, 2), text(x(v), y0 + 23, f"{v:,.10g} {s['unit']}", 12, colour=MUTED)]
    for i, m in enumerate(s["marks"]):
        up, colour = m.get("up", i % 2 == 0), COLOURS[4] if m.get("hot") else COLOURS[0]
        ty = y0 - 48 if up else y0 + 62
        out += [line(x(m["at"]), y0, x(m["at"]), ty + (8 if up else -16), colour, 1.5, "3 3"), f'<circle cx="{x(m["at"]):.1f}" cy="{y0}" r="6" fill="{colour}"/>',
                text(x(m["at"]) - (20 if i == 0 else 0), ty, m["name"], 14, "start" if i == 0 else "middle", colour, "bold")]
    return 195, out


def cube(x, y, a, colour):
    d = a * 0.35
    top = f"{x:.1f},{y:.1f} {x + d:.1f},{y - d:.1f} {x + a + d:.1f},{y - d:.1f} {x + a:.1f},{y:.1f}"
    side = f"{x + a:.1f},{y:.1f} {x + a + d:.1f},{y - d:.1f} {x + a + d:.1f},{y + a - d:.1f} {x + a:.1f},{y + a:.1f}"
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{a:.1f}" height="{a:.1f}" fill="{colour}" fill-opacity=".85" stroke="#ffffff"/>'
            f'<polygon points="{top}" fill="{colour}" fill-opacity=".55" stroke="#ffffff"/><polygon points="{side}" fill="{colour}" fill-opacity=".7" stroke="#ffffff"/>')


def cubes(s):
    out = [cube(90, 90, 130, COLOURS[0])]
    for back in (1, 0):
        for row in (1, 0):
            for col in (0, 1):
                out.append(cube(370 + col * 88 + back * 38, 82 + row * 88 - back * 38, 65, COLOURS[1]))
    return 290, out + [text(175, 268, s["left"], 15, weight="bold"), text(480, 268, s["right"], 15, weight="bold")]


def codons(s):
    dna = s["dna"].split()
    rna, chain = calc.copy(s["dna"]).split(), calc.protein(calc.copy(s["dna"])).split("-")
    out, slot = [], 500 / len(dna)
    for y, name in ((48, "DNA"), (118, "message"), (188, "protein")):
        out.append(text(14, y + 6, name, 14, "start", MUTED))
    for i, d in enumerate(dna):
        x = 110 + slot * i
        for y, letters, colour in ((48, d, COLOURS[0]), (118, rna[i], COLOURS[2])):
            for j, letter in enumerate(letters):
                out += [rect(x + j * 28, y - 16, 26, 32, colour, .88), text(x + j * 28 + 13, y + 6, letter, 16, colour="#ffffff", weight="bold")]
        out.append(arrow(x + 41, 70, x + 41, 98))
        if i < len(chain):
            stop = chain[i] == "stop"
            out += [arrow(x + 41, 140, x + 41, 166), rect(x + 6, 172, 70, 32, COLOURS[4] if stop else COLOURS[1], .9, 16),
                    text(x + 41, 193, chain[i], 15, colour="#ffffff", weight="bold")]
            if i and not stop:
                out.append(line(x + 6, 188, x - slot + 76, 188, COLOURS[1], 3))
    return 222, out


def flow(s):
    out, y = [], 16
    for row in s.get("rows") or [{"boxes": s["boxes"]}]:
        if row.get("title"):
            out.append(text(14, y + 14, row["title"], 14, "start", MUTED, "bold"))
            y += 24
        n = len(row["boxes"])
        slot = (W - 20) / n
        tall = 100 if any(b.get("note") for b in row["boxes"]) else 50
        for i, b in enumerate(row["boxes"]):
            x = 10 + slot * i
            out += [rect(x + 4, y, slot - 32, tall, COLOURS[4] if b.get("hot") else COLOURS[0], .9, 8),
                    wrapped(x + (slot - 24) / 2, y + (24 if b.get("note") else 30), b["name"], slot - 40, 14, colour="#ffffff")]
            if b.get("note"):
                out.append(wrapped(x + (slot - 24) / 2, y + 44, b["note"], slot - 40, 11, colour="#ffffff", gap=13))
            if i < n - 1:
                out.append(arrow(x + slot - 26, y + tall / 2, x + slot + 3, y + tall / 2))
        y += tall + 22
    return y, out


def loop(s):
    n, cx, cy, rx, ry, bw, bh = len(s["nodes"]), W / 2, 190, 215, 135, 172, 58
    at = [(cx + rx * math.cos(2 * math.pi * i / n - math.pi / 2), cy + ry * math.sin(2 * math.pi * i / n - math.pi / 2)) for i in range(n)]
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n - math.pi / 2
        b = a + 2 * math.pi / n
        inside = lambda t: any(abs(cx + rx * math.cos(t) - x) < bw / 2 + 4 and abs(cy + ry * math.sin(t) - y) < bh / 2 + 4 for x, y in at)
        free = [a + (b - a) * k / 200 for k in range(201) if not inside(a + (b - a) * k / 200)]
        pts = [(cx + rx * math.cos(t), cy + ry * math.sin(t)) for t in free]
        if len(pts) > 12:
            out.append('<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts[:-6]) + f'" fill="none" stroke="{MUTED}" stroke-width="2.5"/>')
            out.append(arrow(*pts[-9], *pts[-1]))
        else:
            out.append(arrow(at[i][0], at[i][1] + bh / 2, at[(i + 1) % n][0], at[(i + 1) % n][1] - bh / 2) if at[(i + 1) % n][1] > at[i][1]
                       else arrow(at[i][0], at[i][1] - bh / 2, at[(i + 1) % n][0], at[(i + 1) % n][1] + bh / 2))
    for i, ((x, y), name) in enumerate(zip(at, s["nodes"])):
        rows = wrapped(0, 0, name, bw - 16, 13).count("<text")
        out += [rect(x - bw / 2, y - bh / 2, bw, bh, COLOURS[s.get("colours", [0] * n)[i]], .92, 8),
                wrapped(x, y + 5 - 8 * (rows - 1), name, bw - 16, 13, colour="#ffffff", gap=16)]
    return 380, out + [wrapped(cx, cy + 4, s["centre"], 200, 15, colour=MUTED)]


def curve(s):
    left, right, top, base = 80, 20, 30, 290
    peak = s["ticks"][-1] * 1.05
    x = lambda h: left + (W - left - right) * h / s["hours"]
    y = lambda v: base - (base - top) * v / peak
    out = []
    for t in s["ticks"]:
        out += [line(left, y(t), W - right, y(t), GRID, 1), text(left - 8, y(t) + 5, f"{t:,}", 12, "end", MUTED)]
    out += [text(x(h), base + 20, h, 13, colour=MUTED) for h in range(s["hours"] + 1)]
    count = lambda h: s["start"] * 2 ** (h / s["doubling"])
    pts = [(x(i / 40), y(count(i / 40))) for i in range(s["hours"] * 40 + 1)]
    out.append('<polyline points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b in pts if b >= top - 12) + f'" fill="none" stroke="{COLOURS[4]}" stroke-width="4"/>')
    m = s["mark"]
    out += [line(x(m["at"]), y(count(m["at"])), x(m["at"]), 170, COLOURS[0], 2, "4 4"), f'<circle cx="{x(m["at"]):.1f}" cy="{y(count(m["at"])):.1f}" r="6" fill="{COLOURS[0]}"/>',
            text(x(m["at"]), 160, m["name"], 14, colour=COLOURS[0], weight="bold"), text((left + W) / 2, base + 42, "hours in the warm", 13, colour=MUTED),
            text(14, 16, "bacteria", 13, "start", MUTED)]
    return 345, out


def lever(s):
    left, y, cm = 70, 150, 15.0
    x = lambda d: left + d * cm
    out = [rect(left, y - 9, 34 * cm, 18, "#fcd9b6", 1, 9), line(left, y - 105, left, y, "#fcd9b6", 18), f'<circle cx="{left}" cy="{y}" r="11" fill="{INK}"/>',
           text(left, y + 32, "elbow", 13), arrow(x(s["muscle"]), y - 10, x(s["muscle"]), y - 95, COLOURS[4], 5), text(x(s["muscle"]) + 10, y - 82, "the biceps pulls up", 14, "start", COLOURS[4], "bold")]
    for i, l in enumerate(s["loads"]):
        c = COLOURS[0] if i == 0 else COLOURS[1]
        out += [rect(x(l["at"]) - 20, y - 50, 40, 40, c, .9), arrow(x(l["at"]), y + 10, x(l["at"]), y + 48, c, 4), text(x(l["at"]), y + 68, f"{l['at']} cm", 13, colour=c, weight="bold"),
                wrapped(x(l["at"]) - (20 if i == 0 else 0), y + 88, l["name"], 190, 13, colour=c)]
    return 262, out + [text(x(s["muscle"]), y + 32, f"{s['muscle']} cm", 13, colour=COLOURS[4], weight="bold")]


def sarcomere(s):
    out = []
    for top, half, name in ((34, 230, "at rest"), (160, 178, "shortened")):
        c = 350
        for side in (-1, 1):
            out.append(line(c + side * half, top, c + side * half, top + 80, INK, 5))
            out += [line(c + side * half, top + dy, c + side * (half - 165), top + dy, COLOURS[2], 5) for dy in (12, 40, 68)]
        for dy in (26, 54):
            out.append(line(c - 120, top + dy, c + 120, top + dy, COLOURS[0], 9))
            for k in range(6):
                out += [line(c + side * (30 + 17 * k), top + dy, c + side * (30 + 17 * k) + side * 5, top + dy + up, COLOURS[0], 3) for side in (-1, 1) for up in (-9, 9)]
        out.append(text(14, top + 45, name, 14, "start", MUTED))
    return 290, out + [rect(150, 262, 14, 14, COLOURS[0]), text(170, 274, "thick filament (myosin)", 13, "start"), rect(360, 262, 14, 14, COLOURS[2]), text(380, 274, "thin filament (actin)", 13, "start")]


def punnett(s):
    out, a, x0, y0 = [text(330, 22, f"one parent: {s['top']}", 14, colour=MUTED), text(120, 160, f"other parent: {s['side']}", 14, colour=MUTED)], 90, 240, 60
    for i, letter in enumerate(s["top"]):
        out.append(text(x0 + a * i + a / 2, y0 - 10, letter, 20, weight="bold"))
    for j, letter in enumerate(s["side"]):
        out.append(text(x0 - 18, y0 + a * j + a / 2 + 7, letter, 20, weight="bold"))
    for k, box in enumerate(calc.boxes(s["side"], s["top"])):
        x, y = x0 + a * (k % 2), y0 + a * (k // 2)
        kind = "O" if box == "OO" else "AB" if box == "AB" else box.replace("O", "")[0]
        out += [rect(x + 2, y + 2, a - 4, a - 4, COLOURS[4] if kind == "O" else COLOURS[0], .88, 6), text(x + a / 2, y + 44, box, 24, colour="#ffffff", weight="bold"),
                text(x + a / 2, y + 68, f"type {kind}", 13, colour="#ffffff")]
    return 256, out


KINDS = {"bars": bars, "scale": scale, "cubes": cubes, "codons": codons, "flow": flow, "loop": loop, "curve": curve, "lever": lever,
         "sarcomere": sarcomere, "punnett": punnett}


def draw(spec):
    h, parts = KINDS[spec["kind"]](spec)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" '
            f'aria-label="{html.escape(spec["caption"], quote=True)}"><rect width="{W}" height="{h}" rx="12" fill="#ffffff"/>'
            + "".join(parts) + "</svg>\n")
