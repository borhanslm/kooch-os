// A test machine that stays up, for trying changes without building a new ISO.
//   node vm.mjs start [iso] [memoryMB] [fa|en] | ask "<command as root>" | user "<command in the desktop session>" | key <qemu key>... | type <text> | shot <name> | stop
// Files placed in $SHARE appear inside the machine at /mnt/share.
import { spawn, execFileSync } from 'node:child_process';
import { connect } from 'node:net';
import { mkdirSync, openSync, rmSync } from 'node:fs';

const OUT = process.env.OUT || '/mnt/f/kooch/out';
const SHARE = process.env.SHARE || '/srv/kooch/share';
const RUN = '/tmp/kooch-vm';
const pause = (s) => new Promise((r) => setTimeout(r, s * 1000));
const sh = (c) => execFileSync('bash', ['-c', c], { encoding: 'utf8' });
const [action, ...args] = process.argv.slice(2);

const monitor = (line) => new Promise((resolve, reject) => {
  const s = connect(`${RUN}/mon`);
  s.on('error', reject);
  s.on('connect', () => { s.write(`${line}\n`); setTimeout(() => { s.end(); resolve(); }, 120); });
  s.resume();
});

// The command travels as base64, so quoting inside it can never confuse the serial shell.
function ask(cmd, seconds = 60) {
  return new Promise((resolve, reject) => {
    const s = connect(`${RUN}/ser`);
    const tag = Math.random().toString(36).slice(2, 12);
    let text = '';
    const timer = setTimeout(() => { s.destroy(); reject(new Error(`no answer: ${cmd}`)); }, seconds * 1000);
    s.setEncoding('utf8');
    s.on('error', reject);
    s.on('data', (d) => {
      text += d;
      const m = new RegExp(`<${tag}>\\r?\\n([\\s\\S]*?)</${tag}:(\\d+)>`).exec(text);
      if (m) { clearTimeout(timer); s.destroy(); resolve(m[1].replace(/\r/g, '').replace(/\x1b\[[?\d;]*[a-zA-Z]/g, '')); }
    });
    s.on('connect', () => s.write(`\x15echo "<"${tag}">"; echo ${Buffer.from(cmd).toString('base64')} | base64 -d > /run/k.sh; bash /run/k.sh </dev/null 2>&1; echo "</"${tag}":$?>"\n`));
  });
}
const session = (cmd) => `echo ${Buffer.from(cmd).toString('base64')} | base64 -d > /run/ku.sh; chmod 644 /run/ku.sh
tr '\\0' '\\n' < /proc/$(pgrep -u kooch -x xfce4-session | head -1)/environ | grep -E '^(LANG|LANGUAGE|LC_[A-Z]*|DISPLAY|XAUTHORITY|HOME|USER|PATH|XDG_[A-Z_]*|DBUS_SESSION_BUS_ADDRESS)=' > /run/ku.env
mapfile -t vars < /run/ku.env
cd /home/kooch && runuser -u kooch -- env "\${vars[@]}" bash /run/ku.sh`;

async function start([iso = `${OUT}/kooch-0.4-amd64.iso`, memory = '2048', lang = 'fa']) {
  rmSync(RUN, { recursive: true, force: true });
  mkdirSync(RUN); mkdirSync(SHARE, { recursive: true }); mkdirSync(`${OUT}/shots`, { recursive: true });
  sh(`modprobe kvm_intel; xorriso -osirrox on -indev ${iso} -extract /live ${RUN}/live 2>/dev/null; rm -f ${RUN}/live/*.squashfs`);
  const append = `boot=live components quiet username=kooch user-fullname=Kooch hostname=kooch locales=${lang === 'fa' ? 'fa_IR' : 'en_US'}.UTF-8 keyboard-layouts=us,ir keyboard-options=grp:alt_shift_toggle timezone=Asia/Tehran systemd.debug_shell=ttyS0`;
  const log = openSync(`${RUN}/log`, 'a');
  spawn('qemu-system-x86_64', ['-machine', 'q35', '-accel', 'kvm', '-cpu', 'max', '-m', memory, '-smp', '2', '-cdrom', iso,
    '-kernel', sh(`ls ${RUN}/live/vmlinuz*`).trim(), '-initrd', sh(`ls ${RUN}/live/initrd*`).trim(), '-append', append, '-vga', 'std', '-display', 'none',
    '-nic', 'user,model=virtio-net-pci', '-virtfs', `local,path=${SHARE},mount_tag=share,security_model=none`,
    '-monitor', `unix:${RUN}/mon,server,nowait`, '-serial', `unix:${RUN}/ser,server,nowait`], { detached: true, stdio: ['ignore', log, log] }).unref();
  for (let i = 0; i < 40; i++) {
    await pause(3);
    try {
      if ((await ask('pgrep -x xfce4-panel || echo no', 5)).trim() !== 'no') {
        await ask('stty -echo cols 200; modprobe 9pnet_virtio; mkdir -p /mnt/share; mount -t 9p -o trans=virtio,version=9p2000.L share /mnt/share', 15);
        return console.log(`desktop up after about ${(i + 1) * 3}s`);
      }
    } catch { /* still booting */ }
  }
  throw new Error('desktop did not start');
}

async function shot(name) {
  await monitor(`screendump ${RUN}/${name}.ppm`);
  await pause(1);
  sh(`pnmtopng ${RUN}/${name}.ppm > ${OUT}/shots/${name}.png 2>/dev/null`);
  console.log(`${OUT}/shots/${name}.png`);
}

const actions = {
  start, shot: ([n]) => shot(n),
  ask: async ([c]) => console.log(await ask(c)),
  user: async ([c]) => console.log(await ask(session(c))),
  key: async (keys) => { for (const k of keys) { await monitor(`sendkey ${k}`); await pause(0.15); } },
  type: async ([t]) => { for (const c of t) await monitor(`sendkey ${{ ' ': 'spc', '+': 'shift-equal', '*': 'shift-8' }[c] ?? c}`); },
  wait: ([s]) => pause(Number(s)),
  stop: () => monitor('quit'),
};
// Several steps can be chained with "--".
const steps = [[action]];
for (const a of args) { if (a === '--') steps.push([]); else steps.at(-1).push(a); }
for (const [name, ...rest] of steps) await actions[name](rest);
process.exit(0);
