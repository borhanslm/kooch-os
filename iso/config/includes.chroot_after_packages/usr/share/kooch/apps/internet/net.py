"""What the internet window and the automatic switch know about the network. Uses nmcli, so nothing is kept twice."""
import re
import socket
import subprocess
import threading
import urllib.request

FLAG = '/etc/NetworkManager/conf.d/90-kooch-switch.conf'
TEST = 'http://network-test.debian.org/nm'
DNS = {'auto': '', 'cloudflare': '1.1.1.1,1.0.0.1', 'google': '8.8.8.8,8.8.4.4', 'quad9': '9.9.9.9,149.112.112.112', 'shecan': '178.22.122.100,185.51.200.2'}


def nm(*args, wait=20):
    return subprocess.run(['nmcli', *args], capture_output=True, text=True, timeout=wait, env={'LC_ALL': 'C', 'PATH': '/usr/bin:/bin:/usr/sbin:/sbin', 'DBUS_SESSION_BUS_ADDRESS': ''})


def rows(*args):
    """nmcli -t writes a:b:c and puts a backslash before a colon that belongs to a name."""
    return [[re.sub(r'\\(.)', r'\1', f) for f in re.split(r'(?<!\\):', line)] for line in nm('-t', *args).stdout.splitlines() if line]


def active():
    """The connection that carries the internet now, or None."""
    route = subprocess.run(['ip', '-4', 'route', 'show', 'default'], capture_output=True, text=True).stdout.splitlines()
    best = min((r for r in route if ' dev ' in r), key=lambda r: int((re.search(r'metric (\d+)', r) or [0, 0])[1]), default='')
    dev = (re.search(r' dev (\S+)', best) or ['', ''])[1]
    gate = (re.search(r' via (\S+)', best) or ['', ''])[1]
    for name, uuid, kind, device in rows('-f', 'NAME,UUID,TYPE,DEVICE', 'connection', 'show', '--active'):
        if device and (device == dev or not dev and not kind.startswith(('loopback', 'bridge', 'tun'))):
            return {'name': name, 'uuid': uuid, 'wifi': 'wireless' in kind, 'device': device, 'gateway': gate if device == dev else ''}
    return None


def reach(host, port, seconds=2.5):
    try:
        socket.create_connection((host, port), seconds).close()
        return True
    except OSError:
        return False


def resolves(name):
    try:
        return bool(socket.getaddrinfo(name, 80))
    except OSError:
        return False


def diagnose():
    """One word for what is wrong. Asks only when somebody looks: first the modem, then the internet, then names."""
    devices = rows('-f', 'DEVICE,TYPE,STATE', 'device')
    now = active()
    if not now:
        radios = nm('radio', 'wifi').stdout.strip()
        if any(t == 'wifi' for _, t, _ in devices) and radios == 'disabled':
            return 'wifi-off', None
        return ('no-device' if not any(t in ('wifi', 'ethernet', 'gsm') for _, t, _ in devices) else 'not-connected'), None
    if not now['gateway']:
        return 'no-address', now
    # All questions at once, and nobody waits longer than six seconds for a name service that is silent.
    with_names = threading.Thread(target=lambda: found.append(resolves('deb.debian.org')), daemon=True)
    found, open_ = [], []
    tries = [threading.Thread(target=lambda h=h, p=p: open_.append(reach(h, p)), daemon=True) for h, p in (('1.1.1.1', 443), ('9.9.9.9', 443), ('8.8.8.8', 53))]
    for x in (with_names, *tries):
        x.start()
    with_names.join(6)
    for x in tries:
        x.join(3)
    outside, names = any(open_), any(found)
    if outside and names:
        return 'good', now
    if names:  # a modem that answers every name with its own log-in page
        try:
            with urllib.request.urlopen(TEST, timeout=2) as r:
                page = r.read(300)
                return ('good' if b'NetworkManager is online' in page else 'login'), now
        except OSError:
            pass
    if outside:
        return 'names', now
    ping = subprocess.run(['ping', '-n', '-c', '2', '-W', '1', now['gateway']], capture_output=True).returncode == 0
    return ('modem-no-internet' if ping or reach(now['gateway'], 80, 1.5) or reach(now['gateway'], 53, 1.5) else 'modem-silent'), now


def seen():
    """Names and strength of the Wi-Fi networks in the air."""
    out = {}
    for name, signal in rows('-f', 'SSID,SIGNAL', 'device', 'wifi', 'list'):
        if name:
            out[name] = max(out.get(name, 0), int(signal or 0))
    return out


def saved():
    """Wi-Fi networks of the user, the preferred one first."""
    air, out = seen(), []
    for name, uuid, kind, prio, on in rows('-f', 'NAME,UUID,TYPE,AUTOCONNECT-PRIORITY,ACTIVE', 'connection', 'show'):
        if 'wireless' not in kind:
            continue
        info = nm('-g', '802-11-wireless.ssid,802-11-wireless.mode', 'connection', 'show', uuid).stdout.splitlines()
        ssid = re.sub(r'\\(.)', r'\1', info[0]) if info else name
        if len(info) > 1 and info[1] == 'ap':  # our own hotspot
            continue
        out.append({'name': name, 'uuid': uuid, 'ssid': ssid, 'priority': int(prio or 0), 'active': on == 'yes', 'signal': air.get(ssid, 0)})
    return sorted(out, key=lambda x: (-x['priority'], x['name']))


def dns(uuid):
    value = nm('-g', 'ipv4.dns,ipv4.ignore-auto-dns', 'connection', 'show', uuid).stdout.splitlines()
    if len(value) < 2 or value[1] != 'yes' or not value[0]:
        return 'auto'
    mine = value[0].replace(' ', '').replace('|', ',')
    return next((k for k, v in DNS.items() if v and v.split(',')[0] in mine), 'other')
