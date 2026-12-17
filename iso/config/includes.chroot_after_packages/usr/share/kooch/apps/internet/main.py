#!/usr/bin/python3
"""Internet in plain words: what is wrong, which network comes first, and leaving one that has no internet."""
import subprocess
import sys
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
import net  # noqa: E402
from PyQt6.QtCore import QObject, QTimer, pyqtProperty, pyqtSignal, pyqtSlot  # noqa: E402

t = kit.t
# state: good?, title, what to do, button
SAY = {
    'good': (2, t('اینترنت کار می‌کند', 'The internet works'), t('وصل هستید به «{name}».', 'You are connected to “{name}”.'), ''),
    'not-connected': (0, t('به شبکه‌ای وصل نیستید', 'You are not connected'), t('کابل را بزنید، یا از نشان شبکه کنار ساعت یک وای‌فای انتخاب کنید.', 'Plug in the cable, or choose a Wi-Fi from the network sign next to the clock.'), ''),
    'wifi-off': (0, t('وای‌فای خاموش است', 'Wi-Fi is off'), t('شاید دکمه‌ی هواپیما زده شده باشد.', 'Perhaps the airplane key was pressed.'), 'radio'),
    'no-device': (0, t('کارت شبکه پیدا نشد', 'No network card was found'), t('این کامپیوتر کارت شبکه‌ای ندارد که کوچ بشناسد. می‌توانید گوشی را با کابل USB وصل کنید و اشتراک اینترنتش را روشن کنید.', 'KoochOS knows no network card in this computer. You can connect a phone by USB and share its internet.'), ''),
    'no-address': (0, t('مودم جواب کامل نداد', 'The modem did not answer fully'), t('به «{name}» وصلید ولی مودم نشانی نداده است. مودم را خاموش و روشن کنید.', 'You are connected to “{name}” but the modem gave no address. Turn the modem off and on.'), 'again'),
    'modem-silent': (0, t('مودم جواب نمی‌دهد', 'The modem does not answer'), t('به «{name}» وصلید ولی خود مودم ساکت است. نزدیک‌تر بروید، یا مودم را خاموش و روشن کنید.', 'You are connected to “{name}” but the modem is silent. Move closer, or turn it off and on.'), 'again'),
    'modem-no-internet': (0, t('مودم اینترنت ندارد', 'The modem has no internet'), t('کامپیوتر و «{name}» سالم‌اند؛ اینترنت به خود مودم نمی‌رسد. مودم را خاموش و روشن کنید، شارژ سرویس را ببینید یا به شرکت اینترنت زنگ بزنید.', 'The computer and “{name}” are fine; the internet does not reach the modem. Turn it off and on, check your plan or call the provider.'), ''),
    'names': (1, t('اینترنت هست، ولی سایت‌ها پیدا نمی‌شوند', 'The internet is there, but sites are not found'), t('دفترچه‌ی نام سایت‌ها (DNS) جواب نمی‌دهد. یک DNS دیگر انتخاب کنید.', 'The name service (DNS) does not answer. Choose another one.'), 'dns'),
    'login': (1, t('این شبکه اول ورود می‌خواهد', 'This network wants you to log in first'), t('مثل وای‌فای هتل و دانشگاه. صفحه‌ی ورودش را باز کنید.', 'Like the Wi-Fi of hotels and universities. Open its log-in page.'), 'login'),
    'looking': (1, t('در حال بررسی…', 'Checking…'), t('اول مودم، بعد اینترنت، بعد نام سایت‌ها.', 'First the modem, then the internet, then names.'), ''),
}
DNS = [
    {'id': 'auto', 'name': t('خودکار (مودم)', 'Automatic (modem)'), 'note': t('معمولاً همین خوب است', 'Usually fine')},
    {'id': 'cloudflare', 'name': 'Cloudflare', 'note': '1.1.1.1'}, {'id': 'google', 'name': 'Google', 'note': '8.8.8.8'}, {'id': 'quad9', 'name': 'Quad9', 'note': t('جلوی سایت‌های خطرناک را می‌گیرد', 'Blocks dangerous sites')},
    {'id': 'shecan', 'name': t('شکن', 'Shecan'), 'note': t('ایرانی؛ برای سایت‌هایی که ایران را تحریم کرده‌اند', 'For people in Iran: sites that block Iran')},
]


class Internet(QObject):
    changed = pyqtSignal()
    again = pyqtSignal()
    mended = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._state, self._now, self._nets, self._dns, self._busy, self._problem = 'looking', None, [], 'auto', False, ''
        self._ticks, self._quiet = 0, False
        self.again.connect(self.changed)
        self.mended.connect(self.look)
        self.watch = QTimer(self)
        self.watch.setInterval(4000)
        self.watch.timeout.connect(self.glance)
        self.watch.start()
        self.look()

    def glance(self):
        """Another network was chosen elsewhere, or by the automatic switch; or what was wrong has been mended."""
        if self._busy:
            return
        now = net.active() or {}
        before = self._now or {}
        if (now.get('uuid'), now.get('gateway')) != (before.get('uuid'), before.get('gateway')):
            self.look()
            return
        self._ticks += 1
        if self._state not in ('good', 'looking') and self._ticks % 3 == 0 and not self._quiet:
            self._quiet = True
            shown = self._state

            def run():
                try:
                    if net.diagnose()[0] != shown:
                        self.mended.emit()
                except Exception:
                    pass  # the next glance asks again
                self._quiet = False
            threading.Thread(target=run, daemon=True).start()

    def work(self, job=None):
        if self._busy:
            return
        self._busy, self._problem = True, ''
        self._state = 'looking' if job is None else self._state
        self.changed.emit()

        def run():
            try:
                if job:
                    self._problem = job() or ''
                self._state, self._now = net.diagnose()
                self._nets = net.saved()
                self._dns = net.dns(self._now['uuid']) if self._now else 'auto'
            except Exception as e:
                self._problem = str(e)[-200:]
            self._busy = False
            self.again.emit()
        threading.Thread(target=run, daemon=True).start()

    @pyqtSlot()
    def look(self):
        self.work()

    @pyqtProperty(bool, notify=changed)
    def busy(self):
        return self._busy

    @pyqtProperty(str, notify=changed)
    def problem(self):
        return self._problem

    @pyqtProperty('QVariant', notify=changed)
    def state(self):
        level, title, text, button = SAY[self._state]
        return {'level': level, 'title': title, 'text': text.format(name='\u2068' + self._now['name'] + '\u2069' if self._now else ''), 'button': button}  # \u2068…\u2069: a Latin name keeps its own order inside Persian

    @pyqtProperty(bool, notify=changed)
    def connected(self):
        return bool(self._now)

    @pyqtProperty('QVariant', notify=changed)
    def networks(self):
        return self._nets

    @pyqtProperty('QVariant', constant=True)
    def names(self):
        return DNS

    @pyqtProperty(str, notify=changed)
    def dns(self):
        return self._dns

    @pyqtProperty(bool, notify=changed)
    def switching(self):
        return Path(net.FLAG).exists()

    @staticmethod
    def tell(r):
        return '' if r.returncode == 0 else (r.stderr.strip() or t('انجام نشد.', 'It did not work.'))

    @pyqtSlot(str)
    def setDns(self, which):
        now = self._now

        def job():
            v = net.DNS[which]
            r = net.nm('connection', 'modify', now['uuid'], 'ipv4.dns', v, 'ipv4.ignore-auto-dns', 'yes' if v else 'no', 'ipv6.ignore-auto-dns', 'yes' if v else 'no', wait=120)
            return self.tell(r) or self.tell(net.nm('device', 'reapply', now['device'], wait=60))
        if now:
            self.work(job)

    @pyqtSlot(int, int)
    def raiseNetwork(self, at, by):
        order = list(self._nets)
        if not 0 <= at + by < len(order):
            return
        order.insert(at + by, order.pop(at))

        def job():
            for i, x in enumerate(order):
                want = len(order) - i
                if x['priority'] != want:
                    bad = self.tell(net.nm('connection', 'modify', x['uuid'], 'connection.autoconnect-priority', str(want), wait=120))
                    if bad:
                        return bad
        self.work(job)

    @pyqtSlot(str)
    def use(self, uuid):
        self.work(lambda: self.tell(net.nm('connection', 'up', 'uuid', uuid, wait=90)))

    @pyqtSlot(bool)
    def setSwitching(self, on):
        self.work(lambda: self.tell(subprocess.run(['pkexec', '/usr/sbin/kooch-switch', 'on' if on else 'off'], capture_output=True, text=True)))

    @pyqtSlot(str)
    def press(self, button):
        if button == 'radio':
            self.work(lambda: self.tell(net.nm('radio', 'wifi', 'on')))
        elif button == 'again' and self._now:
            now = self._now
            self.work(lambda: self.tell(net.nm('connection', 'up', 'uuid', now['uuid'], wait=90)))
        elif button == 'login':
            subprocess.Popen(['xdg-open', net.TEST], start_new_session=True)
        elif button == 'dns':
            self.setDns('cloudflare')

    @pyqtSlot()
    def vpn(self):
        subprocess.Popen(['/usr/bin/python3', str(HERE.parent / 'vpn' / 'main.py')], start_new_session=True)

    @pyqtSlot()
    def settings(self):
        subprocess.Popen(['systemsettings', 'kcm_networkmanagement'], start_new_session=True)


app = kit.application('org.kooch.internet', t('اینترنت', 'Internet'), 'kooch-internet')
internet = Internet()
window = kit.show(app, HERE / 'main.qml', internet=internet)
code = app.exec()
del window
sys.exit(code)
