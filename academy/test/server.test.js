import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { request } from 'node:http';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createApp } from '../server.js';
import { cleanup } from '../src/lab.js';
import { byId } from '../src/lessons.js';

const dataDir = mkdtempSync(join(tmpdir(), 'kooch-'));
let app, base;
before(async () => {
  app = createApp({ dataDir, owner: 'test-server' });
  await new Promise((r) => app.server.listen(0, '127.0.0.1', r));
  base = `http://127.0.0.1:${app.server.address().port}`;
});
after(async () => {
  await app.closeSession();
  app.server.close();
  await cleanup('test-server');
  rmSync(dataDir, { recursive: true });
});

const post = async (path, body = {}, headers = { 'x-kooch': '1' }) => {
  const r = await fetch(base + path, { method: 'POST', headers, body: JSON.stringify(body) });
  return { status: r.status, ...(await r.json()) };
};

test('rejects requests from other sites and other hosts', async () => {
  assert.equal((await post('/api/run', { cmd: 'ls' }, {})).status, 403);
  const status = await new Promise((resolve) => {
    request(`${base}/api/lessons`, { headers: { host: 'evil.example' } }, (r) => { r.resume(); resolve(r.statusCode); }).end();
  });
  assert.equal(status, 403);
  assert.equal((await fetch(`${base}/../server.js`)).status, 404);
});

test('commands before a lesson starts get a clear error', async () => {
  const r = await post('/api/run', { cmd: 'ls' });
  assert.equal(r.status, 409);
  assert.equal(r.code, 'NO_LAB');
});

test('a full lesson: steps, quiz and saved progress', { timeout: 120_000 }, async () => {
  const lesson = byId.get('terminal');
  const { key } = await post('/api/start', { id: 'terminal' });
  const run = (cmd) => post('/api/run', { key, cmd });
  const wrong = await run('date');
  assert.equal(wrong.step, 0);
  assert.equal(wrong.advanced, false);
  assert.equal((await post('/api/quiz', { key, answer: lesson.quiz.answer })).status, 409);
  for (const [i, s] of lesson.steps.entries()) assert.equal((await run(s.solution)).step, i + 1);
  const bad = await post('/api/quiz', { key, answer: 0 });
  assert.equal(bad.correct, false);
  assert.equal(bad.why, null);
  assert.equal((await post('/api/quiz', { key, answer: lesson.quiz.answer })).correct, true);

  const reopened = createApp({ dataDir, owner: 'test-server' });
  await new Promise((r) => reopened.server.listen(0, '127.0.0.1', r));
  const { done } = await (await fetch(`http://127.0.0.1:${reopened.server.address().port}/api/lessons`)).json();
  reopened.server.close();
  assert.deepEqual(done, ['terminal']);
});

test('a second window takes over and the first one is told so', { timeout: 60_000 }, async () => {
  const first = await post('/api/start', { id: 'processes' });
  const pending = post('/api/run', { key: first.key, cmd: 'sleep 60' });
  await new Promise((r) => setTimeout(r, 500));
  const second = await post('/api/start', { id: 'terminal' });
  assert.equal((await pending).code, 'NO_LAB');
  assert.equal((await post('/api/run', { key: first.key, cmd: 'pwd' })).code, 'NO_LAB');
  assert.match((await post('/api/run', { key: second.key, cmd: 'ls' })).output, /yaddasht/);
});
