// One disposable, network-less container per lesson, with one persistent bash inside it.
import { spawn, execFile } from 'node:child_process';
import { createHash, randomBytes } from 'node:crypto';
import { readFileSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';

const ENGINE = process.env.KOOCH_ENGINE || 'docker';
const SANDBOX = fileURLToPath(new URL('../sandbox', import.meta.url));
const HOME = '/home/learner';
const MAX_OUTPUT = 64 * 1024;
const RUN_TIMEOUT = 20_000;

// Helpers available to every lesson check.
const CHECK_PRELUDE = `
H=${HOME}
cmd() { [[ "$CMD" =~ $1 ]]; }
out() { [[ "$OUT" =~ $1 ]]; }
ok() { [ "$RC" = 0 ]; }
# Collect first, compare after: piping into grep could match grep's own command line.
running() { local all; all=$(cat /proc/[0-9]*/cmdline 2>/dev/null | tr '\\0' ' '); [[ "$all" == *"$1"* ]]; }
`;

function engine(args, { timeout = 15_000, input = '' } = {}) {
  return new Promise((resolve) => {
    const child = execFile(ENGINE, args, { timeout, maxBuffer: 4 * 1024 * 1024, windowsHide: true },
      (err, stdout, stderr) => resolve({
        code: err ? (typeof err.code === 'number' ? err.code : -1) : 0,
        stdout,
        stderr: stderr || err?.message || '',
      }));
    child.stdin?.on('error', () => {});
    child.stdin?.end(input);
  });
}

export class LabError extends Error {
  constructor(code, message) { super(message || code); this.code = code; }
}

// The tag follows the sandbox files, so editing them rebuilds the image.
export function imageTag() {
  const hash = createHash('sha256');
  for (const f of readdirSync(SANDBOX).sort()) hash.update(f).update(readFileSync(join(SANDBOX, f)));
  return `kooch-lab:${hash.digest('hex').slice(0, 12)}`;
}

let imageReady;
export function ensureImage() {
  imageReady ??= (async () => {
    const tag = imageTag();
    if ((await engine(['image', 'inspect', tag])).code === 0) return tag;
    const up = await engine(['version']);
    if (up.code !== 0) throw new LabError('ENGINE_DOWN', up.stderr);
    const built = await engine(['build', '-t', tag, SANDBOX], { timeout: 600_000 });
    if (built.code !== 0) throw new LabError('BUILD_FAILED', built.stderr.slice(-2000));
    return tag;
  })().catch((e) => { imageReady = undefined; throw e; });
  return imageReady;
}

// Removes containers left behind by a crashed run of the same owner.
export async function cleanup(owner) {
  const { stdout } = await engine(['ps', '-aq', '--filter', `label=kooch.lab=${owner}`]);
  const ids = stdout.split(/\s+/).filter(Boolean);
  if (ids.length) await engine(['rm', '-f', ...ids]);
}

// Progress bars redraw a line with \r; keep only its final state.
const settle = (s) => s.split('\n').map((l) => l.replace(/\r+$/, '').split('\r').pop()).join('\n');
const quote = (s) => `'${s.replaceAll("'", `'\\''`)}'`;
const pause = (ms) => new Promise((r) => setTimeout(r, ms));

export class Lab {
  #name;
  #shell = null;
  #shellPid = 0;
  #buffer = '';
  #waiting = null;
  #jobs = [];
  #stopped = false;
  #token = randomBytes(8).toString('hex');
  cwd = HOME;
  last = { cmd: '', out: '', rc: 0 };

  static async start({ setup = '', owner = 'app' } = {}) {
    const image = await ensureImage();
    const lab = new Lab();
    lab.#name = `kooch-${owner}-${randomBytes(5).toString('hex')}`;
    const caps = ['SETUID', 'SETGID', 'CHOWN', 'DAC_OVERRIDE', 'FOWNER', 'KILL'];
    const r = await engine(['run', '-d', '--rm', '--init', '--name', lab.#name, '--label', `kooch.lab=${owner}`,
      '--hostname', 'kooch', '--network', 'none', '--memory', '256m', '--cpus', '1', '--pids-limit', '128',
      '--cap-drop', 'ALL', ...caps.flatMap((c) => ['--cap-add', c]), image], { timeout: 60_000 });
    if (r.code !== 0) throw new LabError('START_FAILED', r.stderr);
    try {
      if (setup) {
        const s = await lab.#exec('learner', `set -e\ncd ${HOME}\n${setup}`);
        if (s.code !== 0) throw new LabError('SETUP_FAILED', s.stderr);
      }
      await lab.#openShell();
    } catch (e) {
      await lab.stop();
      throw e;
    }
    return lab;
  }

  #exec(user, script, env = {}, cwd = HOME) {
    const vars = Object.entries({ HOME, LANG: 'C.UTF-8', ...env }).flatMap(([k, v]) => ['-e', `${k}=${v}`]);
    return engine(['exec', '-i', '-u', user, '-w', cwd, ...vars, this.#name, 'bash', '-s'], { input: script });
  }

  async #openShell() {
    const child = spawn(ENGINE, ['exec', '-i', '-u', 'learner', '-w', HOME, '-e', `HOME=${HOME}`, '-e', 'USER=learner',
      '-e', 'LANG=C.UTF-8', '-e', 'TERM=dumb', this.#name, 'bash', '--norc', '--noprofile'], { windowsHide: true });
    this.#shell = child;
    this.#buffer = '';
    this.#jobs = [];
    child.stdout.setEncoding('utf8');
    child.stderr.resume();
    child.stdin.on('error', () => {});
    child.on('error', () => {});
    child.stdout.on('data', (d) => { if (this.#shell === child) this.#onData(d); });
    child.on('close', () => {
      if (this.#shell !== child) return;
      this.#shell = null;
      this.#finish({ closed: true });
    });
    const ready = this.#wait(15_000);
    // Without the trap, a non-interactive bash exits when its foreground child dies of SIGINT.
    child.stdin.write(`exec 2>&1; set -m; trap : INT; cd ${quote(this.cwd)} || cd; ${this.#mark('$$')}\n`);
    const r = await ready;
    if (r.closed || r.timeout) throw new LabError('SHELL_FAILED');
    this.#shellPid = r.rc;
  }

  // End-of-command marker: RS token rc|background pids|cwd RS
  #mark(rc) {
    return `printf '\\n\\036%s %s|%s|%s\\036\\n' ${this.#token} "${rc}" "$(jobs -p | tr '\\n' ' ')" "$PWD"`;
  }

  #onData(d) {
    this.#buffer += d;
    const m = new RegExp(`\\n\\x1e${this.#token} (\\d+)\\|([\\d ]*)\\|([^\\x1e]*)\\x1e\\n`).exec(this.#buffer);
    if (m) {
      const out = this.#buffer.slice(0, m.index);
      this.#buffer = '';
      this.#jobs = m[2].trim().split(/\s+/).filter(Boolean);
      this.cwd = m[3];
      this.#finish({ out, rc: Number(m[1]) });
    } else if (this.#buffer.length > MAX_OUTPUT * 4) {
      // Runaway output: keep the head for display and the tail, where the marker will appear.
      this.#buffer = this.#buffer.slice(0, MAX_OUTPUT) + this.#buffer.slice(-4096);
      if (this.#waiting && !this.#waiting.flooded) {
        this.#waiting.flooded = true;
        this.interrupt();
      }
    }
  }

  #wait(ms) {
    return new Promise((resolve) => {
      this.#waiting = { resolve, timer: setTimeout(() => this.#finish({ timeout: true }), ms) };
    });
  }

  #finish(result) {
    const w = this.#waiting;
    if (!w) return;
    this.#waiting = null;
    clearTimeout(w.timer);
    w.resolve({ ...result, flooded: w.flooded });
  }

  get busy() { return this.#waiting !== null; }

  async run(cmd) {
    if (this.#stopped) throw new LabError('NO_LAB');
    if (this.busy) throw new LabError('BUSY');
    if (!this.#shell) await this.#openShell();
    const b64 = Buffer.from(cmd, 'utf8').toString('base64');
    let timedOut = false;
    const finished = this.#wait(RUN_TIMEOUT + 5_000);
    const limit = setTimeout(() => { timedOut = true; this.interrupt(); }, RUN_TIMEOUT);
    // The marker is on its own line: after Ctrl+C bash drops the rest of the interrupted line.
    this.#shell.stdin.write(
      `__k=$!; eval "$(printf %s ${b64} | base64 -d)" </dev/null\n__r=$?; `
      + `if [ -n "$!" ] && [ "$!" != "$__k" ]; then echo "[$(jobs -p | wc -l)] $!"; fi; ${this.#mark('$__r')}\n`);
    const r = await finished;
    clearTimeout(limit);
    if (this.#stopped) throw new LabError('NO_LAB');

    let out = settle(r.out ?? this.#buffer);
    let notice = timedOut ? 'timeout' : r.flooded ? 'flooded' : null;
    if (r.closed || r.timeout) {
      this.#shell?.kill();
      this.#shell = null;
      notice ??= 'restarted';
      await this.#openShell();
    }
    if (out.length > MAX_OUTPUT) {
      out = out.slice(0, MAX_OUTPUT);
      notice ??= 'truncated';
    }
    this.last = { cmd: cmd.trim(), out, rc: r.rc ?? 130 };
    return { output: out, rc: this.last.rc, cwd: this.cwd, notice };
  }

  // Ctrl+C: signal the shell's foreground children, then replace the shell if it still hangs.
  async interrupt() {
    const pending = this.#waiting;
    if (!pending) return false;
    await this.#exec('root', `
      keep=" ${this.#jobs.join(' ')} "
      for f in /proc/[0-9]*/stat; do
        line=$(cat "$f" 2>/dev/null) || continue
        pid=\${line%% *}
        set -- \${line##*) }   # state ppid pgrp ...
        [ "$2" = ${this.#shellPid} ] || continue
        [[ "$keep" == *" $pid "* ]] || kill -INT -- "-$3" 2>/dev/null
      done
      true`);
    for (let i = 0; i < 10 && this.#waiting === pending; i++) await pause(100);
    if (this.#waiting === pending) await this.#exec('root', `kill -9 ${this.#shellPid}`);
    return true;
  }

  async check(script) {
    const env = { CMD: this.last.cmd, OUT: this.last.out.slice(0, 4000), RC: String(this.last.rc), CWD: this.cwd };
    return (await this.#exec('root', `${CHECK_PRELUDE}\n${script}\n`, env)).code === 0;
  }

  async complete(line) {
    const word = /(?:^|[\s|;&])([^\s|;&]*)$/.exec(line)?.[1] ?? '';
    const before = line.slice(0, line.length - word.length).trim();
    const isCommand = (before === '' || /[|;&]$|^sudo$/.test(before)) && !word.includes('/');
    if (isCommand && !word) return { word, options: [] };
    const tilde = word.startsWith('~/');
    const path = tilde ? `${HOME}/${word.slice(2)}` : word;
    const script = isCommand
      ? 'compgen -c -- "$W" | sort -u | head -50'
      : 'compgen -f -- "$W" | sort | head -50 | while IFS= read -r f; do if [ -d "$f" ]; then echo "$f/"; else echo "$f"; fi; done';
    const r = await this.#exec('learner', script, { W: path }, this.cwd);
    const options = r.stdout.split('\n').filter(Boolean).map((o) => (tilde ? `~${o.slice(HOME.length)}` : o));
    return { word, options };
  }

  async stop() {
    this.#stopped = true;
    const shell = this.#shell;
    this.#shell = null;
    this.#finish({ closed: true });
    shell?.kill();
    await engine(['rm', '-f', this.#name]);
  }
}
