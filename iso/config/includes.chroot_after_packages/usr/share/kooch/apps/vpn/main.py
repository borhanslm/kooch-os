#!/usr/bin/python3
"""VPN in one place: turn one on or off, add one from the file your provider gave you.

  main.py              the window
  main.py FILE         the window, with FILE ready to add (for .ovpn and WireGuard .conf files opened from Files)
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import kit  # noqa: E402
from PyQt6.QtCore import QObject, QTimer, QUrl, pyqtProperty, pyqtSignal, pyqtSlot  # noqa: E402

t = kit.t
KINDS = {
    'openvpn': 'OpenVPN', 'wireguard': 'WireGuard', 'l2tp': 'L2TP', 'strongswan': 'IKEv2', 'openconnect': 'Cisco / OpenConnect',
    'sstp': 'SSTP', 'pptp': 'PPTP', 'vpnc': 'Cisco IPsec', 'fortisslvpn': 'Fortinet', 'libreswan': 'IPsec',
}


def nm(*args, wait=30):
    return subprocess.run(['nmcli', *args], capture_output=True, text=True, timeout=wait,
                          env={'LC_ALL': 'C', 'PATH': '/usr/bin:/bin:/usr/sbin:/sbin'})


def rows(*args):
    return [[re.sub(r'\\(.)', r'\1', f) for f in re.split(r'(?<!\\):', line)] for line in nm('-t', *args).stdout.splitlines() if line]


def problem(r):
    if r.returncode == 0:
        return ''
    text = (r.stderr or r.stdout).strip().splitlines()
    text = text[-1] if text else ''
    if 'secrets were required' in text or 'no secrets' in text.lower():
        return t('رمز یا نام کاربری داده نشد.', 'No password or user name was given.')
    if 'timeout' in text.lower() or 'timed out' in text.lower():
        return t('سرور VPN جواب نداد. اینترنت را ببینید، یا یک سرور دیگر امتحان کنید.', 'The VPN server did not answer. Check the internet, or try another server.')
    if 'Not authorized' in text or 'Insufficient privileges' in text:
        return t('اجازه داده نشد.', 'It was not allowed.')
    return text.replace('Error: ', '')[-220:] or t('انجام نشد.', 'It did not work.')


def kind_of(uuid, kind):
    if kind == 'wireguard':
        return 'wireguard'
    service = nm('-g', 'vpn.service-type', 'connection', 'show', 'uuid', uuid).stdout.strip()
    return service.rsplit('.', 1)[-1] if service else 'vpn'


def look_at(path):
    """What a file from a VPN provider is: OpenVPN, WireGuard, or neither; and whether it wants a user name."""
    try:
        text = Path(path).read_text(encoding='utf-8', errors='replace')[:200000]
    except OSError:
        return {'kind': '', 'login': False}
    if re.search(r'^\s*\[Interface\]', text, re.M) and re.search(r'^\s*PrivateKey\s*=', text, re.M):
        return {'kind': 'wireguard', 'login': False}
    if re.search(r'^\s*(remote|client)\b', text, re.M) and ('<ca>' in text or re.search(r'^\s*ca\s', text, re.M) or 'dev tun' in text):
        return {'kind': 'openvpn', 'login': bool(re.search(r'^\s*auth-user-pass\b', text, re.M))}
    return {'kind': '', 'login': False}


HELPER = '/usr/sbin/kooch-v2ray'


def v2ray(*args, root=True, wait=60):
    """The helper for V2Ray links (sing-box); everything but the list needs administrator rights, given by polkit."""
    return subprocess.run((['pkexec', HELPER] if root else [HELPER]) + list(args), capture_output=True, text=True, timeout=wait)


def said(r):
    """The helper writes "Persian|English", sometimes with details on the next lines."""
    if r.returncode == 0:
        return ''
    first = (r.stderr or r.stdout or '').strip().split('\n')[0]
    if '|' in first:
        fa, en = first.split('|', 1)
        return t(fa, en)
    if 'Not authorized' in first or r.returncode in (126, 127):
        return t('اجازه داده نشد.', 'It was not allowed.')
    return first[-220:] or t('انجام نشد.', 'It did not work.')


def v2ray_list():
    if not Path(HELPER).exists():
        return []
    try:
        return json.loads(v2ray('list', root=False, wait=10).stdout or '[]')
    except (ValueError, subprocess.TimeoutExpired):
        return []


class Vpn(QObject):
    changed = pyqtSignal()
    again = pyqtSignal()

    def __init__(self, ready=''):
        super().__init__()
        self._list, self._busy, self._problem, self._note, self._kinds = [], '', '', '', {}
        self._ready = ''
        self.again.connect(self.changed)
        self.timer = QTimer(self)
        self.timer.setInterval(2500)
        self.timer.timeout.connect(self.read)
        self.timer.start()
        self.read()
        if ready:
            self.choose(ready)

    def read(self):
        def run():
            out = []
            try:
                active = {u: s for _, u, _, s in rows('-f', 'NAME,UUID,TYPE,STATE', 'connection', 'show', '--active')}
                for name, uuid, kind in rows('-f', 'NAME,UUID,TYPE', 'connection', 'show'):
                    if kind not in ('vpn', 'wireguard'):
                        continue
                    if uuid not in self._kinds:
                        self._kinds[uuid] = kind_of(uuid, kind)
                    state = active.get(uuid, '')
                    out.append({'name': name, 'uuid': uuid, 'kind': KINDS.get(self._kinds[uuid], 'VPN'),
                                'on': state == 'activated', 'starting': state == 'activating'})
            except Exception:
                return
            for x in v2ray_list():
                out.append({'name': x['name'], 'uuid': 'v2ray:' + x['id'], 'kind': f"V2Ray ({x['kind']})", 'on': x['on'], 'starting': False})
            out.sort(key=lambda x: (not x['on'], x['name'].lower()))
            if out != self._list:
                self._list = out
                self.again.emit()
        threading.Thread(target=run, daemon=True).start()

    def work(self, uuid, job):
        if self._busy:
            return
        self._busy, self._problem, self._note = uuid or 'add', '', ''
        self.changed.emit()

        def run():
            try:
                self._problem = job() or ''
            except Exception as e:
                self._problem = str(e)[-200:]
            self._busy = ''
            self.again.emit()
            self.read()
        threading.Thread(target=run, daemon=True).start()

    @pyqtProperty('QVariant', notify=changed)
    def items(self):
        return self._list

    @pyqtProperty(str, notify=changed)
    def busy(self):
        return self._busy

    @pyqtProperty(str, notify=changed)
    def problem(self):
        return self._problem

    @pyqtProperty(str, notify=changed)
    def note(self):
        return self._note

    @pyqtProperty('QVariant', notify=changed)
    def ready(self):
        """The file chosen to add, and what it is."""
        if not self._ready:
            return {'path': '', 'name': '', 'kind': '', 'login': False}
        seen = look_at(self._ready)
        return {'path': self._ready, 'name': Path(self._ready).stem, 'kind': seen['kind'], 'login': seen['login']}

    @pyqtSlot(str, bool)
    def turn(self, uuid, on):
        others = [x['uuid'] for x in self._list if x['on'] and x['uuid'] != uuid] if on else []

        def job():
            for other in others:  # one VPN at a time, or neither works
                if other.startswith('v2ray:'):
                    v2ray('stop')
                else:
                    nm('connection', 'down', 'uuid', other)
            if uuid.startswith('v2ray:'):
                return said(v2ray('start' if on else 'stop', uuid[6:]))
            return problem(nm('connection', 'up' if on else 'down', 'uuid', uuid, wait=100))
        self.work(uuid, job)

    @pyqtSlot(str, str)
    def links(self, text, name):
        """One or more V2Ray links, or the address of a subscription that sends them."""
        text = text.strip()

        def job():
            found = text.split()
            if re.match(r'https?://', text):
                try:
                    with urllib.request.urlopen(urllib.request.Request(text, headers={'User-Agent': 'KoochOS'}), timeout=20) as r:
                        body = r.read(2_000_000).decode('utf-8', 'replace')
                except OSError:
                    return t('نشانی اشتراک باز نشد. اینترنت را ببینید؛ شاید خود نشانی هم فیلتر باشد.',
                             'The subscription address did not open. Check the internet; the address itself may be blocked.')
                sys.path.insert(0, '/usr/lib/kooch')
                import v2ray_links
                found = v2ray_links.subscription(body)
                if not found:
                    return t('در این اشتراک لینکی پیدا نشد.', 'No links were found in this subscription.')
            added, bad = 0, ''
            for i, link in enumerate(found[:50]):
                label = name.strip() + (f' {i + 1}' if name.strip() and len(found) > 1 else '') if name.strip() else ''
                r = v2ray('add', label, link)
                if r.returncode == 0:
                    added += 1
                else:
                    bad = said(r)
            if added:
                self._note = t(f'{str(added).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))} وی‌پی‌ان افزوده شد. حالا با کلیدش روشنش کنید.', f'{added} VPN(s) added. Now turn one on with its switch.')
            return bad if not added else ''
        self.work('', job)

    @pyqtSlot(str)
    def choose(self, path):
        path = QUrl(path).toLocalFile() if path.startswith('file:') else path
        self._ready, self._problem, self._note = path, '', ''
        self.changed.emit()

    @pyqtSlot()
    def cancel(self):
        self._ready = ''
        self.changed.emit()

    @pyqtSlot(str, str, str)
    def add(self, name, user, password):
        seen, path = look_at(self._ready), self._ready
        if not seen['kind']:
            self._problem = t('این فایل را نشناختم. فایل OpenVPN (‎.ovpn) یا WireGuard (‎.conf) لازم است.',
                              'This file is not known. An OpenVPN (.ovpn) or WireGuard (.conf) file is needed.')
            self.changed.emit()
            return
        name = name.strip() or Path(path).stem

        def job():
            with tempfile.TemporaryDirectory() as d:
                # WireGuard takes the name of the file as the name of its network card: 15 plain letters at most.
                plain = re.sub(r'[^A-Za-z0-9_-]', '', Path(path).stem)[:12] or 'vpn'
                copy = Path(d) / (('wg' + plain[:13] if seen['kind'] == 'wireguard' else plain) + Path(path).suffix)
                if seen['kind'] == 'wireguard':
                    copy = copy.with_name(copy.stem[:15] + '.conf')
                shutil.copyfile(path, copy)
                r = nm('connection', 'import', 'type', seen['kind'], 'file', str(copy), wait=60)
            bad = problem(r)
            if bad:
                return bad
            uuid = (re.search(r'\(([0-9a-f-]{36})\)', r.stdout) or [None, ''])[1]
            if not uuid:
                return t('افزوده شد ولی پیدا نشد.', 'It was added but cannot be found.')
            nm('connection', 'down', 'uuid', uuid)  # added is not on: the user turns it on
            change = ['connection.id', name, 'connection.autoconnect', 'no']
            if seen['kind'] == 'openvpn' and user:
                change += ['+vpn.data', f'username={user}']
                if password:
                    change += ['+vpn.data', 'password-flags=0', 'vpn.secrets', f'password={password}']
            bad = problem(nm('connection', 'modify', 'uuid', uuid, *change))
            if bad:
                return bad
            self._ready = ''
            self._note = t(f'افزوده شد: «\u2068{name}\u2069». حالا با کلیدش روشنش کنید.', f'Added: “{name}”. Now turn it on with its switch.')
            return ''
        self.work('', job)

    @pyqtSlot(str)
    def paste(self, text):
        """The text of a VPN file, as sellers often send it in a chat. It is kept as a file and added like one."""
        text = text.strip()
        if re.match(r'(vless|vmess|trojan|ss|hysteria2|hy2|tuic)://', text, re.I):
            self.links(text, '')
            return
        wireguard = bool(re.search(r'^\s*\[Interface\]', text, re.M))
        folder = Path.home() / '.local/share/kooch/vpn'
        folder.mkdir(parents=True, exist_ok=True)
        n = len(list(folder.iterdir())) + 1
        f = folder / (f'vpn{n}.conf' if wireguard else f'vpn{n}.ovpn')
        f.write_text(text + '\n', encoding='utf-8')
        f.chmod(0o600)
        self.choose(str(f))
        if not look_at(str(f))['kind']:
            f.unlink(missing_ok=True)
            self._ready = ''
            self._problem = t('این متن، متن فایل VPN نیست. کل متن فایل را، از اول تا آخر، کپی کنید.',
                              'This text is not the text of a VPN file. Copy the whole file, from start to end.')
            self.changed.emit()

    @pyqtSlot(str, str, str, str, str, str)
    def server(self, kind, name, address, user, password, key):
        """A VPN made of a server address, a user name and a password: Cisco AnyConnect, L2TP, SSTP or IKEv2."""
        address = re.sub(r'^\w+://', '', address.strip()).strip('/')
        user, name = user.strip(), name.strip() or address
        if not address:
            self._problem = t('نشانی سرور را بنویسید.', 'Write the server address.')
            self.changed.emit()
            return
        host = address.split('/')[0]
        if kind == 'cisco':  # the user name and password are asked by the network sign when it connects
            data, secrets = f'gateway={address},protocol=anyconnect', ''
        elif kind == 'l2tp':
            data = f'gateway={host.split(":")[0]},user={user},password-flags=0' + (',ipsec-enabled=yes,ipsec-psk-flags=0' if key else '')
            secrets = f'password={password}' + (f',ipsec-psk={key}' if key else '')
        elif kind == 'sstp':
            data, secrets = f'gateway={host},user={user},password-flags=0', f'password={password}'
        elif kind == 'ikev2':
            data, secrets = f'address={host.split(":")[0]},user={user},method=eap,virtual=yes,encap=yes,password-flags=0', f'password={password}'
        else:
            return
        service = {'cisco': 'openconnect', 'l2tp': 'l2tp', 'sstp': 'sstp', 'ikev2': 'strongswan'}[kind]

        def job():
            args = ['connection', 'add', 'type', 'vpn', 'vpn-type', service, 'con-name', name, 'ifname', '*',
                    'connection.autoconnect', 'no', 'vpn.data', data]
            if secrets:
                args += ['vpn.secrets', secrets]
            bad = problem(nm(*args))
            if bad:
                return bad
            self._note = t(f'افزوده شد: «⁨{name}⁩». حالا با کلیدش روشنش کنید.', f'Added: “{name}”. Now turn it on with its switch.') + \
                (t(' هنگام وصل شدن، نام کاربری و رمز یک بار پرسیده می‌شود.', ' The user name and password are asked once when it connects.') if kind == 'cisco' else '')
            return ''
        self.work('', job)

    @pyqtSlot(str)
    def remove(self, uuid):
        if uuid.startswith('v2ray:'):
            self.work(uuid, lambda: said(v2ray('delete', uuid[6:])))
        else:
            self.work(uuid, lambda: problem(nm('connection', 'delete', 'uuid', uuid)))

    @pyqtSlot(str)
    def edit(self, uuid):
        # A window of its own: when Settings was already open, the page used to open behind this window, unseen.
        args = ['kcmshell6', 'kcm_networkmanagement'] + (['--args', f'Uuid={uuid}'] if uuid else [])
        subprocess.Popen(args, start_new_session=True)
        if not uuid:
            self._problem = ''
            self._note = t('پنجره‌ی شبکه باز می‌شود. دکمه‌ی + پایین آن را بزنید؛ در فهرستی که می‌آید، نوع‌های VPN در بخش پایینی‌اند.',
                           'The network window opens. Press + at its bottom; the kinds of VPN are in the lower part of the list that comes.')
            self.changed.emit()


app = kit.application('org.kooch.vpn', t('وی‌پی‌ان (فیلترشکن)', 'VPN'), 'network-vpn')
vpn = Vpn(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '')
window = kit.show(app, HERE / 'main.qml', vpn=vpn)
code = app.exec()
del window
sys.exit(code)
