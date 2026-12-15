import level1 from '../lessons/level1.js';
import level2 from '../lessons/level2.js';

export const lessons = [...level1, ...level2];
export const levels = { 1: 'مهاجر', 2: 'کاربر' };
export const byId = new Map(lessons.map((l) => [l.id, l]));

// What the browser may see: no checks and no quiz answers.
export const publicLesson = ({ id, level, title, intro, pairs, steps, quiz }) => ({
  id,
  level,
  title,
  intro,
  pairs,
  steps: steps.map(({ say, hint, solution }) => ({ say, hint, solution: [solution].flat() })),
  quiz: { q: quiz.q, options: quiz.options },
});
