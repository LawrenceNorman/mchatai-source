// test_profile_page.mjs — Phase PP: the chat page asking a pack's questions, in a real browser.
//
//   node miniapps/on-device-chat/tools/test_profile_page.mjs        (PROFILE_SHOTS=<dir> keeps screenshots)
//
// The app is replaced by a stand-in bridge (an on-device model that answers "Okay.", storage kept
// in the browser), so this proves the PAGE: one question at a time as chips, answers stored on the
// device and carried in the model's instructions, skip and "Don't ask me" for good, the list
// under More, "New person", and nothing at all for a pack that keeps nothing.
// Needs Playwright from the mchataiweb checkout beside this repo.

import assert from 'node:assert/strict';
import { mkdir, mkdtemp, readFile, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '../../..');
let chromium;
try { ({ chromium } = await import(pathToFileURL(path.resolve(ROOT, '../mchataiweb/node_modules/playwright/index.mjs')).href)); }
catch (e) { console.log('skipped: Playwright not found in ../mchataiweb/node_modules'); process.exit(0); }

const fixture = JSON.parse(await readFile(path.join(ROOT, 'personas/_tests/profile-fixture.json'), 'utf8'));
const template = await readFile(path.join(HERE, '../index.html'), 'utf8');
const OUT = process.env.PROFILE_SHOTS || null;
if (OUT) await mkdir(OUT, { recursive: true });
const dir = await mkdtemp(path.join(os.tmpdir(), 'profile-page-'));
const pageFor = async (name, extra) => {
  const pack = { id: name, name: 'Money Coach', tagline: 'A test pack', prompt: 'You are a kind money coach.', starters: ['What is a budget?'],
    surfaces: { chat: false, miniapp: true }, model: 'on-device-only', version: 1, profile: fixture.profile, ...extra };
  const html = template.replace(/(<script id="persona-pack" type="application\/json">)[\s\S]*?(<\/script>)/, (_, a, b) => a + JSON.stringify(pack) + b);
  assert.notEqual(html, template, 'the pack was put into the template');
  const file = path.join(dir, name + '.html');
  await writeFile(file, html);
  return pathToFileURL(file).href;
};

const standIn = () => {
  window.webkit = { messageHandlers: { mChatAI: { postMessage() {} } } };
  window.__calls = []; window.__resets = 0;
  const key = (k) => 'standin.' + k;
  window.mChatAI = {
    llm: {
      info: async () => ({ onDevice: { available: true, contextSize: 4096, sessions: true } }),
      generate: async (prompt, options) => { window.__calls.push({ prompt, system: options.system }); return { text: 'Okay.' }; },
      reset: async () => { window.__resets += 1; },
    },
    storage: {
      get: async (k) => localStorage.getItem(key(k)),
      set: async (k, v) => { localStorage.setItem(key(k), typeof v === 'string' ? v : JSON.stringify(v)); },
      remove: async (k) => { localStorage.removeItem(key(k)); },
    },
  };
};

const browser = await chromium.launch();
let step = 'start';
try {
  const context = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  await context.addInitScript(standIn);
  const page = await context.newPage();
  const problems = [];
  page.on('pageerror', (e) => problems.push(e.message));
  const card = page.locator('#profileCard');
  const say = async (text) => {
    await page.locator('#input').fill(text);
    await page.locator('#send').click();
    await page.locator('.msg.bot', { hasText: 'Okay.' }).last().waitFor();
    return page.evaluate(() => window.__calls[window.__calls.length - 1]);
  };
  const shot = async (name) => { if (OUT) await page.screenshot({ path: path.join(OUT, name + '.png') }); };
  const HEADER = fixture.defaultHeader;

  step = 'the first question';
  await page.goto(await pageFor('asks'));
  await card.locator('.ask', { hasText: 'What are you saving for?' }).waitFor();
  assert.equal(await card.locator('.intro').innerText(), fixture.profile.intro);
  assert.deepEqual(await card.locator('.opts button').allInnerTexts(), ['An emergency cushion', 'Something big', 'School', 'Not sure yet']);
  assert.equal(await card.locator('.free input').count(), 1, 'this question also takes a typed answer');
  await shot('p1-first-question');
  const fits = await page.evaluate(() => { const c = document.getElementById('profileCard').getBoundingClientRect(), f = document.getElementById('composer').getBoundingClientRect(); return c.bottom <= f.top + 1 && f.bottom <= window.innerHeight + 1 && c.right <= window.innerWidth + 1; });
  assert.ok(fits, 'the card sits above the composer, on screen');

  step = 'before any answer the model is told nothing';
  let call = await say('hello');
  assert.equal(call.system, 'You are a kind money coach.');

  step = 'a chip, a typed answer, a skip';
  await card.getByRole('button', { name: 'School' }).click();
  await card.locator('.ask', { hasText: 'About how much could you set aside each month?' }).waitFor();
  assert.equal(await card.locator('.intro').count(), 0, 'the intro is said once');
  await card.locator('.free input').fill('  $25  a month ');
  await card.getByRole('button', { name: 'OK' }).click();
  await card.locator('.ask', { hasText: 'How often do you get money?' }).waitFor();
  assert.equal(await card.locator('.free input').count(), 0, 'chips only for this one');
  await card.getByRole('button', { name: 'Skip' }).click();
  await card.waitFor({ state: 'hidden' });
  assert.ok(await page.evaluate(() => window.__resets) >= 1, 'the model starts over with its new instructions');

  step = 'the answers ride in the instructions';
  call = await say('how do I start?');
  assert.equal(call.system, 'You are a kind money coach.\n\n' + HEADER + '\n- Saving for: School\n- Can set aside each month: $25 a month');
  assert.doesNotMatch(call.prompt, /Saving for/, 'never in the prompt itself');

  step = 'what it knows is read back by the page, not the model';
  const before = await page.evaluate(() => window.__calls.length);
  await page.locator('#input').fill('What do you know about me?');
  await page.locator('#send').click();
  const told = page.locator('.msg.bot').last();
  await told.filter({ hasText: fixture.profile.recall.lead }).waitFor();
  assert.equal(await told.innerText(), fixture.profile.recall.lead + '\n\u2022 Saving for: School\n\u2022 Can set aside each month: $25 a month');
  assert.equal(await page.evaluate(() => window.__calls.length), before, 'the model was not asked');
  await shot('p2-recall');
  call = await say('thanks');
  assert.match(call.prompt, /What do you know about me\?[\s\S]*Saving for: School/, 'the next turn carries the exchange');

  step = 'the list under More';
  await page.locator('#more').click();
  const sheet = page.locator('#sheetPanel');
  await sheet.getByText('What I know about you').waitFor();
  assert.deepEqual(await sheet.locator('.row.known').evaluateAll((rows) => rows.map((r) => r.querySelector('span').childNodes[0].textContent + ' = ' + (r.querySelector('.sub') ? r.querySelector('.sub').textContent : ''))),
    ['Saving for = School', 'Can set aside each month = $25 a month', 'How often do you get money? = ']);
  await sheet.getByText('Kept on this device only').waitFor();
  await shot('p2-what-i-know');
  await sheet.locator('.row.known', { hasText: 'How often do you get money?' }).getByRole('button', { name: 'Answer' }).click();
  await card.locator('.ask', { hasText: 'How often do you get money?' }).waitFor();
  assert.equal(await card.getByRole('button', { name: "Don't ask me" }).count(), 0, 'asked for from the list: no "Don\'t ask me"');
  await card.getByRole('button', { name: 'Every two weeks' }).click();
  await card.waitFor({ state: 'hidden' });

  step = 'kept across a reload';
  await page.reload();
  await page.locator('#composer').waitFor();
  assert.equal(await card.isHidden(), true, 'nothing left to ask');
  call = await say('hello again');
  assert.ok(call.system.endsWith('- Saving for: School\n- Can set aside each month: $25 a month\n- Gets money: Every two weeks'), call.system);

  step = 'removing one answer';
  await page.locator('#more').click();
  await sheet.locator('.row.known', { hasText: 'Saving for' }).getByRole('button', { name: 'Remove' }).click();
  await sheet.locator('.row.known', { hasText: 'What are you saving for?' }).waitFor();
  await sheet.getByRole('button', { name: 'Close' }).click();
  assert.equal(await card.isHidden(), true, 'a removed answer is not asked for again by itself');
  call = await say('and now?');
  assert.doesNotMatch(call.system, /Saving for/);
  assert.match(call.system, /Can set aside each month: \$25 a month/);

  step = 'a new person';
  await page.locator('#more').click();
  page.once('dialog', (d) => d.accept());
  await sheet.getByRole('button', { name: /New person/ }).click();
  await card.locator('.ask', { hasText: 'What are you saving for?' }).waitFor();
  assert.equal(await card.locator('.intro').count(), 1, 'a new person is greeted like the first');
  assert.equal(await page.locator('.msg').count(), 0, 'the chat went too');
  assert.equal(await page.evaluate(() => localStorage.getItem('standin.profile.asks')), null, 'nothing is left in storage');
  call = await say('hi');
  assert.equal(call.system, 'You are a kind money coach.');
  const empty = await page.evaluate(() => window.__calls.length);
  await page.locator('#input').fill('what have I told you');
  await page.locator('#send').click();
  await page.locator('.msg.bot', { hasText: fixture.profile.recall.none }).last().waitFor();
  assert.equal(await page.evaluate(() => window.__calls.length), empty, 'nothing kept: the page says so itself');

  step = "don't ask me, for good";
  await card.getByRole('button', { name: "Don't ask me" }).click();
  await card.waitFor({ state: 'hidden' });
  await page.reload();
  await page.locator('#composer').waitFor();
  await page.waitForTimeout(300);
  assert.equal(await card.isHidden(), true, 'still off after a reload');

  step = 'a pack that keeps nothing asks nothing here';
  await page.goto(await pageFor('private', { retention: 'none' }));
  await page.locator('#composer').waitFor();
  await page.waitForTimeout(300);
  assert.equal(await card.isHidden(), true);
  assert.equal(await page.locator('#more').isHidden(), true, 'and offers no list');
  call = await say('hello');
  assert.equal(call.system, 'You are a kind money coach.');
  assert.equal(await page.evaluate(() => Object.keys(localStorage).filter((k) => k.includes('private')).length), 0, 'and stores nothing');

  step = 'a pack with no questions is as before';
  await page.goto(await pageFor('plain', { profile: undefined }));
  await page.locator('#composer').waitFor();
  assert.equal(await card.isHidden(), true);

  assert.deepEqual(problems, [], 'no page errors');
  console.log('PROFILE PAGE PASS');
} catch (err) {
  console.error('PROFILE PAGE FAIL at step: ' + step + '\n' + (err && err.stack ? err.stack : err));
  process.exitCode = 1;
} finally {
  await browser.close();
}
