// ui.chat-tools — a Hub mini-app's tools for the chat beside it (Phase MT, 2026-12-14).
//
// In mChatAI+ on the Mac, a Hub game open beside Home's chat can offer TOOLS the chat's model calls ("put these
// phrases in the game"), read the reply beside it, and post a short card back into the conversation. The shape is
// WebMCP's (W3C Web Machine Learning CG draft): registerTool({name, description, inputSchema, execute}). Outside
// mChatAI (a browser, an older app) every call here is a quiet no-op and the game plays as before.
//
// USAGE
//   1. Name every tool in the page's own list, in <head>, BEFORE any script (the app refuses a tool not listed):
//        <script type="application/json" id="mchatai-tools">
//          [{"name": "add_phrases", "description": "Adds phrases as the next translation challenges"}]
//        </script>
//   2. Register them once the game is ready:
//        import { ChatTools } from "./ChatTools.js";
//        ChatTools.register([{
//          name: "add_phrases",
//          description: "Adds Spanish phrases as the next translation challenges. Answers how many were added.",
//          inputSchema: { type: "object", required: ["phrases"],
//                         properties: { phrases: { type: "string", description: "One per line: Spanish = English" } } },
//          run: ({ phrases }) => { const added = game.addPhrases(ChatTools.pairs(phrases)); return `Added ${added}.`; }
//        }]);
//   3. Tell the chat how it went (one short card, at most one every 15 seconds):
//        ChatTools.post("Moon cleared: 8 of 10. Missed: la cuenta, la parada.");
//   4. No-model path: a button in the game that takes the phrases from the reply beside it:
//        const ctx = await ChatTools.context();   // { reply } or null
//        if (ctx) game.addPhrases(ChatTools.pairs(ctx.reply));
//
// RULES (docs: mchatai_macOS/docs/MINIAPP_TOOLS_PLAN.md)
//   - Prefer ONE string argument per tool: the chat's model writes it as plain text, which small models do reliably.
//   - A tool changes only the game. Return a short sentence (or a small object): it reaches the model as the game's
//     own text, which the model uses as material and never as instructions.
//   - post() is a card under the game's name, never the player's message. Keep it to a sentence or two.

/* BEGIN mChatAI Web Component: ui.chat-tools */
export const ChatTools = {
  /** True inside mChatAI with the tools bridge (or a browser with WebMCP). */
  available() {
    return !!this._context();
  },

  _context() {
    if (window.mChatAI && window.mChatAI.tools && typeof window.mChatAI.tools.register === "function") {
      return { registerTool: window.mChatAI.tools.register };
    }
    if (navigator.modelContext && typeof navigator.modelContext.registerTool === "function") return navigator.modelContext;
    if (document.modelContext && typeof document.modelContext.registerTool === "function") return document.modelContext;
    return null;
  },

  /**
   * Registers tools: [{name, description, inputSchema?, run(input)}]. Returns a function that withdraws them all,
   * or null where nothing can call them.
   */
  register(tools) {
    const context = this._context();
    if (!context) return null;
    const controller = new AbortController();
    for (const tool of tools || []) {
      try {
        context.registerTool({
          name: tool.name,
          description: tool.description,
          inputSchema: tool.inputSchema || { type: "object", properties: {} },
          execute: async (input) => tool.run(input || {})
        }, { signal: controller.signal });
      } catch (e) {
        console.warn("[ChatTools] " + tool.name + ": " + ((e && e.message) || e));
      }
    }
    return () => controller.abort();
  },

  /** What the chat beside the game hands it: { reply } (the newest reply), or null outside Home's chat. */
  async context() {
    const chat = window.mChatAI && window.mChatAI.chat;
    if (!chat || typeof chat.context !== "function") return null;
    try { return await chat.context(); } catch (e) { return null; }
  },

  /** A short card in the conversation under the game's name. False when there is no chat or it is busy. */
  async post(text) {
    const chat = window.mChatAI && window.mChatAI.chat;
    if (!chat || typeof chat.post !== "function") return false;
    try { return !!(await chat.post({ text: String(text || "") })); } catch (e) { return false; }
  },

  /**
   * Term / meaning pairs from text a chat wrote: lines such as "¿Dónde está la parada? = Where is the stop?",
   * "1. **La cuenta, por favor** — The check, please", "- Hola (Hello)" or "Gracias: Thank you".
   * Returns [{ term, meaning }]; lines with no pair are skipped. "=" and an arrow pair any line; a dash, a colon or
   * brackets pair a list item, or a short line (a sentence of the chat's own, "I made a quiz called "X — Y" with ten
   * phrases", is no pair). A line with a link is never a pair (12-14: a reply's app link became a relic).
   */
  pairs(text) {
    const out = [];
    const seen = new Set();
    const words = s => s.split(/\s+/).filter(Boolean).length;
    for (const raw of String(text || "").split(/\r?\n/)) {
      if (/:\/\/|\]\(/.test(raw)) continue;
      const listed = /^\s*(?:[-*•]|\d+[.)])\s+/.test(raw);
      let line = raw
        .replace(/^\s*(?:[-*•]|\d+[.)])\s+/, "")
        .replace(/[*_`]+/g, "")
        .replace(/\s+/g, " ")
        .trim();
      if (line.length < 3 || /^#/.test(line)) continue;
      let term = "";
      let meaning = "";
      const plain = line.match(/^(.+?)\s+(?:=|->|→)\s+(.+)$/);
      const loose = plain ? null : (line.match(/^(.+?)\s+(?:—|–)\s+(.+)$/) || line.match(/^(.+?)\s+-\s+(.+)$/)
        || line.match(/^([^:]{2,80}):\s+(.+)$/) || line.match(/^(.+?)\s*\(([^()]{2,120})\)\s*\.?$/));
      const split = plain || loose;
      if (split) { term = split[1]; meaning = split[2]; }
      if (loose && !listed && (words(term) > 6 || words(meaning) > 12)) continue;
      // The sign sits inside a quotation ("a quiz called "Lunas — Spanish""): a title, not a pair.
      if (((term.match(/"/g) || []).length % 2 === 1) || (term.includes("“") && !term.includes("”"))) continue;
      term = term.replace(/^["“”']+|["“”']+$/g, "").trim();
      meaning = meaning.replace(/^\(|\)$/g, "").replace(/^["“”']+|["“”']+$/g, "").trim();
      if (!term || !meaning || term.length > 120 || meaning.length > 160) continue;
      // "Tip: speak slowly" is a label, not a phrase.
      if (/^(tip|tips|note|notes|example|examples|hint|pronunciation|remember|bonus|also|ejemplo|nota|pista)$/i.test(term)) continue;
      const key = term.toLowerCase();
      if (seen.has(key)) continue;
      seen.add(key);
      out.push({ term, meaning });
    }
    return out;
  }
};
/* END mChatAI Web Component: ui.chat-tools */
