"""V2Ray links (vless, vmess, trojan, ss, hysteria2, tuic) as a sing-box configuration.

Only the fields of a link are read, and the configuration around them is always the same: a TUN device that carries
all traffic, DNS through the tunnel, and nothing that names a file. So whatever a link holds, it cannot make sing-box,
which runs as root, read or write files.
"""
import base64
import json
import re
from urllib.parse import parse_qs, unquote, urlsplit

KINDS = {'vless': 'VLESS', 'vmess': 'VMess', 'trojan': 'Trojan', 'ss': 'Shadowsocks', 'hysteria2': 'Hysteria2', 'hy2': 'Hysteria2', 'tuic': 'TUIC'}


class LinkError(ValueError):
    """A link this module cannot use; the message is for people (Persian first, English after a '|')."""


def b64(text):
    text = text.strip().replace('-', '+').replace('_', '/')
    return base64.b64decode(text + '=' * (-len(text) % 4)).decode('utf-8', 'replace')


def plain(value, limit=255):
    """A value that goes into the configuration: printable, short, no control characters."""
    value = str(value or '').strip()
    if len(value) > limit or re.search(r'[\x00-\x1f\x7f]', value):
        raise LinkError('یک بخش لینک نادرست است.|A part of the link is not valid.')
    return value


def port(value):
    if not str(value).isdigit() or not 0 < int(value) < 65536:
        raise LinkError('شماره‌ی درگاه لینک نادرست است.|The port of the link is not valid.')
    return int(value)


def host(value):
    value = plain(value).strip('[]')
    if not re.fullmatch(r'[A-Za-z0-9.\-:_]+', value or ''):
        raise LinkError('نشانی سرور لینک نادرست است.|The server address of the link is not valid.')
    return value


def tls_block(q, enabled, default_sni):
    if not enabled:
        return None
    t = {'enabled': True, 'server_name': plain(q.get('sni') or q.get('host') or default_sni)}
    if q.get('alpn'):
        t['alpn'] = [plain(a) for a in q['alpn'].split(',') if a]
    if q.get('allowInsecure') in ('1', 'true') or q.get('insecure') in ('1', 'true'):
        t['insecure'] = True
    fp = q.get('fp')
    if fp:
        t['utls'] = {'enabled': True, 'fingerprint': plain(fp, 32)}
    if q.get('security') == 'reality' or q.get('pbk'):
        t['reality'] = {'enabled': True, 'public_key': plain(q.get('pbk')), 'short_id': plain(q.get('sid', ''), 32)}
        t.setdefault('utls', {'enabled': True, 'fingerprint': 'chrome'})
    return t


def transport(q):
    kind = (q.get('type') or q.get('net') or 'tcp').lower()
    if kind in ('tcp', 'raw', ''):
        if q.get('headerType') == 'http':
            return {'type': 'http', 'host': [plain(h) for h in (q.get('host') or '').split(',') if h], 'path': plain(q.get('path') or '/')}
        return None
    if kind == 'ws':
        t = {'type': 'ws', 'path': plain(q.get('path') or '/')}
        if q.get('host'):
            t['headers'] = {'Host': plain(q['host'])}
        return t
    if kind == 'grpc':
        return {'type': 'grpc', 'service_name': plain(q.get('serviceName') or q.get('path') or '')}
    if kind in ('h2', 'http'):
        return {'type': 'http', 'host': [plain(h) for h in (q.get('host') or '').split(',') if h], 'path': plain(q.get('path') or '/')}
    if kind == 'httpupgrade':
        return {'type': 'httpupgrade', 'host': plain(q.get('host') or ''), 'path': plain(q.get('path') or '/')}
    raise LinkError(f'نوع «{plain(kind, 20)}» را sing-box نمی‌شناسد. از فروشنده لینک دیگری بخواهید.|'
                    f'sing-box does not know the kind “{plain(kind, 20)}”. Ask the seller for another link.')


def query(url):
    return {k: v[0] for k, v in parse_qs(url.query, keep_blank_values=True).items()}


def outbound(link):
    """The sing-box outbound for one link, and a name for it."""
    link = link.strip()
    scheme = link.split('://', 1)[0].lower() if '://' in link else ''
    if scheme not in KINDS:
        raise LinkError('این لینک V2Ray نیست. لینک باید با vless:// یا vmess:// یا trojan:// یا ss:// یا hy2:// شروع شود.|'
                        'This is not a V2Ray link. It should start with vless://, vmess://, trojan://, ss:// or hy2://.')
    if scheme == 'vmess':
        try:
            v = json.loads(b64(link[8:]))
        except (ValueError, UnicodeDecodeError):
            raise LinkError('لینک vmess خراب است.|The vmess link is broken.') from None
        q = {'type': v.get('net', 'tcp'), 'host': v.get('host', ''), 'path': v.get('path', ''), 'headerType': v.get('type', ''),
             'serviceName': v.get('path', ''), 'sni': v.get('sni', ''), 'alpn': v.get('alpn', ''), 'fp': v.get('fp', '')}
        out = {'type': 'vmess', 'server': host(v.get('add')), 'server_port': port(v.get('port')), 'uuid': plain(v.get('id')),
               'security': plain(v.get('scy') or 'auto', 32), 'alter_id': int(v.get('aid') or 0)}
        tls = tls_block(q, v.get('tls') in ('tls', 'reality'), out['server'])
        name = v.get('ps') or out['server']
    else:
        u = urlsplit(link)
        q = query(u)
        name = unquote(u.fragment) or u.hostname or ''
        if scheme == 'ss':
            user, server = u.username, u.hostname
            if user is None or server is None:  # ss://base64(method:password@host:port)
                inner = urlsplit('ss://' + b64(link[5:].split('#')[0]))
                user, server, p = f'{inner.username}:{inner.password}', inner.hostname, inner.port
            else:
                user, p = unquote(user) if u.password is None else f'{unquote(user)}:{unquote(u.password)}', u.port
                if ':' not in user:
                    user = b64(user)
            method, _, password = user.partition(':')
            out = {'type': 'shadowsocks', 'server': host(server), 'server_port': port(p), 'method': plain(method, 64), 'password': plain(password)}
            tls = None
        else:
            out = {'server': host(u.hostname), 'server_port': port(u.port or 443)}
            secret = unquote(u.username or '')
            if scheme == 'vless':
                out.update(type='vless', uuid=plain(secret))
                if q.get('flow'):
                    out['flow'] = plain(q['flow'], 64)
                out['packet_encoding'] = 'xudp'
                tls = tls_block(q, q.get('security') in ('tls', 'reality'), out['server'])
            elif scheme == 'trojan':
                out.update(type='trojan', password=plain(secret))
                tls = tls_block(q, q.get('security', 'tls') != 'none', out['server'])
            elif scheme in ('hysteria2', 'hy2'):
                out.update(type='hysteria2', password=plain(f'{secret}:{unquote(u.password)}' if u.password else secret))
                if q.get('obfs'):
                    out['obfs'] = {'type': plain(q['obfs'], 32), 'password': plain(q.get('obfs-password', ''))}
                tls = tls_block(q, True, out['server'])
            else:  # tuic
                out.update(type='tuic', uuid=plain(secret), password=plain(unquote(u.password or '')),
                           congestion_control=plain(q.get('congestion_control', 'bbr'), 16))
                tls = tls_block(q, True, out['server'])
    if tls:
        out['tls'] = tls
    if scheme not in ('ss', 'hysteria2', 'hy2', 'tuic'):
        t = transport(q)
        if t:
            out['transport'] = t
    out['tag'] = 'proxy'
    return out, (plain(name, 80) or out['server']), KINDS[scheme]


def config(link):
    """The whole configuration sing-box runs with."""
    proxy, name, kind = outbound(link)
    return {
        'log': {'level': 'warn'},
        'dns': {
            'servers': [{'type': 'https', 'tag': 'remote', 'server': '1.1.1.1'}, {'type': 'local', 'tag': 'local'}],
            # Many VPN servers have no IPv6: names get IPv4 addresses only. IPv6 still goes into the tunnel, so nothing leaks.
            'final': 'remote', 'strategy': 'ipv4_only',
        },
        'inbounds': [{'type': 'tun', 'tag': 'tun-in', 'interface_name': 'kooch-vpn', 'address': ['172.19.0.1/30', 'fdfe:dcba:9876::1/126'],
                      'mtu': 1400, 'auto_route': True, 'strict_route': True, 'stack': 'gvisor'}],  # the kernel stack lost TCP
        'outbounds': [proxy, {'type': 'direct', 'tag': 'direct'}],
        'route': {
            'rules': [{'action': 'sniff'}, {'protocol': 'dns', 'action': 'hijack-dns'}, {'ip_is_private': True, 'outbound': 'direct'}],
            'final': 'proxy', 'auto_detect_interface': True, 'default_domain_resolver': 'local',
        },
    }, name, kind


def subscription(text):
    """The links in what a subscription address sends back: plain lines, or the same lines in base64."""
    text = text.strip()
    if '://' not in text.split('\n', 1)[0]:
        try:
            text = b64(re.sub(r'\s', '', text))
        except ValueError:
            return []
    return [line.strip() for line in text.splitlines() if line.strip().split('://', 1)[0].lower() in KINDS]
