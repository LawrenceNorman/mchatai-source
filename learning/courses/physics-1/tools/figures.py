"""The pictures of Learning Physics, drawn as SVG from the unit's own numbers (qty.Calc), so a drawing cannot
disagree with the text. A figure spec lives in course.json under the unit's `figures`; its `kind` is one of:

  plot      axes with units; `series` (y as an expression of the axis variable, or a parametric path),
            `marks` (labelled points), `spans` (a labelled length along an axis), `shade` under a series
  fbd       a free-body diagram: a box, and one arrow per force, its length in proportion to its size
  vectors   one vector and its two components, as a right triangle
  lever     a beam on a pivot, with loads at their distances
  circle    a body going round a circle (or an orbit): the velocity along it, the pull toward the centre
  tank      water in a tank, a depth marker, and a floating block
  pendulum  a pivot, a string at an angle, a bob

Labels may hold {{name}} placeholders; they are filled from the same Calc. A white card sits under every
drawing so it reads in light and dark mode. Output is small, plain SVG that StoryMaker's Read view and any
browser draw.
"""
import ast
import html
import math

import qty

W, H = 640, 380
INK, GRID, MUTED = "#1f2937", "#e5e7eb", "#6b7280"
COLOURS = ["#2563eb", "#dc2626", "#059669", "#d97706", "#7c3aed", "#0891b2"]
FONT = "font-family=\"-apple-system, Helvetica, Arial, sans-serif\""


def esc(text):
    return html.escape(text, quote=True)


def text(x, y, s, size=15, anchor="middle", colour=INK, weight="normal"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" {FONT} font-size="{size}" text-anchor="{anchor}" '
            f'fill="{colour}" font-weight="{weight}">{esc(s)}</text>')


def line(x1, y1, x2, y2, colour=INK, width=2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{colour}" stroke-width="{width}"{d}/>'


def arrow(x1, y1, x2, y2, colour=INK, width=3):
    ang = math.atan2(y2 - y1, x2 - x1)
    head = 12
    a1 = (x2 - head * math.cos(ang - 0.4), y2 - head * math.sin(ang - 0.4))
    a2 = (x2 - head * math.cos(ang + 0.4), y2 - head * math.sin(ang + 0.4))
    return (line(x1, y1, x2 - 6 * math.cos(ang), y2 - 6 * math.sin(ang), colour, width)
            + f'<polygon points="{x2:.1f},{y2:.1f} {a1[0]:.1f},{a1[1]:.1f} {a2[0]:.1f},{a2[1]:.1f}" fill="{colour}"/>')


def card(parts, title=None):
    body = "".join(parts)
    head = text(W / 2, 26, title, 16, weight="bold") if title else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">'
            f'<rect x="0" y="0" width="{W}" height="{H}" rx="14" fill="#ffffff"/>{head}{body}</svg>\n')


class Ctx:
    def __init__(self, calc, where):
        self.calc, self.where = calc, where

    def label(self, s):
        return qty.fill(s or "", self.calc, self.where)

    def num(self, v, unit=None):
        """A spec number: a literal, or a name from the unit's calc (in `unit`, else SI)."""
        if isinstance(v, (int, float)):
            return float(v)
        q = self.calc.env[v].q
        if unit is not None:
            return float(q.to(unit).magnitude) if unit else float(q.to("dimensionless").magnitude)
        return float(q.to_base_units().magnitude) if hasattr(q, "to_base_units") else float(q)

    def expr(self, expr, var, x, xunit, yunit):
        env = dict(self.calc.env)
        env[var] = qty.Value(var, qty.Q(x, xunit) if xunit else qty.Q(x), "", xunit, 3, var)
        q = qty.evaluate(ast.parse(expr, mode="eval"), env)
        q = q if hasattr(q, "to") else qty.Q(q)
        return float(q.to(yunit).magnitude) if yunit else float(q.to("dimensionless").magnitude)


def nice_ticks(lo, hi, count=5):
    span = hi - lo
    if span <= 0:
        return [lo]
    raw = span / count
    mag = 10 ** math.floor(math.log10(raw))
    step = min((s * mag for s in (1, 2, 2.5, 5, 10) if s * mag >= raw), default=10 * mag)
    first = math.ceil(lo / step - 1e-9) * step
    ticks, t = [], first
    while t <= hi + 1e-9:
        ticks.append(round(t, 10))
        t += step
    return ticks


def tick_text(t):
    if abs(t) >= 1e5 or (abs(t) < 1e-2 and t != 0):
        return f"{t:.0e}".replace("e+0", "e").replace("e-0", "e-")
    if float(t).is_integer():
        text = f"{int(t):,}" if abs(t) >= 1e4 else str(int(t))
    else:
        text = f"{t:.6g}"
    return text.replace("-", qty.MINUS)


def plot(spec, ctx):
    xa, ya = spec["x"], spec["y"]
    xu, yu = xa.get("unit", ""), ya.get("unit", "")
    x0, x1 = ctx.num(xa.get("min", 0), xu), ctx.num(xa["max"], xu)
    y0, y1 = ctx.num(ya.get("min", 0), yu), ctx.num(ya["max"], yu)
    L, R, T, B = 78, W - 30, 48 if spec.get("title") else 30, H - 58
    sx = lambda x: L + (x - x0) / (x1 - x0) * (R - L)
    sy = lambda y: B - (y - y0) / (y1 - y0) * (B - T)
    parts = []
    for t in nice_ticks(x0, x1):
        parts.append(line(sx(t), T, sx(t), B, GRID, 1))
        parts.append(text(sx(t), B + 20, tick_text(t), 13, colour=MUTED))
    for t in nice_ticks(y0, y1):
        parts.append(line(L, sy(t), R, sy(t), GRID, 1))
        parts.append(text(L - 8, sy(t) + 5, tick_text(t), 13, "end", MUTED))
    zero_y = sy(0) if y0 <= 0 <= y1 else B
    parts.append(line(L, zero_y, R, zero_y, INK, 1.5))
    parts.append(line(L, T, L, B, INK, 1.5))
    parts.append(text((L + R) / 2, H - 16, f"{xa['label']} ({qty.pretty_unit(xu)})" if xu else xa["label"], 14))
    ylab = f"{ya['label']} ({qty.pretty_unit(yu)})" if yu else ya["label"]
    parts.append(f'<g transform="translate(20,{(T + B) / 2:.1f}) rotate(-90)">{text(0, 0, ylab, 14)}</g>')
    for i, s in enumerate(spec.get("series", [])):
        colour = s.get("colour") or COLOURS[i % len(COLOURS)]
        n = 80
        pts = []
        if "param" in s:
            p0, p1 = ctx.num(s["from"], s.get("unit", "")), ctx.num(s["to"], s.get("unit", ""))
            for k in range(n + 1):
                p = p0 + (p1 - p0) * k / n
                pts.append((ctx.expr(s["xe"], s["param"], p, s.get("unit", ""), xu),
                            ctx.expr(s["ye"], s["param"], p, s.get("unit", ""), yu)))
        else:
            a = ctx.num(s.get("from", xa.get("min", 0)), xu)
            b = ctx.num(s.get("to", xa["max"]), xu)
            for k in range(n + 1):
                x = a + (b - a) * k / n
                pts.append((x, ctx.expr(s["expr"], xa["var"], x, xu, yu)))
        path = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in pts)
        if s.get("shade"):
            poly = f"{sx(pts[0][0]):.1f},{zero_y:.1f} {path} {sx(pts[-1][0]):.1f},{zero_y:.1f}"
            parts.append(f'<polygon points="{poly}" fill="{colour}" fill-opacity="0.15"/>')
        dash = ' stroke-dasharray="7 5"' if s.get("dashed") else ""
        parts.append(f'<polyline points="{path}" fill="none" stroke="{colour}" stroke-width="3"{dash}/>')
        if s.get("label"):
            k = min(int(len(pts) * s.get("labelAt", 0.6)), len(pts) - 2)
            (lx, ly), (nx, ny) = pts[k], pts[k + 1]
            rising = (sy(ny) - sy(ly)) < 0
            # off the line: above-left of a rising line, above-right of a falling or flat one
            dx, anchor = (-12, "end") if rising else (12, "start")
            parts.append(text(sx(lx) + dx + s.get("labelDx", 0), sy(ly) - 12 + s.get("labelDy", 0),
                              ctx.label(s["label"]), 14, anchor, colour, "bold"))
    for m in spec.get("marks", []):
        x, y = ctx.num(m["x"], xu), ctx.num(m["y"], yu)
        parts.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="5" fill="{INK}"/>')
        if m.get("guides"):
            parts.append(line(sx(x), sy(y), sx(x), zero_y, MUTED, 1.2, "4 4"))
            parts.append(line(sx(x), sy(y), L, sy(y), MUTED, 1.2, "4 4"))
        anchor = m.get("anchor", "start")
        dx = {"start": 9, "end": -9, "middle": 0}[anchor]
        parts.append(text(sx(x) + dx, sy(y) + m.get("dy", -10), ctx.label(m.get("label", "")), 14, anchor))
    for sp in spec.get("spans", []):
        a, b = ctx.num(sp["from"], xu), ctx.num(sp["to"], xu)
        y = ctx.num(sp["y"], yu)
        parts.append(arrow(sx((a + b) / 2), sy(y), sx(a), sy(y), MUTED, 2))
        parts.append(arrow(sx((a + b) / 2), sy(y), sx(b), sy(y), MUTED, 2))
        parts.append(text(sx((a + b) / 2), sy(y) - 10, ctx.label(sp["label"]), 14))
    return card(parts, ctx.label(spec.get("title")))


def fbd(spec, ctx):
    cx, cy = W / 2, H / 2 + 10
    bw, bh = 110, 70
    parts = []
    if spec.get("incline") is not None:
        a = math.radians(ctx.num(spec["incline"], "deg"))
        dx, dy = math.cos(a) * 300, math.sin(a) * 300
        parts.append(line(cx - dx, cy + bh / 2 + dy, cx + dx, cy + bh / 2 - dy, MUTED, 3))
        parts.append(f'<g transform="rotate({-math.degrees(a):.1f} {cx} {cy})">'
                     f'<rect x="{cx - bw / 2}" y="{cy - bh / 2}" width="{bw}" height="{bh}" rx="8" fill="#f3f4f6" stroke="{INK}" stroke-width="2"/></g>')
    else:
        if spec.get("ground"):
            parts.append(line(cx - 230, cy + bh / 2, cx + 230, cy + bh / 2, MUTED, 3))
        parts.append(f'<rect x="{cx - bw / 2}" y="{cy - bh / 2}" width="{bw}" height="{bh}" rx="8" fill="#f3f4f6" stroke="{INK}" stroke-width="2"/>')
    parts.append(text(cx, cy + 5, ctx.label(spec.get("body", "")), 15, weight="bold"))
    forces = spec["forces"]
    sizes = [abs(ctx.num(f["size"])) if "size" in f else 1.0 for f in forces]
    biggest = max(sizes) or 1.0
    for i, (f, s) in enumerate(zip(forces, sizes)):
        colour = f.get("colour") or COLOURS[i % len(COLOURS)]
        ang = math.radians(ctx.num(f["angle"], "deg") if isinstance(f["angle"], str) else f["angle"])
        length = 40 + 105 * (s / biggest) if "size" in f else 80
        ux, uy = math.cos(ang), -math.sin(ang)
        # start at the box edge in that direction
        edge = min(bw / 2 / max(abs(ux), 1e-6), bh / 2 / max(abs(uy), 1e-6))
        x1, y1 = cx + ux * edge, cy + uy * edge
        x2, y2 = x1 + ux * length, y1 + uy * length
        parts.append(arrow(x1, y1, x2, y2, colour, 4))
        lx, ly = x2 + ux * 16, y2 + uy * 16 + 5
        anchor = "start" if ux > 0.3 else "end" if ux < -0.3 else "middle"
        if anchor == "middle":
            ly += 8 if uy > 0 else -4
        parts.append(text(lx, ly, ctx.label(f["label"]), 15, anchor, colour, "bold"))
    return card(parts, ctx.label(spec.get("title")))


def vectors(spec, ctx):
    mag = ctx.num(spec["size"])
    ang = math.radians(ctx.num(spec["angle"], "deg"))
    scale = 300 / max(mag * math.cos(ang), mag * math.sin(ang) * 1.6, 1e-9)
    ox, oy = 120, H - 70
    vx, vy = mag * math.cos(ang) * scale, mag * math.sin(ang) * scale
    parts = [arrow(ox, oy, ox + vx, oy, COLOURS[0], 3),
             arrow(ox + vx, oy, ox + vx, oy - vy, COLOURS[1], 3),
             arrow(ox, oy, ox + vx, oy - vy, INK, 4),
             text(ox + vx / 2, oy + 26, ctx.label(spec["xLabel"]), 15, colour=COLOURS[0], weight="bold"),
             text(ox + vx + 12, oy - vy / 2, ctx.label(spec["yLabel"]), 15, "start", COLOURS[1], "bold"),
             text(ox + vx / 2 - 14, oy - vy / 2 - 12, ctx.label(spec["label"]), 15, "end", INK, "bold")]
    r = 46
    parts.append(f'<path d="M {ox + r} {oy} A {r} {r} 0 0 0 {ox + r * math.cos(ang):.1f} {oy - r * math.sin(ang):.1f}" '
                 f'fill="none" stroke="{MUTED}" stroke-width="1.5"/>')
    parts.append(text(ox + r + 12, oy - 10, ctx.label(spec.get("angleLabel", "θ")), 14, "start", MUTED))
    return card(parts, ctx.label(spec.get("title")))


def lever(spec, ctx):
    cx, cy = W / 2, H / 2 + 30
    loads = spec["loads"]
    reach = max(abs(ctx.num(l["at"], "m")) for l in loads) or 1
    scale = 250 / reach
    left = ctx.num(spec.get("left", -reach), "m")
    right = ctx.num(spec.get("right", reach), "m")
    parts = [f'<rect x="{cx + left * scale - 10:.1f}" y="{cy - 8}" width="{(right - left) * scale + 20:.1f}" height="16" rx="4" fill="#d1d5db" stroke="{INK}"/>',
             f'<polygon points="{cx},{cy + 8} {cx - 22},{cy + 50} {cx + 22},{cy + 50}" fill="{MUTED}"/>',
             text(cx, cy + 72, ctx.label(spec.get("pivot", "pivot")), 14, colour=MUTED)]
    sizes = [abs(ctx.num(l["size"])) for l in loads]
    biggest = max(sizes) or 1
    for i, (l, s) in enumerate(zip(loads, sizes)):
        x = cx + ctx.num(l["at"], "m") * scale
        colour = COLOURS[i % len(COLOURS)]
        length = 30 + 80 * s / biggest
        up = l.get("up", False)
        if up:
            parts.append(arrow(x, cy + 8 + length, x, cy + 10, colour, 4))
            parts.append(text(x, cy + length + 30, ctx.label(l["label"]), 14, colour=colour, weight="bold"))
        else:
            parts.append(arrow(x, cy - 8 - length, x, cy - 10, colour, 4))
            parts.append(text(x, cy - length - 18, ctx.label(l["label"]), 14, colour=colour, weight="bold"))
        if l.get("distance"):
            parts.append(line(cx, cy + 24 + 18 * i, x, cy + 24 + 18 * i, MUTED, 1.2, "4 3"))
            if abs(x - cx) < 80:   # too short to hold its label: put it beyond the load
                parts.append(text(x + (-8 if x < cx else 8), cy + 28 + 18 * i, ctx.label(l["distance"]), 13,
                                  "end" if x < cx else "start", MUTED))
            else:
                parts.append(text((cx + x) / 2, cy + 20 + 18 * i, ctx.label(l["distance"]), 13, colour=MUTED))
    return card(parts, ctx.label(spec.get("title")))


def circle(spec, ctx):
    cx, cy, r = W / 2 - 40, H / 2 + 14, 120
    parts = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{MUTED}" stroke-width="2" stroke-dasharray="6 5"/>']
    if spec.get("centre"):
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="{spec.get("centreSize", 30)}" fill="#bfdbfe" stroke="{INK}"/>')
        parts.append(text(cx, cy + 5, ctx.label(spec["centre"]), 14))
    else:
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="{INK}"/>')
    bx, by = cx + r, cy
    parts.append(f'<circle cx="{bx}" cy="{by}" r="12" fill="#fde68a" stroke="{INK}"/>')
    parts.append(text(bx + 18, by + 30, ctx.label(spec.get("body", "")), 14, "start"))
    parts.append(arrow(bx, by - 14, bx, by - 130, COLOURS[0], 4))
    parts.append(text(bx + 12, by - 112, ctx.label(spec["velocity"]), 15, "start", COLOURS[0], "bold"))
    parts.append(arrow(bx - 14, by, bx - 92, by, COLOURS[1], 4))
    parts.append(text(bx - 52, by - 12, ctx.label(spec["pull"]), 15, "middle", COLOURS[1], "bold"))
    if spec.get("radius"):
        parts.append(line(cx, cy, cx, cy + r, MUTED, 1.5))
        parts.append(text(cx + 8, cy + r / 2, ctx.label(spec["radius"]), 14, "start", MUTED))
    return card(parts, ctx.label(spec.get("title")))


def tank(spec, ctx):
    L, R, T, B = 150, 490, 70, H - 40
    water_top = T + 40
    parts = [f'<rect x="{L}" y="{water_top}" width="{R - L}" height="{B - water_top}" fill="#bfdbfe"/>',
             line(L, T, L, B, INK, 3), line(R, T, R, B, INK, 3), line(L, B, R, B, INK, 3)]
    if spec.get("depth"):
        dmax = ctx.num(spec.get("depthMax", spec["depth"]), "m")
        d = ctx.num(spec["depth"], "m")
        y = water_top + (B - water_top - 10) * d / dmax
        parts.append(arrow(R - 40, water_top + 2, R - 40, y, COLOURS[1], 3))
        parts.append(text(R - 48, (water_top + y) / 2, ctx.label(spec["depthLabel"]), 14, "end", COLOURS[1], "bold"))
        parts.append(f'<circle cx="{R - 40}" cy="{y:.1f}" r="5" fill="{COLOURS[1]}"/>')
    if spec.get("block"):
        b = spec["block"]
        h = ctx.num(b["height"], "m")
        sub = ctx.num(b["sunk"], "m")
        px = 140 / max(h, 1e-9)
        bh, bs = h * px, sub * px
        bx = L + 60
        parts.append(f'<rect x="{bx}" y="{water_top - (bh - bs):.1f}" width="140" height="{bh:.1f}" fill="#fde68a" fill-opacity="0.9" stroke="{INK}" stroke-width="2"/>')
        parts.append(line(bx + 150, water_top, bx + 150, water_top + bs, MUTED, 1.5))
        parts.append(text(bx + 156, water_top + bs / 2 + 5, ctx.label(b["label"]), 14, "start", MUTED))
    parts.append(line(L, water_top, R, water_top, COLOURS[0], 2))
    parts.append(text(L - 8, water_top + 5, ctx.label(spec.get("surface", "surface")), 13, "end", COLOURS[0]))
    return card(parts, ctx.label(spec.get("title")))


def pendulum(spec, ctx):
    px, py = W / 2, 50
    ang = math.radians(ctx.num(spec.get("angle", 20), "deg") if isinstance(spec.get("angle", 20), str) else spec.get("angle", 20))
    length = 250
    bx, by = px + length * math.sin(ang), py + length * math.cos(ang)
    parts = [line(px - 80, py, px + 80, py, INK, 4),
             line(px, py, px, py + length + 20, MUTED, 1.2, "5 5"),
             line(px, py, bx, by, INK, 2),
             f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="16" fill="#fde68a" stroke="{INK}" stroke-width="2"/>',
             text((px + bx) / 2 + 14, (py + by) / 2, ctx.label(spec.get("lengthLabel", "L")), 15, "start", COLOURS[0], "bold")]
    if spec.get("swing"):
        parts.append(f'<path d="M {px - length * math.sin(ang):.1f} {by:.1f} Q {px} {py + length + 30} {bx:.1f} {by:.1f}" fill="none" stroke="{COLOURS[1]}" stroke-width="2" stroke-dasharray="6 4"/>')
        parts.append(text(px, py + length + 50, ctx.label(spec["swing"]), 14, colour=COLOURS[1], weight="bold"))
    return card(parts, ctx.label(spec.get("title")))


KINDS = {"plot": plot, "fbd": fbd, "vectors": vectors, "lever": lever, "circle": circle, "tank": tank,
         "pendulum": pendulum}


def draw(spec, calc, where):
    kind = spec.get("kind")
    if kind not in KINDS:
        calc.problems.append(f"{where}: unknown figure kind {kind!r}")
        return None
    try:
        return KINDS[kind](spec, Ctx(calc, where))
    except (KeyError, ValueError, ZeroDivisionError, TypeError) as error:
        calc.problems.append(f"{where}: cannot draw ({type(error).__name__}: {error})")
        return None
