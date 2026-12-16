#!/usr/bin/python3
"""Windows programs: opens .exe and .msi files, installs them in a closed world, lists and removes them.
  main.py [file]            a program or an installer
  main.py --run WORLD N     starts entry N of an installed one (used by the menu)
"""
import subprocess
import sys
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
import engine  # noqa: E402
from PyQt6.QtCore import QObject, QUrl, pyqtProperty, pyqtSignal, pyqtSlot  # noqa: E402

t = kit.t

if sys.argv[1:2] == ['--run']:
    sys.exit(engine.start(sys.argv[2], int(sys.argv[3])).wait())


class Windows(QObject):
    changed = pyqtSignal()
    finished = pyqtSignal(str, str)  # kind, text
    again = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._busy, self._file, self._list, self._ready = '', None, [], engine.ready()
        self._world = ''
        self.again.connect(self.read)
        self.read()

    @pyqtSlot()
    def read(self):
        self._ready = engine.ready()
        self._list = engine.worlds()
        self.changed.emit()

    @pyqtProperty(bool, notify=changed)
    def ready(self):
        return self._ready

    @pyqtProperty(str, notify=changed)
    def busy(self):
        return self._busy

    @pyqtProperty('QVariant', notify=changed)
    def file(self):
        return self._file

    @pyqtProperty('QVariant', notify=changed)
    def programs(self):
        return self._list

    @pyqtProperty(str, constant=True)
    def shared(self):
        return engine.SHARED.name

    @pyqtSlot(str)
    def open(self, path):
        p = QUrl(path).toLocalFile() if path.startswith('file:') else path
        try:
            info = engine.read(p)
        except OSError as e:
            self.finished.emit('bad', t('این فایل خوانده نشد: ', 'This file could not be read: ') + str(e.strerror))
            return
        info['better'] = engine.better(info['name'])
        self._file = info
        self.changed.emit()

    @pyqtSlot()
    def forget(self):
        self._file = None
        self.changed.emit()

    def work(self, what, job):
        if self._busy:
            return
        self._busy = what
        self.changed.emit()

        def run():
            try:
                kind, text = job()
            except Exception as e:  # shown to the user instead of a window that stays busy for ever
                kind, text = 'bad', t('انجام نشد: ', 'It did not work: ') + str(e)[-200:]
            self._busy = ''
            self.again.emit()
            self.finished.emit(kind, text)
        threading.Thread(target=run, daemon=True).start()

    @pyqtSlot()
    def fetch(self):
        """Wine itself, from Flathub; the desktop asks for the password."""
        def job():
            r = subprocess.run(['flatpak', 'install', '--system', '-y', '--noninteractive', 'flathub', f'{engine.WINE}//{engine.BRANCH}'], capture_output=True, text=True)
            if r.returncode or not engine.ready():
                return 'bad', t('نصب نشد. اینترنت را بررسی کنید و دوباره بزنید.', 'It was not installed. Check the internet and try again.')
            return 'good', t('آماده است. حالا برنامه‌تان را نصب کنید.', 'Ready. Now install your program.')
        self.work('wine', job)

    @pyqtSlot()
    def install(self):
        info = self._file

        def job():
            world = engine.slug(info['name'])
            engine.prepare(world)
            engine.note(world, name=info['name'], maker=info['maker'], file=info['path'])
            r = engine.install(info['path'], world)
            names = engine.publish(world, portable=info)
            self._file = None
            if not names:
                engine.remove(world)
                return 'bad', t('این برنامه اجرا نشد؛ شاید با کوچ سازگار نیست. ', 'This program did not start; it may not work on KoochOS. ') + (r.stderr or '').strip()[-120:]
            return 'good', t('در منوی کوچ اضافه شد: ', 'Added to the Kooch menu: ') + t('، ', ', ').join(names)
        self.work('install', job)

    @pyqtSlot(str)
    def start(self, world):
        engine.start(world, 0)

    @pyqtSlot(str)
    def remove(self, world):
        def job():
            engine.remove(world)
            return 'good', t('حذف شد.', 'Removed.')
        self.work('remove', job)

    @pyqtSlot()
    def folder(self):
        engine.SHARED.mkdir(exist_ok=True)
        subprocess.Popen(['xdg-open', str(engine.SHARED)], start_new_session=True)

    @pyqtSlot(str)
    def store(self, word):
        subprocess.Popen(['/usr/bin/python3', str(HERE.parent / 'store/main.py'), f'--search={word}'], start_new_session=True)


app = kit.application('org.kooch.windows', t('برنامه‌های ویندوز', 'Windows Programs'), 'kooch-windows')
windows = Windows()
window = kit.show(app, HERE / 'main.qml', windows=windows)
if len(sys.argv) > 1:
    windows.open(sys.argv[1])
code = app.exec()
del window
sys.exit(code)
