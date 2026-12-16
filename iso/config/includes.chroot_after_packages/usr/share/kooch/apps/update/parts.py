"""What this computer is made of, as far as updates go: cards without a driver, and firmware from the makers."""
import json
import re
import subprocess
from pathlib import Path

PCI = Path('/sys/bus/pci/devices')
KIND = {'02': 'network', '03': 'screen', '04': 'sound'}
DRIVER = re.compile(r'^(firmware-|linux-(image|headers)-|.*-microcode$|mesa-|lib(gl1|egl|glx|gbm1|drm|va)|.*-dkms$|nvidia-|xserver-xorg-video-|alsa-ucm|va-driver|intel-media-va|bluez|cups|printer-driver|sane-)')


def read(path):
    try:
        return path.read_text().strip()
    except OSError:
        return ''


def name(slot):
    out = subprocess.run(['lspci', '-s', slot], capture_output=True, text=True).stdout.strip()
    return re.sub(r' \(rev \w+\)$', '', out.split(': ', 1)[-1])


def has(package):
    r = subprocess.run(['dpkg-query', '-W', '-f=${db:Status-Status}', package], capture_output=True, text=True)
    return r.stdout == 'installed'


def cards():
    """[{kind, name, id}]: id is the driver we can offer, or '' for a card that nothing on this computer knows."""
    out = []
    for d in sorted(PCI.glob('*')):
        kind = KIND.get(read(d / 'class')[2:4])
        if not kind:
            continue
        vendor, driver = read(d / 'vendor'), (d / 'driver').resolve().name if (d / 'driver').exists() else ''
        if kind == 'screen' and vendor == '0x10de':
            if driver != 'nvidia':
                out.append({'kind': kind, 'name': name(d.name), 'id': 'nvidia'})
        elif kind == 'network' and vendor == '0x14e4' and not driver and read(d / 'class')[2:6] == '0280':
            out.append({'kind': kind, 'name': name(d.name), 'id': 'broadcom'})
        elif not driver:
            out.append({'kind': kind, 'name': name(d.name), 'id': ''})
    return out


def secure_boot():
    return 'enabled' in subprocess.run(['mokutil', '--sb-state'], capture_output=True, text=True).stdout


def fwupd(*args, wait=90):
    return subprocess.run(['fwupdmgr', *args, '--json'], capture_output=True, text=True, timeout=wait)


def firmware():
    """New firmware from the makers of the computer (BIOS, disk, dock). Asked only when the person checks for updates."""
    try:
        subprocess.run(['fwupdmgr', 'refresh', '--assume-yes'], capture_output=True, timeout=90)
        data = json.loads(fwupd('get-updates').stdout or '{}')
    except (subprocess.TimeoutExpired, ValueError, OSError):
        return []
    out = []
    for d in data.get('Devices', []):
        new = (d.get('Releases') or [{}])[0]
        if new.get('Version'):
            out.append({'id': d.get('DeviceId', ''), 'name': f"{d.get('Vendor', '')} {d.get('Name', '')}".strip(), 'version': new['Version'], 'summary': new.get('Summary', ''), 'security': False})
    return out


def is_driver(package):
    return bool(DRIVER.match(package))


def news():
    """What a newer KoochOS brings. The words travel in the list of packages, so they are known before anything is downloaded."""
    text = subprocess.run(['apt-cache', 'show', '--no-all-versions', 'kooch-desktop'], capture_output=True, text=True).stdout
    m = re.search(r'^Kooch-News: (.*)$', text, re.M)
    try:
        return json.loads(m[1])[0] if m else None
    except (ValueError, LookupError):
        return None
