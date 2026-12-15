// Local, single-user server for the academy. It runs learner commands, so it must stay on loopback.
import { createServer } from 'node:http';
import { randomUUID } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import { mkdirSync, readFileSync, writeFileSync, renameSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { join } from 'node:path';
import { Lab, LabError, cleanup, ensureImage } from './src/lab.js';
import { lessons, levels, byId, publicLesson } from './src/lessons.js';

const PUBLIC = fileURLToPath(new URL('./public', import.meta.url));
const FILES = {
  '/': ['index.html', 'text/html; charset=utf-8'],
  '/app.js': ['app.js', 'text/javascript; charset=utf-8'],
  '/style.css': ['style.css', 'text/css; charset=utf-8'],
  '/fonts/Vazirmatn-wght.woff2': ['fonts/Vazirmatn-wght.woff2', 'font/woff2'],
};
const MESSAGES = {
  ENGINE_DOWN: 'محیط تمرین در دسترس نیست. Docker را روشن کن و دوباره امتحان کن.',
  BUILD_FAILED: 'محیط تمرین ساخته نشد. جزئیات در پنجره‌ای که برنامه را از آن اجرا کردی نوشته شده است.',
  BUSY: 'دستور قبلی هنوز تمام نشده است. اول آن را متوقف کن.',
  NO_LAB: 'این درس در پنجره‌ی دیگری باز شده یا محیط تمرینش بسته شده است. برای ادامه در اینجا، درس را از نو شروع کن.',
};

export function createApp({ dataDir, owner = 'app' }) {
  const progressFile = join(dataDir, 'progress.json');
  let done = {};
  try {
    done = JSON.parse(readFileSync(progressFile, 'utf8')).done ?? {};
  } catch (e) {
    if (e.code !== 'ENOENT') console.error('progress file unreadable, starting fresh:', e.message);
  }
  const saveDone = (id) => {
    done[id] = new Date().toISOString();
    mkdirSync(dataDir, { recursive: true });
    writeFileSync(`${progressFile}.tmp`, JSON.stringify({ done }, null, 2));
    renameSync(`${progressFile}.tmp`, progressFile);
  };

  let session = null; // { key, lesson, lab, step }: one at a time, to stay light; the newest window owns it
  let starting = Promise.resolve();

  const closeSession = async () => {
    const old = session;
    session = null;
    await old?.lab.stop();
  };
  const current = (key) => {
    if (!session || session.key !== key) throw new LabError('NO_LAB');
    return session;
  };

  const api = {
    'GET /api/lessons': () => ({ levels, lessons: lessons.map(publicLesson), done: Object.keys(done) }),

    // Starts are queued, so a quick double click never leaves a stray container.
    'POST /api/start': ({ id }) => {
      const lesson = byId.get(id);
      if (!lesson) return { status: 404, error: 'چنین درسی نداریم.' };
      const next = starting.catch(() => {}).then(async () => {
        await closeSession();
        session = { key: randomUUID(), lesson, lab: await Lab.start({ setup: lesson.setup, owner }), step: 0 };
        return { key: session.key, cwd: session.lab.cwd };
      });
      starting = next;
      return next;
    },

    'POST /api/run': async ({ key, cmd }) => {
      if (typeof cmd !== 'string' || !cmd.trim() || cmd.length > 4000) return { status: 400, error: 'دستور خالی یا خیلی بلند است.' };
      const s = current(key);
      const result = await s.lab.run(cmd);
      const before = s.step;
      while (s.step < s.lesson.steps.length && await s.lab.check(s.lesson.steps[s.step].check)) s.step++;
      return { ...result, step: s.step, advanced: s.step > before };
    },

    'POST /api/interrupt': async ({ key }) => ({ stopped: await current(key).lab.interrupt() }),

    'POST /api/complete': async ({ key, line }) => {
      if (typeof line !== 'string' || line.length > 4000) return { status: 400, error: 'ورودی نامعتبر است.' };
      const { lab } = current(key);
      return lab.busy ? { word: '', options: [] } : lab.complete(line);
    },

    'POST /api/quiz': ({ key, answer }) => {
      const s = current(key);
      if (s.step < s.lesson.steps.length) return { status: 409, error: 'اول مرحله‌های درس را تمام کن.' };
      const correct = answer === s.lesson.quiz.answer;
      if (correct) saveDone(s.lesson.id);
      return { correct, why: correct ? s.lesson.quiz.why : null, done: Object.keys(done) };
    },
  };

  const server = createServer(async (req, res) => {
    const send = (status, body) => {
      res.writeHead(status, { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' });
      res.end(JSON.stringify(body));
    };
    try {
      // Only this machine's own page may talk to us: blocks DNS rebinding and cross-site requests.
      const host = (req.headers.host ?? '').replace(/:\d+$/, '');
      if (host !== '127.0.0.1' && host !== 'localhost') return send(403, { error: 'forbidden' });
      const path = req.url.split('?')[0];

      const handler = api[`${req.method} ${path}`];
      if (handler) {
        let body = {};
        if (req.method === 'POST') {
          if (req.headers['x-kooch'] !== '1') return send(403, { error: 'forbidden' });
          const chunks = [];
          let size = 0;
          for await (const c of req) {
            size += c.length;
            if (size > 64 * 1024) return send(413, { error: 'too large' });
            chunks.push(c);
          }
          try { body = JSON.parse(Buffer.concat(chunks).toString('utf8') || '{}') ?? {}; } catch { return send(400, { error: 'bad json' }); }
        }
        const { status = 200, ...result } = await handler(body);
        return send(status, result);
      }

      const file = req.method === 'GET' && Object.hasOwn(FILES, path) ? FILES[path] : null;
      if (!file) return send(404, { error: 'not found' });
      const content = await readFile(join(PUBLIC, file[0]));
      res.writeHead(200, {
        'content-type': file[1],
        'cache-control': 'no-cache',
        'content-security-policy': "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'",
        'x-content-type-options': 'nosniff',
      });
      res.end(content);
    } catch (e) {
      if (!(e instanceof LabError) || !['BUSY', 'NO_LAB'].includes(e.code)) console.error(e);
      const status = { BUSY: 409, NO_LAB: 409, ENGINE_DOWN: 503 }[e.code] ?? 500;
      send(status, { code: e.code, error: MESSAGES[e.code] ?? 'خطایی پیش آمد. درس را از نو شروع کن.' });
    }
  });

  return { server, closeSession };
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const port = Number(process.env.KOOCH_PORT || 4180);
  const dataDir = process.env.KOOCH_DATA || fileURLToPath(new URL('./data', import.meta.url));
  const owner = `app-${port}`;
  const { server, closeSession } = createApp({ dataDir, owner });
  server.listen(port, '127.0.0.1', async () => {
    console.log(`Academy: http://127.0.0.1:${port}`);
    try {
      await cleanup(owner);
      console.log('Preparing the practice environment...');
      await ensureImage();
      console.log('Ready.');
    } catch (e) { console.error(`Practice environment is not ready: ${e.message}`); }
  });
  for (const sig of ['SIGINT', 'SIGTERM']) {
    process.once(sig, async () => { await closeSession(); process.exit(0); });
  }
}
