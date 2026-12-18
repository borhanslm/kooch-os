#!/usr/bin/python3
"""Battery: how full and how worn the battery is, and battery protection (usr/sbin/kooch-battery)."""
import json
import subprocess
import sys
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import kit  # noqa: E402
from PyQt6.QtCore import QObject, QTimer, pyqtProperty, pyqtSignal, pyqtSlot  # noqa: E402

t = kit.t
HELPER = '/usr/sbin/kooch-battery'


def said(r):
    if r.returncode == 0:
        return ''
    first = (r.stderr or r.stdout or '').strip().split('\n')[0]
    if '|' in first:
        fa, en = first.split('|', 1)
        return t(fa, en)
    return t('اجازه داده نشد.', 'It was not allowed.') if r.returncode in (126, 127) else first[-200:]


class Battery(QObject):
    changed = pyqtSignal()
    again = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._s, self._busy, self._problem = {}, False, ''
        self.again.connect(self.changed)
        self.timer = QTimer(self)
        self.timer.setInterval(5000)
        self.timer.timeout.connect(self.read)
        self.timer.start()
        self.read()

    def read(self):
        def run():
            try:
                s = json.loads(subprocess.run([HELPER, 'status'], capture_output=True, text=True, timeout=10).stdout or '{}')
            except (ValueError, OSError, subprocess.TimeoutExpired):
                return
            if s != self._s:
                self._s = s
                self.again.emit()
        threading.Thread(target=run, daemon=True).start()

    @pyqtProperty('QVariant', notify=changed)
    def info(self):
        return self._s

    @pyqtProperty(bool, notify=changed)
    def busy(self):
        return self._busy

    @pyqtProperty(str, notify=changed)
    def problem(self):
        return self._problem

    @pyqtSlot(bool)
    def protect(self, on):
        if self._busy:
            return
        self._busy, self._problem = True, ''
        self.changed.emit()

        def run():
            self._problem = said(subprocess.run(['pkexec', HELPER, 'on' if on else 'off'], capture_output=True, text=True))
            self._busy = False
            self.again.emit()
            self.read()
        threading.Thread(target=run, daemon=True).start()


app = kit.application('org.kooch.battery', t('باتری', 'Battery'), 'battery')
battery = Battery()
window = kit.show(app, HERE / 'main.qml', battery=battery)
code = app.exec()
del window
sys.exit(code)
