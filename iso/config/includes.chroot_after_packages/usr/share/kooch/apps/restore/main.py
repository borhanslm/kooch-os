#!/usr/bin/python3
"""The way back: a list of days, one button.   main.py --ask  is for the moment the computer was started from an earlier day."""
import json
import subprocess
import sys
import threading
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import kit  # noqa: E402
from PyQt6.QtCore import QObject, pyqtProperty, pyqtSignal, pyqtSlot  # noqa: E402

TOOL = '/usr/sbin/kooch-restore'
t = kit.t
REASONS = {
    'daily': t('خودکار، روزی یک بار', 'Automatic, once a day'), 'update': t('قبل از به‌روزرسانی یا نصب', 'Before an update or an installation'),
    'manual': t('خودتان ساختید', 'Made by you'), 'before-restore': t('سیستم، قبل از آخرین برگشت', 'The system before the last time you went back'),
}


def solar(ts):
    """Day and time in the calendar of the desktop; the panel clock does the same sum."""
    d = datetime.fromtimestamp(ts)
    if not kit.FA:
        return d.strftime('%A, %d %B'), d.strftime('%H:%M')
    out = subprocess.run(['kooch-clock', *d.strftime('%Y %m %d %H %M').split()], capture_output=True, text=True).stdout
    day, clock = out.split('<txt>')[1].split('</txt>')[0].rsplit(None, 1)
    return day.strip(), clock


class Restore(QObject):
    changed = pyqtSignal()
    finished = pyqtSignal(str, bool)

    def __init__(self):
        super().__init__()
        self._busy, self._points, self._status = '', [], {'possible': False, 'inside': None}
        self.read()

    def read(self):
        self._status = json.loads(subprocess.run([TOOL, 'status'], capture_output=True, text=True).stdout or '{"possible": false, "inside": null}')
        points = json.loads(subprocess.run([TOOL, 'list'], capture_output=True, text=True).stdout or '[]')
        today = datetime.now().date()
        self._points = []
        for p in points:
            day, clock = solar(p['time'])
            ago = (today - datetime.fromtimestamp(p['time']).date()).days
            near = {0: t('امروز', 'Today'), 1: t('دیروز', 'Yesterday')}.get(ago)
            self._points.append({'id': p['id'], 'day': f'{near}، {day}' if near and kit.FA else f'{near}, {day}' if near else day, 'clock': clock, 'reason': REASONS.get(p['reason'], p['reason'])})
        self.changed.emit()

    @pyqtProperty(bool, notify=changed)
    def possible(self):
        return bool(self._status['possible'])

    @pyqtProperty(str, notify=changed)
    def inside(self):
        return self._status['inside'] or ''

    @pyqtProperty('QVariant', notify=changed)
    def points(self):
        return self._points

    @pyqtProperty(str, notify=changed)
    def busy(self):
        return self._busy

    @pyqtSlot(str, str)
    def do(self, action, arg):
        """Runs with the administrator password, which the desktop itself asks for."""
        if self._busy:
            return
        self._busy = action
        self.changed.emit()

        def work():
            r = subprocess.run(['pkexec', TOOL, action, arg], capture_output=True, text=True)
            if r.returncode:
                print(r.returncode, r.stderr)
            self._busy = ''
            self.read()
            self.finished.emit(action, r.returncode == 0)
        threading.Thread(target=work, daemon=True).start()

    @pyqtSlot()
    def restart(self):
        subprocess.Popen(['systemctl', 'reboot'])


app = kit.application('org.kooch.restore', t('دکمه‌ی برگشت', 'Go back'), 'kooch-restore')
restore = Restore()
ask = '--ask' in sys.argv
if ask and not restore.inside:
    sys.exit(0)
window = kit.show(app, HERE / 'main.qml', restore=restore)
code = app.exec()
del window
sys.exit(code)
