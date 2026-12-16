#!/usr/bin/python3
"""Win+/ : every shortcut on one screen. Press it again, or Esc, to close."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import kit  # noqa: E402
from PyQt6.QtDBus import QDBusConnection  # noqa: E402

app = kit.application('org.kooch.shortcuts', kit.t('میانبرهای کیبورد', 'Keyboard shortcuts'), 'preferences-desktop-keyboard')
bus = QDBusConnection.sessionBus()
if not bus.registerService('org.kooch.shortcuts'):  # it is open already: the same key closes it
    from PyQt6.QtDBus import QDBusInterface
    QDBusInterface('org.kooch.shortcuts', '/', 'org.kooch.shortcuts', bus).call('close')
    sys.exit(0)
engine = kit.show(app, HERE / 'main.qml', groups=kit.data(HERE / 'shortcuts.json'))

from PyQt6.QtCore import QObject, pyqtClassInfo, pyqtSlot  # noqa: E402


@pyqtClassInfo('D-Bus Interface', 'org.kooch.shortcuts')
class Remote(QObject):
    @pyqtSlot()
    def close(self):
        app.quit()


remote = Remote()
bus.registerObject('/', remote, QDBusConnection.RegisterOption.ExportAllSlots)
sys.exit(app.exec())
