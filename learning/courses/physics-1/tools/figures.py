"""The pictures of Learning Physics, drawn as SVG from the unit's own numbers (qty.Calc), so a drawing cannot
disagree with the text. A figure spec lives in course.json under the unit's `figures`; its `kind` is one of:

  plot      axes with units; `series` (y as an expression of the axis variable, or a parametric path),
            `marks` (labelled points; `joinMarks` joins them with a dashed line), `spans` (a labelled length along an axis), `shade` under a series
  fbd       a free-body diagram: a box, and one arrow per force, its length in proportion to its size
  vectors   one vector and its two components, as a right triangle
  lever     a beam on a pivot, with loads at their distances
  circle    a body going round a circle (or an orbit): the velocity along it, the pull toward the centre
  tank      water in a tank, a depth marker, and a floating block
  pendulum  a pivot, a string at an angle, a bob
  slab      a wall or window: hot on one side, cold on the other, the heat flowing through its thickness
  circuit   a battery and its resistors, in a single loop, in series, or side by side in parallel
  wire      a straight wire seen end-on, the magnetic field in rings round it, and a compass needle
  coil      a coil of wire joined to a meter, and a bar magnet pushed into it
  rays      light meeting a flat surface: the normal, the ray in, and the ray reflected and/or bent
  lens      a converging lens: an object, two rays from its top, and the image where they cross
  spectrum  the bands of light by wavelength, on a scale where each step is ten times longer
  levels    an atom's energy levels as rungs, and the jumps between them that give out light
  lightclock  light bouncing between two mirrors, at rest and seen moving: the slanted path of relativity
  orbitwave a wave wrapped round an orbit: a whole number of wavelengths joins up, any other number doesn't
  chain     a chain reaction: each split frees neutrons that split the next nuclei, doubling each generation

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
    if spec.get("joinMarks"):
        joined_pts = sorted((ctx.num(m["x"], xu), ctx.num(m["y"], yu)) for m in spec.get("marks", []))
        path = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in joined_pts)
        parts.append(f'<polyline points="{path}" fill="none" stroke="{MUTED}" stroke-width="2" stroke-dasharray="6 5"/>')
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
        length = 40 + spec.get("reach", 105) * (s / biggest) if "size" in f else 80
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


def slab(spec, ctx):
    L, R, T, B = 250, 390, 60, H - 50
    parts = [f'<rect x="0" y="40" width="{L}" height="{B - 40}" fill="#fee2e2"/>',
             f'<rect x="{R}" y="40" width="{W - R}" height="{B - 40}" fill="#dbeafe"/>',
             f'<rect x="{L}" y="40" width="{R - L}" height="{B - 40}" fill="#e5e7eb" stroke="{INK}" stroke-width="2"/>',
             text(L / 2, 80, ctx.label(spec["hot"]), 16, colour=COLOURS[1], weight="bold"),
             text((R + W) / 2, 80, ctx.label(spec["cold"]), 16, colour=COLOURS[0], weight="bold"),
             text((L + R) / 2, 80, ctx.label(spec.get("material", "")), 14, colour=INK)]
    for k in range(3):
        y = 150 + 50 * k
        parts.append(arrow(L - 120, y, R + 120, y, COLOURS[3], 5))
    parts.append(text((L + R) / 2, 292, ctx.label(spec.get("flow", "")), 15, colour=COLOURS[3], weight="bold"))
    parts.append(arrow((L + R) / 2, B - 8, L, B - 8, MUTED, 2))
    parts.append(arrow((L + R) / 2, B - 8, R, B - 8, MUTED, 2))
    parts.append(text((L + R) / 2, B + 22, ctx.label(spec.get("thickness", "")), 14, colour=MUTED))
    return card(parts, ctx.label(spec.get("title")))


def resistor(x1, y1, x2, y2, label, colour=INK, side=-1):
    """A box resistor on a straight wire from (x1, y1) to (x2, y2), its label beside it."""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    horizontal = abs(y2 - y1) < 1
    w, h = (64, 22) if horizontal else (22, 64)
    parts = [line(x1, y1, x2, y2, INK, 2),
             f'<rect x="{mx - w / 2:.1f}" y="{my - h / 2:.1f}" width="{w}" height="{h}" fill="#ffffff" stroke="{colour}" stroke-width="2.5"/>']
    if horizontal:
        parts.append(text(mx, my + (side * 24 if side < 0 else 36), label, 14, colour=colour, weight="bold"))
    else:
        parts.append(text(mx + 22, my + 5, label, 14, "start", colour, "bold"))
    return "".join(parts)


def circuit(spec, ctx):
    layout = spec.get("layout", "series")
    loads = spec.get("parts", [])
    L, R, T, B = 110, W - 90, 80, H - 70
    parts = []
    # the battery, on the left side: a long line (+) over a short one (−)
    by = (T + B) / 2
    parts.append(line(L, T, L, by - 12, INK, 2))
    parts.append(line(L, by + 12, L, B, INK, 2))
    parts.append(line(L - 22, by - 12, L + 22, by - 12, INK, 3))
    parts.append(line(L - 11, by + 12, L + 11, by + 12, INK, 5))
    parts.append(text(L - 30, by - 8, "+", 18, "end", INK, "bold"))
    parts.append(text(L - 30, by + 32, "−", 18, "end", INK, "bold"))
    parts.append(text(L + 30, by + 5, ctx.label(spec.get("battery", "")), 14, "start", COLOURS[1], "bold"))
    if layout == "parallel" and loads:
        # rails along the top and bottom; one branch per load, standing between them
        parts.append(line(L, T, R, T, INK, 2))
        parts.append(line(L, B, R, B, INK, 2))
        n = len(loads)
        xs = [L + 200 + (R - L - 200) * (k / max(n - 1, 1)) for k in range(n)] if n > 1 else [R]   # the last branch closes the loop
        for k, (x, load) in enumerate(zip(xs, loads)):
            parts.append(resistor(x, T, x, B, ctx.label(load["label"]), COLOURS[k % len(COLOURS)]))
            if load.get("current"):
                parts.append(arrow(x - 16, T + 30, x - 16, T + 70, COLOURS[2], 2))
                parts.append(text(x - 22, T + 56, ctx.label(load["current"]), 13, "end", COLOURS[2]))
    else:
        parts.append(line(L, B, R, B, INK, 2))
        parts.append(line(R, T, R, B, INK, 2) if len(loads) != 3 else "")
        n = max(len(loads), 1)
        if len(loads) == 3:   # two along the top, one down the right side
            parts.append(resistor(L, T, (L + R) / 2, T, ctx.label(loads[0]["label"]), COLOURS[0]))
            parts.append(resistor((L + R) / 2, T, R, T, ctx.label(loads[1]["label"]), COLOURS[1]))
            parts.append(resistor(R, T, R, B, ctx.label(loads[2]["label"]), COLOURS[2]))
        else:
            edges = [L + (R - L) * k / n for k in range(n + 1)]
            for k, load in enumerate(loads):
                parts.append(resistor(edges[k], T, edges[k + 1], T, ctx.label(load["label"]), COLOURS[k % len(COLOURS)]))
    if spec.get("current"):
        # conventional current leaves the + end (top) and comes back along the bottom wire to the − end
        parts.append(arrow(L + 140, B, L + 40, B, COLOURS[2], 3))
        parts.append(text(L + 90, B + 26, ctx.label(spec["current"]), 14, colour=COLOURS[2], weight="bold"))
    return card(parts, ctx.label(spec.get("title")))


def wire(spec, ctx):
    cx, cy = W / 2 - 60, H / 2 + 10
    parts = []
    for k, r in enumerate((50, 95, 140)):
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{COLOURS[0]}" stroke-width="2" stroke-opacity="{1 - 0.25 * k:.2f}"/>')
        # an arrowhead on each ring, at the top: anticlockwise for a current coming out of the page
        parts.append(f'<polygon points="{cx - 8},{cy - r} {cx + 6},{cy - r - 7} {cx + 6},{cy - r + 7}" fill="{COLOURS[0]}"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="16" fill="#fde68a" stroke="{INK}" stroke-width="2"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="{INK}"/>')
    parts.append(text(cx, cy + 40, ctx.label(spec.get("current", "")), 14, colour=INK, weight="bold"))
    # a compass needle on the right of the wire, lying along the ring (pointing up the page)
    nx, ny = cx + 95, cy
    parts.append(f'<polygon points="{nx},{ny - 26} {nx - 7},{ny} {nx + 7},{ny}" fill="{COLOURS[1]}"/>')
    parts.append(f'<polygon points="{nx},{ny + 26} {nx - 7},{ny} {nx + 7},{ny}" fill="{MUTED}"/>')
    parts.append(text(nx + 14, ny - 12, "N", 13, "start", COLOURS[1], "bold"))
    for k, lab in enumerate(spec.get("labels", [])):
        parts.append(text(cx + 170, 90 + 26 * k, ctx.label(lab), 14, "start", COLOURS[0] if k == 0 else INK))
    return card(parts, ctx.label(spec.get("title")))


def coil(spec, ctx):
    parts = []
    cx, cy = 400, H / 2 - 20
    for k in range(7):
        x = cx - 75 + 25 * k
        parts.append(f'<ellipse cx="{x}" cy="{cy}" rx="12" ry="55" fill="none" stroke="{COLOURS[3]}" stroke-width="3"/>')
    # leads down to a meter
    parts.append(line(cx - 75, cy + 55, cx - 75, cy + 130, INK, 2))
    parts.append(line(cx + 75, cy + 55, cx + 75, cy + 130, INK, 2))
    parts.append(line(cx - 75, cy + 130, cx - 30, cy + 130, INK, 2))
    parts.append(line(cx + 30, cy + 130, cx + 75, cy + 130, INK, 2))
    parts.append(f'<circle cx="{cx}" cy="{cy + 130}" r="30" fill="#ffffff" stroke="{INK}" stroke-width="2"/>')
    parts.append(arrow(cx, cy + 148, cx + 14, cy + 112, COLOURS[1], 2))
    parts.append(text(cx, cy + 182, ctx.label(spec.get("meter", "meter")), 14, colour=INK))
    # the magnet, moving toward the coil
    mx, my = 120, cy
    parts.append(f'<rect x="{mx}" y="{my - 18}" width="70" height="36" fill="{COLOURS[1]}"/>')
    parts.append(f'<rect x="{mx + 70}" y="{my - 18}" width="70" height="36" fill="{COLOURS[0]}"/>')
    parts.append(text(mx + 35, my + 6, "S", 16, colour="#ffffff", weight="bold"))
    parts.append(text(mx + 105, my + 6, "N", 16, colour="#ffffff", weight="bold"))
    parts.append(arrow(mx + 30, my - 40, mx + 130, my - 40, INK, 3))
    parts.append(text(mx + 80, my - 52, ctx.label(spec.get("motion", "pushed in")), 14, colour=INK, weight="bold"))
    for k, lab in enumerate(spec.get("labels", [])):
        parts.append(text(W - 24, 60 + 24 * k, ctx.label(lab), 14, "end", INK))
    return card(parts, ctx.label(spec.get("title")))


def rays(spec, ctx):
    cx, cy = W / 2, (H - 80 if spec.get("mirror") else H / 2 + 20)
    parts = [f'<rect x="20" y="{cy}" width="{W - 40}" height="{H - cy - 20}" fill="{spec.get("lowerColour", "#dbeafe")}"/>']
    if spec.get("mirror"):
        parts = [line(40, cy, W - 40, cy, INK, 4)] + [line(60 + 30 * k, cy, 46 + 30 * k, cy + 14, MUTED, 1.5) for k in range(18)]
    else:
        parts.append(line(20, cy, W - 20, cy, INK, 2))
    parts.append(line(cx, cy - 150, cx, cy + 150 if not spec.get("mirror") else cy, MUTED, 1.5, "6 5"))
    parts.append(text(cx + 6, cy - 156, "normal", 13, "start", MUTED))
    parts.append(text(34, cy - 12, ctx.label(spec.get("top", "")), 15, "start", INK, "bold"))
    if not spec.get("mirror"):
        parts.append(text(34, cy + 28, ctx.label(spec.get("bottom", "")), 15, "start", INK, "bold"))
    a = math.radians(ctx.num(spec["incident"], "deg"))
    L = 170
    sx, sy = cx - L * math.sin(a), cy - L * math.cos(a)
    parts.append(arrow(sx, sy, cx, cy, COLOURS[3], 4))
    parts.append(f'<path d="M {cx} {cy - 60} A 60 60 0 0 0 {cx - 60 * math.sin(a):.1f} {cy - 60 * math.cos(a):.1f}" fill="none" stroke="{COLOURS[3]}" stroke-width="1.5"/>')
    parts.append(text(cx - 100 * math.sin(a / 2), cy - 100 * math.cos(a / 2) + 5, ctx.label(spec.get("incidentLabel", "")), 14, "middle", COLOURS[3], "bold"))
    if spec.get("reflected", spec.get("mirror")):
        rx, ry = cx + L * math.sin(a), cy - L * math.cos(a)
        parts.append(arrow(cx, cy, rx, ry, COLOURS[4], 3 if not spec.get("mirror") else 4))
        if spec.get("reflectedLabel"):
            parts.append(f'<path d="M {cx} {cy - 60} A 60 60 0 0 1 {cx + 60 * math.sin(a):.1f} {cy - 60 * math.cos(a):.1f}" fill="none" stroke="{COLOURS[4]}" stroke-width="1.5"/>')
            parts.append(text(cx + 100 * math.sin(a / 2), cy - 100 * math.cos(a / 2) + 5, ctx.label(spec["reflectedLabel"]), 14, "middle", COLOURS[4], "bold"))
    if spec.get("refracted") is not None:
        b = math.radians(ctx.num(spec["refracted"], "deg"))
        ex, ey = cx + L * math.sin(b), cy + L * math.cos(b)
        parts.append(arrow(cx, cy, ex, ey, COLOURS[3], 4))
        parts.append(f'<path d="M {cx} {cy + 60} A 60 60 0 0 0 {cx + 60 * math.sin(b):.1f} {cy + 60 * math.cos(b):.1f}" fill="none" stroke="{COLOURS[3]}" stroke-width="1.5"/>')
        parts.append(text(cx + 100 * math.sin(b / 2), cy + 100 * math.cos(b / 2) + 5, ctx.label(spec.get("refractedLabel", "")), 14, "middle", COLOURS[3], "bold"))
    return card(parts, ctx.label(spec.get("title")))


def lens(spec, ctx):
    f = ctx.num(spec["f"], "cm")
    do = ctx.num(spec["object"], "cm")
    di = ctx.num(spec["image"], "cm")
    ho = 1.0
    hi = -ho * di / do
    reach = max(do, abs(di), 2 * f) * 1.08
    cx, cy = W / 2, H / 2 + 10
    scale = (W / 2 - 40) / reach
    hs = 90 / max(1.0, abs(hi))      # the taller arrow fits in 90 pixels
    X = lambda d: cx + d * scale
    Y = lambda h: cy - h * hs
    parts = [line(20, cy, W - 20, cy, MUTED, 1.5)]
    parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="12" ry="130" fill="#dbeafe" stroke="{COLOURS[0]}" stroke-width="2"/>')
    for d in (-f, f):
        parts.append(f'<circle cx="{X(d):.1f}" cy="{cy}" r="4" fill="{INK}"/>')
        parts.append(text(X(d), cy + 22, "F", 14, colour=INK, weight="bold"))
    ox = X(-do)
    parts.append(arrow(ox, cy, ox, Y(ho), COLOURS[2], 4))
    parts.append(text(ox, Y(ho) - 10, ctx.label(spec.get("objectLabel", "object")), 14, colour=COLOURS[2], weight="bold"))
    ix = X(di)
    # ray 1: parallel to the axis, then through the far focus
    parts.append(line(ox, Y(ho), cx, Y(ho), COLOURS[3], 2))
    parts.append(line(cx, Y(ho), ix, Y(hi), COLOURS[3], 2))
    # ray 2: straight through the centre
    parts.append(line(ox, Y(ho), ix, Y(hi), COLOURS[4], 2))
    parts.append(arrow(ix, cy, ix, Y(hi), COLOURS[1], 4))
    parts.append(text(ix, Y(hi) + (22 if hi < 0 else -10), ctx.label(spec.get("imageLabel", "image")), 14, colour=COLOURS[1], weight="bold"))
    if spec.get("distances"):
        parts.append(text((ox + cx) / 2, cy - 8, ctx.label(spec["distances"][0]), 13, colour=MUTED))
        parts.append(text((ix + cx) / 2, cy - 8, ctx.label(spec["distances"][1]), 13, colour=MUTED))
    return card(parts, ctx.label(spec.get("title")))


def spectrum(spec, ctx):
    lo, hi = spec.get("from", -13), spec.get("to", 3)       # powers of ten of the wavelength in metres
    L, R, T, B = 40, W - 40, 110, 190
    X = lambda e: L + (e - lo) / (hi - lo) * (R - L)
    parts = []
    for k, band in enumerate(spec["bands"]):
        a, b = band["from"], band["to"]
        colour = band.get("colour") or COLOURS[k % len(COLOURS)]
        parts.append(f'<rect x="{X(a):.1f}" y="{T}" width="{X(b) - X(a):.1f}" height="{B - T}" fill="{colour}" fill-opacity="0.25" stroke="{colour}"/>')
        mid = (X(a) + X(b)) / 2
        y = T - 12 if k % 2 == 0 else B + 22
        parts.append(text(mid, y, ctx.label(band["label"]), 13, colour=INK, weight="bold"))
    for e in range(int(math.ceil(lo)), int(math.floor(hi)) + 1, spec.get("every", 2)):
        parts.append(line(X(e), B, X(e), B + 6, INK, 1.5))
        parts.append(text(X(e), B + 50, "1 m" if e == 0 else f"10{str(e).translate(qty.SUP)} m", 12, colour=MUTED))
    parts.append(text(W / 2, H - 30, ctx.label(spec.get("axis", "wavelength: each mark is a hundred times longer than the one to its left")), 13, colour=MUTED))
    return card(parts, ctx.label(spec.get("title")))


def levels(spec, ctx):
    L, R, T, B = 140, W - 180, 50, H - 40
    es = [ctx.num(l["energy"], "eV") for l in spec["levels"]]
    lo, hi = min(es), max(max(es), 0)
    Y = lambda e: B - (e - lo) / (hi - lo) * (B - T)
    parts = []
    for l, e in zip(spec["levels"], es):
        parts.append(line(L, Y(e), R, Y(e), INK, 3))
        parts.append(text(L - 10, Y(e) + 5, ctx.label(l["label"]), 14, "end", INK, "bold"))
        parts.append(text(R + 10, Y(e) + 5, ctx.label(l.get("value", "")), 14, "start", MUTED))
    for k, j in enumerate(spec.get("jumps", [])):
        e1, e2 = ctx.num(j["from"], "eV"), ctx.num(j["to"], "eV")
        x = L + 70 + 90 * k
        colour = j.get("colour") or COLOURS[k % len(COLOURS)]
        parts.append(arrow(x, Y(e1), x, Y(e2), colour, 3))
        parts.append(text(x + 8, (Y(e1) + Y(e2)) / 2, ctx.label(j.get("label", "")), 13, "start", colour, "bold"))
    return card(parts, ctx.label(spec.get("title")))


def lightclock(spec, ctx):
    """Einstein's light clock: light bouncing between two mirrors, at rest and moving sideways at `beta` (v/c).
    Seen moving, the light takes the long slanted path, so each tick takes longer."""
    beta = ctx.num(spec["beta"], "")
    top, side = 70, 150
    bot = top + side
    parts = []

    def mirrors(x, colour, width=5):
        return [line(x - 38, top, x + 38, top, colour, width), line(x - 38, bot, x + 38, bot, colour, width)]

    xr = 120
    parts += mirrors(xr, INK)
    parts.append(arrow(xr - 9, bot - 4, xr - 9, top + 4, COLOURS[0], 3))
    parts.append(arrow(xr + 9, top + 4, xr + 9, bot - 4, COLOURS[0], 3))
    parts.append(text(xr - 50, (top + bot) / 2 + 5, ctx.label(spec.get("height", "L")), 15, "end", INK, "bold"))
    parts.append(text(xr, bot + 40, ctx.label(spec.get("restLabel", "at rest")), 14))
    half = side * beta / math.sqrt(1 - beta ** 2)
    x0 = 330
    x1, x2 = x0 + half, x0 + 2 * half
    parts += mirrors(x0, "#cbd5e1", 4) + mirrors(x2, "#cbd5e1", 4) + mirrors(x1, INK)
    parts.append(arrow(x0, bot - 2, x1, top + 2, COLOURS[0], 3))
    parts.append(arrow(x1, top + 2, x2, bot - 2, COLOURS[0], 3))
    parts.append(line(x1, top, x1, bot, MUTED, 1.5, "5 4"))
    parts.append(line(x0, bot + 14, x1, bot + 14, MUTED, 1.5))
    parts.append(text((x0 + x1) / 2, bot + 32, ctx.label(spec.get("across", "vt/2")), 14, colour=MUTED, weight="bold"))
    parts.append(text(x1 + 8, (top + bot) / 2 + 30, ctx.label(spec.get("height", "L")), 15, "start", INK, "bold"))
    parts.append(text((x0 + x1) / 2 - 12, (top + bot) / 2 - 8, ctx.label(spec.get("slant", "ct/2")), 15, "end", COLOURS[0], "bold"))
    parts.append(arrow(x0 - 10, bot + 62, x0 + 70, bot + 62, INK, 3))
    parts.append(text(x0 + 80, bot + 67, ctx.label(spec.get("speed", "v")), 15, "start", INK, "bold"))
    parts.append(text((x0 + x2) / 2, bot + 96, ctx.label(spec.get("movingLabel", "the same clock, moving")), 14))
    return card(parts, ctx.label(spec.get("title")))


def orbitwave(spec, ctx):
    """A wave wrapped round an orbit, in two panels: a whole number of wavelengths joins up with itself, a
    number that isn't whole doesn't. `fits` and `misfit` are the numbers of wavelengths round the circle."""
    parts = []
    for k, (n, label) in enumerate(((spec.get("fits", 4), spec.get("fitLabel", "fits")),
                                     (spec.get("misfit", 4.5), spec.get("misfitLabel", "doesn't fit")))):
        cx, cy, r, amp = 170 + 300 * k, 185, 95, 18
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{GRID}" stroke-width="2" stroke-dasharray="5 5"/>')
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="7" fill="{COLOURS[1]}"/>')
        steps = 240
        pts = []
        for i in range(steps + 1):
            th = 2 * math.pi * i / steps
            rr = r + amp * math.sin(n * th)
            pts.append(f"{cx + rr * math.cos(th):.1f},{cy - rr * math.sin(th):.1f}")
        colour = COLOURS[0] if float(n).is_integer() else COLOURS[3]
        parts.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{colour}" stroke-width="3"/>')
        parts.append(text(cx, cy + r + 52, ctx.label(label), 14, colour=INK, weight="bold"))
    return card(parts, ctx.label(spec.get("title")))


def chain(spec, ctx):
    """A chain reaction, left to right: a neutron splits a heavy nucleus into two fragments and spare neutrons,
    and each spare neutron splits another nucleus. `generations` columns (default 3), two neutrons a split;
    `counts` labels each column; `nucleusLabel`, `fragmentLabel`, `neutronLabel` make the key."""
    gens = int(spec.get("generations", 3))
    nucleus, fragment, neutron = "#93c5fd", "#fdba74", INK
    top, bottom = 62, 318
    xs = [110 + k * (420 / max(gens - 1, 1)) for k in range(gens)]
    parts = []
    # key
    key = [(nucleus, 14, ctx.label(spec.get("nucleusLabel", "heavy nucleus"))),
           (fragment, 8, ctx.label(spec.get("fragmentLabel", "fragments"))),
           (neutron, 4, ctx.label(spec.get("neutronLabel", "neutron")))]
    kx = 70
    for colour, r, label in key:
        parts.append(f'<circle cx="{kx}" cy="28" r="{r}" fill="{colour}" stroke="{INK}" stroke-width="1"/>')
        parts.append(text(kx + r + 8, 33, label, 14, "start"))
        kx += r + 22 + 8 * len(label)
    columns = []
    for k in range(gens):
        n = 2 ** k
        gap = (bottom - top) / n
        columns.append([top + gap * (i + 0.5) for i in range(n)])
    # the first neutron
    parts.append(f'<circle cx="34" cy="{columns[0][0]:.1f}" r="4" fill="{neutron}"/>')
    parts.append(arrow(40, columns[0][0], xs[0] - 24, columns[0][0], neutron, 2))
    for k, ys in enumerate(columns):
        x = xs[k]
        for i, y in enumerate(ys):
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="20" fill="{nucleus}" stroke="{INK}" stroke-width="1.5"/>')
            for dy in (-13, 13):
                parts.append(f'<circle cx="{x + 34:.1f}" cy="{y + dy:.1f}" r="10" fill="{fragment}" stroke="{INK}" stroke-width="1"/>')
            # two spare neutrons from each split, to the next column or off the edge
            if k + 1 < gens:
                for j in (0, 1):
                    ty = columns[k + 1][2 * i + j]
                    parts.append(f'<circle cx="{x + 52:.1f}" cy="{y + (j * 2 - 1) * 4:.1f}" r="4" fill="{neutron}"/>')
                    parts.append(arrow(x + 56, y + (j * 2 - 1) * 4, xs[k + 1] - 24, ty, neutron, 2))
            else:
                for j in (0, 1):
                    parts.append(f'<circle cx="{x + 52:.1f}" cy="{y + (j * 2 - 1) * 4:.1f}" r="4" fill="{neutron}"/>')
                    parts.append(arrow(x + 56, y + (j * 2 - 1) * 4, x + 88, y + (j * 2 - 1) * 12, neutron, 2))
        counts = spec.get("counts", [])
        if k < len(counts):
            parts.append(text(x + 17, H - 22, ctx.label(counts[k]), 14, weight="bold"))
    return card(parts, ctx.label(spec.get("title")))


KINDS = {"plot": plot, "fbd": fbd, "vectors": vectors, "lever": lever, "circle": circle, "tank": tank,
         "pendulum": pendulum, "slab": slab, "circuit": circuit, "wire": wire, "coil": coil, "rays": rays,
         "lens": lens, "spectrum": spectrum, "levels": levels, "lightclock": lightclock, "orbitwave": orbitwave,
         "chain": chain}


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
