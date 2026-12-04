// ui.mute-toggle — small mute/unmute button for mini-app games that use
// AudioManager. v0.1 ships alongside recipe.with-sound-effects (Phase 1C
// of the enhancement-offers framework, 2026-05-12).
//
// USAGE
//   import { AudioManager } from "../resources/AudioManager.js";
//   import { MuteToggle } from "./MuteToggle.js";
//   const audio = new AudioManager();
//   MuteToggle.mount(document.querySelector("#hud"), { audio });   // inline, in the game's own bar
//   MuteToggle.mount(document.body, { audio });                     // no bar: a fixed top-right bar
//
// v0.2 (2026-12-04): the platform puts its own icons (the leaderboard trophy, a
// fallback speaker button) into an empty <div data-mchatai-host-slot> (wisdom
// u-host-slot). Mounted into a bar, the button renders inline and the game ends
// that bar with the slot. Mounted on document.body, it renders a small fixed
// bar at the top right holding the button AND the slot, so the trophy sits
// beside it instead of on top of it. Before, the button floated at top:12px
// right:12px, the same corner as the trophy, and the two covered each other.
// Touch target 44px (cli-project-context rule 11). Persists mute state via
// AudioManager.setMuted (which writes localStorage).

/* BEGIN mChatAI Web Component: ui.mute-toggle */
export const MuteToggle = {
  mount(host, { audio, position } = {}) {
    if (!host || !audio) return null;
    const existing = host.querySelector('[data-mchatai-mute-toggle="1"]');
    if (existing) return existing;

    const btn = document.createElement("button");
    btn.dataset.mchataiMuteToggle = "1";
    btn.type = "button";
    btn.setAttribute("aria-label", audio.isMuted() ? "Unmute sound" : "Mute sound");
    btn.style.cssText = [
      "width:44px",
      "height:44px",
      "flex:0 0 44px",
      "border-radius:50%",
      "border:none",
      "background:rgba(15,23,42,0.75)",
      "color:#fff",
      "cursor:pointer",
      "display:flex",
      "align-items:center",
      "justify-content:center",
      "font-size:18px",
      "line-height:1",
      "padding:0",
      "user-select:none",
      "transition:background 0.15s ease, transform 0.1s ease",
      "box-shadow:0 1px 3px rgba(0,0,0,0.3)"
    ].join(";");

    const render = () => {
      btn.textContent = audio.isMuted() ? "🔇" : "🔊";
      btn.setAttribute("aria-pressed", audio.isMuted() ? "true" : "false");
      btn.setAttribute("aria-label", audio.isMuted() ? "Unmute sound" : "Mute sound");
    };
    render();

    btn.addEventListener("click", () => {
      audio.toggleMuted();
      // The first click on iOS Safari is the user-gesture that unlocks
      // AudioContext — play a tiny click so the user gets immediate
      // feedback that audio works.
      if (!audio.isMuted()) {
        try { audio.sfx("click"); } catch (_) {}
      }
      render();
    });
    btn.addEventListener("mouseenter", () => { btn.style.background = "rgba(15,23,42,0.92)"; });
    btn.addEventListener("mouseleave", () => { btn.style.background = "rgba(15,23,42,0.75)"; });

    const floating = host === document.body || host === document.documentElement;
    if (!floating) {
      host.appendChild(btn);
      return btn;
    }
    // No bar of the game's own: a fixed top-right bar with the button and the host slot.
    const bar = document.createElement("div");
    bar.dataset.mchataiSoundBar = "1";
    bar.style.cssText = [
      "position:fixed",
      position?.top ? `top:${position.top}` : "top:max(8px, env(safe-area-inset-top))",
      position?.right ? `right:${position.right}` : "right:max(8px, env(safe-area-inset-right))",
      "z-index:9999",
      "display:flex",
      "align-items:center",
      "gap:6px"
    ].join(";");
    const slot = document.createElement("div");
    slot.setAttribute("data-mchatai-host-slot", "");
    slot.style.cssText = "display:flex;align-items:center;gap:6px;min-height:36px";
    bar.appendChild(btn);
    bar.appendChild(slot);
    host.appendChild(bar);
    return btn;
  }
};
/* END mChatAI Web Component: ui.mute-toggle */
