"""The pictures of Learning Philosophy, drawn as SVG from a spec in course.json (a unit's `figures`):

  map      an argument: the conclusion on top, the premises under it, an arrow up. An unsaid premise is dashed
  circles  one to three panels of circles (kinds of thing) and dots (one thing)
  flow     questions down the page, each with where a "no" (or its own word) sends you
  stairs   steps from weak to strong
  grid     a table drawn as a plan; a cell that begins with * is green, with ! red

Every drawing sits on a white card, so it reads in light and dark mode. Helpers from cooking-1/tools/figures.py.
"""
import html

W = 640
INK, MUTED = "#1f2937", "#6b7280"
BLUE, GREEN, AMBER, RED, PALE = "#2563eb", "#047857", "#b45309", "#b91c1c", "#eef2ff"
FONT = 'font-family="-apple-system, Helvetica, Arial, sans-serif"'


def text(x, y, s, size=14, anchor="middle", colour=INK, weight="normal"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" {FONT} font-size="{size}" text-anchor="{anchor}" fill="{colour}" '
            f'font-weight="{weight}">{html.escape(str(s))}</text>')


def rows_of(s, width, size):
    rows, row = [], ""
    for word in str(s).split():
        if row and len(row + " " + word) * size * 0.53 > width:
            rows.append(row)
            row = word
        else:
            row = (row + " " + word).strip()
    return rows + [row]


def boxed(x, y, w, s, size=14, fill=PALE, stroke=BLUE, colour=INK, dash=False, pad=12, least=0, weight="normal"):
    """Words in a box as tall as they need (at least `least`). Returns (svg, height)."""
    rows = rows_of(s, w - 2 * pad, size)
    h = max(least, len(rows) * (size + 4) + 2 * pad - 4)
    top = y + (h - len(rows) * (size + 4)) / 2 + size
    d = ' stroke-dasharray="6 5"' if dash else ""
    out = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="8" fill="{fill}" stroke="{stroke}" '
           f'stroke-width="1.6"{d}/>')
    return out + "".join(text(x + w / 2, top + i * (size + 4), r, size, "middle", colour, weight) for i, r in enumerate(rows)), h


def height(w, s, size=14, pad=12):
    return len(rows_of(s, w - 2 * pad, size)) * (size + 4) + 2 * pad - 4


def line(x1, y1, x2, y2, colour=MUTED, width=2.0):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{colour}" stroke-width="{width}" '
            f'stroke-linecap="round"/>')


def arrow(x1, y1, x2, y2, colour=MUTED):
    """Straight up, down or right."""
    if x1 == x2:
        s = 1 if y2 > y1 else -1
        head = f"{x2 - 6:.1f},{y2 - 9 * s:.1f} {x2 + 6:.1f},{y2 - 9 * s:.1f} {x2:.1f},{y2:.1f}"
    else:
        head = f"{x2 - 9:.1f},{y2 - 6:.1f} {x2 - 9:.1f},{y2 + 6:.1f} {x2:.1f},{y2:.1f}"
    return line(x1, y1, x2, y2, colour) + f'<polygon points="{head}" fill="{colour}"/>'


def map_(s):
    n, gap = len(s["premises"]), 14
    w = (W - 40 - gap * (n - 1)) / n
    top, th = boxed(110, 20, W - 220, s["conclusion"], 15, "#ecfdf5", GREEN, weight="bold")
    bar = 20 + th + 34
    y = bar + 20
    tall = max(height(w, p["text"]) for p in s["premises"])
    out = [top, arrow(W / 2, bar, W / 2, 20 + th + 4), line(20 + w / 2, bar, W - 20 - w / 2, bar) if n > 1 else ""]
    for i, p in enumerate(s["premises"]):
        x = 20 + i * (w + gap)
        box, _ = boxed(x, y, w, p["text"], dash=p.get("unsaid", False), stroke=AMBER if p.get("unsaid") else BLUE,
                       fill="#fffbeb" if p.get("unsaid") else PALE, least=tall)
        out += [line(x + w / 2, bar, x + w / 2, y), box]
        if p.get("unsaid"):
            out.append(text(x + w / 2, y + tall + 18, "nobody said this one", 12.5, colour=AMBER))
    return y + tall + (30 if any(p.get("unsaid") for p in s["premises"]) else 18), out


def circles(s):
    out, slot, H = [], W / len(s["panels"]), 268
    for i, p in enumerate(s["panels"]):
        ox = slot * i
        out.append(text(ox + slot / 2, 26, p["title"], 15, weight="bold", colour={"yes": GREEN, "no": RED}.get(p.get("mark"), INK)))
        for c in p["circles"]:
            colour = {"blue": BLUE, "amber": AMBER}[c.get("colour", "blue")]
            out.append(f'<circle cx="{ox + c["at"][0]:.1f}" cy="{c["at"][1]:.1f}" r="{c["r"]}" fill="{colour}" fill-opacity="0.10" '
                       f'stroke="{colour}" stroke-width="2"/>')
            out.append(text(ox + c["label"][0], c["label"][1], c["name"], 13, colour=colour, weight="bold"))
        for d in p.get("dots", []):
            x, y = ox + d["at"][0], d["at"][1]
            out += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{INK}"/>', text(x, y + 18, d["name"], 12.5)]
        for j, r in enumerate(rows_of(p["note"], slot - 24, 13)):
            out.append(text(ox + slot / 2, H - 28 + j * 17, r, 13, colour=MUTED))
    return H, out


def flow(s):
    out, y = [], 18
    for i, step in enumerate(s["steps"]):
        h = max(height(330, step["ask"]), height(200, step["then"], 13), 42)
        out += [boxed(20, y, 330, step["ask"], least=h)[0], arrow(350, y + h / 2, 418, y + h / 2),
                text(382, y + h / 2 - 7, step.get("when", "no"), 12.5, colour=MUTED),
                boxed(420, y, 200, step["then"], 13, "#fffbeb", AMBER, least=h)[0]]
        y += h
        if i < len(s["steps"]) - 1 or s.get("end"):
            out.append(arrow(185, y, 185, y + 24))
            if step.get("on", "yes"):
                out.append(text(197, y + 16, step.get("on", "yes"), 12.5, "start", MUTED))
            y += 26
    if s.get("end"):
        box, h = boxed(20, y, 330, s["end"], 14, "#ecfdf5", GREEN, weight="bold")
        out.append(box)
        y += h
    return y + 18, out


def stairs(s):
    n = len(s["steps"])
    w, rise, base = (W - 40) / n, 30, 40 + 30 * n + 70
    out = []
    for i, st in enumerate(s["steps"]):
        top = base - 70 - rise * i
        out.append(f'<rect x="{20 + w * i:.1f}" y="{top:.1f}" width="{w - 4:.1f}" height="{base - top:.1f}" rx="4" fill="{BLUE}" '
                   f'fill-opacity="{0.10 + 0.09 * i:.2f}"/>')
        for j, r in enumerate(rows_of(st, w - 16, 12.5)):
            out.append(text(20 + w * i + (w - 4) / 2, top + 20 + j * 16, r, 12.5))
    out += [text(20, base + 22, s["weak"], 13, "start", MUTED), text(W - 24, base + 22, s["strong"], 13, "end", MUTED)]
    return base + 36, out


def grid(s):
    cols, left, size = s["columns"], s.get("left", 130), 12.5
    slot = (W - left - 14) / len(cols)
    out, y = [], 16
    head = max(len(rows_of(c, slot - 10, 13)) for c in cols) * 17
    for i, c in enumerate(cols):
        for j, r in enumerate(rows_of(c, slot - 10, 13)):
            out.append(text(left + slot * (i + .5), y + 14 + j * 17, r, 13, weight="bold"))
    y += head + 8
    for row in s["rows"]:
        h = max([height(slot - 6, c.lstrip("*!"), size, 9) for c in row["cells"]] + [len(rows_of(row["name"], left - 16, 13)) * 17 + 10, 34])
        names = rows_of(row["name"], left - 16, 13)
        for j, r in enumerate(names):
            out.append(text(10, y + h / 2 - len(names) * 8.5 + 13 + j * 17, r, 13, "start", weight="bold"))
        for i, cell in enumerate(row["cells"]):
            fill, edge = {"*": ("#ecfdf5", GREEN), "!": ("#fef2f2", RED)}.get(cell[0], ("#f3f4f6", "#d1d5db"))
            out.append(boxed(left + slot * i + 3, y, slot - 6, cell.lstrip("*!"), size, fill, edge, pad=9, least=h)[0])
        y += h + 7
    return y + 10, out


KINDS = {"map": map_, "circles": circles, "flow": flow, "stairs": stairs, "grid": grid}


def draw(spec):
    h, parts = KINDS[spec["kind"]](spec)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h:.0f}" width="{W}" height="{h:.0f}" role="img" '
            f'aria-label="{html.escape(spec["caption"], quote=True)}"><rect width="{W}" height="{h:.0f}" rx="12" fill="#ffffff"/>'
            + "".join(parts) + "</svg>\n")
