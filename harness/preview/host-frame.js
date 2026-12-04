/*
 * host-frame.js  (2026-12-04): the page side of the HOST FRAME.
 *
 * Lawrence, 4 Dec: the floating "Leaderboard" pill kept landing on top of games' own buttons, and
 * asked for a way to handle host chrome that always lands well. The answer: the host's buttons live
 * in the host's own frame (the native bar above the page in mChatAI+), never painted over the game.
 * This file is how a page tells that frame what to show, and how the frame reaches back in.
 *
 * Loaded by a host that HAS a frame, at document start, right after the host sets
 *     window.__mchataiHostFrameCaps = { v: 1, mute: <bool: the frame can mute the whole page> }
 * Without that object (an older app, or a surface with no bar) this file does nothing, and the page
 * keeps the in-page fallback (harness/host-strip/host-strip.js).
 *
 * Page -> host:  webkit.messageHandlers.mChatAI.postMessage({method: "host.chrome", args: state})
 *                state = { leaderboard: bool, audio: bool }, sent whole on every change (and once, empty,
 *                at load, so a reload clears the bar).
 *                - leaderboard: something on the page called __mchataiHostFrame.offer("leaderboard", open)
 *                  (harness/preview/leaderboard-preview-bridge.js does).
 *                - audio: the page has sent sound toward the speakers (WebAudio to a destination, or a
 *                  media element played). The host shows its speaker only then.
 * Host -> page:  window.__mchataiHostFrame.act("leaderboard")  runs the offered handler.
 * Muting is the HOST's (WebKit's page mute), so it covers WebAudio and <audio> in every game, old or new.
 */
(function () {
  "use strict";
  var caps = window.__mchataiHostFrameCaps;
  if (!caps || window.__mchataiHostFrame) return;

  var state = { leaderboard: false, audio: false }, handlers = {}, sent = "";

  function post() {
    var s = JSON.stringify(state);
    if (s === sent) return;
    sent = s;
    try {
      var p = window.webkit.messageHandlers.mChatAI.postMessage({ method: "host.chrome", args: state });
      if (p && p.catch) p.catch(function () {});
    } catch (e) {}
  }
  function set(k, v) { if (state[k] !== v) { state[k] = v; post(); } }
  function heard() { if (!state.audio) set("audio", true); }

  // Sound detection: observe only; every call goes straight through to the original.
  try {
    var connect = AudioNode.prototype.connect;
    AudioNode.prototype.connect = function (dest) {
      if (!state.audio && typeof AudioDestinationNode !== "undefined" && dest instanceof AudioDestinationNode) heard();
      return connect.apply(this, arguments);
    };
  } catch (e) {}
  try {
    var play = HTMLMediaElement.prototype.play;
    HTMLMediaElement.prototype.play = function () { heard(); return play.apply(this, arguments); };
    document.addEventListener("play", heard, true);   // <audio autoplay> never calls play()
  } catch (e) {}

  window.__mchataiHostFrame = {
    caps: caps,
    offer: function (name, fn) { handlers[name] = fn; set(name, true); },
    withdraw: function (name) { delete handlers[name]; set(name, false); },
    act: function (name) {
      var fn = handlers[name];
      if (!fn) return false;
      try { fn(); } catch (e) {}
      return true;
    },
    state: function () { return JSON.parse(JSON.stringify(state)); }
  };
  post();
})();
