import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { Lab, cleanup } from '../src/lab.js';

const pause = (ms) => new Promise((r) => setTimeout(r, ms));
let lab;
before(async () => {
  lab = await Lab.start({ owner: 'test-lab', setup: 'mkdir Documents; touch "Documents/یادداشت.txt"' });
}, { timeout: 600_000 });
after(async () => { await lab?.stop(); await cleanup('test-lab'); });

test('keeps directory and variables between commands', async () => {
  await lab.run('cd Documents; x=انار');
  const r = await lab.run('echo $x; pwd');
  assert.equal(r.output, 'انار\n/home/learner/Documents\n');
  assert.equal(r.cwd, '/home/learner/Documents');
  await lab.run('cd');
});

test('syntax errors and unknown commands do not break the shell', async () => {
  assert.notEqual((await lab.run('echo "abc')).rc, 0);
  assert.equal((await lab.run('nosuchcmd')).rc, 127);
  assert.equal((await lab.run('echo ok')).output, 'ok\n');
});

test('a command waiting for input returns instead of hanging', async () => {
  assert.equal((await lab.run('cat')).rc, 0);
});

test('exit restarts the shell in the same directory', async () => {
  await lab.run('cd Documents');
  assert.equal((await lab.run('exit')).notice, 'restarted');
  assert.equal((await lab.run('pwd')).output, '/home/learner/Documents\n');
  await lab.run('cd');
});

test('interrupt stops the foreground command and leaves background jobs alone', { timeout: 30_000 }, async () => {
  await lab.run('sleep 400 &');
  const fg = lab.run('sleep 300');
  await pause(500);
  await lab.interrupt();
  assert.equal((await fg).rc, 130);
  assert.match((await lab.run('jobs')).output, /Running.*sleep 400/);
});

test('interrupt replaces a shell stuck in a builtin loop', { timeout: 30_000 }, async () => {
  const loop = lab.run('while true; do :; done');
  await pause(500);
  await lab.interrupt();
  assert.equal((await loop).notice, 'restarted');
  assert.equal((await lab.run('echo alive')).output, 'alive\n');
});

test('endless output is cut off', { timeout: 30_000 }, async () => {
  const r = await lab.run('yes');
  assert.equal(r.notice, 'flooded');
  assert.ok(r.output.length <= 64 * 1024);
  assert.equal((await lab.run('echo alive')).output, 'alive\n');
});

test('tab completion', async () => {
  assert.deepEqual((await lab.complete('ls Doc')).options, ['Documents/']);
  assert.deepEqual((await lab.complete('cat Documents/یا')).options, ['Documents/یادداشت.txt']);
  assert.deepEqual((await lab.complete('cd ~/Doc')).options, ['~/Documents/']);
  assert.ok((await lab.complete('whoa')).options.includes('whoami'));
});

test('the sandbox has no network', async () => {
  assert.equal((await lab.run('ls /sys/class/net')).output.trim(), 'lo');
});
