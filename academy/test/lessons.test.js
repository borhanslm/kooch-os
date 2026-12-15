// Solves every lesson in the real sandbox: each check must fail before its solution and pass after it.
import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { Lab, ensureImage, cleanup } from '../src/lab.js';
import { lessons, publicLesson } from '../src/lessons.js';

before(async () => { await ensureImage(); await cleanup('test'); }, { timeout: 600_000 });
after(() => cleanup('test'));

test('lesson data is complete', () => {
  assert.equal(new Set(lessons.map((l) => l.id)).size, lessons.length);
  for (const l of lessons) {
    assert.ok(l.title && l.intro && l.pairs.length && l.steps.length >= 4, l.id);
    assert.ok(l.quiz.options[l.quiz.answer] && l.quiz.why, l.id);
    for (const s of l.steps) assert.ok(s.say && s.hint && s.solution && s.check, l.id);
    assert.doesNotMatch(JSON.stringify(publicLesson(l)), /"(check|answer|why)"/);
  }
});

for (const lesson of lessons) {
  test(`lesson ${lesson.id}`, { timeout: 120_000 }, async () => {
    const lab = await Lab.start({ setup: lesson.setup, owner: 'test' });
    try {
      for (const [i, step] of lesson.steps.entries()) {
        assert.equal(await lab.check(step.check), false, `step ${i + 1} passes before it is solved`);
        for (const cmd of [step.solution].flat()) {
          const running = lab.run(cmd);
          if (step.interrupt) {
            await new Promise((r) => setTimeout(r, 700));
            await lab.interrupt();
          }
          await running;
        }
        assert.equal(await lab.check(step.check), true, `step ${i + 1} fails after its solution: ${JSON.stringify(lab.last)}`);
      }
    } finally {
      await lab.stop();
    }
  });
}
