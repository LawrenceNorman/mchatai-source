// The page's own clipSentences: whole sentences, and never a cut inside a web address or a number.
//   node miniapps/on-device-chat/tools/test_clip.mjs
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
const page = readFileSync(new URL("../index.html", import.meta.url), "utf8");
const source = page.match(/function clipSentences\(text, max\) \{[\s\S]*?\n\}/)[0];
const clip = new Function(source + "; return clipSentences;")();
const help = "Open Chat. Pick Foundation. Type. Press Return. It runs on your Mac. More details are at mchatai.com/docs.";
assert.equal(clip(help, 6), help);
assert.equal(clip(help + " And more. Again.", 6), help);
assert.equal(clip("It costs 3.50 a day. Over a year that adds up! Really? Yes.", 2), "It costs 3.50 a day. Over a year that adds up!");
assert.equal(clip('He said "Wait." Then he left. Gone.', 2), 'He said "Wait." Then he left.');
assert.equal(clip("One line\nTwo lines. Three", 5), "One line\nTwo lines. Three");
assert.equal(clip("Hola. (Hello.) ¿Qué tal? (How are you?) Bien.", 2), "Hola. (Hello.)");
console.log("clip ok");
