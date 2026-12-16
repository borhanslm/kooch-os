"""What can be installed: one list from Debian and Flathub, searchable in Persian and English. No network here."""
import json
import os
import re
import subprocess
from pathlib import Path

import gi

gi.require_version('AppStream', '1.0')
from gi.repository import AppStream  # noqa: E402

HERE = Path(__file__).resolve().parent
FOLD = str.maketrans({'ي': 'ی', 'ك': 'ک', 'آ': 'ا', 'أ': 'ا', 'إ': 'ا', 'ة': 'ه', 'ۀ': 'ه', '‌': '', ' ': '', '-': '', '_': '', '.': ''})

# id, Persian, English, freedesktop categories, icon
GROUPS = [
    ('internet', 'اینترنت و پیام‌رسان', 'Internet and chat', {'Network', 'WebBrowser', 'Email', 'InstantMessaging', 'Chat'}, 'applications-internet'),
    ('media', 'فیلم و موسیقی', 'Video and music', {'AudioVideo', 'Audio', 'Video', 'Player', 'Recorder'}, 'applications-multimedia'),
    ('graphics', 'عکس و طراحی', 'Photos and design', {'Graphics', 'Photography', '2DGraphics', '3DGraphics'}, 'applications-graphics'),
    ('office', 'کار و سند', 'Work and documents', {'Office', 'WordProcessor', 'Spreadsheet', 'Finance', 'Calendar'}, 'applications-office'),
    ('games', 'بازی', 'Games', {'Game'}, 'applications-games'),
    ('education', 'آموزش و علم', 'Education and science', {'Education', 'Science', 'Math'}, 'applications-education'),
    ('develop', 'برنامه‌نویسی', 'Programming', {'Development', 'IDE'}, 'applications-development'),
    ('tools', 'ابزارها', 'Tools', {'Utility', 'System', 'Settings', 'Security', 'FileTools'}, 'applications-utilities'),
]
FRONT = ['org.telegram.desktop', 'org.videolan.VLC', 'org.gimp.GIMP', 'org.onlyoffice.desktopeditors', 'com.google.Chrome', 'com.valvesoftware.Steam',
         'com.obsproject.Studio', 'com.spotify.Client', 'org.localsend.localsend_app', 'com.visualstudio.code', 'org.kde.kdenlive', 'org.keepassxc.KeePassXC']

# Part of KoochOS under another name: the store must not offer it a second time.
BUILT_IN = {'org.libreoffice.libreoffice': 'libreoffice-writer', 'org.mozilla.firefox': 'firefox-esr'}


def fold(s):
    return (s or '').casefold().translate(FOLD)


def base(cid):
    return re.sub(r'\.desktop$', '', cid or '')


def load_json(name):
    return json.loads((HERE / name).read_text(encoding='utf-8'))


class Catalog:
    def __init__(self, fa):
        self.fa = fa
        self.words = load_json('persian.json')
        self.swaps = load_json('replace.json')
        self.apps = {}

    def load(self):
        pool = AppStream.Pool()
        pool.set_flags(AppStream.PoolFlags.LOAD_OS_CATALOG | AppStream.PoolFlags.LOAD_FLATPAK)
        pool.load(None)
        apps = {}
        box = pool.get_components()
        for c in (box.as_array() if hasattr(box, 'as_array') else box):
            if c.get_kind() not in (AppStream.ComponentKind.DESKTOP_APP, AppStream.ComponentKind.CONSOLE_APP):
                continue
            cid, bundle, pkg = base(c.get_id()), c.get_bundle(AppStream.BundleKind.FLATPAK), c.get_pkgname()
            if not bundle and not pkg:
                continue
            app = apps.get(cid.casefold())
            if app is None:
                app = apps[cid.casefold()] = {'id': cid, 'name': '', 'summary': '', 'icon': '', 'groups': [], 'sources': {}, 'verified': False, 'component': None}
            source = 'flathub' if bundle else 'debian'
            app['sources'][source] = bundle.get_id() if bundle else pkg
            # Flathub's description is the newer one, so it wins when both have the program.
            if source == 'flathub' or not app['name']:
                app['name'] = c.get_name() or cid
                app['summary'] = c.get_summary() or ''
                cats = set(c.get_categories() or [])
                app['groups'] = [g[0] for g in GROUPS if cats & g[3]] or ['tools']
                app['component'] = c
                app['icon'] = self.icon(c) or app['icon']
                if source == 'flathub':
                    app['verified'] = c.get_custom_value('flathub::verification::verified') == 'true'
            elif not app['icon']:
                app['icon'] = self.icon(c)
        for cid, (name, summary, alias) in self.words.items():
            app = apps.get(base(cid).casefold())
            if app:
                app['fa'], app['fa_summary'], app['alias'] = name, summary, alias
        for cid, pkg in BUILT_IN.items():
            if cid in apps:
                apps[cid]['sources']['debian'] = pkg
        for app in apps.values():
            # Verified on Flathub, then Debian's own package, then a Flathub package made by somebody else.
            app['source'] = 'flathub' if 'flathub' in app['sources'] and (app['verified'] or 'debian' not in app['sources']) else 'debian'
            app['key'] = [fold(app['name']), fold(app.get('fa')), [fold(w) for w in app.get('alias', '').split()],
                          fold(app['summary'] + app.get('fa_summary', '')), fold(app['id'])]
        self.apps = apps
        return len(apps)

    @staticmethod
    def icon(c):
        best = ''
        for i in c.get_icons() or []:
            kind = i.get_kind()
            if kind in (AppStream.IconKind.CACHED, AppStream.IconKind.LOCAL) and i.get_filename() and os.path.exists(i.get_filename()):
                if i.get_width() >= 64:
                    return 'file://' + i.get_filename()
                best = best or 'file://' + i.get_filename()
            elif kind == AppStream.IconKind.STOCK and not best:
                best = i.get_name() or ''
        return best

    def row(self, app, installed=()):
        return {'id': app['id'], 'name': (self.fa and app.get('fa')) or app['name'], 'real': app['name'],
                'summary': (self.fa and app.get('fa_summary')) or app['summary'], 'icon': app['icon'] or 'application-x-executable',
                'source': app['source'], 'verified': app['verified'], 'installed': any((s, r) in installed for s, r in app['sources'].items())}

    def get(self, cid):
        return self.apps.get(base(cid).casefold())

    def front(self):
        return [a for a in map(self.get, FRONT) if a]

    def group(self, gid):
        # Known names first, then programs whose maker is confirmed, then the alphabet.
        return sorted((a for a in self.apps.values() if gid in a['groups']), key=lambda a: ('fa' not in a, not a['verified'], a['name'].casefold()))

    def search(self, text, limit=60):
        q = fold(text)
        if not q:
            return []
        found = []
        for a in self.apps.values():
            name, fa, alias, summary, cid = a['key']
            if q in (name, fa):
                score = 0
            elif name.startswith(q) or (fa and fa.startswith(q)):
                score = 1
            elif any(w == q for w in alias):
                score = 2
            elif q in name or (fa and q in fa):
                score = 3
            elif len(q) > 2 and any(w.startswith(q) for w in alias):
                score = 4
            elif len(q) > 2 and (q in cid or q in summary):
                score = 5
            else:
                continue
            found.append((score, 'fa' not in a, not a['verified'], len(a['name']), a))
        found.sort(key=lambda x: x[:4])
        return [x[4] for x in found[:limit]]

    def swap(self, text):
        q = fold(text)

        def hit(s):
            words = [fold(w) for w in s['keys'].split()]
            return not q or q in fold(s['win']) or q in fold(s['keys']) or (len(q) > 3 and any(len(w) > 2 and w in q for w in words))
        return [{'win': s['win'], 'fit': s['fit'], 'text': s['fa'] if self.fa else s['en'], 'apps': [a for a in s['apps'] if self.get(a)]}
                for s in self.swaps if hit(s)]

    def details(self, app):
        c = app['component']
        shots = []
        for s in (c.get_screenshots_all() or [])[:5]:
            img = s.get_image(1100, 620, 1)
            if img and img.get_url():
                shots.append(img.get_url())
        dev = c.get_developer()
        return {'description': c.get_description() or '', 'license': c.get_project_license() or '', 'developer': (dev.get_name() if dev else '') or '', 'shots': shots}


def packages(text, limit=80):
    """Plain Debian packages, for people who look for tools such as nginx or git."""
    words = re.findall(r'[\w.+-]+', text)[:4]
    if not words or len(words[0]) < 2:
        return []
    out = subprocess.run(['apt-cache', 'search', '--', *words], capture_output=True, text=True, env={**os.environ, 'LC_ALL': 'C.UTF-8'}).stdout.splitlines()
    rows = [line.split(' - ', 1) for line in out if ' - ' in line]
    q = words[0].lower()
    rows.sort(key=lambda r: (r[0] != q, not r[0].startswith(q), q not in r[0], len(r[0])))
    return [{'id': n, 'summary': s} for n, s in rows[:limit]]
