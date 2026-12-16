#!/usr/bin/python3
"""Kooch Store: search, one click, done. Debian and Flathub only; nothing is ever fetched from other sites.
  main.py [--updates|--swap|--packages|--mine]   opens that page
  main.py --search=WORDS                          opens with that search
"""
import platform
import subprocess
import sys
import threading
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import kit  # noqa: E402
import catalog  # noqa: E402
import engine as eng  # noqa: E402
from gi.repository import Gio, GLib  # noqa: E402
from PyQt6.QtCore import QObject, pyqtProperty, pyqtSignal, pyqtSlot  # noqa: E402

t = kit.t
PERMISSIONS = {
    'files': (2, t('به همه‌ی فایل‌های شما دسترسی دارد', 'Can read and change all your files')),
    'some-files': (1, t('به بعضی پوشه‌ها دسترسی دارد، مثل دانلودها', 'Can use some folders, such as Downloads')),
    'devices': (2, t('به دستگاه‌ها دسترسی دارد: دوربین، USB', 'Can use devices: camera, USB')),
    'sound': (1, t('صدا پخش و ضبط می‌کند', 'Can play and record sound')),
    'network': (0, t('به اینترنت وصل می‌شود', 'Uses the internet')),
}


class Store(QObject):
    stateChanged = pyqtSignal()
    jobsChanged = pyqtSignal()
    detailsReady = pyqtSignal(str, 'QVariant')
    updatesReady = pyqtSignal()
    message = pyqtSignal(str, str)
    installedChanged = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.cat = catalog.Catalog(kit.FA)
        self._state, self._count, self.have, self._jobs = 'loading', 0, set(), {}
        self._updates, self._checking = {'system': [], 'apps': [], 'known': False}, False
        self.run(self.start)

    def run(self, f, *args):
        def safe():
            try:
                f(*args)
            except Exception:  # a background failure must not leave the window waiting for ever
                traceback.print_exc()
                if self._state == 'loading':
                    self._state = 'failed'
                    self.stateChanged.emit()
        threading.Thread(target=safe, daemon=True).start()

    def start(self):
        self.have = eng.installed()
        self._count = self.cat.load()
        if self._count:
            self._state = 'ready'
        self.stateChanged.emit()
        try:
            if eng.refresh_flathub():
                self._count = self.cat.load()
            self._state = 'ready'
        except GLib.Error as e:
            print('flathub:', e.message)
            self._state = 'offline'
        self.stateChanged.emit()

    @pyqtProperty(str, notify=stateChanged)
    def state(self):
        return self._state

    @pyqtProperty(int, notify=stateChanged)
    def count(self):
        return self._count

    @pyqtProperty('QVariant', notify=jobsChanged)
    def jobs(self):
        return {k: {'progress': j['progress'], 'kind': j['kind']} for k, j in self._jobs.items()}

    @pyqtProperty('QVariant', notify=updatesReady)
    def updates(self):
        return self._updates

    @pyqtProperty(bool, notify=updatesReady)
    def restartNeeded(self):
        """A newer kernel waits on the disk, or a package asked for a restart."""
        ours = platform.release()
        return not Path('/run/live').is_dir() and (Path('/run/reboot-required').exists() or any(
            f.stat().st_mtime > Path('/proc/1').stat().st_mtime for f in Path('/boot').glob('initrd.img-*') if not f.name.endswith(ours)))

    @pyqtSlot()
    def restart(self):
        subprocess.Popen(['systemctl', 'reboot'])

    @pyqtProperty(bool, notify=updatesReady)
    def checking(self):
        return self._checking

    def rows(self, apps):
        return [self.cat.row(a, self.have) for a in apps]

    @pyqtSlot(result='QVariant')
    def groups(self):
        return [{'id': g[0], 'name': g[1] if kit.FA else g[2], 'icon': g[4]} for g in catalog.GROUPS]

    @pyqtSlot(result='QVariant')
    def front(self):
        return self.rows(self.cat.front())

    @pyqtSlot(str, result='QVariant')
    def group(self, gid):
        return self.rows(self.cat.group(gid)[:400])

    @pyqtSlot(str, result='QVariant')
    def search(self, text):
        return self.rows(self.cat.search(text))

    @pyqtSlot(str, result='QVariant')
    def swap(self, text):
        out = self.cat.swap(text)
        for s in out:
            s['apps'] = self.rows(self.cat.get(a) for a in s['apps'])
        return out

    @pyqtSlot(str, result='QVariant')
    def packages(self, text):
        return [{**p, 'installed': ('debian', p['id']) in self.have} for p in catalog.packages(text)]

    def here(self, app):
        return next(((s, r) for s, r in app['sources'].items() if (s, r) in self.have), None)

    @pyqtSlot(result='QVariant')
    def mine(self):
        return self.rows(sorted((a for a in self.cat.apps.values() if self.here(a)), key=lambda a: a['name'].casefold()))

    @pyqtSlot(str, result='QVariant')
    def app(self, cid):
        a = self.cat.get(cid)
        return {**self.cat.row(a, self.have), **self.cat.details(a)} if a else {}

    @pyqtSlot(str)
    def loadPermissions(self, cid):
        def work():
            a = self.cat.get(cid)
            if a['source'] == 'debian':
                rows = [{'level': 1, 'text': t('مثل بقیه‌ی برنامه‌های سیستم، به فایل‌های شما دسترسی دارد', 'Like other system programs, it can use your files')}]
            else:
                try:
                    rows = [{'level': PERMISSIONS[p][0], 'text': PERMISSIONS[p][1]} for p in eng.permissions(a['sources']['flathub'])]
                except GLib.Error as e:
                    print('permissions:', e.message)
                    rows = [{'level': 1, 'text': t('دسترسی‌ها خوانده نشد؛ اینترنت را بررسی کنید', 'The permissions could not be read; check the internet')}]
            self.detailsReady.emit(cid, rows)
        self.run(work)

    # --- jobs --------------------------------------------------------------------------------
    def job(self, key, kind, work, done):
        if key in self._jobs:
            return
        cancel = Gio.Cancellable()
        self._jobs[key] = {'progress': 0.0, 'kind': kind, 'cancel': cancel}
        self.jobsChanged.emit()

        def progress(f):
            j = self._jobs.get(key)
            if j and abs(f - j['progress']) >= 0.01:
                j['progress'] = min(1.0, f)
                self.jobsChanged.emit()

        def run():
            note = None
            try:
                work(progress, cancel)
                note = ('good', done)
            except eng.Cancelled:
                note = ('bad', self.explain('authentication')) if not cancel.is_cancelled() else None
            except GLib.Error as e:
                if not e.matches(Gio.io_error_quark(), Gio.IOErrorEnum.CANCELLED):
                    print(e.domain, e.message)
                    note = ('bad', self.explain(e.message))
            except Exception as e:  # whatever happened, the person must see that it did not work
                traceback.print_exc()
                note = ('bad', self.explain(str(e)))
            finally:
                self._jobs.pop(key, None)
                self.have = eng.installed()
                self.jobsChanged.emit()
                self.installedChanged.emit()
                if note:
                    self.message.emit(*note)
        self.run(run)

    @staticmethod
    def explain(text):
        low = text.casefold()
        if any(w in low for w in ('resolve', 'timed out', 'timeout', 'connect', 'network', 'curl', '403', 'unreachable')):
            return t('دانلود انجام نشد. اینترنت یا VPN را بررسی کنید و دوباره بزنید.', 'The download failed. Check the internet or the VPN and try again.')
        if 'authentication' in low or 'authoriz' in low:
            return t('بدون رمز مدیر نصب نمی‌شود. دوباره بزنید و رمز خودتان را بنویسید.', 'This needs your password. Try again and type it.')
        if 'space' in low:
            return t('دیسک جای کافی ندارد. چند فایل بزرگ را پاک کنید و دوباره بزنید.', 'The disk is full. Remove a few large files and try again.')
        return t('انجام نشد: ', 'It did not work: ') + text[:200]

    @pyqtSlot(str)
    def install(self, cid):
        a = self.cat.get(cid)
        source = a['source']
        name = self.cat.row(a)['name']
        self.job(cid, 'install', lambda p, c: eng.install(source, a['sources'][source], p, c),
                 t(f'{name} نصب شد و در منوی کوچ است.', f'{name} is installed and in the menu.'))

    @pyqtSlot(str)
    def remove(self, cid):
        a = self.cat.get(cid)
        source, ref = self.here(a)
        name = self.cat.row(a)['name']
        self.job(cid, 'remove', lambda p, c: eng.remove(source, ref, p, c), t(f'{name} حذف شد.', f'{name} was removed.'))

    @pyqtSlot(str, bool)
    def package(self, name, install):
        f = eng.install if install else eng.remove
        done = t(f'{name} نصب شد.', f'{name} is installed.') if install else t(f'{name} حذف شد.', f'{name} was removed.')
        self.job('pkg:' + name, 'install' if install else 'remove', lambda p, c: f('debian', name, p, c), done)

    @pyqtSlot(str)
    def cancel(self, key):
        if key in self._jobs:
            self._jobs[key]['cancel'].cancel()

    @pyqtSlot(str)
    def open(self, cid):
        a = self.cat.get(cid)
        source, ref = self.here(a)
        try:
            eng.launch(source, ref, a['id'])
        except (GLib.Error, RuntimeError):
            self.message.emit('bad', t('از اینجا باز نشد. آن را از منوی کوچ باز کنید.', 'It did not open from here. Open it from the menu.'))

    @pyqtSlot()
    def checkUpdates(self):
        if self._checking:
            return
        self._checking = True
        self.updatesReady.emit()

        def work():
            try:
                system, apps = eng.updates(None)
                self._updates = {'system': system, 'apps': apps, 'known': True}
            except (GLib.Error, RuntimeError) as e:
                self.message.emit('bad', self.explain(str(e)))
            finally:
                self._checking = False
                self.updatesReady.emit()
        self.run(work)

    @pyqtSlot()
    def updateAll(self):
        system, apps = [x['id'] for x in self._updates['system']], [x['id'] for x in self._updates['apps']]

        def work(p, c):
            eng.update_all(system, apps, p, c)
            self._updates = {'system': [], 'apps': [], 'known': True}
            self.updatesReady.emit()
        self.job('updates', 'update', work, t('همه‌چیز به‌روز شد.', 'Everything is up to date.'))


app = kit.application('org.kooch.store', t('فروشگاه کوچ', 'Kooch Store'), 'system-software-install')
store = Store()
window = kit.show(app, HERE / 'main.qml', store=store, startPage=next((a[2:] for a in sys.argv[1:] if a.startswith('--') and '=' not in a), 'home'), startWords=next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--search=')), ''))
code = app.exec()
del window
sys.exit(code)
