#!/usr/bin/python3
"""How the desktop looks: light or dark, and where the bars are.
  main.py                     the window
  main.py --layout NAME       kooch, familiar, dock or side, without a window
"""
import subprocess
import sys
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import kit  # noqa: E402
from gi.repository import Gio, GLib  # noqa: E402
from PyQt6.QtCore import QObject, pyqtProperty, pyqtSignal, pyqtSlot  # noqa: E402

NAMES = ('kooch', 'familiar', 'dock', 'side')
t = kit.t


def config(key, value=None):
    if value is None:
        return subprocess.run(['kreadconfig6', '--file', 'koochrc', '--group', 'Look', '--key', key], capture_output=True, text=True).stdout.strip()
    subprocess.run(['kwriteconfig6', '--file', 'koochrc', '--group', 'Look', '--key', key, value])


def arrange(name):
    """Returns what went wrong, or an empty string."""
    script = f'var want = "{name}", side = "{"right" if kit.FA else "left"}";\n' + (HERE / 'layout.js').read_text(encoding='utf-8')
    try:
        out = Gio.bus_get_sync(Gio.BusType.SESSION).call_sync('org.kde.plasmashell', '/PlasmaShell', 'org.kde.PlasmaShell', 'evaluateScript',
                                                              GLib.Variant('(s)', (script,)), None, Gio.DBusCallFlags.NONE, 20000, None).unpack()[0]
    except GLib.Error as e:
        return e.message
    if 'Error' not in out:
        config('Layout', name)
        return ''
    return out


if sys.argv[1:2] == ['--layout']:
    if sys.argv[2:] and sys.argv[2] in NAMES:
        sys.exit(arrange(sys.argv[2]) or 0)
    sys.exit(__doc__)


class Look(QObject):
    changed = pyqtSignal()
    again = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._busy, self._problem = False, ''
        self.again.connect(self.changed)

    @pyqtProperty(bool, notify=changed)
    def busy(self):
        return self._busy

    @pyqtProperty(str, notify=changed)
    def problem(self):
        return self._problem

    @pyqtProperty(bool, notify=changed)
    def day(self):
        return subprocess.run(['kreadconfig6', '--file', 'kdeglobals', '--group', 'General', '--key', 'ColorScheme'], capture_output=True, text=True).stdout.strip() == 'KoochDay'

    @pyqtProperty(str, notify=changed)
    def layout(self):
        return config('Layout') or 'kooch'

    def work(self, job):
        if self._busy:
            return
        self._busy, self._problem = True, ''
        self.changed.emit()

        def run():
            self._problem = job() or ''
            self._busy = False
            self.again.emit()
        threading.Thread(target=run, daemon=True).start()

    @pyqtSlot(str)
    def arrange(self, name):
        self.work(lambda: arrange(name))

    @pyqtSlot(bool)
    def paint(self, day):
        self.work(lambda: '' if subprocess.run(['kooch-look', 'day' if day else 'night'], capture_output=True).returncode == 0 else t('رنگ عوض نشد.', 'The colours did not change.'))


app = kit.application('org.kooch.look', t('ظاهر کوچ', 'Kooch Look'), 'preferences-desktop-theme')
look = Look()
window = kit.show(app, HERE / 'main.qml', look=look)
code = app.exec()
del window
sys.exit(code)
