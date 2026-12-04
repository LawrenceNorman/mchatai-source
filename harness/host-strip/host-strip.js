/* BEGIN mchatai-host-strip v1 */
/*
 * The host strip (2026-12-04): ONE small row of 32px round icon buttons that holds everything the HOST adds to a
 * mini-app page (the leaderboard trophy, the fallback sound button). Canonical copy: harness/host-strip/host-strip.js.
 * Copies live inside harness/preview/leaderboard-preview-bridge.js and harness/gates/audio-calm-snippet.js;
 * `python3 harness/host-strip/sync.py` rewrites them, `--check` fails when one has drifted.
 *
 * Where it goes, in order:
 *   1. Into the page's own visible  <div data-mchatai-host-slot></div>  (the designated slot a builder leaves at the
 *      end of its top bar; wisdom rule u-host-slot). Several screens may each carry one: the visible one wins.
 *   2. Otherwise fixed, in the first spot that covers nothing: along the top from the right, down the right edge,
 *      down the left edge, along the bottom. "Nothing" = no button, link, input, slider, no painted text, no small
 *      tile or icon, no other host chrome. Large canvases/images count as free only when nothing else is; on a
 *      screen dense enough that every spot touches something, a spot over a tile or picture but clear of text and
 *      controls will do, and after that one clear of controls.
 *   3. Nowhere clear of controls: the spot overlapping them least, dimmed until hovered.
 * Re-placed on resize, on screen changes (class/hidden/style mutations; plain text updates are ignored) and a few
 * times after load, and only moved when its spot stops being free.
 */
(function () {
  if (window.__mchataiHostStrip) return;
  var STRIP_ID = "__mchatai-host-strip__";
  var INTERACTIVE = /^(BUTTON|A|INPUT|SELECT|TEXTAREA|LABEL|SUMMARY|OPTION)$/;
  var MEDIA = /^(CANVAS|IMG|SVG|VIDEO|PICTURE|IFRAME)$/i;
  var ROLES = /^(button|link|slider|tab|checkbox|radio|switch|menuitem|textbox|spinbutton|combobox|option)$/;
  var strip = null, placed = "", spot = null, lastRun = 0, pending = 0;

  function ensure() {
    if (strip) return strip;
    strip = document.createElement("div");
    strip.id = STRIP_ID;
    strip.setAttribute("data-mchatai-chrome", "");
    strip.setAttribute("role", "toolbar");
    strip.setAttribute("aria-label", "mChatAI");
    strip.style.cssText = "display:flex;flex-direction:row;align-items:center;gap:6px;z-index:2147483000;pointer-events:auto;transition:opacity .2s ease;";
    strip.addEventListener("mouseenter", function () { strip.style.opacity = "1"; });
    strip.addEventListener("mouseleave", function () { if (placed === "dim") strip.style.opacity = "0.55"; });
    return strip;
  }

  function button(svg, label) {
    var b = document.createElement("button");
    b.type = "button";
    b.setAttribute("aria-label", label);
    b.title = label;
    b.innerHTML = svg;
    b.style.cssText = "width:32px;height:32px;flex:0 0 32px;margin:0;padding:0;border-radius:999px;display:flex;align-items:center;justify-content:center;background:rgba(20,20,28,.82);color:#ffd54a;border:1px solid rgba(255,213,74,.4);box-shadow:0 2px 6px rgba(0,0,0,.25);cursor:pointer;line-height:0;-webkit-tap-highlight-color:transparent;";
    return b;
  }

  function shown(el) { return !!el && el.getClientRects().length > 0 && getComputedStyle(el).visibility !== "hidden"; }

  function visibleSlot() {
    var s = document.querySelectorAll("[data-mchatai-host-slot]");
    for (var i = 0; i < s.length; i++) if (shown(s[i])) return s[i];
    return null;
  }

  // Every box the strip must not cover. level 0: everything, large canvases/images too; level 1: large media are
  // fair game; level 2: only controls, text and host chrome (tiles and pictures are fair game); level 3: only
  // controls and host chrome (a screen so dense that every spot touches text).
  function obstacles(level) {
    var strict = level === 0, controlsOnly = level === 3, textToo = level === 2;
    var out = [], vwA = innerWidth * innerHeight, all = document.body ? document.body.getElementsByTagName("*") : [];
    var n = Math.min(all.length, 4000);
    for (var i = 0; i < n; i++) {
      var e = all[i];
      if (strip && (e === strip || strip.contains(e))) continue;
      if (e.tagName === "SCRIPT" || e.tagName === "STYLE" || e.tagName === "TEMPLATE") continue;
      var rects = e.getClientRects();
      if (!rects.length) continue;
      var r = e.getBoundingClientRect();
      if (r.width < 1 || r.height < 1 || r.bottom < 0 || r.right < 0 || r.top > innerHeight || r.left > innerWidth) continue;
      var cs = getComputedStyle(e);
      if (cs.visibility === "hidden" || +cs.opacity < 0.05) continue;
      var tag = e.tagName.toUpperCase(), role = e.getAttribute("role"), area = r.width * r.height;
      if (INTERACTIVE.test(tag) || (role && ROLES.test(role)) || e.hasAttribute("onclick") || e.isContentEditable ||
          e.hasAttribute("data-mchatai-chrome") || /^_*mchatai/i.test(e.id || "")) { out.push(r); continue; }
      if (controlsOnly) continue;
      if (MEDIA.test(tag) || e.ownerSVGElement) { if (e.ownerSVGElement || textToo) continue; if (strict || area < vwA * 0.4) out.push(r); continue; }
      for (var t = e.firstChild; t; t = t.nextSibling) {
        if (t.nodeType === 3 && /\S/.test(t.nodeValue)) {
          var rg = document.createRange(); rg.selectNodeContents(t);
          var tr = rg.getClientRects();
          for (var k = 0; k < tr.length; k++) if (tr[k].width > 0) out.push(tr[k]);
        }
      }
      if (!textToo && area < vwA * 0.3) {
        var bg = /rgba?\(([^)]+)\)/.exec(cs.backgroundColor), p = bg ? bg[1].split(",") : null;
        if (cs.backgroundImage !== "none" || (p && (p.length < 4 || +p[3] > 0.05)) ||
            (parseFloat(cs.borderTopWidth) > 0 && cs.borderTopStyle !== "none" && cs.borderTopColor.indexOf("0)") < 0)) out.push(r);
      }
    }
    return out;
  }

  function overlap(x, y, w, h, obs) {
    var a = 0;
    for (var i = 0; i < obs.length; i++) {
      var o = obs[i], ix = Math.min(x + w, o.right) - Math.max(x, o.left), iy = Math.min(y + h, o.bottom) - Math.max(y, o.top);
      if (ix > 0 && iy > 0) a += ix * iy;
    }
    return a;
  }

  function free(x, y, w, h, obs) {
    var m = 3;
    for (var i = 0; i < obs.length; i++) {
      var o = obs[i];
      if (x - m < o.right && x + w + m > o.left && y - m < o.bottom && y + h + m > o.top) return false;
    }
    return true;
  }

  function candidates(w, h) {
    var W = innerWidth, H = innerHeight, e = 8, st = 8, c = [], x, y;
    for (x = W - e - w; x >= W * 0.45; x -= st) c.push([x, e]);                    // along the top, from the right
    for (y = e + st; y <= H - e - h; y += st) c.push([W - e - w, y]);              // down the right edge
    for (y = e; y <= H - e - h; y += st) c.push([e, y]);                           // down the left edge
    for (x = W - e - w; x >= e; x -= st) c.push([x, H - e - h]);                   // along the bottom
    return c;
  }

  function fixAt(x, y, dim) {
    var s = ensure();
    if (s.parentNode !== document.body) document.body.appendChild(s);
    s.style.position = "fixed"; s.style.left = Math.round(x) + "px"; s.style.top = Math.round(y) + "px";
    s.style.right = "auto"; s.style.bottom = "auto"; s.style.margin = "0";
    s.style.opacity = dim ? "0.55" : "1";
    placed = dim ? "dim" : "fixed"; spot = [x, y];
  }

  function place() {
    pending = 0; lastRun = Date.now();
    if (!document.body) return;
    var s = ensure();
    if (!s.children.length) { if (s.parentNode) s.parentNode.removeChild(s); placed = ""; return; }
    var sl = visibleSlot();
    if (sl) {
      if (s.parentNode !== sl) sl.appendChild(s);
      s.style.position = "static"; s.style.left = s.style.top = s.style.right = s.style.bottom = "auto"; s.style.opacity = "1";
      placed = "slot"; spot = null; return;
    }
    if (s.parentNode !== document.body) { s.style.position = "fixed"; s.style.left = "-9999px"; s.style.top = "0"; document.body.appendChild(s); }
    var w = s.offsetWidth || 32, h = s.offsetHeight || 32, c = candidates(w, h), obs;
    for (var pass = 0; pass < 4; pass++) {
      obs = obstacles(pass);
      if (spot && placed === "fixed" && free(spot[0], spot[1], w, h, obs) && spot[0] + w <= innerWidth && spot[1] + h <= innerHeight) return;
      for (var i = 0; i < c.length; i++) if (free(c[i][0], c[i][1], w, h, obs)) { fixAt(c[i][0], c[i][1], false); return; }
    }
    var best = [innerWidth - 8 - w, 8], least = Infinity;            // obs = controls only, from the last pass
    for (var j = 0; j < c.length; j++) { var a = overlap(c[j][0], c[j][1], w, h, obs); if (a < least) { least = a; best = c[j]; } }
    fixAt(best[0], best[1], true);
  }

  function schedule(ms) {
    if (pending) return;
    var wait = Math.max(ms || 0, 400 - (Date.now() - lastRun));
    pending = setTimeout(place, Math.max(0, wait));
  }

  function boot() {
    [0, 300, 1200, 3000].forEach(function (t) { setTimeout(function () { schedule(0); }, t); });
    addEventListener("resize", function () { schedule(0); });
    addEventListener("orientationchange", function () { schedule(0); });
    addEventListener("load", function () { schedule(0); });
    try {
      new MutationObserver(function (list) {
        for (var i = 0; i < list.length; i++) {
          var m = list[i], t = m.target;
          if (strip && (t === strip || strip.contains(t))) continue;
          if (m.type === "childList") {
            var structural = false, nodes = [].slice.call(m.addedNodes).concat([].slice.call(m.removedNodes));
            for (var j = 0; j < nodes.length; j++) if (nodes[j].nodeType === 1 && nodes[j] !== strip) { structural = true; break; }
            if (!structural) continue;   // a score or timer text update, not a screen change
          }
          schedule(0); return;
        }
      }).observe(document.body, { subtree: true, childList: true, attributes: true, attributeFilter: ["class", "hidden", "style", "open"] });
    } catch (e) {}
  }

  var booted = false;
  window.__mchataiHostStrip = {
    // Nothing runs until the first add(): a page that never gets host chrome pays nothing.
    add: function (el, order) {
      el.style.order = String(order || 0); ensure().appendChild(el);
      if (!booted) { booted = true; if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot); else boot(); }
      schedule(0); return el;
    },
    remove: function (el) { if (el && el.parentNode === strip) strip.removeChild(el); schedule(0); },
    button: button,
    place: function () { schedule(0); },
    state: function () { return { placed: placed, spot: spot, el: strip }; }
  };
})();
/* END mchatai-host-strip v1 */
