/* mchatai output-gate audio-calm (2026-12-04)
 * Injected at the TOP of <head> by the install gate (harness/gates/reinvention-rules.json, rule "audio-calm") into a
 * GAME that makes sound. It travels inside the game's own HTML, so it holds on the Hub, iOS and the web too.
 * Lawrence, 4 Dec: a whooshing background bed ran through his whole demo of Fast Forward, and Gatebreak's and Fast
 * Forward's sound buttons were hidden under the leaderboard pill. "We just are not that good at background sounds."
 * Three guarantees, whatever the builder wrote (wisdom u-audio-* asks for the same; this is the deterministic floor):
 *
 *  1. A master mute. Every connection to a context's speakers goes through one gain per context, and every
 *     <audio>/<video> the page plays is tracked, so one switch silences everything (and is remembered).
 *  2. A way to reach it. When the current screen shows no sound control of the game's own, a speaker button joins
 *     the host strip (the page's <div data-mchatai-host-slot>, or a spot that covers nothing). While the host mute
 *     is on, the button always shows, so the sound can come back. In a host with a frame that mutes the page
 *     (window.__mchataiHostFrame.caps.mute, mChatAI+ 1.09+) the speaker is the frame's and none is drawn here.
 *  3. No background sound while nobody plays. A LOOPING source (AudioBufferSourceNode.loop, an oscillator still
 *     running after 3 s with no stop near, a looping <audio>) plays only while the player plays: up over 0.6 s on a
 *     tap, key or wheel, held 5 s after the last one, faded over 1.5 s; quiet when the page is hidden. One-shot
 *     effects are untouched. Exempt: <meta name="mchatai-audio" content="continuous"> (an app whose point is the
 *     sound) and Tone.js pages (music toys).
 * Idempotent: the rule's skipIfAny keys off __mchataiAudioCalm.
 */
(function () {
  if (window.__mchataiAudioCalm) return;
  window.__mchataiAudioCalm = true;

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

  var HOLD = 5000, UP = 0.6, DOWN = 1.5, DRONE_AFTER = 3000;
  var KEY = "__mchatai_host_mute__";
  // A host frame that mutes the page itself (mChatAI+ 1.09+: the speaker in the bar above the game,
  // harness/preview/host-frame.js) owns the switch: no speaker in the page, and an in-page mute left
  // from before is not applied, or the game would stay silent with no way back from inside it.
  var HF = window.__mchataiHostFrame, framed = !!(HF && HF.caps && HF.caps.mute);
  var muted = false; if (!framed) { try { muted = localStorage.getItem(KEY) === "1"; } catch (e) {} }
  var lastAct = -1e9, up = false, exemptCache = null;
  var ctxs = [], beds = [], medias = [];
  var masters = typeof WeakMap === "function" ? new WeakMap() : null;

  function now() { return (window.performance && performance.now) ? performance.now() : Date.now(); }
  function active() { return !document.hidden && now() - lastAct < HOLD; }
  function exempt() {
    if (exemptCache !== null) return exemptCache;
    var m = document.querySelector('meta[name="mchatai-audio"]');
    var ex = !!(m && /continuous/i.test(m.getAttribute("content") || "")) || !!window.Tone;
    if (document.readyState !== "loading") exemptCache = ex;   // settled once the head has been read
    return ex;
  }
  function ramp(param, ctx, v, secs) {
    try { var t = ctx.currentTime; param.cancelScheduledValues(t); param.setValueAtTime(param.value, t); param.linearRampToValueAtTime(v, t + secs); }
    catch (e) { param.value = v; }
  }

  // ---- 1 + 3: WebAudio ------------------------------------------------------------------------------
  var AN = window.AudioNode, ADN = window.AudioDestinationNode, AP = window.AudioParam;
  if (AN && ADN && masters) {
    var connect0 = AN.prototype.connect, disconnect0 = AN.prototype.disconnect;
    var live = function (c) { return !(window.OfflineAudioContext && c instanceof window.OfflineAudioContext); };
    var master = function (c) {
      var g = masters.get(c);
      if (!g) { g = c.createGain(); g.__mcMaster = true; g.gain.value = muted ? 0 : 1; connect0.call(g, c.destination); masters.set(c, g); ctxs.push(c); }
      return g;
    };
    var gateable = function (n) {
      return (window.AudioBufferSourceNode && n instanceof window.AudioBufferSourceNode) || (window.OscillatorNode && n instanceof window.OscillatorNode);
    };
    var gateOf = function (n) {
      if (!n.__mcGate) { var g = n.context.createGain(); connect0.call(n, g); n.__mcGate = g; }
      return n.__mcGate;
    };
    AN.prototype.connect = function (dest) {
      if (AP && dest instanceof AP) { this.__mcToParam = true; return connect0.apply(this, arguments); }   // modulation: untouched
      this.__mcToNode = true;
      (this.__mcOuts || (this.__mcOuts = [])).push(dest);
      var args = [].slice.call(arguments);
      if (dest instanceof ADN && live(dest.context) && !this.__mcMaster) args[0] = master(dest.context);
      if (gateable(this) && !exempt()) { connect0.apply(gateOf(this), args); return dest; }
      connect0.apply(this, args);
      return dest;
    };
    AN.prototype.disconnect = function (dest) {
      var args = [].slice.call(arguments);
      if (AP && dest instanceof AP) return disconnect0.apply(this, args);              // a param was connected directly
      if (dest instanceof ADN && masters.get(dest.context)) args[0] = masters.get(dest.context);
      return disconnect0.apply(this.__mcGate || this, args);
    };
    var bed = function (n) {
      if (n.__mcBed || !n.__mcGate || exempt()) return;
      n.__mcBed = true;
      var g = n.__mcGate; beds.push(g);
      try { g.gain.setValueAtTime(active() ? 1 : 0, n.context.currentTime); } catch (e) { g.gain.value = active() ? 1 : 0; }
      try { n.addEventListener("ended", function () { var i = beds.indexOf(g); if (i >= 0) beds.splice(i, 1); }); } catch (e) {}
    };
    if (window.AudioBufferSourceNode) {
      var bStart = window.AudioBufferSourceNode.prototype.start;
      window.AudioBufferSourceNode.prototype.start = function () { var r = bStart.apply(this, arguments); if (this.loop) bed(this); return r; };
    }
    if (window.OscillatorNode) {
      var oStart = window.OscillatorNode.prototype.start, oStop = window.OscillatorNode.prototype.stop;
      window.OscillatorNode.prototype.stop = function (when) { this.__mcStopAt = when || 0; return oStop.apply(this, arguments); };
      window.OscillatorNode.prototype.start = function () {
        var r = oStart.apply(this, arguments), o = this;
        setTimeout(function () {
          if (!o.__mcGate || (o.__mcStopAt !== undefined && o.__mcStopAt <= o.context.currentTime + 1)) return;
          // An LFO feeding a gain that only drives AudioParams is a modulator, not a sound: leave it alone.
          var outs = o.__mcOuts || [], mod = outs.length > 0;
          for (var i = 0; i < outs.length; i++) if (!(outs[i].__mcToParam && !outs[i].__mcToNode)) { mod = false; break; }
          if (!mod) bed(o);
        }, DRONE_AFTER);
        return r;
      };
    }
  }

  // ---- 1 + 3: <audio> / <video> ----------------------------------------------------------------------
  function applyMedia(el) { el.muted = !!(el.__mcOwnMuted || muted || el.__mcBedMuted); }
  function seeMedia(el) {
    if (!el || el.__mcSeen) return;
    el.__mcSeen = true; el.__mcOwnMuted = el.muted; medias.push(el);
    if (el.loop && !exempt() && !active()) el.__mcBedMuted = true;
    applyMedia(el);
  }
  var HME = window.HTMLMediaElement;
  if (HME) {
    var play0 = HME.prototype.play;
    HME.prototype.play = function () {
      seeMedia(this);
      if (this.loop && !exempt() && !active()) { this.__mcBedMuted = true; applyMedia(this); }
      return play0.apply(this, arguments);
    };
  }
  document.addEventListener("play", function (e) { var t = e.target; if (t && /^(AUDIO|VIDEO)$/.test(t.tagName)) { seeMedia(t); if (t.loop && !exempt() && !active()) { t.__mcBedMuted = true; applyMedia(t); } } }, true);

  // ---- 3: activity -----------------------------------------------------------------------------------
  function stir() {
    lastAct = now();
    if (up || document.hidden) return;
    up = true;
    for (var i = 0; i < beds.length; i++) ramp(beds[i].gain, beds[i].context, 1, UP);
    for (var j = 0; j < medias.length; j++) if (medias[j].__mcBedMuted) { medias[j].__mcBedMuted = false; applyMedia(medias[j]); }
  }
  function calm() {
    if (!up || active()) return;
    up = false;
    for (var i = 0; i < beds.length; i++) ramp(beds[i].gain, beds[i].context, 0, DOWN);
    for (var j = 0; j < medias.length; j++) { var el = medias[j]; if (el.loop && !el.paused && !exempt()) { el.__mcBedMuted = true; applyMedia(el); } }
  }
  ["pointerdown", "keydown", "touchstart", "wheel"].forEach(function (ev) { document.addEventListener(ev, stir, { capture: true, passive: true }); });
  document.addEventListener("mousemove", function () { if (document.pointerLockElement) stir(); }, { capture: true, passive: true });
  document.addEventListener("visibilitychange", calm);
  setInterval(calm, 250);

  // ---- 1 + 2: the switch and the button ----------------------------------------------------------------
  function setMuted(m) {
    muted = m;
    try { localStorage.setItem(KEY, m ? "1" : "0"); } catch (e) {}
    for (var i = 0; i < ctxs.length; i++) { var g = masters.get(ctxs[i]); if (g) ramp(g.gain, ctxs[i], m ? 0 : 1, 0.05); }
    for (var j = 0; j < medias.length; j++) applyMedia(medias[j]);
    render();
  }
  var ON = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display:block"><path d="M11 5 6 9H3v6h3l5 4V5z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.5 5.5a9 9 0 0 1 0 13"/></svg>';
  var OFF = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display:block"><path d="M11 5 6 9H3v6h3l5 4V5z"/><path d="m22 9-6 6"/><path d="m16 9 6 6"/></svg>';
  var btn = null;
  function render() {
    if (!btn) return;
    btn.innerHTML = muted ? OFF : ON;
    btn.setAttribute("aria-label", muted ? "Sound off (tap for sound)" : "Sound on (tap to mute)");
    btn.title = btn.getAttribute("aria-label");
    btn.setAttribute("aria-pressed", muted ? "true" : "false");
    btn.style.opacity = muted ? "0.8" : "1";
  }
  var TAGGED = "[data-mchatai-mute-toggle],[data-mchatai-sound-toggle],[data-mchatai-sound-control]";
  var WORD = /\b(sounds?|mute|unmute|muted|audio|music|volume|sfx)\b/i, IDWORD = /(sound|mute|audio|music|volume|sfx)/i;
  var GLYPH = /^(♪|♫|🔊|🔇|🔈|🔉|🎵|🎶|🔕)$/;
  function reachable(el) {
    var r = el.getBoundingClientRect();
    if (r.width < 4 || r.height < 4 || r.right <= 0 || r.bottom <= 0 || r.left >= innerWidth || r.top >= innerHeight) return false;
    var x = Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), y = Math.min(innerHeight - 1, Math.max(0, r.top + r.height / 2));
    var top = document.elementFromPoint(x, y);
    return !!top && (top === el || el.contains(top) || top.contains(el));
  }
  function ownControl() {
    var els = document.querySelectorAll(TAGGED + ',button,[role="button"],[role="switch"],input[type="checkbox"],input[type="range"]');
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      if (el.closest && el.closest("[data-mchatai-chrome]")) continue;
      var label = (el.getAttribute("aria-label") || "") + " " + (el.getAttribute("title") || "");
      var ids = (el.id || "") + " " + (typeof el.className === "string" ? el.className : "");
      var text = (el.textContent || "").trim();
      if ((el.matches && el.matches(TAGGED)) || WORD.test(label) || IDWORD.test(ids) || GLYPH.test(text) || (text.length < 24 && WORD.test(text))) {
        if (reachable(el)) return true;
      }
    }
    return false;
  }
  function tick() {
    var S = window.__mchataiHostStrip; if (framed || !S || !document.body) return;
    if (!btn) {
      btn = S.button(ON, "Sound on (tap to mute)");
      btn.setAttribute("data-mchatai-mute-toggle", "host");
      btn.addEventListener("click", function () { setMuted(!muted); });
      render();
    }
    var need = muted || !ownControl();
    if (need && !btn.parentNode) S.add(btn, 1);
    else if (!need && btn.parentNode) S.remove(btn);
  }
  function bootUI() { tick(); setInterval(tick, 1000); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { setTimeout(bootUI, 50); }); else setTimeout(bootUI, 50);

  window.__mchataiAudioCalmState = function () {
    return { muted: muted, framed: framed, up: up, active: active(), beds: beds.length, medias: medias.length, contexts: ctxs.length, exempt: exempt(), button: !!(btn && btn.parentNode),
      masterGains: ctxs.map(function (c) { var g = masters.get(c); return g ? +g.gain.value.toFixed(3) : null; }),
      bedGains: beds.map(function (g) { return +g.gain.value.toFixed(3); }) };
  };
})();
