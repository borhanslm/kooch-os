#!/usr/bin/python3
"""Hardware check: does every part of this computer work under KoochOS? Graphics, Wi-Fi, Bluetooth, sound, microphone,
camera, battery, brightness, touchpad, disk, Secure Boot, sleep. Some parts are checked alone, some ask the person
("did you hear it?"). At the end a Persian report is written to a file. Nothing is sent anywhere: the person sends the
file to us if they want, and the report holds no serial numbers or network addresses."""
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import kit  # noqa: E402
from PyQt6.QtCore import QObject, QUrl, pyqtProperty, pyqtSignal, pyqtSlot  # noqa: E402
from PyQt6.QtGui import QDesktopServices  # noqa: E402

t = kit.t
ENV = {**os.environ, 'LC_ALL': 'C'}
GOOD, WARN, BAD, ASK, NONE = 'good', 'warn', 'bad', 'ask', 'none'  # none: this computer has no such part


def run(*cmd, wait=10):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=wait, env=ENV).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ''


def read(path):
    try:
        return Path(path).read_text(errors='replace').strip()
    except OSError:
        return ''


def fa_num(n):
    return str(n).translate(str.maketrans('0123456789.', '۰۱۲۳۴۵۶۷۸۹٫')) if kit.FA else str(n)


# --- the parts -------------------------------------------------------------------------------------------------------

def machine():
    vendor, product, version = (read(f'/sys/class/dmi/id/{k}') for k in ('sys_vendor', 'product_name', 'product_version'))
    name = ' '.join(x for x in (vendor, version if vendor.upper() == 'LENOVO' and version else product) if x) or t('ناشناخته', 'unknown')
    cpu = (re.search(r'model name\s*:\s*(.+)', read('/proc/cpuinfo')) or [None, ''])[1]
    mem = int((re.search(r'MemTotal:\s*(\d+)', read('/proc/meminfo')) or [0, '0'])[1]) / 1048576
    return name, cpu, round(mem, 1)


def graphics():
    cards = []
    for line in re.split(r'\n(?=\S)', run('lspci', '-nnk')):
        if re.search(r'VGA|3D controller|Display controller', line.split('\n')[0]):
            name = re.sub(r'^\S+ [^:]+: ', '', line.split('\n')[0])
            used = (re.search(r'Kernel driver in use: (\S+)', line) or [None, ''])[1]
            cards.append((name, used))
    if not cards:
        return NONE, t('کارت گرافیک پیدا نشد', 'No graphics card found'), ''
    nvidia = [c for c in cards if 'NVIDIA' in c[0]]
    detail = '، '.join(f'{n} ({u or t("بدون درایور", "no driver")})' for n, u in cards) if kit.FA else ', '.join(f'{n} ({u or "no driver"})' for n, u in cards)
    if nvidia and nvidia[0][1] != 'nvidia':
        return WARN, t('کارت NVIDIA با درایور ساده کار می‌کند', 'The NVIDIA card runs on the simple driver'), \
            detail + '\n' + t('برای سرعت کامل، درایور NVIDIA را از «به‌روزرسانی کوچ» نصب کنید.', 'For full speed, install the NVIDIA driver from Kooch Update.')
    if any(not u for _, u in cards):
        return WARN, t('یک کارت گرافیک درایور ندارد', 'A graphics card has no driver'), detail
    return GOOD, t('گرافیک کار می‌کند', 'Graphics work'), detail


def network():
    devs = [l.split(':') for l in run('nmcli', '-t', '-f', 'TYPE,STATE,DEVICE', 'device').splitlines()]
    wifi = [d for d in devs if d[0] == 'wifi']
    if not wifi:
        return BAD if Path('/sys/class/ieee80211').exists() else NONE, t('وای‌فای پیدا نشد', 'No Wi-Fi found'), \
            t('اگر این کامپیوتر وای‌فای دارد، شاید درایورش در «به‌روزرسانی کوچ» باشد (مثلاً Broadcom).', 'If this computer has Wi-Fi, its driver may be in Kooch Update (Broadcom, for example).')
    driver = os.path.basename(os.path.realpath(f'/sys/class/net/{wifi[0][2]}/device/driver')) if wifi[0][2] else ''
    if wifi[0][1].startswith('connected'):
        return GOOD, t('وای‌فای وصل است', 'Wi-Fi is connected'), t('درایور: ', 'Driver: ') + driver
    if 'unavailable' in wifi[0][1]:
        return WARN, t('وای‌فای خاموش است', 'Wi-Fi is off'), t('شاید کلید هواپیما روشن است.', 'Perhaps airplane mode is on.')
    return ASK, t('وای‌فای هست، ولی وصل نیست', 'Wi-Fi is there but not connected'), \
        t('از نشان شبکه کنار ساعت به یک وای‌فای وصل شوید، بعد «بررسی دوباره» را بزنید.', 'Connect to a Wi-Fi from the network sign by the clock, then check again.')


def bluetooth():
    if not Path('/sys/class/bluetooth').exists() or not os.listdir('/sys/class/bluetooth'):
        return NONE, t('بلوتوث ندارد', 'No Bluetooth'), ''
    blocked = 'Soft blocked: yes' in run('rfkill', 'list', 'bluetooth')
    return (WARN, t('بلوتوث خاموش است', 'Bluetooth is off'), t('از نشان بلوتوث کنار ساعت روشنش کنید.', 'Turn it on from the Bluetooth sign by the clock.')) if blocked \
        else (GOOD, t('بلوتوث هست', 'Bluetooth is there'), '')


def sinks(kind):
    """Sound outputs ('sinks') or inputs ('sources') as PipeWire knows them, by their names."""
    want = 'Audio/Sink' if kind == 'sinks' else 'Audio/Source'
    try:
        nodes = json.loads(run('pw-dump') or '[]')
    except ValueError:
        return []
    return [o['info']['props'].get('node.description', '') for o in nodes
            if o.get('type', '').endswith('Node') and (o.get('info') or {}).get('props', {}).get('media.class') == want]


def sound():
    s = sinks('sinks')
    if not s:
        return BAD, t('هیچ خروجی صدایی پیدا نشد', 'No sound output found'), ''
    return ASK, t('صدا: آزمایش را بزنید', 'Sound: press Test'), '، '.join(s) if kit.FA else ', '.join(s)


def microphone():
    s = sinks('sources')
    if not s:
        return NONE, t('میکروفون پیدا نشد', 'No microphone found'), ''
    return ASK, t('میکروفون: ضبط ۳ ثانیه‌ای', 'Microphone: 3-second recording'), t('بعد از زدن «ضبط»، سه ثانیه حرف بزنید؛ صدایتان پخش می‌شود.', 'After Record, speak for three seconds; you will hear yourself.') + '\n' + ('، '.join(s) if kit.FA else ', '.join(s))


def camera():
    names = [read(f'/sys/class/video4linux/{d}/name') for d in sorted(os.listdir('/sys/class/video4linux'))] if Path('/sys/class/video4linux').exists() else []
    names = sorted(set(n for n in names if n))
    return (GOOD, t('دوربین پیدا شد', 'Camera found'), '، '.join(names) if kit.FA else ', '.join(names)) if names \
        else (NONE, t('دوربین پیدا نشد', 'No camera found'), '')


def battery():
    bats = sorted(Path('/sys/class/power_supply').glob('BAT*'))
    if not bats:
        return NONE, t('باتری ندارد', 'No battery'), ''
    b = bats[0]
    cap = read(b / 'capacity')
    full = read(b / 'energy_full') or read(b / 'charge_full')
    design = read(b / 'energy_full_design') or read(b / 'charge_full_design')
    health = round(100 * int(full) / int(design)) if full.isdigit() and design.isdigit() and int(design) else None
    text = t(f'شارژ: {fa_num(cap)}٪', f'Charge: {cap}%') + (t(f'، سلامت: {fa_num(health)}٪', f', health: {health}%') if health else '')
    if health is not None and health < 60:
        return WARN, t('باتری فرسوده است', 'The battery is worn'), text + '\n' + t('باتری کمتر از ۶۰٪ گنجایش اولش را دارد.', 'The battery holds less than 60% of its first capacity.')
    return GOOD, t('باتری سالم است', 'The battery is fine'), text


def backlights():
    return sorted(Path('/sys/class/backlight').glob('*')) if Path('/sys/class/backlight').exists() else []


def brightness():
    if not backlights():
        return NONE, t('روشنایی صفحه کنترل‌شدنی نیست', 'Screen brightness cannot be controlled'), t('برای مانیتورهای جدا عادی است.', 'Normal for separate monitors.')
    return ASK, t('روشنایی: کلیدهای روشنایی را بزنید', 'Brightness: press the brightness keys'), t('یک بار کم و یک بار زیاد کنید.', 'Turn it down once and up once.')


def touchpad():
    if 'touchpad' not in read('/proc/bus/input/devices').lower():
        return NONE, t('تاچ‌پد ندارد', 'No touchpad'), ''
    return GOOD, t('تاچ‌پد پیدا شد', 'Touchpad found'), t('تنظیمش در پنجره‌ی «ماوس و تاچ‌پد» است.', 'Its settings are in the Mouse and touchpad window.')


def disk():
    rows = [l.split(None, 3) for l in run('lsblk', '-dno', 'NAME,ROTA,SIZE,MODEL').splitlines()]
    rows = [r for r in rows if r and not r[0].startswith(('loop', 'zram', 'sr', 'ram'))]
    if not rows:
        return WARN, t('دیسک دیده نشد', 'No disk seen'), ''
    parts = [f'{(r[3] if len(r) > 3 else r[0]).strip()} {r[2]} ' + (t('(SSD)', '(SSD)') if r[1] == '0' else t('(دیسک چرخان)', '(spinning)')) for r in rows]
    return GOOD, t('دیسک', 'Disk'), '\n'.join(parts)


def secureboot():
    state = run('mokutil', '--sb-state')
    if 'enabled' in state:
        return GOOD, t('Secure Boot روشن است و کوچ با آن کار می‌کند', 'Secure Boot is on and KoochOS works with it'), ''
    if 'disabled' in state:
        return GOOD, t('Secure Boot خاموش است', 'Secure Boot is off'), ''
    return NONE, t('این کامپیوتر به شیوه‌ی قدیمی (BIOS) روشن شده است', 'This computer started the old way (BIOS)'), ''


def sleep():
    mode = read('/sys/power/mem_sleep')
    return ASK, t('خواب: درِ لپ‌تاپ را ببندید و باز کنید', 'Sleep: close and open the lid'), \
        t('یا از دکمه‌ی «خاموش» در منو «خواب» را بزنید. بعد از بیدار شدن، جواب بدهید.', 'Or use Sleep from the Power button in the menu. After waking up, answer here.') + \
        (f'\n({mode})' if mode else '')


PARTS = [('graphics', t('گرافیک', 'Graphics'), 'video-display', graphics), ('wifi', t('وای‌فای', 'Wi-Fi'), 'network-wireless', network),
         ('bluetooth', t('بلوتوث', 'Bluetooth'), 'preferences-system-bluetooth', bluetooth), ('sound', t('صدا', 'Sound'), 'audio-volume-high', sound),
         ('mic', t('میکروفون', 'Microphone'), 'audio-input-microphone', microphone), ('camera', t('دوربین', 'Camera'), 'camera-web', camera),
         ('battery', t('باتری', 'Battery'), 'battery', battery), ('brightness', t('روشنایی صفحه', 'Screen brightness'), 'video-display-brightness', brightness),
         ('touchpad', t('تاچ‌پد', 'Touchpad'), 'input-touchpad', touchpad), ('disk', t('دیسک', 'Disk'), 'drive-harddisk', disk),
         ('secureboot', 'Secure Boot', 'security-high', secureboot), ('sleep', t('خواب', 'Sleep'), 'system-suspend', sleep)]
ACTIONS = {'sound': t('آزمایش', 'Test'), 'mic': t('ضبط', 'Record'), 'sleep': '', 'wifi': ''}


class Check(QObject):
    changed = pyqtSignal()
    again = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._rows, self._busy, self._saved, self._watching = {}, False, '', False
        self._info = machine()
        self.again.connect(self.changed)
        self.look()

    @pyqtSlot()
    def look(self):
        if self._busy:
            return
        self._busy = True
        self.changed.emit()

        def job():
            for key, name, icon, test in PARTS:
                old = self._rows.get(key)
                if old and old['answered']:
                    continue  # what the person told us stays
                try:
                    state, title, text = test()
                except Exception as e:  # one broken check must not stop the others
                    state, title, text = WARN, name, str(e)[-120:]
                self._rows[key] = {'key': key, 'name': name, 'icon': icon, 'state': state, 'title': title, 'text': text,
                                   'action': ACTIONS.get(key, '') if state == ASK else '', 'answered': False,
                                   'ask': state == ASK and key in ('sleep', 'brightness'),
                                   'open': t('محافظت از باتری', 'Battery protection') if key == 'battery' and state != NONE else ''}
            self._busy = False
            self.again.emit()
            if self._rows.get('brightness', {}).get('state') == ASK:
                self.watch_brightness()
        threading.Thread(target=job, daemon=True).start()

    def answer(self, key, ok, text=None):
        r = self._rows[key]
        r['state'], r['answered'], r['action'], r['ask'] = (GOOD if ok else BAD), True, '', False
        r['title'] = f"{r['name']}: " + (t('کار می‌کند', 'works') if ok else t('کار نمی‌کند', 'does not work'))
        if text is not None:
            r['text'] = text
        self.again.emit()

    @pyqtSlot(str, bool)
    def tell(self, key, ok):
        """The person's own answer: heard it, it woke up, and so on."""
        self.answer(key, ok)

    def watch_brightness(self):
        """Brightness keys: the value in /sys changes when they work. Waits two minutes, then asks instead."""
        if self._watching:
            return
        self._watching = True

        def job():
            files = [b / 'brightness' for b in backlights()]
            first = [read(f) for f in files]
            seen = set()
            end = time.monotonic() + 120
            while time.monotonic() < end:
                now = [read(f) for f in files]
                for a, b in zip(first, now):
                    if a.isdigit() and b.isdigit():
                        seen.add('down' if int(b) < int(a) else 'up' if int(b) > int(a) else '')
                first = now
                if {'down', 'up'} <= seen:
                    self.answer('brightness', True, t('کلیدهای روشنایی کار می‌کنند.', 'The brightness keys work.'))
                    break
                time.sleep(0.3)
            self._watching = False
        threading.Thread(target=job, daemon=True).start()

    @pyqtSlot(str)
    def act(self, key):
        r = self._rows[key]
        if key == 'sound':
            for f in ('/usr/share/sounds/freedesktop/stereo/audio-test-signal.oga', '/usr/share/sounds/freedesktop/stereo/complete.oga',
                      '/usr/share/sounds/ocean/stereo/desktop-login.oga'):
                if Path(f).exists():
                    subprocess.Popen(['pw-play', f] if shutil.which('pw-play') else ['paplay', f], start_new_session=True)
                    break
            r['text'] = t('شنیدید؟', 'Did you hear it?')
            r['action'] = ''
            r['ask'] = True
        elif key == 'mic':
            r['action'], r['text'] = '', t('در حال ضبط… حرف بزنید', 'Recording… speak now')
            self.again.emit()

            def job():
                f = Path(tempfile.gettempdir()) / f'kooch-mic-{os.getuid()}.wav'
                rec = ['pw-record', '--channels', '1', str(f)] if shutil.which('pw-record') else ['parecord', '--channels=1', str(f)]
                p = subprocess.Popen(rec)
                time.sleep(3)
                p.terminate()
                p.wait(5)
                r['text'], r['ask'] = t('در حال پخش… صدای خودتان را شنیدید؟', 'Playing… did you hear yourself?'), True
                self.again.emit()
                subprocess.run(['pw-play', str(f)] if shutil.which('pw-play') else ['paplay', str(f)], timeout=10)
                f.unlink(missing_ok=True)
            threading.Thread(target=job, daemon=True).start()
        self.again.emit()

    @pyqtProperty('QVariant', notify=changed)
    def rows(self):
        return [self._rows[k] for k, *_ in PARTS if k in self._rows]

    @pyqtProperty(bool, notify=changed)
    def busy(self):
        return self._busy

    @pyqtProperty(str, constant=True)
    def model(self):
        return self._info[0]

    @pyqtProperty(str, constant=True)
    def summary(self):
        name, cpu, mem = self._info
        return f'{cpu} · ' + t(f'{fa_num(mem)} گیگابایت حافظه', f'{mem} GB memory')

    @pyqtProperty(str, notify=changed)
    def saved(self):
        return self._saved

    @pyqtSlot()
    def report(self):
        """A Persian text file on the desktop, or in the home folder when there is no desktop folder."""
        name, cpu, mem = self._info
        sign = {GOOD: '✓', WARN: '!', BAD: '✗', ASK: '?', NONE: '–'}
        version = run('dpkg-query', '-W', '-f=${Version}', 'kooch-desktop') or '?'
        lines = [t('گزارش سخت‌افزار کوچ', 'KoochOS hardware report'), '=' * 30,
                 t('تاریخ: ', 'Date: ') + datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
                 t('کامپیوتر: ', 'Computer: ') + name, t('پردازنده: ', 'Processor: ') + cpu,
                 t('حافظه: ', 'Memory: ') + f'{mem} GB', t('نسخه‌ی کوچ: ', 'KoochOS version: ') + version,
                 t('هسته: ', 'Kernel: ') + os.uname().release, '']
        for r in self.rows:
            lines.append(f"{sign[r['state']]} {r['title']}")
            lines += ['    ' + x for x in r['text'].splitlines() if x]
        lines += ['', t('--- جزئیات فنی (برای سازندگان کوچ) ---', '--- Technical details (for the KoochOS makers) ---'),
                  run('lspci', '-nnk').strip(), '', run('lsusb').strip(), '',
                  run('cat', '/proc/cmdline').strip(), read('/sys/power/mem_sleep'),
                  run('journalctl', '-b', '-p', '3', '-q', '--no-pager', '-n', '40', '-o', 'cat').strip()]
        folder = Path(run('xdg-user-dir', 'DESKTOP').strip() or Path.home())
        if not folder.is_dir():
            folder = Path.home()
        path = folder / (t('گزارش-سخت‌افزار-کوچ', 'koochos-hardware-report') + datetime.datetime.now().strftime('-%Y%m%d-%H%M') + '.txt')
        path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
        self._saved = str(path)
        self.changed.emit()

    @pyqtSlot()
    def battery(self):
        subprocess.Popen(['/usr/bin/python3', str(HERE.parent / 'battery' / 'main.py')], start_new_session=True)

    @pyqtSlot()
    def show(self):
        if self._saved:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(Path(self._saved).parent)))


app = kit.application('org.kooch.hardware', t('بررسی سخت‌افزار', 'Hardware check'), 'computer')
check = Check()
window = kit.show(app, HERE / 'main.qml', check=check)
code = app.exec()
del window
sys.exit(code)
