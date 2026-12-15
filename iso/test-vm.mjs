// Boots the ISO in QEMU with little memory, takes screenshots and asks the running system for its usage.
// Runs as root in the build environment (see README.md): node test-vm.mjs [memoryMB] [cpus] [fa|en]
import { spawn, execFileSync } from 'node:child_process';
import { connect } from 'node:net';
import { mkdirSync, existsSync } from 'node:fs';

const [memory = '2048', cpus = '2', lang = 'fa'] = process.argv.slice(2);
const OUT = process.env.OUT || '/mnt/f/kooch/out';
const ISO = `${OUT}/kooch-0.3-amd64.iso`;
const SHOTS = `${OUT}/shots`;
const pause = (s) => new Promise((r) => setTimeout(r, s * 1000));
mkdirSync(SHOTS, { recursive: true });
mkdirSync('/tmp/boot', { recursive: true });

// Boot the image's own kernel directly, so a root shell on the serial port can be added for this test only.
const sh = (cmd) => execFileSync('bash', ['-c', cmd], { encoding: 'utf8' });
sh(`xorriso -osirrox on -indev ${ISO} -extract /live /tmp/live -extract /boot/grub/grub.cfg /tmp/boot/grub.cfg 2>/dev/null || true`);
const kernel = sh('ls /tmp/live/vmlinuz* | head -1').trim();
const initrd = sh('ls /tmp/live/initrd* | head -1').trim();
const append = (/^\s*linux\s+\S+\s+(.*)$/m.exec(sh('cat /tmp/boot/grub.cfg'))?.[1]
  ?? 'boot=live components quiet username=kooch')
  .replace(/\s*findiso=\S*/, '') // GRUB fills this variable in; here there is no GRUB
  + (lang === 'en' ? ' locales=en_US.UTF-8 timezone=UTC' : '')

const accel = existsSync('/dev/kvm') ? 'kvm' : 'tcg,thread=multi';
console.log(`memory=${memory}MB cpus=${cpus} accel=${accel}\nappend: ${append}`);
const vm = spawn('qemu-system-x86_64', ['-machine', 'q35', '-accel', accel, '-cpu', 'max', '-m', memory, '-smp', cpus,
  '-cdrom', ISO, '-kernel', kernel, '-initrd', initrd, '-append', `${append} systemd.debug_shell=ttyS0`,
  '-vga', 'std', '-display', 'none', '-nic', 'user,model=virtio-net-pci',
  '-monitor', 'unix:/tmp/mon,server,nowait', '-serial', 'unix:/tmp/ser,server,nowait'], { stdio: 'inherit' });
vm.on('exit', (c) => { console.log('qemu exit', c); process.exit(c ?? 1); });
await pause(3);

const monitor = connect('/tmp/mon');
monitor.resume();
const serial = connect('/tmp/ser');
let text = '';
serial.setEncoding('utf8');
serial.on('data', (d) => { text += d; });

async function shot(name) {
  monitor.write(`screendump /tmp/${name}.ppm\n`);
  await pause(3);
  sh(`pnmtopng /tmp/${name}.ppm > ${SHOTS}/${lang}-${name}.png 2>/dev/null`);
  console.log(`shot ${name}`);
}
async function ask(cmd, seconds = 90) {
  const tag = `K${Math.random().toString(36).slice(2, 10)}`;
  text = '';
  serial.write(`${cmd}; echo ${tag.slice(0, 4)}""${tag.slice(4)}\n`);
  for (let i = 0; i < seconds && !text.includes(tag); i++) await pause(1);
  return text.includes(tag) ? text.slice(text.indexOf('\n') + 1, text.indexOf(tag)).replace(/\r/g, '') : null;
}
const key = (k) => monitor.write(`sendkey ${k}\n`);

const started = Date.now();
let up = false;
for (let i = 0; i < 60 && !up; i++) {
  up = /yes/.test((await ask('pgrep -x xfce4-panel >/dev/null && echo yes', 8)) ?? '');
  if (i % 8 === 7) await shot(`boot-${i}`);
}
console.log(up ? `desktop after ${Math.round((Date.now() - started) / 1000)}s (accel=${accel})` : 'DESKTOP DID NOT START');
await ask('stty cols 200', 10);
await pause(60); // let the session settle before measuring
await shot('desktop');
for (const cmd of [
  'free -m', 'swapon --show', 'grep PRETTY /etc/os-release', 'localectl', 'cat /etc/default/locale',
  'systemctl --failed --no-legend --no-pager', 'systemd-analyze --no-pager', 'systemd-analyze blame --no-pager | head -12',
  'systemctl list-units --type=service --state=running --no-legend --no-pager | cut -c1-90',
  'ps -eo rss,user,comm --sort=-rss | head -22',
  'journalctl -b -p err --no-pager | tail -25',
  'runuser -u kooch -- env | grep -i lang; tr "\\0" "\\n" < /proc/$(pgrep -x xfce4-panel)/environ | grep -E "LANG|LC_"',
]) console.log(`\n$ ${cmd}\n${await ask(cmd)}`);

key('meta_l');
await pause(8);
await shot('menu');
for (const k of 'file') key(k);
await pause(5);
await shot('search');
key('esc');
key('esc');
await pause(2);
key('ctrl-alt-t');
await pause(25);
await shot('terminal');
key('meta_l-e');
await pause(25);
await shot('files');
console.log(`\n$ free -m (terminal and file manager open)\n${await ask('free -m')}`);
await ask('runuser -u kooch -- env DISPLAY=:0 pkill xfce4-terminal; runuser -u kooch -- env DISPLAY=:0 pkill -i thunar', 10);
await ask('(runuser -u kooch -- env DISPLAY=:0 XAUTHORITY=/home/kooch/.Xauthority $(tr "\\0" "\\n" < /proc/$(pgrep -x xfce4-panel)/environ | grep -E "^(LANG|XDG_CURRENT_DESKTOP)=" | xargs) DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus xfce4-settings-manager >/dev/null 2>&1 &)', 10);
await pause(10);
await shot('settings');
await ask('rm -f /etc/lightdm/lightdm.conf.d/*live* ; sed -i "s/^autologin/#autologin/" /etc/lightdm/lightdm.conf; systemctl restart lightdm', 30);
await pause(15);
await shot('login');
monitor.write('quit\n');
await pause(2);
process.exit(0);
