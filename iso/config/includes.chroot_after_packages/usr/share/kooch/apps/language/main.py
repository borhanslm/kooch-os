#!/usr/bin/python3
"""Persian or English for the whole computer, in one click: menus and windows, dates and numbers, the login screen.
  main.py                 the window
  main.py --set fa|en     the same without a window (the login screen part asks for the administrator password)
  main.py --person fa|en  only this person's language, without the login screen
"""
import os
import subprocess
import sys
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import kit  # noqa: E402

LANGS = {'fa': ('fa_IR.UTF-8', 'fa'), 'en': ('en_US.UTF-8', 'en_US')}
FORMATS = ('LANG', 'LC_NUMERIC', 'LC_TIME', 'LC_MONETARY', 'LC_MEASUREMENT', 'LC_COLLATE', 'LC_CTYPE', 'LC_PAPER', 'LC_ADDRESS', 'LC_NAME', 'LC_TELEPHONE')


def now():
    """The language this person has now, as Plasma keeps it."""
    out = subprocess.run(['kreadconfig6', '--file', 'plasma-localerc', '--group', 'Translations', '--key', 'LANGUAGE'], capture_output=True, text=True).stdout.strip()
    lang = out or os.environ.get('LANGUAGE') or os.environ.get('LANG', '')
    return 'en' if lang.startswith('en') else 'fa'


def system_now():
    try:
        return 'en' if 'LANG=en' in Path('/etc/default/locale').read_text() else 'fa'
    except OSError:
        return 'fa'


def set_person(code):
    """Menus, windows, dates and numbers of this person: what Settings > Region and Language writes."""
    locale, language = LANGS[code]
    for key in FORMATS[1:]:
        subprocess.run(['kwriteconfig6', '--file', 'plasma-localerc', '--group', 'Formats', '--key', key, '--delete'])
    subprocess.run(['kwriteconfig6', '--file', 'plasma-localerc', '--group', 'Formats', '--key', 'LANG', locale])
    subprocess.run(['kwriteconfig6', '--file', 'plasma-localerc', '--group', 'Translations', '--key', 'LANGUAGE', language])


def set_system(code):
    """The login screen and messages of the system, with the administrator password the desktop asks for."""
    r = subprocess.run(['pkexec', '/usr/sbin/kooch-language', code], capture_output=True, text=True)
    return r.returncode == 0


if sys.argv[1:2] == ['--person']:
    # Only this person's menus, windows, dates and numbers (the Settings page asks for the login screen itself).
    if sys.argv[2:] and sys.argv[2] in LANGS:
        set_person(sys.argv[2])
        sys.exit(0)
    sys.exit(__doc__)

if sys.argv[1:2] == ['--set']:
    if sys.argv[2:] and sys.argv[2] in LANGS:
        set_person(sys.argv[2])
        sys.exit(0 if set_system(sys.argv[2]) else 1)
    sys.exit(__doc__)

from gi.repository import Gio, GLib  # noqa: E402
from PyQt6.QtCore import QObject, pyqtProperty, pyqtSignal, pyqtSlot  # noqa: E402

t = kit.t


class Language(QObject):
    changed = pyqtSignal()
    again = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._now, self._busy, self._done, self._problem = now(), False, False, ''
        self.again.connect(self.changed)

    @pyqtProperty(str, notify=changed)
    def current(self):
        return self._now

    @pyqtProperty(bool, notify=changed)
    def busy(self):
        return self._busy

    @pyqtProperty(bool, notify=changed)
    def done(self):
        return self._done

    @pyqtProperty(str, notify=changed)
    def problem(self):
        return self._problem

    @pyqtSlot(str, bool)
    def choose(self, code, everywhere):
        if self._busy or code not in LANGS:
            return
        self._busy, self._problem = True, ''
        self.changed.emit()

        def run():
            set_person(code)
            ok = True
            if everywhere and system_now() != code:
                ok = set_system(code)
            self._now, self._busy, self._done = code, False, True
            if not ok:
                self._problem = t('زبان صفحه‌ی ورود عوض نشد (رمز مدیر وارد نشد). بقیه عوض شد.',
                                  'The login screen kept its language (no administrator password). Everything else changed.')
            self.again.emit()
        threading.Thread(target=run, daemon=True).start()

    @pyqtSlot()
    def logout(self):
        """Out of the desktop, and back in with the new language."""
        try:
            Gio.bus_get_sync(Gio.BusType.SESSION).call_sync('org.kde.Shutdown', '/Shutdown', 'org.kde.Shutdown', 'logout',
                                                            None, None, Gio.DBusCallFlags.NONE, 5000, None)
        except GLib.Error as e:
            print(e.message, file=sys.stderr)

    @pyqtSlot()
    def more(self):
        subprocess.Popen(['systemsettings', 'kcm_regionandlang'], start_new_session=True)


app = kit.application('org.kooch.language', t('زبان', 'Language'), 'preferences-desktop-locale')
language = Language()
window = kit.show(app, HERE / 'main.qml', language=language)
code = app.exec()
del window
sys.exit(code)
