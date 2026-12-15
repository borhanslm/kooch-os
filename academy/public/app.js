const $ = (id) => document.getElementById(id);
const [route, article, log, screen, input, ps1, stopButton] = ['route', 'lesson', 'log', 'screen', 'cmd', 'ps1', 'stop'].map($);
const MAX_LINES = 2000;
const NOTICES = {
  timeout: 'این دستور بیش از ۲۰ ثانیه طول کشید و متوقف شد.',
  flooded: 'خروجی تمام نمی‌شد، پس متوقفش کردم.',
  truncated: 'خروجی خیلی بلند بود و فقط اولش نشان داده شد.',
  restarted: 'ترمینال از نو باز شد. فایل‌هایت سر جایشان هستند.',
};

let lessons = [];
let done = new Set();
let lesson = null;
let step = 0;
let cwd = '';
let running = false;
let startId = 0;
let key = null; // this window's claim on the practice environment
let history = [];
let cursor = 0;

async function call(path, body) {
  let res;
  try {
    res = await fetch(path, body === undefined ? {} : {
      method: 'POST', headers: { 'content-type': 'application/json', 'x-kooch': '1' }, body: JSON.stringify(body),
    });
  } catch {
    throw new Error('ارتباط با آموزشگاه قطع شد. برنامه را دوباره اجرا کن و صفحه را تازه کن.');
  }
  const data = await res.json();
  if (!res.ok) throw new Error(data.error);
  return data;
}

function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}
// `code` in lesson text becomes a <code> element.
const rich = (text) => text.split('`').map((part, i) => (i % 2 ? el('code', { textContent: part }) : part));
// By position or by letter, so shortcuts also work on a Persian keyboard layout.
const ctrl = (e, letter) => e.ctrlKey && (e.code === `Key${letter}` || e.key.toUpperCase() === letter);
const direction = (s) => (/[؀-ۿ]/.test(s) ? 'rtl' : 'ltr');

function print(text, className = '') {
  const lines = text.replace(/\n$/, '').split('\n');
  log.append(...lines.map((l) => el('div', { className, textContent: l })));
  while (log.childElementCount > MAX_LINES) log.firstChild.remove();
  screen.scrollTop = screen.scrollHeight;
}
const promptText = () => `learner@kooch:${cwd.replace(/^\/home\/learner(?=\/|$)/, '~')}$`;

function setRunning(value) {
  running = value;
  stopButton.hidden = !value;
  $('prompt').hidden = value;
  if (!value) {
    ps1.textContent = promptText();
    input.focus({ preventScroll: true });
    screen.scrollTop = screen.scrollHeight;
  }
}

function drawRoute() {
  route.replaceChildren(...lessons.map((l) => {
    const b = el('button', { type: 'button', className: `stop${done.has(l.id) ? ' done' : ''}`, textContent: l.title, onclick: () => open(l.id) });
    if (done.has(l.id)) b.setAttribute('aria-label', `${l.title}، تمام شده`);
    if (l === lesson) b.setAttribute('aria-current', 'step');
    return b;
  }));
  route.querySelector('[aria-current]')?.scrollIntoView({ block: 'nearest', inline: 'center' });
}

function stepItem(s, i) {
  const li = el('li', { className: i < step ? 'done' : i === step ? 'now' : '' }, el('p', {}, ...rich(s.say)));
  if (i !== step) return li;
  const help = el('p', { className: 'help', hidden: true });
  const show = (...nodes) => { help.replaceChildren(...nodes); help.hidden = false; input.focus({ preventScroll: true }); };
  const answer = s.solution.flatMap((c, n) => [...(n ? [' و بعد '] : []), el('code', { textContent: c })]);
  li.append(
    el('div', { className: 'actions' },
      el('button', { type: 'button', className: 'plain', textContent: 'راهنمایی', onclick: () => show(...rich(s.hint)) }),
      el('button', { type: 'button', className: 'plain', textContent: 'نشانم بده', onclick: () => show('این را بنویس: ', ...answer) })),
    help);
  return li;
}

function quizBlock() {
  const result = el('p');
  const options = el('div', { className: 'options' }, ...lesson.quiz.options.map((text, i) =>
    el('button', { type: 'button', onclick: (e) => choose(e.currentTarget, i) }, ...rich(text))));
  async function choose(button, answer) {
    try {
      const r = await call('/api/quiz', { key, answer });
      button.className = r.correct ? 'right' : 'wrong';
      button.disabled = true;
      if (!r.correct) { result.textContent = 'این نیست. یکی دیگر را امتحان کن.'; return; }
      done = new Set(r.done);
      options.querySelectorAll('button').forEach((b) => { b.disabled = true; });
      result.replaceChildren('درست است. ', ...rich(r.why));
      drawRoute();
      const next = lessons[lessons.indexOf(lesson) + 1];
      if (next) {
        const go = el('button', { type: 'button', className: 'main', textContent: `درس بعد: ${next.title}`, onclick: () => open(next.id) });
        result.after(go);
        go.focus();
      } else {
        result.after(el('p', { textContent: done.size === lessons.length ? 'هر ۱۰ درس را تمام کردی. درس‌های سطح بعد هنوز آماده نیستند.' : 'این آخرین درس بود. چند درس جا مانده را از مسیر بالای صفحه باز کن.' }));
      }
    } catch (e) { result.textContent = e.message; result.className = 'problem'; }
  }
  return el('section', { className: 'quiz' }, el('h2', {}, ...rich(lesson.quiz.q)), options, result);
}

function drawLesson() {
  const rows = lesson.pairs.map(([win, lin]) => el('tr', {},
    el('td', {}, el('span', { dir: direction(win), textContent: win })),
    el('td', {}, el('span', { dir: direction(lin), textContent: lin }))));
  const finished = step >= lesson.steps.length;
  article.replaceChildren(
    el('h1', { textContent: lesson.title }),
    el('p', {}, ...rich(lesson.intro)),
    el('table', { className: 'pairs' },
      el('thead', {}, el('tr', {}, el('th', { scope: 'col', textContent: 'در ویندوز' }), el('th', { scope: 'col', textContent: 'در لینوکس' }))),
      el('tbody', {}, ...rows)),
    el('ol', { className: 'steps' }, ...lesson.steps.map(stepItem)),
    ...(finished ? [quizBlock()] : []));
  article.querySelector(finished ? '.quiz' : '.now')?.scrollIntoView({ block: 'nearest' });
}

async function open(id) {
  const mine = ++startId;
  lesson = lessons.find((l) => l.id === id);
  step = 0;
  history = [];
  cursor = 0;
  location.hash = id;
  drawRoute();
  drawLesson();
  article.scrollTop = 0;
  log.replaceChildren();
  input.value = '';
  input.disabled = true;
  setRunning(false);
  ps1.textContent = '';
  print('محیط تمرین آماده می‌شود…', 'note');
  try {
    const r = await call('/api/start', { id });
    if (mine !== startId) return;
    key = r.key;
    cwd = r.cwd;
    log.replaceChildren();
    input.disabled = false;
    setRunning(false);
  } catch (e) {
    if (mine === startId) print(e.message, 'note');
  }
}

async function run(cmd) {
  const mine = startId;
  log.append(el('div', { className: 'typed' }, `${promptText()} `, el('b', { textContent: cmd })));
  input.value = '';
  if (!cmd.trim()) { screen.scrollTop = screen.scrollHeight; return; }
  if (history.at(-1) !== cmd) history.push(cmd);
  cursor = history.length;
  if (cmd.trim() === 'clear') { log.replaceChildren(); return; }
  setRunning(true);
  try {
    const r = await call('/api/run', { key, cmd });
    if (mine !== startId) return;
    cwd = r.cwd;
    if (r.output) print(r.output);
    if (r.notice) print(NOTICES[r.notice], 'note');
    if (r.advanced) {
      step = r.step;
      print(step >= lesson.steps.length ? '✓ همه‌ی مرحله‌ها تمام شد. یک سؤال مانده.' : '✓ درست بود.', 'good');
      drawLesson();
    }
  } catch (e) {
    if (mine === startId) print(e.message, 'note');
  } finally {
    if (mine === startId) setRunning(false);
  }
}

const interrupt = () => call('/api/interrupt', { key }).catch((e) => print(e.message, 'note'));

async function complete() {
  const line = input.value.slice(0, input.selectionStart);
  const rest = input.value.slice(input.selectionStart);
  const { word, options } = await call('/api/complete', { key, line });
  if (!options.length || input.value !== line + rest) return;
  let common = options[0];
  for (const o of options) while (!o.startsWith(common)) common = common.slice(0, -1);
  const tail = options.length === 1 && !common.endsWith('/') ? ' ' : '';
  if (common.length > word.length || tail) {
    const head = line.slice(0, line.length - word.length) + common + tail;
    input.value = head + rest;
    input.setSelectionRange(head.length, head.length);
  } else {
    print(options.join('  '));
  }
}

$('prompt').addEventListener('submit', (e) => { e.preventDefault(); if (!running) run(input.value); });
input.addEventListener('keydown', (e) => {
  if (e.key === 'ArrowUp' || e.key === 'ArrowDown') {
    e.preventDefault();
    cursor = Math.min(Math.max(cursor + (e.key === 'ArrowUp' ? -1 : 1), 0), history.length);
    input.value = history[cursor] ?? '';
  } else if (e.key === 'Tab' && !e.shiftKey && input.value.trim()) {
    // An empty prompt leaves Tab alone, so keyboard users can move on.
    e.preventDefault();
    complete().catch((err) => print(err.message, 'note'));
  } else if (ctrl(e, 'L')) {
    e.preventDefault();
    log.replaceChildren();
  }
});
document.addEventListener('keydown', (e) => {
  if (!ctrl(e, 'C') || String(getSelection())) return;
  if (running) { e.preventDefault(); interrupt(); }
  else if (document.activeElement === input && input.selectionStart === input.selectionEnd) {
    log.append(el('div', { className: 'typed' }, `${promptText()} ${input.value}^C`));
    input.value = '';
  }
});
screen.addEventListener('click', () => { if (!String(getSelection())) input.focus({ preventScroll: true }); });
stopButton.addEventListener('click', interrupt);
$('restart').addEventListener('click', () => { if (lesson) open(lesson.id); });

try {
  const data = await call('/api/lessons');
  lessons = data.lessons;
  done = new Set(data.done);
  const wanted = location.hash.slice(1);
  open((lessons.find((l) => l.id === wanted) ?? lessons.find((l) => !done.has(l.id)) ?? lessons[0]).id);
} catch (e) {
  article.replaceChildren(el('p', { className: 'problem', textContent: e.message }));
}
