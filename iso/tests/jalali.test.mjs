// Compares our calendar with the one built into Node, every day from 1990 to 2050.  node iso/tests/jalali.test.mjs
import { readFileSync } from 'node:fs';
const file = new URL('../config/includes.chroot_after_packages/usr/share/plasma/plasmoids/org.kooch.clock/contents/code/jalali.js', import.meta.url);
const J = new Function(readFileSync(file, 'utf8').replace('.pragma library', '') + '; return { fromDate, toDate, length }')();
const ref = new Intl.DateTimeFormat('en-u-ca-persian', { year: 'numeric', month: 'numeric', day: 'numeric' });
let days = 0, wrong = 0;
for (let t = new Date(1990, 0, 1, 12); t < new Date(2050, 0, 1); t = new Date(t.getFullYear(), t.getMonth(), t.getDate() + 1, 12)) {
  const j = J.fromDate(t), p = Object.fromEntries(ref.formatToParts(t).map((x) => [x.type, Number(x.value)]));
  days++;
  if (p.year !== j.y || p.month !== j.m || p.day !== j.d || J.toDate(j.y, j.m, j.d).toDateString() !== t.toDateString() || j.d > J.length(j.y, j.m)) { wrong++; console.log('wrong', t.toDateString(), j); }
}
console.log(`${days} days checked, ${wrong} wrong`);
process.exit(wrong ? 1 : 0);
