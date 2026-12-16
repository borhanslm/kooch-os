"""Small shared base of the Kooch programs: one window from a QML file, our words in two languages."""
import json
import locale
import os
import signal
import sys
from pathlib import Path

os.environ.setdefault('QT_QUICK_CONTROLS_STYLE', 'org.kde.desktop')
locale.setlocale(locale.LC_ALL, '')
FA = (os.environ.get('LC_ALL') or os.environ.get('LC_MESSAGES') or os.environ.get('LANG', '')).startswith('fa')
APPS = Path(__file__).resolve().parent.parent

from PyQt6.QtCore import Qt, QUrl  # noqa: E402
from PyQt6.QtGui import QGuiApplication, QIcon  # noqa: E402
from PyQt6.QtQml import QQmlApplicationEngine  # noqa: E402


def t(persian, english):
    return persian if FA else english


def data(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def application(name, title, icon):
    """Uses the widgets application when it is there, so the desktop style can draw real controls."""
    try:
        from PyQt6.QtWidgets import QApplication as App
    except ImportError:
        App = QGuiApplication
    app = App(sys.argv)
    app.setDesktopFileName(name)
    app.setApplicationName(name)
    app.setApplicationDisplayName(title)
    app.setWindowIcon(QIcon.fromTheme(icon))
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft if FA else Qt.LayoutDirection.LeftToRight)
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    return app


def show(app, qml, **context):
    engine = QQmlApplicationEngine()
    engine.addImportPath(str(APPS / 'qml'))
    root = engine.rootContext()
    root.setContextProperty('FA', FA)
    for key, value in context.items():
        root.setContextProperty(key, value)
    engine.load(QUrl.fromLocalFile(str(qml)))
    if not engine.rootObjects():
        sys.exit(1)
    return engine
