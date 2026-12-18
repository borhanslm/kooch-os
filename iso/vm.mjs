// A test machine that stays up, for trying changes without building a new ISO.
//   node vm.mjs start [iso] [memoryMB] [fa|en] | ask "<command as root>" | user "<command in the desktop session>" | key <qemu key>... | type <text> | shot <name> | stop
// drag <x1> <y1> <x2> <y2> moves with the button held.
// click <x> <y> uses screen pixels of the last screenshot (1280x800); rclick <x> <y> is the right button.
// DISK=file.raw adds a virtual hard disk; UEFI=1 uses UEFI firmware; "boot [memoryMB]" starts from that disk alone, like a real computer.
// SECURE=1 turns Secure Boot on with Microsoft's keys (with UEFI=1). OFFLINE=1 takes the network away. "plain [iso] [memoryMB]" starts the ISO through its own boot menu.
// "stick <file.img> [memoryMB]" starts from that file as a USB stick.
// SCREEN=1366x768 is another size of the screen (clicks then use its pixels).
// CARD=virtio|vmware is another graphics card. Safe graphics with UEFI needs it: Debian's signed boot loader has a driver for
// the standard pretend card inside, which gives the kernel a wrong picture. No real computer has that card.
// APPEND adds kernel options to "start", for example nomodeset.
// Files placed in $SHARE appear inside the machine at /mnt/share.
import { spawn, execFileSync } from 'node:child_process';
import { connect } from 'node:net';
import { mkdirSync, openSync, rmSync } from 'node:fs';

const OUT = process.env.OUT || '/mnt/f/kooch/out';
const SHARE = process.env.SHARE || '/srv/kooch/share';
const RUN = process.env.RUN || '/tmp/kooch-vm'; // another folder is another machine
const [WIDE, HIGH] = (process.env.SCREEN || '1280x800').split('x').map(Number);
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
p=$(pgrep -x plasmashell | head -1); u=$(ps -o user:32= -p $p)
tr '\\0' '\\n' < /proc/$p/environ | grep -E '^(LANG|LANGUAGE|LC_[A-Z]*|DISPLAY|XAUTHORITY|WAYLAND_DISPLAY|QT_[A-Z_]*|KDE_[A-Z_]*|HOME|USER|PATH|XDG_[A-Z_]*|DBUS_SESSION_BUS_ADDRESS)=' > /run/ku.env
mapfile -t vars < /run/ku.env
cd /home/$u && runuser -u $u -- env "\${vars[@]}" bash /run/ku.sh`;

const disk = process.env.DISK ? ['-drive', `file=${process.env.DISK},format=raw,if=virtio,cache=unsafe`] : [];
const firmware = () => {
  if (!process.env.UEFI) return [];
  const vars = `${process.env.DISK}.vars`;
  sh(`[ -e ${vars} ] || cp /usr/share/OVMF/OVMF_VARS_4M${process.env.SECURE ? '.ms' : ''}.fd ${vars}`);
  return ['-drive', 'if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M' + (process.env.SECURE ? '.ms' : '') + '.fd', '-drive', `if=pflash,format=raw,file=${vars}`];
};
const common = (memory) => ['-machine', process.env.SECURE ? 'q35,smm=on' : 'q35', ...(process.env.SECURE ? ['-global', 'driver=cfi.pflash01,property=secure,value=on'] : []), '-accel', 'kvm', '-cpu', 'max', '-m', memory, '-smp', process.env.CORES || '2', ...(process.env.CARD ? ['-vga', process.env.CARD] : process.env.SCREEN ? ['-vga', 'none', '-device', `VGA,edid=on,xres=${process.env.SCREEN.split('x')[0]},yres=${process.env.SCREEN.split('x')[1]}`] : ['-vga', 'std']), '-audiodev', 'none,id=snd', '-device', 'intel-hda', '-device', 'hda-duplex,audiodev=snd', '-display', 'none', '-device', 'qemu-xhci,id=xhci', '-device', 'usb-tablet',
  '-nic', process.env.OFFLINE ? 'none' : 'user,model=virtio-net-pci', '-virtfs', `local,path=${SHARE},mount_tag=share,security_model=none`, ...disk, ...firmware(),
  '-monitor', `unix:${RUN}/mon,server,nowait`, '-qmp', `unix:${RUN}/qmp,server,nowait`, '-serial', `unix:${RUN}/ser,server,nowait`];
function launch(args) {
  sh('modprobe kvm_intel 2>/dev/null || modprobe kvm_amd');
  const log = openSync(`${RUN}/log`, 'a');
  spawn('qemu-system-x86_64', args, { detached: true, stdio: ['ignore', log, log] }).unref();
}
async function boot([memory = '2048']) {
  rmSync(RUN, { recursive: true, force: true });
  mkdirSync(RUN); mkdirSync(SHARE, { recursive: true });
  launch(common(memory));
}
const click = ([x, y], which = 'left') => new Promise((resolve, reject) => {
  const s = connect(`${RUN}/qmp`);
  const axis = (a, v, max) => ({ type: 'abs', data: { axis: a, value: Math.round(v / max * 32767) } });
  const button = (down) => ({ type: 'btn', data: { button: which, down } });
  const send = (events) => s.write(`${JSON.stringify({ execute: 'input-send-event', arguments: { events } })}\n`);
  s.on('error', reject); s.resume();
  s.on('connect', async () => {
    s.write('{"execute":"qmp_capabilities"}\n'); await pause(0.2);
    send([axis('x', x, WIDE), axis('y', y, HIGH)]); await pause(0.3);
    send([button(true)]); await pause(0.08); send([button(false)]); await pause(0.3);
    s.end(); resolve();
  });
});

const drag = (args) => new Promise((resolve, reject) => {
  const [x1, y1, x2, y2] = args.map(Number);
  const s = connect(`${RUN}/qmp`);
  const at = (x, y) => [['x', x, WIDE], ['y', y, HIGH]].map(([axis, v, max]) => ({ type: 'abs', data: { axis, value: Math.round(v / max * 32767) } }));
  const send = async (events) => { s.write(`${JSON.stringify({ execute: 'input-send-event', arguments: { events } })}\n`); await pause(0.06); };
  s.on('error', reject); s.resume();
  s.on('connect', async () => {
    s.write('{"execute":"qmp_capabilities"}\n'); await pause(0.2);
    await send(at(x1, y1)); await pause(0.4); await send([{ type: 'btn', data: { button: 'left', down: true } }]); await pause(0.2);
    for (let i = 1; i <= 12; i++) await send(at(x1 + (x2 - x1) * i / 12, y1 + (y2 - y1) * i / 12));
    await send([{ type: 'btn', data: { button: 'left', down: false } }]); await pause(0.2);
    s.end(); resolve();
  });
});

async function start([iso = `${OUT}/kooch-0.8-amd64.iso`, memory = '4096', lang = 'fa']) {
  rmSync(RUN, { recursive: true, force: true });
  mkdirSync(RUN); mkdirSync(SHARE, { recursive: true }); mkdirSync(`${OUT}/shots`, { recursive: true });
  sh(`xorriso -osirrox on -indev ${iso} -extract /live ${RUN}/live 2>/dev/null; rm -f ${RUN}/live/*.squashfs`);
  const append = `boot=live components quiet username=kooch user-fullname=Kooch hostname=kooch locales=${lang === 'fa' ? 'fa_IR' : 'en_US'}.UTF-8 keyboard-layouts=us,ir keyboard-options=grp:alt_shift_toggle timezone=Asia/Tehran systemd.debug_shell=ttyS0 ${process.env.APPEND || ''}`;
  const direct = process.env.UEFI ? ['-boot', 'd'] : [];
  launch([...common(memory), '-cdrom', iso, '-kernel', sh(`ls ${RUN}/live/vmlinuz*`).trim(), '-initrd', sh(`ls ${RUN}/live/initrd*`).trim(), '-append', append, ...direct]);
  for (let i = 0; i < 60; i++) {
    await pause(3);
    try {
      if ((await ask(process.env.APPEND ? 'pgrep lightdm || echo no' : 'pgrep -x plasmashell || echo no', 5)).trim() !== 'no') {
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

// Starts the ISO as a real computer would: firmware, boot menu, kernel. No serial shell; only pictures, keys and clicks.
async function plain([iso = `${OUT}/kooch-0.8-amd64.iso`, memory = '4096']) {
  rmSync(RUN, { recursive: true, force: true });
  mkdirSync(RUN); mkdirSync(SHARE, { recursive: true });
  launch([...common(memory), '-cdrom', iso, '-boot', 'd']);
}

// Starts from a USB stick (a raw file), as a laptop does when it boots from the stick that Rufus wrote.
async function stick([image, memory = '4096']) {
  rmSync(RUN, { recursive: true, force: true });
  mkdirSync(RUN); mkdirSync(SHARE, { recursive: true });
  launch([...common(memory), '-drive', `if=none,id=stick,file=${image},format=raw,cache=unsafe`, '-device', 'usb-storage,bus=xhci.0,drive=stick,bootindex=0']);
}

const actions = {
  start, boot, plain, stick, click, rclick: (a) => click(a, 'right'), drag, shot: ([n]) => shot(n),
  ask: async ([c]) => console.log(await ask(c)),
  user: async ([c]) => console.log(await ask(session(c))),
  key: async (keys) => { for (const k of keys) { await monitor(`sendkey ${k}`); await pause(0.15); } },
  type: async ([t]) => { for (const c of t) await monitor(`sendkey ${{ ' ': 'spc', '+': 'shift-equal', '*': 'shift-8', '-': 'minus', '.': 'dot', '/': 'slash' }[c] ?? c}`); },
  wait: ([s]) => pause(Number(s)),
  stop: () => monitor('quit'),
};
// Several steps can be chained with "--".
const steps = [[action]];
for (const a of args) { if (a === '--') steps.push([]); else steps.at(-1).push(a); }
for (const [name, ...rest] of steps) await actions[name](rest);
process.exit(0);
