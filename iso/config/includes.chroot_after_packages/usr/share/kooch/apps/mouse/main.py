#!/usr/bin/python3
"""Mouse and touchpad: speed, buttons, scrolling, tapping, pointer size, double click.
Changes reach the pointer at once through KWin and are kept where Plasma keeps them (kcminputrc, kdeglobals, kwinrc),
so Plasma's own settings pages show the same values."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import kit  # noqa: E402
from gi.repository import Gio, GLib  # noqa: E402
from PyQt6.QtCore import QObject, pyqtProperty, pyqtSignal, pyqtSlot  # noqa: E402

t = kit.t
KWIN, ROOT, DEVICE = 'org.kde.KWin', '/org/kde/KWin/InputDevice', 'org.kde.KWin.InputDevice'
# What this window changes, with the name Plasma gives it in kcminputrc and the property KWin knows it by.
KEYS = {'speed': ('PointerAcceleration', 'pointerAcceleration'), 'left': ('LeftHanded', 'leftHanded'),
        'natural': ('NaturalScroll', 'naturalScroll'), 'scroll': ('ScrollFactor', 'scrollFactor'),
        'tap': ('TapToClick', 'tapToClick'), 'typing': ('DisableWhileTyping', 'disableWhileTyping')}


def bus():
    return Gio.bus_get_sync(Gio.BusType.SESSION)


def get(path, name, interface=DEVICE):
    return bus().call_sync(KWIN, path, 'org.freedesktop.DBus.Properties', 'Get', GLib.Variant('(ss)', (interface, name)),
                           None, Gio.DBusCallFlags.NONE, 3000, None).unpack()[0]


def config(file, groups, key, value=None, kind=None):
    where = [a for g in groups for a in ('--group', g)]
    if value is None:
        return subprocess.run(['kreadconfig6', '--file', file, *where, '--key', key], capture_output=True, text=True).stdout.strip()
    subprocess.run(['kwriteconfig6', '--file', file, *where, '--key', key, *(['--type', kind] if kind else []), str(value)])


def devices():
    """Mice and touchpads as KWin sees them now. A pretend pointer of a virtual machine has none of the settings."""
    try:
        names = get(ROOT, 'devicesSysNames', 'org.kde.KWin.InputDeviceManager')
    except GLib.Error:
        return []
    found = []
    for sys_name in names:
        path = f'{ROOT}/{sys_name}'
        try:
            if not get(path, 'pointer') or not get(path, 'enabled'):
                continue
            d = {'path': path, 'name': get(path, 'name'), 'vendor': get(path, 'vendor'), 'product': get(path, 'product'),
                 'touchpad': bool(get(path, 'touchpad'))}
            d['can'] = {'speed': get(path, 'supportsPointerAcceleration'), 'left': get(path, 'supportsLeftHanded'),
                        'natural': get(path, 'supportsNaturalScroll'), 'scroll': True,
                        'tap': get(path, 'tapFingerCount') > 0, 'typing': get(path, 'supportsDisableWhileTyping')}
            d['now'] = {k: get(path, prop) for k, (_, prop) in KEYS.items() if d['can'][k]}
        except GLib.Error:
            continue
        found.append(d)
    return found


class Mouse(QObject):
    changed = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.read()

    def read(self):
        self._devices = devices()
        self.changed.emit()

    @pyqtSlot()
    def refresh(self):
        """A mouse plugged in or taken out. Only then the page is drawn again, so a slider being moved stays put."""
        new = devices()
        if [d['path'] for d in new] != [d['path'] for d in self._devices]:
            self._devices = new
            self.changed.emit()

    def kind(self, touchpad):
        return [d for d in self._devices if d['touchpad'] == touchpad]

    def value(self, touchpad, key, default):
        for d in self.kind(touchpad):
            if key in d['now']:
                return d['now'][key]
        return default

    @pyqtProperty(bool, notify=changed)
    def hasMouse(self):
        return bool(self.kind(False))

    @pyqtProperty(bool, notify=changed)
    def hasTouchpad(self):
        return bool(self.kind(True))

    @pyqtProperty('QVariant', notify=changed)
    def can(self):
        """Which settings each kind of pointer offers, for example a touchpad without tapping."""
        out = {}
        for touchpad, side in ((False, 'mouse'), (True, 'touchpad')):
            for k in KEYS:
                out[f'{side}.{k}'] = any(d['can'][k] for d in self.kind(touchpad))
        return out

    @pyqtProperty('QVariant', notify=changed)
    def now(self):
        out = {}
        for touchpad, side in ((False, 'mouse'), (True, 'touchpad')):
            out[f'{side}.speed'] = float(self.value(touchpad, 'speed', 0.0))
            out[f'{side}.left'] = bool(self.value(touchpad, 'left', False))
            out[f'{side}.natural'] = bool(self.value(touchpad, 'natural', touchpad))
            out[f'{side}.scroll'] = float(self.value(touchpad, 'scroll', 1.0))
            out[f'{side}.tap'] = bool(self.value(touchpad, 'tap', True))
            out[f'{side}.typing'] = bool(self.value(touchpad, 'typing', True))
        out['size'] = int(config('kcminputrc', ['Mouse'], 'cursorSize') or 24)
        out['double'] = int(config('kdeglobals', ['KDE'], 'DoubleClickInterval') or 400)
        out['shake'] = config('kwinrc', ['Plugins'], 'shakecursorEnabled') != 'false'
        return out

    @pyqtSlot(str, 'QVariant')
    def set(self, name, value):
        """name is 'mouse.speed', 'touchpad.tap' and so on. Every pointer of that kind gets it at once and keeps it."""
        side, key = name.split('.')
        conf, prop = KEYS[key]
        if key in ('speed', 'scroll'):
            value = round(float(value), 2)
            variant = GLib.Variant('d', value)
            text = f'{value:.3f}'
        else:
            value = bool(value)
            variant = GLib.Variant('b', value)
            text = 'true' if value else 'false'
        for d in self.kind(side == 'touchpad'):
            if not d['can'][key]:
                continue
            try:
                bus().call_sync(KWIN, d['path'], 'org.freedesktop.DBus.Properties', 'Set', GLib.Variant('(ssv)', (DEVICE, prop, variant)),
                                None, Gio.DBusCallFlags.NONE, 3000, None)
            except GLib.Error as e:
                print(e.message, file=sys.stderr)
                continue
            config('kcminputrc', ['Libinput', str(d['vendor']), str(d['product']), d['name']], conf, text)
            d['now'][key] = value
        self.changed.emit()

    @pyqtSlot(int)
    def size(self, px):
        config('kcminputrc', ['Mouse'], 'cursorSize', px)
        theme = config('kcminputrc', ['Mouse'], 'cursorTheme') or 'breeze_cursors'
        # Plasma's own tool tells KWin and every program that the pointer changed.
        subprocess.run(['plasma-apply-cursortheme', theme, '--size', str(px)], capture_output=True)
        self.changed.emit()

    @pyqtSlot(int)
    def double(self, ms):
        config('kdeglobals', ['KDE'], 'DoubleClickInterval', ms)
        self.changed.emit()

    @pyqtSlot(bool)
    def shake(self, on):
        config('kwinrc', ['Plugins'], 'shakecursorEnabled', 'true' if on else 'false', 'bool')
        subprocess.run(['qdbus6', KWIN, '/KWin', 'reconfigure'], capture_output=True)
        self.changed.emit()

    @pyqtSlot(str)
    def more(self, page):
        subprocess.Popen(['systemsettings', page], start_new_session=True)


app = kit.application('org.kooch.mouse', t('ماوس و تاچ‌پد', 'Mouse and Touchpad'), 'input-mouse')
mouse = Mouse()
window = kit.show(app, HERE / 'main.qml', mouse=mouse)
code = app.exec()
del window
sys.exit(code)
