"""Windows programs on KoochOS, without the window: reading .exe files, and running them with Wine from Flathub.

Every program gets a world of its own (a Wine "prefix") and runs closed in: it sees its own files, the folder of its
installer (reading only) and one shared folder. Photos, documents and passwords of the user are out of its reach.
"""
import configparser
import os
import re
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

import kit

WINE = 'org.winehq.Wine'
BRANCH = 'stable'
HOME = Path.home()
WORLD = HOME / '.var/app' / WINE / 'data/kooch'          # one folder for each program
MENU = HOME / '.local/share/applications'
ICONS = HOME / '.local/share/icons/hicolor'
SHARED = HOME / kit.t('فایل ویندوز', 'Windows program files')     # flatpak refuses a name with a half-space
# Flathub's Wine may read the folders of the user; each has to be taken away by name. Cameras and other devices too.
CLOSED = ['--nofilesystem=host', '--nofilesystem=home', *(f'--nofilesystem=xdg-{d}' for d in ('documents', 'desktop', 'pictures', 'music', 'videos', 'download')), '--nodevice=all', '--device=dri', '--device=input']
OWN = ('Documents', 'Downloads', 'Desktop', 'Music', 'Pictures', 'Videos')


def ready():
    return subprocess.run(['flatpak', 'info', f'{WINE}//{BRANCH}'], capture_output=True).returncode == 0


def read(path):
    """Name, maker and kind of a Windows program, taken from the file itself."""
    path = Path(path)
    out = {'path': str(path), 'name': re.sub(r'[-_. ]*(setup|install(er)?|x64|x86|win(dows)?(32|64)?|v?\d[\d.]*)+', ' ', path.stem, flags=re.I).strip() or path.stem, 'maker': '', 'bits': 0, 'ok': False}
    with path.open('rb') as f:
        head = f.read(4096)
        if path.suffix.lower() == '.msi':
            out['ok'] = head[:8] == b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1'
            return out
        if head[:2] != b'MZ':
            return out
        at = struct.unpack('<I', head[60:64])[0]
        f.seek(at)
        pe = f.read(6)
        if pe[:4] != b'PE\0\0':
            return out  # a program for DOS
        out['ok'], out['bits'] = True, {0x8664: 64, 0x14C: 32, 0xAA64: -64}.get(struct.unpack('<H', pe[4:6])[0], 0)
        f.seek(0)
        body = f.read(80 << 20)

    def value(key):
        k = (key + '\0').encode('utf-16le')
        i = body.find(k)
        if i < 0:
            return ''
        i += len(k)
        i += -i % 2 if body[i:i + 2] != b'\0\0' else 0
        while body[i:i + 2] == b'\0\0':
            i += 2
        raw = bytearray()
        while len(raw) < 240 and body[i:i + 2] not in (b'\0\0', b''):
            raw += body[i:i + 2]
            i += 2
        s = raw.decode('utf-16le', 'ignore').strip()
        return s if s.isprintable() and len(s) > 1 else ''
    out['name'] = value('ProductName') or value('FileDescription') or out['name']
    out['maker'] = value('CompanyName')
    return out


def better(name):
    """The same program made for Linux, when the store has one. Returns the word to look for."""
    low = re.sub(r'[^a-z0-9+#]+', ' ', name.lower())
    words = set(low.split()) - {'setup', 'installer', 'desktop', 'for', 'windows', 'the', 'microsoft', 'player', 'media', 'app', 'browser', 'client', 'studio', 'free'}
    for x in kit.data(kit.APPS / 'store/replace.json'):
        keys = {w for w in re.split(r'[^a-z0-9+#]+', (x['win'] + ' ' + x['keys']).lower()) if len(w) > 3} - {'microsoft', 'adobe', 'windows', 'player'}
        if words & keys:
            return {'app': '', 'title': x['win'], 'why': x['fa' if kit.FA else 'en']}
    for app, names in kit.data(kit.APPS / 'store/persian.json').items():
        last = {p for p in re.split(r'[^a-z0-9+#]+', app.lower().rsplit('.', 1)[-1] + ' ' + (app.lower().split('.')[-2] if app.lower().endswith(('desktop', 'client', 'app')) else '')) if len(p) > 2} - {'org', 'com', 'net', 'app', 'desktop', 'client', 'github', 'gitlab', 'flatpak', 'kde', 'gnome', 'studio', 'office', 'winehq', 'wine'}
        if words & last:
            return {'app': app, 'title': names[0] if kit.FA else max(words & last, key=len).title(), 'why': names[1] if kit.FA else ''}
    return None


def slug(name):
    s = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')[:40] or 'program'
    n, i = s, 2
    while (WORLD / n).exists():
        n, i = f'{s}-{i}', i + 1
    return n


def command(world, *inside, folder=None, tool='wine'):
    SHARED.mkdir(exist_ok=True)
    cmd = ['flatpak', 'run', f'--branch={BRANCH}', *CLOSED, f'--filesystem={SHARED}', f'--env=WINEPREFIX={WORLD / world}', '--env=WINEDEBUG=-all']
    if folder:
        cmd.append(f'--filesystem={folder}:ro')
    return [*cmd, f'--command={tool}', WINE, *inside]


def prepare(world):
    """A new world. Its Documents, Downloads and so on lead to the shared folder: by default Wine links them to the
    user's real folders, which are closed here, and whatever a program saved would be lost."""
    (WORLD / world).mkdir(parents=True, exist_ok=True)
    r = subprocess.run(command(world, 'wineboot', '--init'), capture_output=True, text=True)
    users = WORLD / world / 'drive_c/users'
    if not users.is_dir():
        raise RuntimeError(r.stderr.strip()[-300:] or 'wineboot failed')
    for user in users.iterdir():
        if user.name == 'Public' or not user.is_dir():
            continue
        for name in OWN:
            p = user / name
            if p.is_symlink():
                p.unlink()
            elif p.is_dir():
                if any(p.iterdir()):
                    continue
                p.rmdir()
            if name in ('Documents', 'Downloads', 'Desktop'):
                p.symlink_to(SHARED)
            else:
                p.mkdir()


def note(world, **values):
    c = configparser.ConfigParser(interpolation=None)
    f = WORLD / world / 'kooch.ini'
    c.read(f, encoding='utf-8')
    if 'program' not in c:
        c['program'] = {}
    c['program'].update({k: str(v) for k, v in values.items()})
    with f.open('w', encoding='utf-8') as out:
        c.write(out)
    return c['program']


def target(lnk):
    """The program a Windows shortcut leads to, as C:\\..., or an empty string."""
    d = lnk.read_bytes()
    if len(d) < 78 or d[:4] != b'\x4c\0\0\0':
        return ''
    flags, at = struct.unpack('<I', d[20:24])[0], 76
    if flags & 1:
        at += 2 + struct.unpack('<H', d[at:at + 2])[0]
    if not flags & 2 or len(d) < at + 20:
        return ''
    start = at + struct.unpack('<I', d[at + 16:at + 20])[0]
    return d[start:d.find(b'\0', start)].decode('cp1252', 'replace')


def host(world, path):
    """C:\\Program Files\\x.exe as a path of this computer; letters may differ in size."""
    here = WORLD / world / 'drive_c'
    for part in re.split(r'[\\/]+', path)[1:]:
        here = next((x for x in here.iterdir() if x.name.lower() == part.lower()), None) if here.is_dir() else None
        if here is None:
            return None
    return here


NOT = re.compile(r'unins|uninstall|^remove |read ?me|^help|website|web site|license|manual|documentation|release notes', re.I)


def entries(world):
    """What was installed: the shortcuts of the Start menu, or the programs themselves when there are none.
    Removers, manuals and web pages are left out."""
    c = WORLD / world / 'drive_c'
    menus = [c / 'ProgramData/Microsoft/Windows/Start Menu', *c.glob('users/*/AppData/Roaming/Microsoft/Windows/Start Menu'), c / 'users/Public/Desktop']
    out, seen = [], set()
    for lnk in [x for m in menus if m.is_dir() for x in sorted(m.rglob('*')) if x.suffix.lower() == '.lnk']:
        to = target(lnk)
        if NOT.search(lnk.stem) or (to and not to.lower().endswith('.exe')) or to.lower() in seen and to:
            continue
        seen.add(to.lower())
        out.append({'name': lnk.stem, 'path': str(lnk), 'program': host(world, to) if to else None})
    if not out:
        for exe in sorted(x for d in c.glob('Program Files*') for x in d.rglob('*') if x.suffix.lower() == '.exe'):
            if not NOT.search(exe.stem) and exe.relative_to(c).parts[1] not in ('Common Files', 'Internet Explorer', 'Windows Media Player', 'Windows NT', 'Windows Photo Viewer'):
                out.append({'name': read(exe)['name'], 'path': str(exe), 'program': exe})
    return out[:8]


def icon(program, world, number):
    """The picture inside the program, in every size it has."""
    plain = 'application-x-ms-dos-executable'
    if not program or not shutil.which('wrestool'):
        return plain
    own = f'kooch-win-{world}-{number}'
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['wrestool', '-x', '-t14', '-o', tmp, str(program)], capture_output=True)
        icos = sorted(Path(tmp).glob('*.ico'))
        if not icos:
            return plain
        subprocess.run(['icotool', '-x', '-o', tmp, str(icos[0])], capture_output=True)
        best = {}
        for png in Path(tmp).glob('*.png'):
            m = re.search(r'_(\d+)x\1x(\d+)\.png$', png.name)
            if m and int(m[2]) >= best.get(int(m[1]), (0, None))[0]:
                best[int(m[1])] = (int(m[2]), png)
        for size, (_, png) in best.items():
            to = ICONS / f'{size}x{size}/apps'
            to.mkdir(parents=True, exist_ok=True)
            shutil.copy(png, to / f'{own}.png')
    return own if best else plain


def publish(world, portable=None):
    """Puts the programs of a world into the menu of the desktop. Returns their names."""
    MENU.mkdir(parents=True, exist_ok=True)
    found = entries(world)
    if not found and portable and not re.search(r'setup|install', Path(portable['path']).name, re.I) and not portable['path'].lower().endswith('.msi'):
        found = [{'name': portable['name'], 'path': portable['path'], 'program': Path(portable['path'])}]
    for i, e in enumerate(found):
        note(world, **{f'start{i}': e['path']})
        (MENU / f'kooch-win-{world}-{i}.desktop').write_text(f'''[Desktop Entry]
Type=Application
Name={e['name']}
Comment={kit.t('برنامه‌ی ویندوز', 'Windows program')}
Exec=kooch-windows --run {world} {i}
Icon={icon(e['program'], world, i)}
Categories=X-Kooch-Windows;Utility;
Keywords=windows;wine;ویندوز;
StartupNotify=true
''', encoding='utf-8')
    subprocess.run(['update-desktop-database', '-q', str(MENU)], capture_output=True)
    return [e['name'] for e in found]


def install(path, world):
    """Runs an installer (or a program that needs none) and waits until it is closed."""
    p = Path(path)
    inside = ['msiexec', '/i', str(p)] if p.suffix.lower() == '.msi' else [str(p)]
    return subprocess.run(command(world, *inside, folder=p.parent), capture_output=True, text=True)


def start(world, number):
    p = Path(note(world)[f'start{number}'])
    if p.suffix.lower() == '.lnk':
        return subprocess.Popen(command(world, 'start', '/wait', '/unix', str(p)), start_new_session=True)
    return subprocess.Popen(command(world, str(p), folder=None if WORLD in p.parents else p.parent), start_new_session=True)


def worlds():
    out = []
    for d in sorted(WORLD.iterdir()) if WORLD.is_dir() else []:
        if (d / 'kooch.ini').exists():
            n = note(d.name)
            out.append({'id': d.name, 'name': n.get('name', d.name), 'maker': n.get('maker', ''), 'starts': sum(k.startswith('start') for k in n), 'icon': next((m[1] for m in [re.search(r'^Icon=(.*)$', f.read_text(encoding='utf-8'), re.M) for f in sorted(MENU.glob(f'kooch-win-{d.name}-*.desktop'))] if m), 'application-x-ms-dos-executable')})
    return out


def remove(world):
    """The whole world goes: program, settings and menu entries. The shared folder stays."""
    if not re.fullmatch(r'[a-z0-9-]+', world) or not (WORLD / world).is_dir():
        return
    subprocess.run(command(world, '-k', tool='wineserver'), capture_output=True)
    for f in [*MENU.glob(f'kooch-win-{world}-[0-9]*.desktop'), *ICONS.rglob(f'kooch-win-{world}-*.png')]:
        f.unlink()
    shutil.rmtree(WORLD / world)
    subprocess.run(['update-desktop-database', '-q', str(MENU)], capture_output=True)
