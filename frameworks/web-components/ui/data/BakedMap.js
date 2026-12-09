// BakedMap — a street-and-water map drawn on a canvas from a basemap baked into the page. No tiles, no keys,
// nothing fetched from a map service: works on pages whose policy allows only their own files (mchatai.com /u/).
//
// Why this exists: Seattle Landmarks drew its map this way (scripts/tools/landmark-corpus/pipeline/build_web_html.py)
// and Seattle Events needed the same map for "where is it" (2026-12-04). This is that renderer, made reusable:
// any page with places can show them without sending people out to a maps app.
//
// The basemap is the packed JSON `build_basemap.py` writes (OpenStreetMap streets and water, ODbL):
//   { "b": [S, W, N, E], "streets": [{ "c": 1|2|3, "n": name, "g": packed }], "water": [{ "c": 0|1, "g": packed }],
//     "hoods": [{ "n": name, "r": [[[lon, lat], ...]] }] }
//   packed = [lat0*1e5, lon0*1e5, dlat, dlon, ...]; street class 1 = motorway..primary, 2 = secondary/tertiary,
//   3 = residential; water c 1 = coastline (drawn as a line), 0 = a lake or river area (filled).
//   Bake one:  build_basemap.py --bbox S,W,N,E --out geo.json --roads motorway,trunk,primary,secondary --merge
//
// Usage:
//   usage: bring in { BakedMap } from the path ../../ui/data/BakedMap.js
//   const map = new BakedMap(containerEl, { theme: "auto", dot: "#0f7b6c", onTap: (dot) => open(dot.id) });
//   map.addGeo(await (await fetch("resources/region.json")).json());   // layers draw in the order added
//   map.setDots([{ id: "e1", lat: 47.6135, lon: -122.3318 }, ...]);
//   map.select("e1"); map.show(47.6135, -122.3318, BakedMap.STREET);  // or map.fit() to all dots
//
// The container gets the canvas, + / − / fit buttons and the OpenStreetMap credit; give it a height in CSS.
// Pan by dragging, pinch or scroll to zoom, double-click to zoom in, tap a dot for onTap(dot, dotsHere):
// dotsHere is every dot under the finger, nearest first (places often hold several: one venue, many events).

const BM_STYLE_ID = "mchatai-baked-map-styles";
const BM_CSS = `
.mchatai-baked-map{position:relative;overflow:hidden;border-radius:inherit;touch-action:none;user-select:none;-webkit-user-select:none}
.mchatai-baked-map canvas{display:block;width:100%;height:100%;cursor:grab}
.mchatai-baked-map canvas:active{cursor:grabbing}
.mchatai-baked-map .bm-ctl{position:absolute;right:8px;top:8px;display:flex;flex-direction:column;gap:6px}
.mchatai-baked-map .bm-ctl button{width:34px;height:34px;border-radius:9px;border:0;font:600 18px/1 system-ui,sans-serif;cursor:pointer;
  display:flex;align-items:center;justify-content:center;box-shadow:0 1px 3px rgba(0,0,0,.25)}
.mchatai-baked-map .bm-ctl button:focus-visible{outline:2px solid currentColor;outline-offset:2px}
.mchatai-baked-map .bm-credit{position:absolute;left:8px;bottom:6px;font:10px/1.2 system-ui,sans-serif;opacity:.75;pointer-events:none}
`;

const PALETTES = {
  dark: { bg: "#12181a", water: "#1a3d4b", road: ["", "#616b65", "#4a544f", "#333c39"], label: "#97a09a", halo: "rgba(18,24,26,.9)",
          hood: "rgba(150,165,158,.6)", dotRing: "rgba(18,24,26,.85)", sel: "#d98a70", btn: "#1f2a2d", btnInk: "#dfe6e2", credit: "#8a9a94" },
  light: { bg: "#efebe3", water: "#a9cbe0", road: ["", "#ffffff", "#ffffff", "#fbfaf7"], casing: ["", "#d7cfbf", "#e0d9cc", ""],
           label: "#5e6066", halo: "rgba(255,255,255,.95)", hood: "rgba(90,95,105,.55)", dotRing: "#ffffff", sel: "#c2410c",
           btn: "#ffffff", btnInk: "#2b2d33", credit: "#6b6d73" },
};

const mercY = (lat) => { const p = lat * Math.PI / 180; return Math.log(Math.tan(Math.PI / 4 + p / 2)); };
const mercX = (lon) => lon * Math.PI / 180;

function unpack(g) {
  const out = []; let la = g[0], lo = g[1];
  out.push([mercX(lo / 1e5), mercY(la / 1e5)]);
  for (let i = 2; i < g.length; i += 2) { la += g[i]; lo += g[i + 1]; out.push([mercX(lo / 1e5), mercY(la / 1e5)]); }
  return out;
}
function withBox(o) {
  let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  for (const [a, b] of o.pts) { if (a < x0) x0 = a; if (a > x1) x1 = a; if (b < y0) y0 = b; if (b > y1) y1 = b; }
  o.bb = [x0, y0, x1, y1]; return o;
}

export class BakedMap {
  static STREET = 900000;     // a scale (px per radian) at which a block or two fills a phone-width map
  static CITY = 160000;

  constructor(container, opts = {}) {
    if (!document.getElementById(BM_STYLE_ID)) {
      const st = document.createElement("style"); st.id = BM_STYLE_ID; st.textContent = BM_CSS; document.head.appendChild(st);
    }
    this.opts = Object.assign({ theme: "auto", dot: "#0f7b6c", controls: true, onTap: null, credit: true }, opts);
    this.el = container; container.classList.add("mchatai-baked-map");
    this.cv = document.createElement("canvas"); container.appendChild(this.cv);
    this.water = []; this.streets = []; this.hoods = []; this.dots = []; this.sel = null; this.hot = [];
    this.view = { cx: mercX(-122.335), cy: mercY(47.61), s: BakedMap.CITY };
    const mq = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
    this.pal = () => PALETTES[this.opts.theme === "auto" ? (mq && mq.matches ? "dark" : "light") : this.opts.theme] || PALETTES.light;
    if (mq && mq.addEventListener) mq.addEventListener("change", () => { this.styleChrome(); this.draw(); });
    if (this.opts.controls) {
      const c = document.createElement("div"); c.className = "bm-ctl";
      const b = (label, aria, fn) => { const x = document.createElement("button"); x.type = "button"; x.textContent = label;
        x.setAttribute("aria-label", aria); x.addEventListener("click", (e) => { e.stopPropagation(); fn(); }); c.appendChild(x); return x; };
      b("+", "Zoom in", () => this.zoomBy(1.6)); b("−", "Zoom out", () => this.zoomBy(1 / 1.6));
      if (this.opts.fitButton !== false) b("⤢", "Show all", () => this.fit());
      container.appendChild(c); this.ctl = c;
    }
    if (this.opts.credit) {
      const cr = document.createElement("div"); cr.className = "bm-credit"; cr.textContent = "Streets & water © OpenStreetMap contributors";
      container.appendChild(cr); this.creditEl = cr;
    }
    this.styleChrome();
    this.wire();
    this.ro = window.ResizeObserver ? new ResizeObserver(() => this.draw()) : null;
    if (this.ro) this.ro.observe(container); else window.addEventListener("resize", () => this.draw());
  }

  styleChrome() {
    const p = this.pal();
    this.el.style.background = p.bg;
    if (this.ctl) this.ctl.querySelectorAll("button").forEach((x) => { x.style.background = p.btn; x.style.color = p.btnInk; });
    if (this.creditEl) this.creditEl.style.color = p.credit;
  }

  addGeo(geo) {
    (geo.water || []).forEach((w) => this.water.push(withBox({ cl: w.c || 0, pts: unpack(w.g) })));
    (geo.streets || []).forEach((t) => this.streets.push(withBox({ cl: t.c, n: t.n || "", pts: unpack(t.g) })));
    (geo.hoods || []).forEach((h) => {
      const ring = ((h.r && h.r[0]) || []).map((c) => [mercX(c[0]), mercY(c[1])]);
      if (ring.length) this.hoods.push({ n: h.n, ring });
    });
    this.draw();
  }

  setDots(dots) { this.dots = dots.filter((d) => d.lat != null && d.lon != null); this.draw(); }
  select(id) { this.sel = id; this.draw(); }
  show(lat, lon, s) { this.view = { cx: mercX(lon), cy: mercY(lat), s: this.clampS(s || this.view.s) }; this.draw(); }

  fit(dots, pad = 36) {
    const pts = (dots || this.dots).filter((d) => d.lat != null);
    const r = this.cv.getBoundingClientRect();
    if (!pts.length || r.width < 2) return;
    if (pts.length === 1) return this.show(pts[0].lat, pts[0].lon, BakedMap.STREET / 2);
    const xs = pts.map((p) => mercX(p.lon)), ys = pts.map((p) => mercY(p.lat));
    const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
    const s = Math.min((r.width - 2 * pad) / Math.max(x1 - x0, 1e-6), (r.height - 2 * pad) / Math.max(y1 - y0, 1e-6));
    this.view = { cx: (x0 + x1) / 2, cy: (y0 + y1) / 2, s: this.clampS(s) };
    this.draw();
  }

  clampS(v) { return Math.max(20000, Math.min(9000000, v)); }
  zoomBy(f, clx, cly) {
    const r = this.cv.getBoundingClientRect(), v = this.view;
    const px = clx == null ? 0 : clx - r.left - r.width / 2, py = cly == null ? 0 : cly - r.top - r.height / 2;
    const s0 = v.s, s1 = this.clampS(s0 * f);
    v.cx = v.cx + px / s0 - px / s1; v.cy = v.cy - py / s0 + py / s1; v.s = s1;
    this.draw();
  }

  draw() {
    if (this.raf) return;
    this.raf = requestAnimationFrame(() => { this.raf = 0; this.paint(); });
  }

  paint() {
    const cv = this.cv, r = cv.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return;
    const d = Math.min(window.devicePixelRatio || 1, 2.5);
    const W = Math.round(r.width * d), H = Math.round(r.height * d);
    if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
    const ctx = cv.getContext("2d"), p = this.pal();
    ctx.setTransform(d, 0, 0, d, 0, 0);
    const w = r.width, h = r.height, { s, cx, cy } = this.view, hw = w / 2, hh = h / 2;
    const X = (x) => (x - cx) * s + hw, Y = (y) => hh - (y - cy) * s;
    const vx0 = cx - (hw + 40) / s, vx1 = cx + (hw + 40) / s, vy0 = cy - (hh + 40) / s, vy1 = cy + (hh + 40) / s;
    const near = (b) => !(b[2] < vx0 || b[0] > vx1 || b[3] < vy0 || b[1] > vy1);
    const path = (q) => { ctx.moveTo(X(q[0][0]), Y(q[0][1])); for (let j = 1; j < q.length; j++) ctx.lineTo(X(q[j][0]), Y(q[j][1])); };

    ctx.fillStyle = p.bg; ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = p.water;
    for (const o of this.water) {
      if (o.cl === 1 || o.pts.length < 3 || !near(o.bb)) continue;
      ctx.beginPath(); path(o.pts); ctx.closePath(); ctx.fill();
    }
    ctx.strokeStyle = p.water; ctx.lineWidth = Math.min(9, 2.2 + s / 420000); ctx.lineCap = "round"; ctx.lineJoin = "round";
    ctx.beginPath();
    for (const o of this.water) if (o.cl === 1 && near(o.bb)) path(o.pts);
    ctx.stroke();

    if (s < 620000 && s > 90000 && w > 260) {
      ctx.font = "500 11px system-ui,-apple-system,sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
      const used = [];
      for (const o of this.hoods) {
        let ax = 0, ay = 0; for (const q of o.ring) { ax += q[0]; ay += q[1]; }
        const hx = X(ax / o.ring.length), hy = Y(ay / o.ring.length);
        if (hx < 40 || hx > w - 40 || hy < 14 || hy > h - 14) continue;
        if (used.some((u) => Math.abs(u[0] - hx) < (w < 700 ? 110 : 70) && Math.abs(u[1] - hy) < 18)) continue;
        used.push([hx, hy]);
        ctx.strokeStyle = p.halo; ctx.lineWidth = 3; ctx.lineJoin = "round"; ctx.strokeText(o.n, hx, hy);
        ctx.fillStyle = p.hood; ctx.fillText(o.n, hx, hy);
      }
    }

    const widths = (cl) => cl === 1 ? Math.min(5, 1.1 + s / 620000) : cl === 2 ? Math.min(3.2, 0.85 + s / 900000) : Math.min(2.2, 0.55 + s / 1400000);
    for (const pass of (p.casing ? ["casing", "road"] : ["road"])) {
      for (const cl of [3, 2, 1]) {
        if (cl === 3 && s < 620000) continue;
        if (cl === 2 && s < 190000) continue;
        const col = pass === "casing" ? p.casing[cl] : p.road[cl];
        if (!col) continue;
        ctx.strokeStyle = col; ctx.lineWidth = widths(cl) + (pass === "casing" ? 1.6 : 0);
        ctx.lineCap = "round"; ctx.lineJoin = "round"; ctx.beginPath();
        for (const t of this.streets) if (t.cl === cl && near(t.bb)) path(t.pts);
        ctx.stroke();
      }
    }

    if (s > 260000) {
      ctx.font = "500 10.5px system-ui,-apple-system,sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
      const lu = [], seen = {}; let cap = 0;
      const taken = (x, y, ww) => lu.some((u) => Math.abs(u[0] - x) < (u[2] + ww) / 2 + 14 && Math.abs(u[1] - y) < 15);
      for (const t of this.streets) {
        if (cap >= 40) break;
        if (!t.n || !near(t.bb) || (t.cl === 3 && s < 1000000) || (t.cl === 2 && s < 380000) || seen[t.n] > 1) continue;
        const q = t.pts; let best = -1, bl = 0;
        for (let j = 0; j < q.length - 1; j++) {
          const ax = X(q[j][0]), ay = Y(q[j][1]), bx = X(q[j + 1][0]), by = Y(q[j + 1][1]);
          if ((ax < 0 && bx < 0) || (ax > w && bx > w) || (ay < 0 && by < 0) || (ay > h && by > h)) continue;
          const L = Math.hypot(bx - ax, by - ay); if (L > bl) { bl = L; best = j; }
        }
        if (best < 0 || bl < 58) continue;
        const x1 = X(q[best][0]), y1 = Y(q[best][1]), x2 = X(q[best + 1][0]), y2 = Y(q[best + 1][1]);
        const mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
        if (mx < 24 || mx > w - 24 || my < 14 || my > h - 14) continue;
        const tw = ctx.measureText(t.n).width;
        if (tw > bl - 10 || taken(mx, my, tw)) continue;
        let ang = Math.atan2(y2 - y1, x2 - x1);
        if (ang > Math.PI / 2) ang -= Math.PI; if (ang < -Math.PI / 2) ang += Math.PI;
        ctx.save(); ctx.translate(mx, my); ctx.rotate(ang);
        ctx.strokeStyle = p.halo; ctx.lineWidth = 3; ctx.lineJoin = "round"; ctx.strokeText(t.n, 0, 0);
        ctx.fillStyle = p.label; ctx.fillText(t.n, 0, 0); ctx.restore();
        lu.push([mx, my, tw]); seen[t.n] = (seen[t.n] || 0) + 1; cap++;
      }
    }

    this.hot = [];
    let selDot = null;
    for (const q of this.dots) {
      const x = X(mercX(q.lon)), y = Y(mercY(q.lat));
      if (x < -20 || x > w + 20 || y < -20 || y > h + 20) continue;
      this.hot.push([x, y, q]);
      if (q.id === this.sel) { selDot = [x, y]; continue; }
      ctx.beginPath(); ctx.arc(x, y, 5, 0, 6.284); ctx.fillStyle = q.color || this.opts.dot; ctx.fill();
      ctx.lineWidth = 1.8; ctx.strokeStyle = p.dotRing; ctx.stroke();
    }
    if (selDot) {
      const [x, y] = selDot;
      ctx.beginPath(); ctx.arc(x, y, 15, 0, 6.284); ctx.fillStyle = p.sel; ctx.globalAlpha = 0.18; ctx.fill(); ctx.globalAlpha = 1;
      ctx.beginPath(); ctx.arc(x, y, 8, 0, 6.284); ctx.fillStyle = p.sel; ctx.fill();
      ctx.lineWidth = 2.6; ctx.strokeStyle = p.dotRing; ctx.stroke();
    }
    if (!this.streets.length && !this.water.length) {
      ctx.fillStyle = p.credit; ctx.font = "12px system-ui,sans-serif"; ctx.textAlign = "center"; ctx.fillText("Loading map…", w / 2, h / 2);
    }
  }

  wire() {
    const cv = this.cv, pts = new Map();
    let last = null, moved = false;
    const snap = () => ({ a: [...pts.values()], v: Object.assign({}, this.view) });
    cv.addEventListener("pointerdown", (e) => { cv.setPointerCapture(e.pointerId); pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); last = snap(); moved = false; });
    cv.addEventListener("pointermove", (e) => {
      if (!pts.has(e.pointerId) || !last) return;
      pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
      const a = [...pts.values()], v = this.view;
      if (a.length === 1 && last.a.length === 1) {
        const dx = a[0].x - last.a[0].x, dy = a[0].y - last.a[0].y;
        if (Math.abs(dx) + Math.abs(dy) > 4) moved = true;
        v.cx = last.v.cx - dx / last.v.s; v.cy = last.v.cy + dy / last.v.s; v.s = last.v.s;
        this.draw();
      } else if (a.length >= 2 && last.a.length >= 2) {
        moved = true;
        const d0 = Math.hypot(last.a[0].x - last.a[1].x, last.a[0].y - last.a[1].y) || 1;
        const d1 = Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y) || 1;
        v.cx = last.v.cx; v.cy = last.v.cy; v.s = this.clampS(last.v.s * (d1 / d0));
        this.draw();
      }
    });
    ["pointerup", "pointercancel"].forEach((t) => cv.addEventListener(t, (e) => { pts.delete(e.pointerId); last = snap(); }));
    cv.addEventListener("wheel", (e) => { e.preventDefault(); this.zoomBy(e.deltaY > 0 ? 1 / 1.18 : 1.18, e.clientX, e.clientY); }, { passive: false });
    cv.addEventListener("dblclick", (e) => { e.preventDefault(); this.zoomBy(1.8, e.clientX, e.clientY); });
    cv.addEventListener("click", (e) => {
      if (moved || !this.opts.onTap) return;
      const r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
      const here = this.hot.map((o) => [(o[0] - x) ** 2 + (o[1] - y) ** 2, o[2]]).filter((o) => o[0] < 22 * 22)
        .sort((a, b) => a[0] - b[0]).map((o) => o[1]);
      if (here.length) this.opts.onTap(here[0], here);
    });
  }

  destroy() { if (this.ro) this.ro.disconnect(); this.el.innerHTML = ""; this.el.classList.remove("mchatai-baked-map"); }
}
