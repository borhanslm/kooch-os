#!/usr/bin/python3
"""Called a few times a day (kooch-update-ask.timer): when updates wait, says so once a day, next to the clock. Nothing is installed without a click,
except security fixes, which the system installs by itself. The list of packages was already fetched by the system."""
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'store'))
import kit  # noqa: E402
from PyQt6.QtCore import QCoreApplication, QTimer, QVariant, pyqtSlot, QObject, QMetaType  # noqa: E402
from PyQt6.QtDBus import QDBusArgument, QDBusConnection, QDBusInterface  # noqa: E402

t = kit.t
STAMP = Path.home() / '.cache/kooch-update-asked'
if Path('/run/live').is_dir():
    sys.exit()


def waiting():
    """Number of packages with something newer, from the lists that are already on the disk."""
    out = subprocess.run(['apt-get', '-s', '-o', 'Debug::NoLocking=true', 'upgrade'], capture_output=True, text=True, env={'LC_ALL': 'C', 'PATH': '/usr/sbin:/usr/bin:/sbin:/bin'}).stdout
    names = [line.split()[1] for line in out.splitlines() if line.startswith('Inst ')]
    return names


class Bell(QObject):
    def __init__(self):
        super().__init__()
        self.bus = QDBusConnection.sessionBus()
        self.face = QDBusInterface('org.freedesktop.Notifications', '/org/freedesktop/Notifications', 'org.freedesktop.Notifications', self.bus)
        self.bus.connect('org.freedesktop.Notifications', '/org/freedesktop/Notifications', 'org.freedesktop.Notifications', 'ActionInvoked', self.pressed)
        self.mine = -1

    @pyqtSlot('uint', str)
    def pressed(self, number, action):
        if number == self.mine:
            subprocess.run(['systemd-run', '--user', '--collect', '-q', '/usr/bin/python3', str(HERE / 'main.py')])
            QCoreApplication.quit()

    def look(self):
        if time.time() - (STAMP.stat().st_mtime if STAMP.exists() else 0) > 20 * 3600:
            names = waiting()
            if names:
                STAMP.parent.mkdir(exist_ok=True)
                STAMP.touch()
                kooch = any(n.startswith('kooch-') for n in names)
                title = t('نسخه‌ی تازه‌ی کوچ آماده است', 'A new version of KoochOS is ready') if kooch else t('به‌روزرسانی آماده است', 'Updates are ready')
                text = t('هر وقت خواستید بزنید؛ چیزی خودش شروع نمی‌شود.', 'Click whenever you like; nothing starts by itself.')
                number = QDBusArgument()
                number.add(0, QMetaType.Type.UInt.value)
                actions = QDBusArgument(['default', t('دیدن', 'Show'), 'show', t('دیدن به‌روزرسانی', 'Show updates')], QMetaType.Type.QStringList.value)
                wait = QDBusArgument()
                wait.add(20000, QMetaType.Type.Int.value)
                r = self.face.call('Notify', t('به‌روزرسانی کوچ', 'Kooch Update'), number, 'kooch-update', title, text, actions, {'desktop-entry': 'org.kooch.update'}, wait)
                self.mine = r.arguments()[0] if r.arguments() and not r.errorName() else -1
                print(r.errorName(), r.errorMessage(), self.mine)
                if self.mine > 0:
                    QTimer.singleShot(3600 * 1000, QCoreApplication.quit)  # the click may come later
                    return
        QCoreApplication.quit()


app = QCoreApplication(sys.argv)
bell = Bell()
QTimer.singleShot(0, bell.look)
sys.exit(app.exec())
