// Boots the ISO the way a real computer does, through its own GRUB menu, and takes screenshots.
// node test-grub.mjs bios|uefi
import { spawn, execFileSync } from 'node:child_process';
import { connect } from 'node:net';
import { mkdirSync } from 'node:fs';

const mode = process.argv[2] ?? 'bios';
const OUT = process.env.OUT || '/mnt/f/kooch/out';
const pause = (s) => new Promise((r) => setTimeout(r, s * 1000));
mkdirSync(`${OUT}/shots`, { recursive: true });
const firmware = mode === 'uefi' ? ['-drive', 'if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd'] : [];
const vm = spawn('qemu-system-x86_64', ['-machine', 'q35', '-accel', 'kvm', '-cpu', 'max', '-m', '2048', '-smp', '2', ...firmware,
  '-cdrom', `${OUT}/kooch-0.3-amd64.iso`, '-vga', 'std', '-display', 'none', '-monitor', `unix:/tmp/mon-${mode},server,nowait`], { stdio: 'inherit' });
await pause(2);
const monitor = connect(`/tmp/mon-${mode}`);
monitor.resume();
async function shot(name) {
  monitor.write(`screendump /tmp/${name}.ppm\n`);
  await pause(2);
  execFileSync('bash', ['-c', `pnmtopng /tmp/${name}.ppm > ${OUT}/shots/${name}.png 2>/dev/null`]);
}
await pause(10);
await shot(`${mode}-menu`);
monitor.write('sendkey ret\n');
await pause(90);
await shot(`${mode}-desktop`);
monitor.write('quit\n');
await pause(2);
vm.kill();
process.exit(0);
