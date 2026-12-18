#!/usr/bin/env python3
"""Runs inside the system image: gives the KDE programs our Persian sentences and names.

KDE's own Persian is far from complete. Their translations stay; ours fill the gaps.
usage: kde.py [root] [--again]
On an installed computer the package runs it with --again after every update, because an update brings the old files back.
Files that did not change are left alone, and every file is exchanged in one step: running programs keep the one they use.
"""
import glob
import hashlib
import json
import os
import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AGAIN = '--again' in sys.argv
ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith('-')), '/'))
LOCALE = ROOT / 'usr/share/locale'
PLURALS = b'Content-Type: text/plain; charset=UTF-8\nPlural-Forms: nplurals=2; plural=(n > 1);\n'


def put(path, data):
    data = data.encode() if isinstance(data, str) else data
    if path.exists() and path.read_bytes() == data:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name('.' + path.name + '.kooch')
    tmp.write_bytes(data)
    tmp.chmod(path.stat().st_mode & 0o777 if path.exists() else 0o644)
    os.replace(tmp, path)


def must(ok, why):
    """In a build a surprise stops everything. On somebody's computer the rest must still be done."""
    if not ok:
        if AGAIN:
            print('skipped:', why)
        else:
            sys.exit(why)
    return ok


def words(name):
    out = {}
    for line in (HERE / name).read_text(encoding='utf-8').split('\n'):
        if line and not line.startswith('#'):
            en, fa = line.split('=', 1)
            out[en.replace('\\n', '\n')] = fa.replace('\\n', '\n')
    return out


def read_mo(path):
    d = path.read_bytes()
    if struct.unpack('<I', d[:4])[0] != 0x950412DE:
        return {}
    n, ids, strs = struct.unpack('<3I', d[8:20])
    out = {}
    for i in range(n):
        a, b = struct.unpack('<2I', d[ids + 8 * i:ids + 8 * i + 8])
        c, e = struct.unpack('<2I', d[strs + 8 * i:strs + 8 * i + 8])
        out[d[b:b + a]] = d[e:e + c]
    return out


def write_mo(path, cat):
    items = sorted(cat.items())
    n, ids, strs, blob = len(items), b'', b'', b''
    pos = 28 + 16 * n
    for k, _ in items:
        ids += struct.pack('<2I', len(k), pos + len(blob))
        blob += k + b'\0'
    for _, v in items:
        strs += struct.pack('<2I', len(v), pos + len(blob))
        blob += v + b'\0'
    put(path, struct.pack('<7I', 0x950412DE, 0, n, 28, 28 + 8 * n, 0, pos) + ids + strs + blob)


# --- sentences ------------------------------------------------------------------------------
TEXT = {k.replace('&', ''): v for k, v in words('kde-fa.txt').items()}
# Sentences that hold "=" themselves (links, HTML) live in a second file, English and Persian split by a tab.
for line in (HERE / 'kde-fa-tab.txt').read_text(encoding='utf-8').split('\n'):
    if line and not line.startswith('#') and '\t' in line:
        en, fa = line.split('\t', 1)
        TEXT[en.replace('\\n', '\n').replace('&', '')] = fa.replace('\\n', '\n')
added = files = 0
# Catalogues of other languages tell which sentences exist; Ukrainian and Dutch are the most complete.
names = {Path(p).name for lang in ('uk', 'nl', 'de') for p in glob.glob(str(LOCALE / lang / 'LC_MESSAGES/*.mo'))}
for name in sorted(names):
    ref = {}
    for lang in ('de', 'nl', 'uk'):
        f = LOCALE / lang / 'LC_MESSAGES' / name
        if f.exists():
            ref.update(read_mo(f))
    ours = LOCALE / 'fa/LC_MESSAGES' / name
    cat = {k: v for k, v in read_mo(ours).items() if v} if ours.exists() else {}
    n = 0
    for key in ref:
        if not key:
            continue
        forms = key.decode('utf-8', 'replace').split('\x04')[-1].split('\0')
        fa = TEXT.get(forms[0].replace('&', ''))
        # Before 2026-12-17 a plural took the singular sentence for every number; such an entry is ours and is made again.
        wrong = len(forms) > 1 and fa is not None and cat.get(key) == (fa + '\0' + fa).encode()
        if cat.get(key) and not wrong:
            continue
        if len(forms) > 1:
            # A noun after a number stays the same in Persian, so the plural sentence, which holds the number,
            # serves every number. "One pending operation" alone would also be shown for 0 and 7.
            many = TEXT.get(forms[1].replace('&', ''))
            if many is None and fa is not None and not set(re.findall(r'%\d', forms[1])) <= set(re.findall(r'%\d', fa)):
                fa = None
            fa = many if many is not None else fa
            if fa is not None:
                fa = fa + '\0' + fa
        if fa is None:
            if wrong:  # better English than a wrong number
                del cat[key]
                n += 1
            continue
        if cat.get(key) == fa.encode():
            continue
        cat[key] = fa.encode()
        n += 1
    if n:
        header = cat.get(b'', PLURALS)
        if b'Plural-Forms' not in header:
            header += b'Plural-Forms: nplurals=2; plural=(n > 1);\n'
        elif b'nplurals=1' in header:
            header = re.sub(rb'Plural-Forms:[^\n]*', b'Plural-Forms: nplurals=2; plural=(n > 1);', header)
        cat[b''] = header
        write_mo(ours, cat)
        added += n
        files += 1
print(f'sentences: {added} added in {files} programs')

# Words of the existing Persian catalogues that Kooch says otherwise, so every window uses the same word:
# the program name «فایل‌ها» instead of Dolphin, and the everyday words for device, file and pictures.
FIX = [(re.compile(r'(?<![؀-ۿ‌])دلفین'), '«فایل‌ها»'), (re.compile(r'(?<![؀-ۿ‌])افزاره'), 'دستگاه'),
       (re.compile(r'(?<![؀-ۿ‌])پرونده'), 'فایل'), (re.compile(r'(?<![؀-ۿ‌])نگاره‌ها'), 'عکس‌ها')]
fixed = 0
for f in (LOCALE / 'fa/LC_MESSAGES').glob('*.mo'):
    cat = read_mo(f)
    if not cat:
        continue
    new = {}
    for k, v in cat.items():
        if k and v:
            s = v.decode('utf-8', 'replace')
            s = 'فایل‌ها' if s == 'دلفین' else s  # the name alone, as in a title, needs no quotes
            for pattern, word in FIX:
                s = pattern.sub(word, s)
            v = s.encode()
        new[k] = v
    if new != cat:
        write_mo(f, new)
        fixed += 1
print(f'words made the same: {fixed} programs')


# --- why a password is asked ------------------------------------------------------------------
WHY = words('why-fa.txt')
asked = 0
for f in glob.glob(str(ROOT / 'usr/share/polkit-1/actions/*.policy')):
    text = Path(f).read_text(encoding='utf-8')
    if '<message xml:lang="fa">' in text:
        continue
    new = re.sub(r'( *)<message>([^<]*)</message>', lambda m: m[0] + (f'\n{m[1]}<message xml:lang="fa">{WHY[m[2]]}</message>' if m[2] in WHY else ''), text)
    if new != text:
        put(Path(f), new)
        asked += 1
must(asked > 4 or AGAIN or ROOT != Path('/'), f'only {asked} policies got Persian')


# --- names kept inside plugin files -----------------------------------------------------------
# A plugin carries its name in a small CBOR block. It lists about 50 languages; KoochOS has two, so the others
# make room for ours. The block keeps its size, and nothing else in the file moves.
class Cbor:
    def __init__(self, data):
        self.d, self.i = data, 0

    def head(self):
        b = self.d[self.i]
        self.i += 1
        major, low = b >> 5, b & 31
        if low < 24:
            return major, low
        if low == 31:
            return major, None
        size = 1 << (low - 24)
        v = int.from_bytes(self.d[self.i:self.i + size], 'big')
        self.i += size
        return major, v

    def read(self):
        start = self.i
        major, v = self.head()
        if major == 0:
            return v
        if major == 1:
            return -1 - v
        if major in (2, 3):
            if v is None:
                raise ValueError('split string')
            s = self.d[self.i:self.i + v]
            self.i += v
            return s.decode() if major == 3 else bytes(s)
        if major in (4, 5):
            out = []
            count = v if major == 4 else (None if v is None else 2 * v)
            while (count is None and self.d[self.i] != 0xFF) or (count is not None and len(out) < count):
                out.append(self.read())
            if count is None:
                self.i += 1
            return out if major == 4 else dict(zip(out[::2], out[1::2]))
        if major == 7:
            return {20: False, 21: True, 22: None}.get(v, Raw(self.d[start:self.i]))
        raise ValueError(f'major {major}')


class Raw(bytes):
    pass


def head(major, v):
    if v < 24:
        return bytes([major << 5 | v])
    for low, size in ((24, 1), (25, 2), (26, 4), (27, 8)):
        if v < 1 << 8 * size:
            return bytes([major << 5 | low]) + v.to_bytes(size, 'big')
    raise ValueError(v)


def dump(x):
    if isinstance(x, Raw):
        return bytes(x)
    if x is None or isinstance(x, bool):
        return bytes([{False: 0xF4, True: 0xF5, None: 0xF6}[x]])
    if isinstance(x, int):
        return head(0, x) if x >= 0 else head(1, -1 - x)
    if isinstance(x, bytes):
        return head(2, len(x)) + x
    if isinstance(x, str):
        return head(3, len(x.encode())) + x.encode()
    if isinstance(x, list):
        return head(4, len(x)) + b''.join(map(dump, x))
    return head(5, len(x)) + b''.join(dump(k) + dump(v) for k, v in x.items())


NAMES = words('kde-names.txt')


def translate(plugin):
    """Adds our name to a KPlugin dictionary. False when there is nothing to add."""
    fa = NAMES.get(plugin.get('Name'))
    if not fa:
        return False
    plugin['Name[fa]'] = fa
    return True


def patch_plugin(path):
    data = bytearray(path.read_bytes())
    mark = data.find(b'qt-project!\0')
    if mark < 12:
        return False
    size = struct.unpack('<I', data[mark - 8:mark - 4])[0]
    start = mark + 12 + 4  # after the note name and Qt's own four version bytes
    room = size - 4
    parser = Cbor(bytes(data[start:start + room]))
    meta = parser.read()

    def walk(x):
        hit = False
        if isinstance(x, dict):
            if isinstance(x.get('KPlugin'), dict):
                hit = translate(x['KPlugin'])
                for group in (x, x['KPlugin']):
                    for k in [k for k in group if isinstance(k, str) and re.search(r'\[(?!fa\])[^]]+\]$', k)]:
                        del group[k]
            for v in x.values():
                hit = walk(v) or hit
        return hit
    if not walk(meta):
        return False
    new = dump(meta)
    if len(new) > room:
        return False
    assert Cbor(new).read() == meta
    data[start:start + room] = new + bytes(room - len(new))
    put(path, bytes(data))
    return True


done = []
for pattern in ('plasma/kcms/**/*.so', 'plasma/applets/*.so', 'kcms/*.so', 'kf6/krunner/*.so'):
    for f in glob.glob(str(ROOT / 'usr/lib/x86_64-linux-gnu/qt6/plugins' / pattern), recursive=True):
        try:
            hit = patch_plugin(Path(f))
        except Exception as e:
            must(False, f'{f}: {e}')
            continue
        if hit:
            done.append(Path(f).stem)
must(len(done) > 40 or ROOT != Path('/'), f'only {len(done)} plugins got a name')
print(f'names in plugins: {len(done)}')

for f in glob.glob(str(ROOT / 'usr/share/plasma/plasmoids/*/metadata.json')):
    meta = json.loads(Path(f).read_text(encoding='utf-8'))
    if 'Name[fa]' not in meta['KPlugin'] and translate(meta['KPlugin']):
        put(Path(f), json.dumps(meta, ensure_ascii=False, indent=2))


def desktop_name(path, fa, en=None):
    text = path.read_text(encoding='utf-8')
    if en:
        text = re.sub(r'^Name=.*$', f'Name={en}', text, count=1, flags=re.M)
        text = re.sub(r'^Name\[en[^\]]*\]=.*\n', '', text, flags=re.M)
    text = re.sub(r'^Name\[fa[^\]]*\]=.*\n', '', text, flags=re.M)
    put(path, re.sub(r'^Name=.*$', lambda m: f'{m[0]}\nName[fa]={fa}', text, count=1, flags=re.M))


# Settings pages have a second name in a .desktop file: the menu searches it and the first page shows it.
for f in [*glob.glob(str(ROOT / 'usr/share/systemsettings/categories/*.desktop')), *glob.glob(str(ROOT / 'usr/share/applications/kcm*.desktop')), *glob.glob(str(ROOT / 'usr/share/applications/kwincompositing.desktop'))]:
    en = re.search(r'^Name=(.*)$', Path(f).read_text(encoding='utf-8'), re.M)
    if en and en[1] in NAMES:
        desktop_name(Path(f), NAMES[en[1]])

# What to do with a phone, a camera or a USB stick when it is plugged in: every named part of these files.
SOLID = {'Browse Files with File Manager': 'دیدن فایل‌ها در «فایل‌ها»', 'Open with File Manager': 'باز کردن در «فایل‌ها»',
         'Reformat or Edit with Partition Manager': 'فرمت یا ویرایش با «مدیریت پارتیشن»', 'Download Photos with Gwenview': 'برداشتن عکس‌ها با «عکس‌ها»'}
for f in glob.glob(str(ROOT / 'usr/share/solid/actions/*.desktop')):
    text = Path(f).read_text(encoding='utf-8')
    new = re.sub(r'^Name\[fa[^\]]*\]=.*\n', '', text, flags=re.M)
    new = re.sub(r'^Name=(.*)$', lambda m: f'{m[0]}\nName[fa]={SOLID[m[1]]}' if m[1] in SOLID else m[0], new, flags=re.M)
    if new != text:
        put(Path(f), new)

# The pages of the system monitor carry their titles in the page files, with every language but Persian.
PAGES = {'Overview': 'نمای کلی', 'Applications': 'برنامه‌ها', 'History': 'پیشینه', 'Processes': 'پردازه‌ها', 'CPU': 'پردازنده',
         'Disk': 'دیسک', 'Memory': 'حافظه', 'Network': 'شبکه', 'Network & System': 'شبکه و سیستم', 'Network Rates': 'سرعت شبکه',
         'Networks': 'شبکه‌ها', 'System': 'سیستم'}
for f in glob.glob(str(ROOT / 'usr/share/plasma-systemmonitor/*.page')):
    text = Path(f).read_text(encoding='utf-8')
    new = re.sub(r'^Title\[fa[^\]]*\]=.*\n', '', text, flags=re.M)
    new = re.sub(r'^Title=(.*)$', lambda m: f'{m[0]}\nTitle[fa]={PAGES[m[1]]}' if m[1] in PAGES else m[0], new, flags=re.M)
    if new != text:
        put(Path(f), new)

# Programs get names that say what they do, as on the old desktop.
APPS = {
    'org.kde.dolphin': 'فایل‌ها', 'org.kde.konsole': 'ترمینال', 'org.kde.kate': 'یادداشت', 'org.kde.gwenview': 'عکس‌ها', 'org.kde.okular': 'خواندن PDF', 'org.kde.ark': 'فایل فشرده', 'org.kde.kcalc': 'ماشین‌حساب',
    'org.kde.spectacle': 'عکس و فیلم از صفحه', 'org.kde.haruna': 'پخش ویدئو', 'org.kde.elisa': 'موسیقی', 'org.kde.kamoso': 'دوربین', 'org.kde.skanpage': 'اسکن سند', 'org.kde.filelight': 'فضای دیسک', 'org.kde.partitionmanager': 'مدیریت پارتیشن',
    'org.kde.discover': 'نصب برنامه', 'systemsettings': 'تنظیمات', 'kdesystemsettings': 'تنظیمات', 'org.kde.kinfocenter': 'درباره‌ی سیستم', 'org.kde.plasma-systemmonitor': 'مدیر برنامه‌ها', 'org.kde.kdeconnect.app': 'اتصال به گوشی', 'org.kde.kclock': 'ساعت و زنگ',
    'org.kde.kolourpaint': 'نقاشی', 'org.kde.krdc': 'اتصال به کامپیوتر دیگر', 'org.kde.krfb': 'اشتراک صفحه', 'org.kde.isoimagewriter': 'ساخت فلش نصب', 'org.kde.kwalletmanager': 'کیف رمزها', 'org.kde.kmenuedit': 'ویرایش منو', 'firefox-esr': 'فایرفاکس',
    'libreoffice-writer': 'نوشتن (Writer)', 'libreoffice-calc': 'جدول (Calc)', 'libreoffice-impress': 'ارائه (Impress)', 'libreoffice-draw': 'رسم (Draw)', 'libreoffice-math': 'فرمول (Math)', 'timeshift-gtk': 'نقطه‌ی بازگشت', 'gdebi': 'نصب فایل deb', 'calamares-install-debian': 'نصب کوچ',
}
# What the program is, not what it is called inside KDE.
ENGLISH = {
    'org.kde.dolphin': 'Files', 'org.kde.konsole': 'Terminal', 'org.kde.kate': 'Notes', 'org.kde.gwenview': 'Photos', 'org.kde.okular': 'PDF Reader', 'org.kde.ark': 'Archives', 'org.kde.kcalc': 'Calculator',
    'org.kde.spectacle': 'Screenshot', 'org.kde.haruna': 'Video Player', 'org.kde.elisa': 'Music', 'org.kde.kamoso': 'Camera', 'org.kde.skanpage': 'Scanner', 'org.kde.filelight': 'Disk Usage', 'org.kde.partitionmanager': 'Partitions',
    'systemsettings': 'Settings', 'org.kde.kinfocenter': 'About This System', 'org.kde.plasma-systemmonitor': 'Task Manager', 'org.kde.kdeconnect.app': 'Phone', 'org.kde.kclock': 'Clock', 'org.kde.kolourpaint': 'Paint',
    'org.kde.krdc': 'Remote Desktop', 'org.kde.krfb': 'Share Screen', 'firefox-esr': 'Firefox',
}
missing = [a for a, fa in APPS.items() if not (ROOT / f'usr/share/applications/{a}.desktop').exists() or desktop_name(ROOT / f'usr/share/applications/{a}.desktop', fa, ENGLISH.get(a))]
# The Kooch store takes the place of Discover; Discover still works when something calls it.
# The other two are parts of KDE Connect and of the colour settings; on their own they only confuse.
for name in ('org.kde.discover', 'org.kde.kdeconnect.sms', 'org.gnome.ColorProfileViewer'):
    d = ROOT / f'usr/share/applications/{name}.desktop'
    if d.exists():
        text = re.sub(r'^NoDisplay=.*\n', '', d.read_text(encoding='utf-8'), flags=re.M)
        put(d, text.replace('[Desktop Entry]\n', '[Desktop Entry]\nNoDisplay=true\n', 1))

# Kooch's own lock screen (Dawn style, sharp wallpaper, no blue). It keeps Plasma's unlocking logic, so it is put
# in place only over the Plasma lock screen it was made from; a newer Plasma keeps its own until Kooch catches up.
lock = ROOT / 'usr/share/plasma/shells/org.kde.plasma.desktop/contents/lockscreen'
ours = ROOT / 'usr/share/kooch/lockscreen'
KNOWN_LOCK = {'7154011ec3f7bd6985577293f0bb8de7da27e259de05917b3074cf39221a6d17'}  # Plasma 6.3 LockScreenUi.qml
kooch_lock = False
if lock.is_dir() and ours.is_dir():
    ui = (lock / 'LockScreenUi.qml').read_bytes()
    if hashlib.sha256(ui).hexdigest() in KNOWN_LOCK or ui == (ours / 'LockScreenUi.qml').read_bytes():
        for f in ('LockScreenUi.qml', 'MainBlock.qml', 'NoPasswordUnlock.qml'):
            put(lock / f, (ours / f).read_bytes())
        put(lock / 'jalali.js', (ROOT / 'usr/share/plasma/plasmoids/org.kooch.clock/contents/code/jalali.js').read_bytes())
        kooch_lock = True
    else:
        print('lock screen: Plasma has a newer one; it stays as it is')

# The lock screen speaks of a fingerprint and a smart card on every computer, with or without a reader. Both still work.
m = ROOT / 'usr/share/plasma/shells/org.kde.plasma.desktop/contents/lockscreen/MainBlock.qml'
if m.exists() and not kooch_lock:
    text = m.read_text(encoding='utf-8')
    new = re.sub(r'\n    FailableLabel \{\n        kind: ScreenLocker\.Authenticator\.(Fingerprint|Smartcard)\n[^}]*\}', '', text)
    must(AGAIN or new != text, 'the lock screen has changed')
    put(m, new)

# The lock screen shows the date of the desktop calendar.
c = ROOT / 'usr/lib/x86_64-linux-gnu/qt6/qml/org/kde/breeze/components'
if c.is_dir():
    text = (c / 'Clock.qml').read_text(encoding='utf-8')
    old = 'Qt.formatDate(timeSource.data["Local"]["DateTime"], Qt.locale(), Locale.LongFormat)'
    if 'root.day(' not in text and must(old in text, 'the lock screen clock has changed'):
        text = text.replace(old, 'root.day(timeSource.data["Local"]["DateTime"])')
        text = text.replace('    id: root\n', '    id: root\n    function day(d) { if (Qt.locale().name.indexOf("fa") !== 0) return Qt.formatDate(d, Qt.locale(), Locale.LongFormat); const j = J.fromDate(d); '
                            'return J.week[J.weekday(d)] + " " + J.fa(j.d) + " " + J.months[j.m - 1] + " " + J.fa(j.y) }\n', 1)
        text = text.replace('import QtQuick 2.15\n', 'import QtQuick 2.15\nimport "jalali.js" as J\n', 1)
        put(c / 'Clock.qml', text)
    put(c / 'jalali.js', (ROOT / 'usr/share/plasma/plasmoids/org.kooch.clock/contents/code/jalali.js').read_bytes())
    # A copy of the old file is built into the library; without this line the one on the disk is used.
    m = c / 'qmldir'
    put(m, re.sub(r'^prefer .*\n', '', m.read_text(), flags=re.M))
# Catalogues of Qt itself that come ready-made.
for f in (HERE / 'qm').glob('*.qm'):
    put(LOCALE / 'fa/LC_MESSAGES' / f.name, f.read_bytes())
print('programs not installed:', ', '.join(missing) or 'none')
