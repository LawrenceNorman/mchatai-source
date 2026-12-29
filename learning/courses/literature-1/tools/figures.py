"""The pictures of Learning Literature, drawn as SVG from a spec in course.json (a unit's `figures`):

  nest      boxes inside boxes, the outermost first
  arc       three to five boxes left to right with arrows; `mark` colours one of them
  carry     a metaphor taken apart: rows of [the thing, what it is seen as, yes or no]
  beats     lines of verse, one dot a syllable: large for a strong beat, small for a weak one (from a unit's `scan`)
  shape     the lines of a poem as bars in groups, with the turn marked
  timeline  dated events on a line
  grid      a table drawn as a plan; a cell that begins with * is green, with ! amber

Every drawing sits on a white card, so it reads in light and dark mode. Helpers and grid from philosophy-1/tools/figures.py.
"""
import html

W = 640
INK, MUTED = "#1f2937", "#6b7280"
BLUE, GREEN, AMBER, PALE = "#2563eb", "#047857", "#b45309", "#eef2ff"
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


def height(w, s, size=14, pad=12):
    return len(rows_of(s, w - 2 * pad, size)) * (size + 4) + 2 * pad - 4


def boxed(x, y, w, s, size=14, fill=PALE, stroke=BLUE, colour=INK, pad=12, least=0, weight="normal"):
    rows = rows_of(s, w - 2 * pad, size)
    h = max(least, height(w, s, size, pad))
    top = y + (h - len(rows) * (size + 4)) / 2 + size
    out = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="8" fill="{fill}" stroke="{stroke}" '
           f'stroke-width="1.6"/>')
    return out + "".join(text(x + w / 2, top + i * (size + 4), r, size, "middle", colour, weight) for i, r in enumerate(rows)), h


def line(x1, y1, x2, y2, colour=MUTED, width=2.0, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{colour}" stroke-width="{width}" '
            f'stroke-linecap="round"{d}/>')


def nest(s):
    n, top = len(s["boxes"]), 14
    H = top + 58 * n + 14 * (n - 1) + 24
    out = []
    for i, b in enumerate(s["boxes"]):
        x, y = 16 + 34 * i, top + 58 * i
        w, h = W - 2 * x, H - 10 - 14 * i - y
        fill, edge = ("#fffbeb", AMBER) if i == n - 1 else (PALE, BLUE)
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{edge}" stroke-width="1.6"/>')
        out.append(text(x + 14, y + 23, b["name"], 14.5, "start", weight="bold"))
        for j, r in enumerate(rows_of(b["note"], w - 28, 13)[:1]):
            out.append(text(x + 14, y + 43 + j * 16, r, 13, "start", MUTED))
    return H, out


def arc(s):
    n, gap = len(s["steps"]), 30
    w = (W - 32 - gap * (n - 1)) / n
    tall = max(height(w, x["text"], 13) for x in s["steps"])
    out = []
    for i, st in enumerate(s["steps"]):
        x = 16 + i * (w + gap)
        fill, edge = ("#fffbeb", AMBER) if st.get("mark") else (PALE, BLUE)
        out += [text(x + w / 2, 28, st["name"], 14, weight="bold", colour=edge), boxed(x, 40, w, st["text"], 13, fill, edge, least=tall)[0]]
        if i < n - 1:
            y = 40 + tall / 2
            out += [line(x + w + 3, y, x + w + gap - 9, y), f'<polygon points="{x+w+gap-10:.1f},{y-6:.1f} {x+w+gap-10:.1f},{y+6:.1f} {x+w+gap-2:.1f},{y:.1f}" fill="{MUTED}"/>']
    return 40 + tall + 18, out


def carry(s):
    out, y, w = [text(140, 28, s["left"], 15, weight="bold"), text(500, 28, s["right"], 15, weight="bold")], 42, 230
    for a, b, ok in s["rows"]:
        h = max(height(w, a, 13, 9), height(w, b, 13, 9))
        fill, edge = ("#ecfdf5", GREEN) if ok else ("#f3f4f6", "#9ca3af")
        out += [boxed(25, y, w, a, 13, fill, edge, pad=9, least=h)[0], boxed(385, y, w, b, 13, fill, edge, pad=9, least=h)[0],
                line(259, y + h / 2, 381, y + h / 2, edge, 2, "" if ok else "3 6"),
                text(320, y + h / 2 - 6, "carries over" if ok else "stays behind", 12, colour=edge if ok else MUTED)]
        y += h + 9
    return y + 8, out


def beats(s):
    """`lines` is filled in by build.py from the unit's `scan` rows: [[syllable, strong], ...] a line."""
    out, y = [], 20
    for row in s["lines"]:
        slot = (W - 40) / len(row)
        for i, (syllable, strong) in enumerate(row):
            x = 20 + slot * (i + .5)
            out += [f'<circle cx="{x:.1f}" cy="{y + 12}" r="{9 if strong else 4}" fill="{AMBER if strong else "#9ca3af"}"/>',
                    text(x, y + 42, syllable, 13.5, weight="bold" if strong else "normal")]
        y += 66
    return y, out


def shape(s):
    out, y, n = [], 18, 1
    for g in s["groups"]:
        top = y
        for _ in range(g["lines"]):
            out += [text(34, y + 9, n, 11, "end", MUTED), f'<rect x="44" y="{y}" width="230" height="10" rx="4" fill="{AMBER if g.get("mark") else BLUE}" fill-opacity="0.55"/>']
            y, n = y + 17, n + 1
        out.append(line(288, top + 2, 288, y - 9, AMBER if g.get("mark") else BLUE, 3))
        rows = rows_of(g["note"], 310, 13.5)
        for j, r in enumerate(rows):
            out.append(text(302, (top + y - 7) / 2 + 5 - (len(rows) - 1) * 8.5 + j * 17, r, 13.5, "start"))
        y += 13
    return y + 4, out


def timeline(s):
    n, out = len(s["events"]), [line(30, 60, W - 30, 60, INK, 2)]
    w = (W - 30) / n
    tall = 0
    for i, e in enumerate(s["events"]):
        x = 15 + w * (i + .5)
        out += [f'<circle cx="{x:.1f}" cy="60" r="7" fill="{AMBER if e.get("mark") else BLUE}"/>', text(x, 40, e["when"], 15, weight="bold")]
        rows = rows_of(e["what"], w - 12, 13)
        tall = max(tall, len(rows))
        out += [text(x, 88 + j * 17, r, 13) for j, r in enumerate(rows)]
    return 88 + tall * 17 + 8, out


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
        names = rows_of(row["name"], left - 16, 13)
        h = max([height(slot - 6, c.lstrip("*!"), size, 9) for c in row["cells"]] + [len(names) * 17 + 10, 34])
        for j, r in enumerate(names):
            out.append(text(10, y + h / 2 - len(names) * 8.5 + 13 + j * 17, r, 13, "start", weight="bold"))
        for i, cell in enumerate(row["cells"]):
            fill, edge = {"*": ("#ecfdf5", GREEN), "!": ("#fffbeb", AMBER)}.get(cell[0], ("#f3f4f6", "#d1d5db"))
            out.append(boxed(left + slot * i + 3, y, slot - 6, cell.lstrip("*!"), size, fill, edge, pad=9, least=h)[0])
        y += h + 7
    return y + 10, out


KINDS = {"nest": nest, "arc": arc, "carry": carry, "beats": beats, "shape": shape, "timeline": timeline, "grid": grid}


def words_in(spec):
    """Every word that a drawing prints, so its quotes can be checked too."""
    out = []
    def walk(v):
        if isinstance(v, str):
            out.append(v)
        elif isinstance(v, dict):
            [walk(x) for k, x in v.items() if k not in ("kind", "scan")]
        elif isinstance(v, list):
            [walk(x) for x in v]
    walk(spec)
    return "\n".join(out)


def draw(spec):
    h, parts = KINDS[spec["kind"]](spec)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h:.0f}" width="{W}" height="{h:.0f}" role="img" '
            f'aria-label="{html.escape(spec["caption"], quote=True)}"><rect width="{W}" height="{h:.0f}" rx="12" fill="#ffffff"/>'
            + "".join(parts) + "</svg>\n")
