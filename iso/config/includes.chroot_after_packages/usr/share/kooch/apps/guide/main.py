#!/usr/bin/python3
"""Show me: pick a task, and Kooch opens the right window and draws a ring around the next thing to click.

The place of a button comes from two sources: the accessibility tree of the program says where it is inside its
window, and the window manager says where the window is. Both stay on this computer.
  main.py [task id]
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import kit  # noqa: E402
import gi  # noqa: E402

gi.require_version('Atspi', '2.0')
from gi.repository import Atspi, GLib  # noqa: E402
from PyQt6.QtCore import QObject, QTimer, pyqtClassInfo, pyqtProperty, pyqtSignal, pyqtSlot  # noqa: E402
from PyQt6.QtDBus import QDBusConnection, QDBusInterface, QDBusMessage, QDBusVariant  # noqa: E402

BUS = QDBusConnection.sessionBus()
NAME = 'org.kooch.guide'
KWIN = '''
const out = [];
const all = workspace.stackingOrder;
for (let i = 0; i < all.length; i++) {
    const w = all[i];
    if (w.normalWindow && !w.minimized) out.push({ app: String(w.resourceClass), pid: w.pid, x: w.clientGeometry.x, y: w.clientGeometry.y, w: w.clientGeometry.width, h: w.clientGeometry.height });
}
callDBus("org.kooch.guide", "/windows", "org.kooch.guide", "windows", JSON.stringify(out));
'''


def plain(s):
    return (s or '').replace('&', '').replace('…', '').replace('‌', '').strip().casefold()


@pyqtClassInfo('D-Bus Interface', NAME)
class Remote(QObject):
    """KWin answers here."""
    got = pyqtSignal(str)

    @pyqtSlot(str)
    def windows(self, text):
        self.got.emit(text)


def moved(node, host):
    """A settings page drawn inside another one keeps reporting its old place after that page moved. It fills its host
    exactly, so the distance between the two is the correction for everything inside it."""
    if node.get_role() != Atspi.Role.PAGE_TAB:
        return 0, 0
    a, b = node.get_extents(Atspi.CoordType.WINDOW), host.get_extents(Atspi.CoordType.WINDOW)
    return (b.x - a.x, b.y - a.y) if (a.width, a.height) == (b.width, b.height) else (0, 0)


class Guide(QObject):
    changed = pyqtSignal()
    ringChanged = pyqtSignal()

    def __init__(self, tasks):
        super().__init__()
        self._tasks, self._task, self._at, self._ring = tasks, None, 0, None
        self.remote = Remote()
        self.remote.got.connect(self.locate)
        BUS.registerService(NAME)
        BUS.registerObject('/windows', self.remote, QDBusConnection.RegisterOption.ExportAllSlots)
        with tempfile.NamedTemporaryFile('w', suffix='.js', prefix='kooch-guide-', delete=False) as f:
            f.write(KWIN)
        self.script = f.name
        self.timer = QTimer(self)
        self.timer.setInterval(900)
        self.timer.timeout.connect(self.ask)

    # --- for the window ----------------------------------------------------------------------
    @pyqtProperty('QVariant', notify=changed)
    def task(self):
        return self._task

    @pyqtProperty(int, notify=changed)
    def at(self):
        return self._at

    @pyqtProperty('QVariant', notify=ringChanged)
    def ring(self):
        return self._ring

    @pyqtSlot(str, result='QVariant')
    def find(self, text):
        words = [w for w in plain(text).split() if len(w) > 1]

        def score(x):
            return sum(w in plain(x['title'] + ' ' + x['words']) for w in words)
        return sorted((x for x in self._tasks if not words or score(x)), key=lambda x: -score(x))

    @pyqtSlot(str)
    def start(self, tid):
        self._task = next(x for x in self._tasks if x['id'] == tid)
        self._at = 0
        self.listen(True)
        self.enter()

    @pyqtSlot()
    def stop(self):
        self.timer.stop()
        self._task = None
        self.set_ring(None)
        self.listen(False)
        self.changed.emit()

    @pyqtSlot(int)
    def move(self, by):
        self._at = max(0, min(len(self._task['steps']) - 1, self._at + by))
        self.enter()

    # --- inside ------------------------------------------------------------------------------
    @staticmethod
    def listen(on):
        """Programs describe their buttons only while somebody listens; off again afterwards, because it costs a little."""
        msg = QDBusMessage.createMethodCall('org.a11y.Bus', '/org/a11y/bus', 'org.freedesktop.DBus.Properties', 'Set')
        msg.setArguments(['org.a11y.Status', 'IsEnabled', QDBusVariant(on)])
        BUS.call(msg)

    def enter(self):
        self.set_ring(None)
        self.changed.emit()
        step = self._task['steps'][self._at]
        if step.get('run'):
            subprocess.Popen(step['run'], start_new_session=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if step.get('find'):
            self.timer.start()
        else:
            self.timer.stop()

    def ask(self):
        scripting = QDBusInterface('org.kde.KWin', '/Scripting', 'org.kde.kwin.Scripting', BUS)
        scripting.call('unloadScript', NAME)
        reply = scripting.call('loadScript', self.script, NAME)
        if reply.arguments():
            QDBusInterface('org.kde.KWin', f'/Scripting/Script{reply.arguments()[0]}', 'org.kde.kwin.Script', BUS).call('run')

    def locate(self, text):
        want = self._task and self._task['steps'][self._at].get('find')
        if not want:
            return
        names = {plain(n) for n in want['names']}
        # The window on top comes last; a button hidden behind another window is of no use.
        for w in reversed(json.loads(text)):
            if want['app'] in w['app'].casefold():
                box = self.search(w, names, want.get('trio'))
                if box:
                    self.set_ring({'x': w['x'] + box[0], 'y': w['y'] + box[1], 'w': box[2], 'h': box[3]})
                    return
        self.set_ring(None)

    @staticmethod
    def search(window, names, trio=False):
        desktop = Atspi.get_desktop(0)
        for i in range(desktop.get_child_count()):
            try:
                app = desktop.get_child_at_index(i)
                if not app or app.get_process_id() != window['pid']:
                    continue
                best, queue, seen, bare = None, [(app, 0, 0)], 0, []
                while queue and seen < 4000:
                    node, dx, dy = queue.pop(0)
                    seen += 1
                    if plain(node.get_name()) in names and node.get_state_set().contains(Atspi.StateType.SHOWING):
                        r = node.get_extents(Atspi.CoordType.WINDOW)
                        if 4 < r.width <= window['w'] and 4 < r.height < 260 and (best is None or r.width * r.height < best[2] * best[3]):
                            best = (r.x + dx, r.y + dy, r.width, r.height)
                    if trio and not node.get_name() and 'button' in node.get_role_name() and node.get_state_set().contains(Atspi.StateType.SHOWING):
                        r = node.get_extents(Atspi.CoordType.WINDOW)
                        bare.append((r.x + dx, r.y + dy, r.width, r.height))
                    for c in (node.get_child_at_index(k) for k in range(min(node.get_child_count(), 300))):
                        if c:
                            x, y = moved(c, node)
                            queue.append((c, dx + x, dy + y))
                # Under the list of connections there are three small buttons without names: add, delete, export.
                # They keep this order from the left in Persian too, so the first one adds.
                bare.sort()
                for a, b, c in zip(bare, bare[1:], bare[2:]):
                    if abs(a[1] - b[1]) < 6 and abs(b[1] - c[1]) < 6 and b[0] - a[0] < 60 and c[0] - b[0] < 60:
                        best = best or a
                if best:
                    return best
            except GLib.Error:  # the program closed or changed while we were looking
                continue
        return None

    def set_ring(self, ring):
        if ring != self._ring:
            self._ring = ring
            self.ringChanged.emit()


def words(x):
    """Keeps only the language of the desktop."""
    if isinstance(x, dict):
        if set(x) == {'fa', 'en'}:
            return x['fa' if kit.FA else 'en']
        return {k: words(v) for k, v in x.items()}
    return [words(v) for v in x] if isinstance(x, list) else x


app = kit.application(NAME, kit.t('نشانم بده', 'Show me'), 'kooch-guide')
app.setQuitOnLastWindowClosed(False)
guide = Guide(words(kit.data(HERE / 'tasks.json')))
window = kit.show(app, HERE / 'main.qml', guide=guide)
if len(sys.argv) > 1:
    guide.start(sys.argv[1])
code = app.exec()
guide.listen(False)
Path(guide.script).unlink(missing_ok=True)
del window
sys.exit(code)
