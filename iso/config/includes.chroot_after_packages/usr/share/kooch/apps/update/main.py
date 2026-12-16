#!/usr/bin/python3
"""Kooch Update: new features, drivers, security and programs on one page."""
import platform
import re
import subprocess
import sys
import threading
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'store'))
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
import engine as eng  # noqa: E402
import parts  # noqa: E402
from gi.repository import Gio, GLib  # noqa: E402
from PyQt6.QtCore import QObject, pyqtProperty, pyqtSignal, pyqtSlot  # noqa: E402

t = kit.t
AUTO = Path('/etc/apt/apt.conf.d/20auto-upgrades')
EMPTY = {'kooch': [], 'system': [], 'drivers': [], 'apps': [], 'firmware': []}
REFUSED = {
    'live': t('از روی فلش نمی‌شود درایور گذاشت. اول کوچ را نصب کنید.', 'Drivers cannot be added while running from USB. Install KoochOS first.'),
    'secure-boot': t('Secure Boot روشن است و این درایور را قبول نمی‌کند. آن را در تنظیم BIOS خاموش کنید و دوباره بزنید.', 'Secure Boot is on and refuses this driver. Turn it off in the BIOS settings and try again.'),
    'not-supported': t('برای این کارت درایور سازنده پیدا نشد. همان درایور فعلی بهترین انتخاب است.', 'The maker has no driver for this card. The present one is the best choice.'),
    'not-built': t('درایور با این نسخه‌ی سیستم جور نشد و برداشته شد. چیزی عوض نشده است.', 'The driver does not fit this version of the system and was taken away again. Nothing has changed.'),
}


class Update(QObject):
    changed = pyqtSignal()
    message = pyqtSignal(str, str)

    def __init__(self):
        super().__init__()
        self._found, self._busy, self._progress, self._known, self._problem = dict(EMPTY), 'checking', 0.0, False, ''
        self._news, self._cards = None, []
        self.cancel = None
        self.start(self.find)

    def start(self, job):
        def run():
            try:
                job()
            except eng.Cancelled:
                pass  # the password window was closed
            except Exception as e:  # whatever happened, the person must see that it did not work
                traceback.print_exc()
                self._problem = self.explain(e.message if isinstance(e, GLib.Error) else str(e))
            self._busy, self.cancel = '', None
            self.changed.emit()
        threading.Thread(target=run, daemon=True).start()

    @staticmethod
    def explain(text):
        low = text.casefold()
        if any(w in low for w in ('offline', 'resolve', 'timed out', 'timeout', 'connect', 'network', 'curl', '403', 'unreachable', 'failed to fetch')):
            return t('دانلود انجام نشد. اینترنت را بررسی کنید و دوباره بزنید. چیزی نیمه‌کاره نمانده است.', 'The download failed. Check the internet and try again. Nothing is left half done.')
        if 'space' in low:
            return t('دیسک جای کافی ندارد. چند فایل بزرگ را پاک کنید و دوباره بزنید.', 'The disk is full. Remove a few large files and try again.')
        if 'lock' in low:
            return t('یک نصب دیگر در حال انجام است. چند دقیقه‌ی دیگر دوباره بزنید.', 'Another installation is running. Try again in a few minutes.')
        return t('انجام نشد: ', 'It did not work: ') + text[-200:]

    # --- looking ------------------------------------------------------------------------------
    def find(self):
        self._cards = parts.cards()
        self.changed.emit()
        system, apps = eng.updates(None, strict=True)
        found = {k: [] for k in EMPTY}
        for p in system:
            found['kooch' if p['name'].startswith('kooch-') else 'drivers' if parts.is_driver(p['name']) else 'system'].append(p)
        found['apps'] = apps
        self._news = parts.news() if found['kooch'] else None
        self._found, self._known = found, True
        self.changed.emit()
        if not Path('/run/live').is_dir():
            self._found = {**found, 'firmware': parts.firmware()}

    @pyqtSlot()
    def look(self):
        if not self._busy:
            self._busy, self._problem = 'checking', ''
            self.changed.emit()
            self.start(self.find)

    @pyqtProperty('QVariant', notify=changed)
    def found(self):
        return self._found

    @pyqtProperty(int, notify=changed)
    def total(self):
        return sum(len(self._found[k]) for k in ('kooch', 'system', 'drivers', 'apps'))

    @pyqtProperty('QVariant', notify=changed)
    def news(self):
        return {'version': self._news['version'], 'lines': self._news['fa' if kit.FA else 'en']} if self._news else {'version': '', 'lines': []}

    @pyqtProperty(bool, notify=changed)
    def missed(self):
        return eng.missed

    @pyqtProperty('QVariant', notify=changed)
    def cards(self):
        return self._cards

    @pyqtProperty(str, notify=changed)
    def busy(self):
        return self._busy

    @pyqtProperty(bool, notify=changed)
    def known(self):
        return self._known

    @pyqtProperty(str, notify=changed)
    def problem(self):
        return self._problem

    @pyqtProperty(float, notify=changed)
    def progress(self):
        return self._progress

    @pyqtProperty(bool, constant=True)
    def live(self):
        return Path('/run/live').is_dir()

    @pyqtProperty(bool, notify=changed)
    def restartNeeded(self):
        """A newer kernel waits on the disk, or a package asked for a restart."""
        return not self.live and (Path('/run/reboot-required').exists() or any(
            f.stat().st_mtime > Path('/proc/1').stat().st_mtime for f in Path('/boot').glob('initrd.img-*') if not f.name.endswith(platform.release())))

    @pyqtProperty(str, constant=True)
    def version(self):
        m = re.search(r'^VERSION_ID="?([^"\n]+)', Path('/etc/os-release').read_text(), re.M)
        return m[1] if m else ''

    @pyqtProperty(float, notify=changed)
    def last(self):
        """When something was last installed by an update, in milliseconds; 0 when never."""
        try:
            times = re.findall(r'^Start-Date: (\S+)  (\S+)(?:\n(?!End-Date).*)*\nUpgrade: ', Path('/var/log/apt/history.log').read_text(), re.M)
            return time.mktime(time.strptime(' '.join(times[-1]), '%Y-%m-%d %H:%M:%S')) * 1000 if times else 0.0
        except (OSError, ValueError):
            return 0.0

    # --- doing --------------------------------------------------------------------------------
    def step(self, f):
        if abs(f - self._progress) >= 0.01:
            self._progress = min(1.0, f)
            self.changed.emit()

    def work(self, kind, job):
        if self._busy:
            return
        self._busy, self._problem, self._progress = kind, '', 0.0
        self.cancel = Gio.Cancellable()
        self.changed.emit()
        self.start(job)

    @pyqtSlot()
    def all(self):
        f = self._found
        system, apps = [x['id'] for k in ('kooch', 'system', 'drivers') for x in f[k]], [x['id'] for x in f['apps']]

        def job():
            eng.update_all(system, apps, self.step, self.cancel)
            self._found = {**EMPTY, 'firmware': f['firmware']}
            self._news = None
            self.message.emit('good', t('همه‌چیز به‌روز شد.', 'Everything is up to date.'))
        self.work('updating', job)

    def root(self, *args):
        r = subprocess.run(['pkexec', '/usr/sbin/kooch-update', *args], capture_output=True, text=True)
        print(r.stdout[-3000:], r.stderr[-1000:])
        if r.returncode in (126, 127):  # the password window was closed
            raise eng.Cancelled()
        if r.returncode:
            why = (r.stderr.strip().splitlines() or ['?'])[-1]
            self._problem = REFUSED.get(why) or self.explain(r.stdout[-400:] + why)
        return r.returncode == 0

    @pyqtSlot(str)
    def driver(self, which):
        def job():
            if self.root('driver', which):
                self.message.emit('good', t('درایور نصب شد. بعد از راه‌اندازی دوباره کار می‌کند.', 'The driver is installed. It works after a restart.'))
            self._cards = parts.cards()
        self.work('driver', job)

    @pyqtSlot(str)
    def firmware(self, device):
        def job():
            r = subprocess.run(['fwupdmgr', 'update', device, '--assume-yes', '--no-reboot-check'], capture_output=True, text=True)
            print(r.stdout[-2000:], r.stderr[-1000:])
            if r.returncode == 0:
                self._found = {**self._found, 'firmware': [x for x in self._found['firmware'] if x['id'] != device]}
                self.message.emit('good', t('آماده شد. با راه‌اندازی دوباره کامل می‌شود؛ آن موقع لپ‌تاپ را از برق نکشید.', 'Ready. It is completed at the next restart; keep the computer plugged in then.'))
            else:
                self._problem = t('نصب نشد. لپ‌تاپ را به برق وصل کنید و دوباره بزنید.', 'It was not installed. Connect the charger and try again.')
        self.work('firmware', job)

    @pyqtProperty(bool, notify=changed)
    def automatic(self):
        try:
            return 'Unattended-Upgrade "1"' in AUTO.read_text()
        except OSError:
            return False

    @pyqtSlot(bool)
    def setAutomatic(self, on):
        self.work('setting', lambda: self.root('auto', 'on' if on else 'off'))

    @pyqtSlot()
    def stop(self):
        if self.cancel:
            self.cancel.cancel()

    @pyqtSlot()
    def restart(self):
        subprocess.Popen(['systemctl', 'reboot'])

    @pyqtSlot()
    def goBack(self):
        subprocess.Popen(['/usr/bin/python3', str(HERE.parent / 'restore/main.py')], start_new_session=True)


app = kit.application('org.kooch.update', t('به‌روزرسانی کوچ', 'Kooch Update'), 'kooch-update')
updates = Update()
window = kit.show(app, HERE / 'main.qml', updates=updates)
code = app.exec()
del window
sys.exit(code)
