Add sound effects to this game using the web-components addon recipe `recipe.with-sound-effects`{{recipeNote}}. Import `AudioManager` from `../../resources/AudioManager.js` and `MuteToggle` from `../../ui/MuteToggle.js`. Instantiate `const audio = new AudioManager()` when the page loads (it unlocks itself on the first tap, so nothing plays before one) and mount the sound button where EVERY screen shows it, title and finale included: `MuteToggle.mount(<the game's top bar>, { audio })` renders it inline (end that bar with an empty `<div data-mchatai-host-slot></div>` for the platform's icons); a game with no bar uses `MuteToggle.mount(document.body, { audio })`, which adds a small top-right bar carrying the button and the slot. Short effects only: no looping background bed, drone or music (wisdom u-audio-quiet-at-rest). Wire the existing game events:

  - on score increment: `audio.sfx('score')`
  - on collision / death: `audio.sfx('hit')`
  - on game over: `audio.sfx('gameover')`
  - on level up: `audio.sfx('levelup')`

Add `recipe.with-sound-effects` to the marker `addons` array, and include `resources.audio-manager` + `ui.mute-toggle` in the marker `components` array. Persist mute state to localStorage so the player's choice survives reloads (AudioManager handles this automatically). Preserve ALL existing game behavior — sound is purely additive. If the existing game already has audio (look for `new Audio`, `AudioContext`, `.play()`), STOP and report "already-sonified" rather than layering AudioManager on top.
