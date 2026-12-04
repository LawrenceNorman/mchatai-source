// LiveRoom - put a room of phones behind any mini-app, game or deck page.
//
// The page is the HOST'S screen. It shows a join code and a QR code; people
// open mchatai.com/join on their own phones (no app, no account) and answer.
// The page asks questions and reads the tallies: a game lets the class vote
// on each choice, a quiz night keeps score, a deck turns a slide into a poll.
//
// NO-OP SAFE: every method resolves to null (and render* returns null) when
// `window.mChatAI.live` is absent - a local preview, the app's offline
// player, a page not yet published. Callers never branch on availability and
// never need try/catch. Read LiveRoom.lastError to tell the person why.
//
// Usage:
//   import { LiveRoom } from "../../ui/LiveRoom.js";
//   const room = await LiveRoom.start({ title: "Fast Forward", audience: "class" });
//   if (room) LiveRoom.renderJoinCard("#join");
//   const pick = await LiveRoom.vote("Save it or spend it?", ["Save", "Spend"], { seconds: 20 });
//   if (pick) applyChoice(pick.winner);    // null -> keep the on-screen buttons
//
// The whole host panel in one call (start, join card, live results, next):
//   LiveRoom.mount("#live", { title: "Quiz night", audience: "open", questions: [...] });
//
// Question shapes (the service validates and trims them):
//   { type: "choice", prompt, options: [2 to 8 strings] }
//   { type: "quiz",   prompt, options: [...], correct: 0, seconds: 60 }
//   { type: "words",  prompt, maxWords: 3 }                  a word cloud
//   { type: "scale",  prompt, min: 1, max: 5, lo: "Not at all", hi: "Very" }
//   { type: "text",   prompt }
//
// Nobody gives a name. scoreboard: true = a quiz scoreboard; each phone is given a
// made-up name ("Calm Panda") and may change it. review: true = typed answers wait
// for the host. audience: "class" = the strict word filter, names from the list only;
// "open" = adults, the lighter filter.
// A session holds up to 40 questions; starting one needs the host signed in
// to mchatai.com (the people who join never sign in).
//
// Bridge contract (mchatai.com adds it when the published page mentions
// mChatAI.live or imports this file):
//   window.mChatAI.live.start/ask/control/view/watch/end/leave/session/qr

const LIVEROOM_STYLE_ID = "mchatai-liveroom-styles";

const LIVEROOM_STYLE_CSS = `
.mchatai-live { font-family: inherit; color: inherit; --lv-bar: #338ced; --lv-good: #0aac23; --lv-line: rgba(148, 163, 184, 0.35); --lv-soft: rgba(148, 163, 184, 0.16); }
.mchatai-live button { font: inherit; padding: 10px 16px; border-radius: 10px; border: 1px solid var(--lv-line); background: transparent; color: inherit; cursor: pointer; min-height: 44px; }
.mchatai-live button.primary { background: #2563eb; border-color: #2563eb; color: #ffffff; font-weight: 700; }
.mchatai-live button:disabled { opacity: 0.5; cursor: default; }
.mchatai-live__join { display: flex; gap: 16px; align-items: center; flex-wrap: wrap; padding: 14px 16px; border: 1px solid var(--lv-line); border-radius: 14px; }
.mchatai-live__join canvas { border-radius: 8px; background: #ffffff; padding: 4px; }
.mchatai-live__where { font-size: 0.95em; opacity: 0.8; }
.mchatai-live__code { font-size: clamp(1.8rem, 6vw, 3rem); font-weight: 800; letter-spacing: 0.14em; font-variant-numeric: tabular-nums; line-height: 1.1; }
.mchatai-live__count { font-size: 0.9em; opacity: 0.8; }
.mchatai-live__prompt { font-size: 1.25em; font-weight: 700; margin: 12px 0 8px; }
.mchatai-live__rows { display: grid; gap: 8px; }
.mchatai-live__row { display: grid; grid-template-columns: minmax(6em, 14em) 1fr auto; gap: 10px; align-items: center; }
.mchatai-live__label { overflow-wrap: anywhere; }
.mchatai-live__track { height: 22px; border-radius: 4px; background: var(--lv-soft); overflow: hidden; }
.mchatai-live__fill { height: 100%; min-width: 2px; border-radius: 0 4px 4px 0; background: var(--lv-bar); transition: width 0.3s ease; }
.mchatai-live__fill.good { background: var(--lv-good); }
.mchatai-live__n { font-variant-numeric: tabular-nums; font-weight: 700; min-width: 2.5em; text-align: right; }
.mchatai-live__tag { font-size: 0.8em; font-weight: 700; color: var(--lv-good); margin-left: 6px; white-space: nowrap; }
.mchatai-live__cloud { display: flex; flex-wrap: wrap; gap: 6px 16px; align-items: baseline; justify-content: center; padding: 8px 0; }
.mchatai-live__cloud span { line-height: 1.1; font-weight: 700; overflow-wrap: anywhere; }
.mchatai-live__texts { display: grid; gap: 6px; margin: 0; padding: 0; list-style: none; }
.mchatai-live__texts li { padding: 8px 12px; border-radius: 10px; background: var(--lv-soft); overflow-wrap: anywhere; }
.mchatai-live__mean { font-size: 1.1em; font-weight: 700; margin-bottom: 6px; }
.mchatai-live__note { opacity: 0.75; font-size: 0.95em; margin-top: 10px; }
.mchatai-live__bar { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 12px; align-items: center; }
`.trim();

function liveRoomEnsureStyles() {
  if (typeof document === "undefined") return;
  if (document.getElementById(LIVEROOM_STYLE_ID)) return;
  const style = document.createElement("style");
  style.id = LIVEROOM_STYLE_ID;
  style.textContent = LIVEROOM_STYLE_CSS;
  document.head.appendChild(style);
}

function liveRoomBridge() {
  const b = globalThis?.window?.mChatAI?.live || null;
  return b && typeof b.start === "function" ? b : null;
}

function liveRoomTarget(target) {
  if (!target || typeof document === "undefined") return null;
  return typeof target === "string" ? document.querySelector(target) : target;
}

// Every text goes in through textContent: answers come from strangers' phones.
function liveRoomEl(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined && text !== null) node.textContent = String(text);
  return node;
}

function liveRoomWait(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function liveRoomTry(work) {
  const b = liveRoomBridge();
  if (!b) {
    LiveRoom.lastError = { code: "unavailable", message: "Live sessions work on the published page at mchatai.com" };
    return null;
  }
  try {
    const value = await work(b);
    LiveRoom.lastError = null;
    return value === undefined ? null : value;
  } catch (err) {
    LiveRoom.lastError = { code: (err && err.code) || "failed", message: (err && err.message) || "That did not work" };
    return null;
  }
}

/** Which option won a choice tally. A tie goes to the earlier option. */
export function liveRoomWinner(counts) {
  const list = Array.isArray(counts) ? counts : [];
  let winner = -1;
  let best = 0;
  let tie = false;
  list.forEach((c, i) => {
    if (c > best) { best = c; winner = i; tie = false; } else if (c === best && c > 0) { tie = true; }
  });
  return { winner, tie, total: list.reduce((a, c) => a + (c || 0), 0) };
}

export const LiveRoom = {
  /** Why the last call returned null: { code, message } or null. */
  lastError: null,

  /** True when this page can host a live session (published on mchatai.com). */
  isAvailable() {
    return !!liveRoomBridge();
  },

  /** The session this page is hosting: { code, joinUrl, joinAt } or null. */
  session() {
    const b = liveRoomBridge();
    try { return b ? b.session() : null; } catch (err) { return null; }
  },

  /**
   * Start a session, or pick up the one this page already hosts (a reload
   * keeps the room). Resolves to { code, joinUrl, joinAt } or null.
   * Call it from a tap: the first time, it may open the sign-in window.
   */
  async start(options = {}) {
    const existing = LiveRoom.session();
    if (existing && options.fresh !== true) return existing;
    return liveRoomTry((b) => b.start(options));
  },

  /** Ask one question now; phones show it at once. -> { qid, index } or null. */
  async ask(question) {
    return liveRoomTry((b) => b.ask(question));
  },

  /** Stop taking answers for the open question. */
  async close() { return liveRoomTry((b) => b.control("lock")); },
  /** Show the results on every phone (and the right answer of a quiz). */
  async reveal() { return liveRoomTry((b) => b.control("reveal")); },
  /** Show the scoreboard (quiz sessions). */
  async showScores() { return liveRoomTry((b) => b.control("scores")); },
  /** Open the next prepared question. */
  async next() { return liveRoomTry((b) => b.control("next")); },
  /** End the session for everyone. */
  async end() { return liveRoomTry((b) => b.end()); },

  /** What the host screen may show now: { state, results, pending?, scores? } or null. */
  async view() {
    return liveRoomTry((b) => b.view());
  },

  /**
   * Calls back with view() about once a second while the session runs, and
   * once with null if the session is gone (ended elsewhere, or timed out).
   * Returns a function that stops it. Without the bridge it never calls back.
   */
  watch(callback, ms) {
    const b = liveRoomBridge();
    if (!b || !LiveRoom.session()) return () => {};
    try {
      return b.watch((view, err) => {
        if (err) {
          LiveRoom.lastError = { code: err.code || "failed", message: err.message || "" };
          if (LiveRoom.session()) return;          // a dropped connection: the next tick tries again
          view = null;
        }
        try { callback(view); } catch (e) { if (typeof console !== "undefined") console.warn("[LiveRoom] watch callback failed", e); }
      }, ms);
    } catch (err) {
      return () => {};
    }
  },

  /**
   * Let the room choose. Asks a multiple-choice question, waits `seconds`
   * (default 20) or until everyone in the room has answered, closes it, shows
   * the result on the phones, and resolves to
   *   { winner, tie, counts, total }    winner is the option's index, -1 if nobody answered
   * or null when there is no session (keep your on-screen buttons as the fallback).
   * `onTick(secondsLeft, counts, total)` lets the page draw a countdown.
   */
  async vote(prompt, options, settings = {}) {
    if (!LiveRoom.session()) {
      LiveRoom.lastError = { code: "no_session", message: "Start a live session first" };
      return null;
    }
    const asked = await LiveRoom.ask({ type: "choice", prompt, options });
    if (!asked) return null;
    const seconds = Math.min(120, Math.max(5, Number(settings.seconds) || 20));
    const ends = Date.now() + seconds * 1000;
    let counts = options.map(() => 0);
    let total = 0;
    while (Date.now() < ends) {
      const view = await LiveRoom.view();
      if (view && view.results && Array.isArray(view.results.counts)) {
        counts = view.results.counts;
        total = view.results.n || 0;
        const people = (view.state && view.state.participants) || 0;
        if (settings.endWhenAllAnswered !== false && people > 0 && total >= people) break;
      }
      if (typeof settings.onTick === "function") {
        try { settings.onTick(Math.max(0, Math.ceil((ends - Date.now()) / 1000)), counts, total); } catch (e) { /* the page's drawing code */ }
      }
      await liveRoomWait(1000);
    }
    await LiveRoom.close();
    const last = await LiveRoom.view();
    if (last && last.results && Array.isArray(last.results.counts)) { counts = last.results.counts; total = last.results.n || 0; }
    if (settings.reveal !== false) await LiveRoom.reveal();
    const result = liveRoomWinner(counts);
    return { winner: result.winner, tie: result.tie, counts, total };
  },

  /**
   * The join card: where to go, the code, a QR code, how many are in.
   * Returns the DOM node (it keeps its count fresh until removed) or null.
   */
  renderJoinCard(target, options = {}) {
    const host = liveRoomTarget(target);
    const room = LiveRoom.session();
    if (!host || !room) return null;
    liveRoomEnsureStyles();
    const root = liveRoomEl("div", "mchatai-live mchatai-live__join");
    const words = liveRoomEl("div");
    words.appendChild(liveRoomEl("div", "mchatai-live__where", (options.label || "Join at") + " " + room.joinAt));
    words.appendChild(liveRoomEl("div", "mchatai-live__code", room.code));
    const count = liveRoomEl("div", "mchatai-live__count", "");
    words.appendChild(count);
    root.appendChild(words);
    host.appendChild(root);
    const b = liveRoomBridge();
    if (b && options.qr !== false) {
      b.qr(options.qrSize || 132).then((canvas) => {
        canvas.setAttribute("role", "img");
        canvas.setAttribute("aria-label", "QR code for " + room.joinUrl);
        root.insertBefore(canvas, words);
      }).catch(() => {});
    }
    const stop = LiveRoom.watch((view) => {
      if (!root.isConnected || !view) { stop(); return; }
      const n = (view.state && view.state.participants) || 0;
      count.textContent = n === 1 ? "1 person is in" : n + " people are in";
    }, 2500);
    return root;
  },

  /**
   * Draw one question's results. `results` is view().results. Bars show each
   * option's share of all answers. A QUIZ shows no tallies and no right
   * answer until you pass { reveal: true } (this is the screen the whole room
   * is looking at); then the right answer gets a tick and a word, not colour
   * alone. Returns the DOM node or null.
   */
  renderResults(target, question, results, options = {}) {
    const host = liveRoomTarget(target);
    if (!host || !question) return null;
    liveRoomEnsureStyles();
    const r = results || { n: 0 };
    const root = liveRoomEl("div", "mchatai-live");
    if (options.prompt !== false) root.appendChild(liveRoomEl("div", "mchatai-live__prompt", question.prompt));
    const total = r.n || 0;
    if (question.type === "choice" || question.type === "quiz" || question.type === "scale") {
      const labels = question.type === "scale"
        ? Array.from({ length: question.max - question.min + 1 }, (_, i) => String(question.min + i))
        : question.options;
      if (question.type === "scale" && r.mean !== null && r.mean !== undefined) {
        root.appendChild(liveRoomEl("div", "mchatai-live__mean", "Average " + r.mean + " of " + question.max));
      }
      const rows = liveRoomEl("div", "mchatai-live__rows");
      const sum = (r.counts || []).reduce((a, c) => a + (c || 0), 0) || 1;
      const secret = question.type === "quiz" && options.reveal !== true;
      labels.forEach((label, i) => {
        const c = secret ? 0 : (r.counts && r.counts[i]) || 0;
        const right = !secret && question.type === "quiz" && r.correct === i;
        const row = liveRoomEl("div", "mchatai-live__row");
        const name = liveRoomEl("div", "mchatai-live__label", label);
        if (right) name.appendChild(liveRoomEl("span", "mchatai-live__tag", "\u2713 Right answer"));
        const track = liveRoomEl("div", "mchatai-live__track");
        const fill = liveRoomEl("div", "mchatai-live__fill" + (right ? " good" : ""));
        fill.style.width = c ? Math.round((c / sum) * 100) + "%" : "0";
        if (!c) fill.style.minWidth = "0";
        track.appendChild(fill);
        row.appendChild(name);
        row.appendChild(track);
        row.appendChild(liveRoomEl("div", "mchatai-live__n", secret ? "" : c));
        rows.appendChild(row);
      });
      root.appendChild(rows);
    } else if (question.type === "words") {
      const words = r.words || [];
      const top = words.length ? words[0][1] : 1;
      const cloud = liveRoomEl("div", "mchatai-live__cloud");
      words.slice(0, options.maxWords || 60).forEach(([word, c]) => {
        const span = liveRoomEl("span", "", word);
        span.style.fontSize = (1 + 2.2 * Math.sqrt(c / top)).toFixed(2) + "em";
        span.title = c + (c === 1 ? " answer" : " answers");
        cloud.appendChild(span);
      });
      root.appendChild(cloud);
    } else {
      const list = liveRoomEl("ul", "mchatai-live__texts");
      (r.texts || []).slice(-(options.maxTexts || 20)).reverse().forEach((t) => list.appendChild(liveRoomEl("li", "", t)));
      root.appendChild(list);
    }
    const waiting = r.pending ? " \u00b7 " + r.pending + " waiting for you at mchatai.com/live" : "";
    root.appendChild(liveRoomEl("div", "mchatai-live__note", (total === 1 ? "1 answer" : total + " answers") + waiting));
    host.appendChild(root);
    return root;
  },

  /**
   * A whole host panel: a Start button, then the join card, the open
   * question's live results and one "next step" button. Enough for a quiz
   * night or a poll page with no other code. Returns { stop() } or null
   * when the bridge is absent (the target is left untouched).
   */
  mount(target, options = {}) {
    const host = liveRoomTarget(target);
    if (!host || !LiveRoom.isAvailable()) return null;
    liveRoomEnsureStyles();
    const root = liveRoomEl("div", "mchatai-live");
    const joinHost = liveRoomEl("div");
    const stage = liveRoomEl("div");
    const bar = liveRoomEl("div", "mchatai-live__bar");
    const note = liveRoomEl("div", "mchatai-live__note");
    root.appendChild(joinHost); root.appendChild(stage); root.appendChild(bar); root.appendChild(note);
    host.appendChild(root);
    let stopWatch = () => {};
    let lastKey = "";

    const say = () => { note.textContent = LiveRoom.lastError ? LiveRoom.lastError.message : ""; };
    const button = (label, primary, action) => {
      const b = liveRoomEl("button", primary ? "primary" : "", label);
      b.type = "button";
      b.addEventListener("click", async () => { b.disabled = true; await action(); say(); b.disabled = false; });
      return b;
    };

    const showEnded = () => {
      stopWatch();
      try { liveRoomBridge().leave(); } catch (e) { /* already gone */ }
      lastKey = "";
      joinHost.textContent = "";
      stage.textContent = "";
      bar.textContent = "";
      stage.appendChild(liveRoomEl("div", "mchatai-live__prompt", "The session has ended"));
      bar.appendChild(button(options.startLabel || "Start a live session", true, begin));
    };

    const draw = (view) => {
      if (!view || !view.state) { if (!LiveRoom.session()) showEnded(); return; }
      const s = view.state;
      if (s.phase === "ended") { showEnded(); return; }
      const key = [s.phase, s.index, JSON.stringify(view.results || {}), JSON.stringify(view.scores || [])].join("|");
      if (key === lastKey) return;
      lastKey = key;
      stage.textContent = "";
      bar.textContent = "";
      if (s.phase === "scores") {
        stage.appendChild(liveRoomEl("div", "mchatai-live__prompt", "Scores"));
        const rows = liveRoomEl("div", "mchatai-live__rows");
        (view.scores || []).forEach((p, i) => {
          const row = liveRoomEl("div", "mchatai-live__row");
          row.appendChild(liveRoomEl("div", "mchatai-live__label", (i + 1) + ". " + p.nick));
          row.appendChild(liveRoomEl("div"));
          row.appendChild(liveRoomEl("div", "mchatai-live__n", p.score));
          rows.appendChild(row);
        });
        stage.appendChild(rows);
      } else if (s.question && s.phase !== "lobby") {
        LiveRoom.renderResults(stage, s.question, view.results, { reveal: s.phase === "results" });
      } else {
        stage.appendChild(liveRoomEl("div", "mchatai-live__note", s.total ? "Ready when the room is." : "No questions yet."));
      }
      const last = s.index >= s.total - 1;
      if (s.phase === "lobby" && s.total) bar.appendChild(button("Start", true, () => liveRoomTry((b) => b.control("open"))));
      else if (s.phase === "open") bar.appendChild(button("Show results", true, LiveRoom.reveal));
      else if (s.phase === "locked") bar.appendChild(button("Show results", true, LiveRoom.reveal));
      else if (s.phase === "results" && !last) bar.appendChild(button("Next question", true, LiveRoom.next));
      else if (s.phase === "results" && last && s.scoreboard && (view.scores || []).length) bar.appendChild(button("Show scores", true, LiveRoom.showScores));   // nobody scored: no empty board
      bar.appendChild(button("End session", false, async () => { if (await LiveRoom.end()) showEnded(); }));
    };

    const run = () => {
      joinHost.textContent = "";
      LiveRoom.renderJoinCard(joinHost);
      stopWatch();
      lastKey = "";
      stopWatch = LiveRoom.watch(draw);
    };

    async function begin() {
      const room = await LiveRoom.start({ title: options.title, audience: options.audience, questions: options.questions, review: options.review, scoreboard: options.scoreboard, fresh: true });
      if (room) run();
    }

    if (LiveRoom.session()) run();
    else bar.appendChild(button(options.startLabel || "Start a live session", true, begin));

    return { stop() { stopWatch(); root.remove(); } };
  },
};
