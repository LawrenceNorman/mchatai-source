/*
 * leaderboard-preview-bridge.js  (Phase LB-PREVIEW, 2026-07-10)
 *
 * DEV-ONLY preview layer for the hub leaderboard. The REAL leaderboard is
 * server-injected by mchataiweb serveUserProject at serve time (the trophy pill,
 * top-scores panel, game-over rank card, and window.mChatAI.leaderboard DOM-polling
 * auto-submit). macOS never injects that (RULE #1), so in LOCAL preview a correctly-
 * built game (meta tag + score element + "Game Over" text, no bespoke board) shows
 * NOTHING  -  which reads as "the leaderboard didn't get added." This bridge closes
 * that verifiability gap: it replays the server bridge's behavior against a LOCAL
 * mock (localStorage), clearly labeled PREVIEW, so an author can SEE the leaderboard
 * work before publishing. It never talks to the real backend and never ships to the
 * hub (the hub uses the real server bridge).
 *
 * Self-gating: activates only when the app declares a leaderboard (meta tag) or has a
 * score element the server bridge would read. No-op for everything else.
 *
 * 2026-12-04: the trophy is an icon (no "Leaderboard" label) in the HOST STRIP: inside the page's
 * own <div data-mchatai-host-slot> when it has one, otherwise in a spot that covers none of the
 * game's buttons or text. The old fixed top:10px right:10px pill sat on top of games' own
 * controls (Gatebreak's sound button, Fast Forward's ♪ and ?), so they could not be found.
 * The strip block below is generated: edit harness/host-strip/host-strip.js and run sync.py.
 * When the host has a frame of its own (window.__mchataiHostFrame, harness/preview/host-frame.js), the
 * trophy goes in THAT bar instead and nothing is drawn in the page; the strip is the fallback.
 */
(function () {
  "use strict";
  // This file is a development aid for LOCAL Harness artifacts. A host may
  // keep its WKUserScript configuration while browsing an external link in
  // the same web view, so content-shape detection alone is not a sufficient
  // boundary: ordinary sites can also contain #score or *score* classes.
  var previewProtocol = window.location.protocol;
  var previewOrigin = window.location.origin;
  var isLocalFile = previewProtocol === "file:";
  var isHarnessHTML = previewProtocol === "about:" &&
    (previewOrigin === "null" || previewOrigin === "");
  if (!isLocalFile && !isHarnessHTML) return;

  if (window.__mchataiPreviewLeaderboard) return;      // idempotent
  window.__mchataiPreviewLeaderboard = true;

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

  var GAME_OVER_RE = /(game\s*over|you\s*(win|won|lose|lost|died)|you\s*reached|final\s*score|victory|defeat|caught|you\s*escaped|time'?s?\s*up)/i;
  var SCORE_SELECTORS = ["[data-mchatai-score]", "#final-score", "#finalScore", "#score", "#points"];

  function boot() {
    var meta = document.querySelector('meta[name="mchatai-leaderboard-mode"]');
    var mode = (meta && meta.getAttribute("content")) || "default"; // default|winstreak|fastest|fewest-moves
    var scoreEl = firstScoreEl();
    // Only activate for games that actually declare/expose a leaderboard signal.
    if (!meta && !scoreEl) return;

    var key = "__mchatai_preview_lb__" + (location.pathname || "app") + "|" + (document.title || "");
    var lowerBetter = (mode === "fastest" || mode === "fewest-moves");
    var lastOver = false;

    injectStyles();
    var pill = injectPill();
    pollLoop();

    function firstScoreEl() {
      for (var i = 0; i < SCORE_SELECTORS.length; i++) {
        var el = document.querySelector(SCORE_SELECTORS[i]);
        if (el) return el;
      }
      // substring fallback (id/class contains 'score')
      var cands = document.querySelectorAll('[id*="core"],[class*="core"]');
      for (var j = 0; j < cands.length; j++) {
        if (/score/i.test(cands[j].id + " " + cands[j].className)) return cands[j];
      }
      return null;
    }

    function readScore() {
      var el = firstScoreEl();
      if (!el) return null;
      var raw = (el.getAttribute && el.getAttribute("data-mchatai-score")) || el.textContent || "";
      var m = String(raw).replace(/,/g, "").match(/-?\d+(\.\d+)?/);
      return m ? parseFloat(m[0]) : null;
    }

    function load() { try { return JSON.parse(localStorage.getItem(key) || "[]"); } catch (_) { return []; } }
    function save(a) { try { localStorage.setItem(key, JSON.stringify(a.slice(0, 20))); } catch (_) {} }

    function record(score) {
      var rows = load();
      rows.push({ score: score, at: Date.now() });
      rows.sort(function (a, b) { return lowerBetter ? a.score - b.score : b.score - a.score; });
      save(rows);
      var rank = rows.findIndex(function (r) { return r.at === rows[rows.length - 1].at; });
      // recompute rank of THIS score deterministically
      rank = 1;
      for (var i = 0; i < rows.length; i++) {
        if (lowerBetter ? rows[i].score < score : rows[i].score > score) rank++;
      }
      return { rows: rows, rank: rank, total: rows.length };
    }

    function pollLoop() {
      setInterval(function () {
        var over = GAME_OVER_RE.test(visibleText());
        if (over && !lastOver) onGameOver();
        lastOver = over;
      }, 800);
    }

    function visibleText() {
      // Only text that is actually shown (skip display:none panels).
      var t = "";
      var overlays = document.querySelectorAll("body *");
      for (var i = 0; i < overlays.length && i < 4000; i++) {
        var e = overlays[i];
        if (e.children.length === 0 && e.offsetParent !== null) t += " " + (e.textContent || "");
      }
      return t;
    }

    function onGameOver() {
      var score = readScore();
      if (score === null || isNaN(score)) score = 0;
      var res = record(score);
      showPanel(score, res.rank, res.total, res.rows);
    }

    // ---- UI ----
    function injectPill() {
      function browse() {
        var rows = load();
        showPanel(rows.length ? rows[0].score : null, rows.length ? 1 : 0, rows.length, rows, true);
      }
      // A host with a frame (mChatAI+ 1.09+) draws the trophy in its own bar above the page: nothing is
      // painted over the game. harness/preview/host-frame.js.
      if (window.__mchataiHostFrame) { window.__mchataiHostFrame.offer("leaderboard", browse); return null; }
      var TROPHY ='<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display:block"><path d="M8 21h8"/><path d="M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0V4z"/><path d="M17 4h3v3a3 3 0 0 1-3 3"/><path d="M7 4H4v3a3 3 0 0 0 3 3"/></svg>';
      var b = window.__mchataiHostStrip.button(TROPHY, "Leaderboard");
      b.className = "mch-lb-pill";
      b.title = "Leaderboard (local preview). Real scores appear when you publish.";
      b.addEventListener("click", browse);
      return window.__mchataiHostStrip.add(b, 2);
    }

    function showPanel(score, rank, total, rows, browseOnly) {
      var old = document.querySelector(".mch-lb-panel");
      if (old) old.remove();
      var wrap = document.createElement("div");
      wrap.className = "mch-lb-panel";
      var list = rows.slice(0, 5).map(function (r, i) {
        var me = (!browseOnly && r.score === score && i + 1 === rank);
        return '<li' + (me ? ' class="me"' : "") + '><b>' + (i + 1) + "</b>" +
          fmt(r.score) + "</li>";
      }).join("");
      wrap.innerHTML =
        '<div class="mch-lb-head">🏆 Leaderboard <span class="mch-lb-tag">PREVIEW</span></div>' +
        (browseOnly ? "" : '<div class="mch-lb-you">Your score: <b>' + fmt(score) + "</b> &middot; rank <b>#" + rank + "</b> of " + total + "</div>") +
        '<ol class="mch-lb-list">' + (list || "<li>No scores yet  -  finish a game.</li>") + "</ol>" +
        '<div class="mch-lb-note">Local preview only. When you <b>Publish</b> &amp; sign in at mchatai.com, real player scores show here.</div>' +
        '<button class="mch-lb-close" type="button">Close</button>';
      wrap.querySelector(".mch-lb-close").addEventListener("click", function () { wrap.remove(); });
      document.body.appendChild(wrap);
    }

    function fmt(s) {
      if (s === null || s === undefined) return "-";
      if (mode === "fastest" && s > 0) { var m = Math.floor(s / 60), sec = (s % 60).toFixed(2); return " " + (m ? m + ":" + (sec < 10 ? "0" : "") : "") + sec + "s"; }
      return " " + s;
    }

    function injectStyles() {
      var css = document.createElement("style");
      css.textContent =
        ".mch-lb-panel{position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);z-index:2147483001;min-width:260px;max-width:340px;background:rgba(18,18,26,.97);color:#eee;border:1px solid rgba(255,213,74,.35);border-radius:14px;padding:18px 20px;font:14px system-ui,sans-serif;box-shadow:0 12px 40px rgba(0,0,0,.6)}" +
        ".mch-lb-head{font-size:18px;font-weight:700;margin-bottom:10px;display:flex;align-items:center;gap:8px}" +
        ".mch-lb-tag{font-size:10px;letter-spacing:.08em;background:#ffd54a;color:#111;border-radius:4px;padding:2px 6px;font-weight:800}" +
        ".mch-lb-you{margin-bottom:10px;color:#ffd54a}" +
        ".mch-lb-list{list-style:none;margin:0 0 10px;padding:0;font-variant-numeric:tabular-nums}" +
        ".mch-lb-list li{display:flex;gap:10px;padding:4px 0;border-bottom:1px solid rgba(255,255,255,.06)}" +
        ".mch-lb-list li b{color:#ffd54a;min-width:20px}" +
        ".mch-lb-list li.me{color:#8fffb0}" +
        ".mch-lb-note{font-size:11px;color:#9aa;line-height:1.5;margin-bottom:12px}" +
        ".mch-lb-close{width:100%;background:#2a2a38;color:#eee;border:0;border-radius:8px;padding:8px;cursor:pointer;font:600 13px system-ui}";
      document.head.appendChild(css);
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
