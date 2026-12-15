# Generates three bilingual look-and-feel proposals (Persian RTL and English LTR) as canvas artboards.
# python make.py [assets.json]   assets.json maps hills/silk/dawn to uploaded urls; default = local files
import json, sys
from pathlib import Path
HERE = Path(__file__).parent
R = HERE / 'project'
R.mkdir(exist_ok=True)
WALL = json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else {k: f'../wall/{k}.jpg' for k in ('hills', 'silk', 'dawn')}
W, H = 1440, 900

T = dict(
    fa=dict(dir='rtl', search='جست‌وجوی برنامه‌ها و فایل‌ها', most='پرکاربردها', places='جاها', home='خانه', docs='سندها', down='دانلودها', pics='عکس‌ها', music='موسیقی', video='ویدئوها', settings='تنظیمات', help='راهنما', all='همه‌ی برنامه‌ها', user='سارا احمدی', initial='س', web='اینترنت', files='فایل‌ها', learn='آموزشگاه', note='یادداشت', photos='عکس‌ها', term='ترمینال', store='نرم‌افزارها', cal='تقویم', calc='ماشین‌حساب', sheet='جدول', play='ویدئو', power='خاموش کردن', time='۱۰:۲۴', date='سه‌شنبه ۲۴ آذر', lang='فا', other='EN', pinned='سنجاق‌شده', recent='اخیر', r1='برنامه‌ی هفتگی', r2='عکس‌های سفر یزد', r1s='امروز، ۹:۴۰', r2s='دیروز', menu='شروع', desk='میزکار', trash='زباله‌دان', back='عقب', fwd='جلو', find='جست‌وجو', close='بستن', mx='بزرگ کردن', mn='کوچک کردن', items='۸ مورد', free='۴۲ گیگابایت خالی', cont='ادامه‌ی یادگیری', lesson='کار با فایل‌ها و پوشه‌ها', prog='درس ۴ از ۱۰', go='ادامه', query='آموزش', best='بهترین نتیجه', app='برنامه', ff='پوشه‌ها و فایل‌ها', f1='آموزش لینوکس', f1s='خانه / سندها', f2='یادداشت‌های آموزشی', f2s='خانه / سندها / تمرین‌ها', sel='انتخاب', open='باز کردن', pw='رمز عبور', login='ورود', hello='خوش آمدی', budget='هزینه‌های آذر', letter='نامه‌ی اداره', projects='پروژه‌ها', share='اشتراک', name='نام'),
    en=dict(dir='ltr', search='Search apps and files', most='Most used', places='Places', home='Home', docs='Documents', down='Downloads', pics='Pictures', music='Music', video='Videos', settings='Settings', help='Help', all='All apps', user='Sara Ahmadi', initial='S', web='Browser', files='Files', learn='Academy', note='Notes', photos='Photos', term='Terminal', store='Software', cal='Calendar', calc='Calculator', sheet='Sheets', play='Videos', power='Shut down', time='10:24', date='Tuesday, 15 December', lang='EN', other='فا', pinned='Pinned', recent='Recent', r1='Weekly plan', r2='Yazd trip photos', r1s='Today, 9:40', r2s='Yesterday', menu='Start', desk='Desktop', trash='Trash', back='Back', fwd='Forward', find='Search', close='Close', mx='Maximize', mn='Minimize', items='8 items', free='42 GB free', cont='Keep learning', lesson='Working with files and folders', prog='Lesson 4 of 10', go='Continue', query='learn', best='Best match', app='App', ff='Folders and files', f1='Learn Linux', f1s='Home / Documents', f2='Learning notes', f2s='Home / Documents / Exercises', sel='Select', open='Open', pw='Password', login='Log in', hello='Welcome back', budget='December budget', letter='Office letter', projects='Projects', share='Share', name='Name'))

G = {  # 24px line glyphs, one weight
    'folder': 'M3 7a2 2 0 012-2h4l2 3h8a2 2 0 012 2v7a2 2 0 01-2 2H5a2 2 0 01-2-2z', 'globe': 'M12 3a9 9 0 100 18 9 9 0 000-18zM3 12h18M12 3c3 3 3.500 6 3.500 9S15 18 12 21c-3-3-3.500-6-3.500-9S9 6 12 3z',
    'cap': 'M12 5L2 10l10 5 10-5zM6 12.500V17c3 2.500 9 2.500 12 0v-4.500M22 10v5', 'term': 'M5 8l4 4-4 4M12 17h7', 'note': 'M6 3h12v18H6zM9.500 8h5M9.500 12h5M9.500 16h3',
    'image': 'M4 4h16v16H4zM4 16l5-5 4 4 3-3 4 4M15.500 8.500h.01', 'bag': 'M5 8h14l1 12H4zM8.500 8V7a3.500 3.500 0 017 0v1', 'music': 'M9 18V5l11-2v13M9 18a2.500 2.500 0 11-5 0 2.500 2.500 0 015 0zM20 16a2.500 2.500 0 11-5 0 2.500 2.500 0 015 0z',
    'cal': 'M4 6h16v14H4zM4 11h16M8 3v5M16 3v5', 'calc': 'M6 3h12v18H6zM9 7h6M9.500 12h.01M14.500 12h.01M9.500 16.500h.01M14.500 16.500h.01', 'sheet': 'M4 4h16v16H4zM4 10h16M4 15h16M10 4v16', 'play': 'M8 5l11 7-11 7z',
    'gear': 'M4 7h9M17 7h3M4 17h3M11 17h9M15 4.500v5M9 14.500v5', 'search': 'M11 4a7 7 0 100 14 7 7 0 000-14zM16 16l4.500 4.500', 'power': 'M12 3v9M7 6.500a7.500 7.500 0 1010 0', 'wifi': 'M2.500 9.500c5.500-5 13.500-5 19 0M6 13.500c3.500-3 8.500-3 12 0M9.500 17c1.500-1 3.500-1 5 0',
    'vol': 'M4 9.500h3.500L12 6v12l-4.500-3.500H4zM15.500 9.500c1.300 1.500 1.300 3.500 0 5M18.500 7c2.600 3 2.600 7 0 10', 'bat': 'M3 8h15v8H3zM21 11v2M6 11v2M9 11v2M12 11v2', 'film': 'M4 5h16v14H4zM10.500 9.500l4 2.500-4 2.500z', 'home': 'M4 11l8-7 8 7v9H4zM10 20v-6h4v6', 'down': 'M12 4v11M7 11l5 5 5-5M5 20h14', 'x': 'M6 6l12 12M18 6L6 18', 'min': 'M6 12h12', 'max': 'M6.500 6.500h11v11h-11z',
    'fwd': 'M9 5l7 7-7 7', 'trash': 'M4 7h16M9 7V4h6v3M6 7l1 14h10l1-14', 'arrow': 'M4 12h16M14 6l6 6-6 6', 'enter': 'M19 6v7H6M10 9l-4 4 4 4', 'help': 'M12 3a9 9 0 100 18 9 9 0 000-18zM9.500 9.500a2.500 2.500 0 113.500 2.300c-.7.400-1 .8-1 1.700M12 17h.01'}
def glyph(n, s=20, c='currentColor', w=1.8, flip=False):
    fill = c if n == 'play' else 'none'
    return f'<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" style="flex:none;display:block{";transform:scaleX(-1)" if flip else ""}"><path d="{G[n]}"/></svg>'
APP = {'web': ('globe', '#4b93f7', '#2463d9'), 'files': ('folder', '#f6b64a', '#de8a1b'), 'learn': ('cap', '#1fb795', '#0a8570'), 'note': ('note', '#f08a5d', '#d55a34'), 'photos': ('image', '#a985ea', '#7a54c9'), 'term': ('term', '#4a5878', '#252f49'), 'store': ('bag', '#37b3d0', '#157d9f'), 'music': ('music', '#ee6f93', '#cb3f6b'), 'cal': ('cal', '#ee6a62', '#c93a3c'), 'calc': ('calc', '#7390bd', '#47638f'), 'sheet': ('sheet', '#58b86c', '#2c8646'), 'play': ('play', '#8f6bea', '#6340c4'), 'settings': ('gear', '#93a0b5', '#647089')}
def app(n, s, radius=.26):
    g, a, b = APP[n]
    return box(f'width:{s}px;height:{s}px;flex:none;border-radius:{round(s * radius)}px;background:linear-gradient(160deg,{a},{b});display:flex;align-items:center;justify-content:center', glyph(g, round(s * .58), '#ffffff', 1.9))
_n = 0
def folder(s, a, b):
    global _n; _n += 1
    return f'<svg aria-hidden="true" width="{s}" height="{round(s * .8)}" viewBox="0 0 60 48" style="display:block"><defs><linearGradient id="f{_n}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs><path d="M4 8a5 5 0 015-5h12c2 0 3 .6 4.200 2L28 8h23a5 5 0 015 5v26H4z" fill="{b}"/><path d="M4 16a4 4 0 014-4h44a4 4 0 014 4v24a5 5 0 01-5 5H9a5 5 0 01-5-5z" fill="url(#f{_n})"/></svg>'
def logo(s, c): return f'<svg aria-hidden="true" width="{s}" height="{round(s * .68)}" viewBox="0 0 50 34" fill="none" stroke="{c}" stroke-width="7" stroke-linejoin="miter" style="display:block;flex:none"><path d="M3 28L19 9L26 17"/><path d="M19 29L35 10L47 24"/></svg>'

def box(style, inner='', tag='div', **a):
    return f'<{tag} style="{style}"' + ''.join(f' {k.replace("_", "-")}="{v}"' for k, v in a.items()) + f'>{inner}</{tag}>'
def btn(style, inner, label=None):
    return box('border:0;background:none;padding:0;font:inherit;color:inherit;cursor:pointer;text-align:start;' + style, inner, 'button', type='button', **({'aria_label': label} if label else {}))
def txt(s, style=''): return box(style, s, 'span')
def row(gap, inner, st=''): return box(f'display:flex;align-items:center;gap:{gap}px;{st}', inner)
def lang_link(t, href, st): return f'<a href="{href}" aria-label="{"English" if t["other"] == "EN" else "فارسی"}" style="text-decoration:none;display:flex;align-items:center;justify-content:center;min-width:44px;height:32px;border-radius:8px;font-weight:600;font-size:14px;{st}">{t["lang"]}</a>'
def tray(t, href, c, st=''):
    return row(14, lang_link(t, href, f'color:{c}') + glyph('wifi', 19, c) + glyph('vol', 19, c) + glyph('bat', 21, c) + txt(t['time'], 'font-weight:600;font-size:15px;white-space:nowrap'), f'color:{c};{st}')
def page(name, title, lang, wall, inner):
    t = T[lang]
    (R / name).write_text(f'''<!doctype html>
<html lang="{lang}" dir="{t['dir']}">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;family=Vazirmatn:wght@300;400;500;600;700;800&amp;display=swap">
<style>
body{{margin:0}}
</style>
</helmet>
<div dir="{t['dir']}" style="position:relative;width:{W}px;height:{H}px;overflow:hidden;box-sizing:border-box;font-family:{'Vazirmatn' if lang == 'fa' else 'Inter,Vazirmatn'},sans-serif;font-size:15px;line-height:1.6">
<img src="{WALL[wall]}" alt="" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block">
{inner}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":{H}}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
''', encoding='utf-8', newline='')

def files(t, s, pos, w=820, h=520):
    side = [('home', 'home'), ('image', 'desk'), ('note', 'docs'), ('down', 'down'), ('music', 'music'), ('film', 'video'), ('trash', 'trash')]
    nav = ''.join(btn(f'display:flex;align-items:center;gap:12px;width:100%;box-sizing:border-box;height:40px;padding:0 12px;border-radius:{s["r2"]}px;{f"background:{s["accbg"]};color:{s["acc"]};font-weight:600" if i == 0 else f"color:{s["ink"]}"}', glyph(g, 18, s['acc'] if i == 0 else s['mut']) + t[k]) for i, (g, k) in enumerate(side))
    f = s['fold']
    cells = [(folder(72, *f), 'desk'), (folder(72, *f), 'docs'), (folder(72, *f), 'down'), (folder(72, *f), 'music'), (folder(72, *f), 'projects'), (app('photos', 56), 'r2'), (app('sheet', 56), 'budget'), (app('note', 56), 'letter')]
    grid = ''.join(btn(f'display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:10px;height:124px;padding:0 4px 12px;box-sizing:border-box;border-radius:{s["r2"]}px;{f"background:{s["accbg"]}" if i == 1 else ""}', ic + txt(t[k], 'font-size:14px;line-height:1.5;white-space:nowrap')) for i, (ic, k) in enumerate(cells))
    rtl = t['dir'] == 'rtl'
    ctl = ''.join(btn('width:40px;height:40px;display:flex;align-items:center;justify-content:center', glyph(g, 16, s['mut'], 1.8), t[l]) for g, l in (('min', 'mn'), ('max', 'mx'), ('x', 'close')))
    return box(f'position:absolute;{pos};width:{w}px;height:{h}px;box-sizing:border-box;background:{s["card"]};color:{s["ink"]};border:1px solid {s["line"]};border-radius:{s["r"]}px;overflow:hidden;display:flex;box-shadow:{s["sh"]}',
        box(f'width:204px;box-sizing:border-box;padding:16px 12px;background:{s["soft"]};display:flex;flex-direction:column;gap:2px', row(10, app('files', 26) + txt(t['files'], 'font-weight:700;font-size:16px'), 'padding:2px 10px 14px') + nav + box(f'margin-top:auto;padding:0 12px;font-size:13px;color:{s["mut"]}', t['free']))
        + box('flex:1;min-width:0;display:flex;flex-direction:column',
              box('display:flex;align-items:center;gap:6px;padding:10px 12px', btn('width:36px;height:40px;display:flex;align-items:center;justify-content:center', glyph('fwd', 18, s['ink'], flip=not rtl), t['back']) + btn('width:36px;height:40px;display:flex;align-items:center;justify-content:center', glyph('fwd', 18, s['mut'], flip=rtl), t['fwd'])
                  + txt(t['home'], 'font-weight:600;font-size:16px;margin-inline-start:6px;flex:1') + row(10, glyph('search', 17, s['mut']) + txt(t['find'], f'color:{s["mut"]};font-size:14px'), f'width:170px;height:38px;box-sizing:border-box;padding:0 12px;background:{s["soft"]};border-radius:{s["r2"]}px') + box('display:flex;margin-inline-start:6px', ctl))
              + box('flex:1;padding:6px 20px;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));align-content:start;gap:14px', grid) + box(f'padding:10px 24px;font-size:13px;color:{s["mut"]}', t['items'])))
def power(t, c, st=''): return btn('width:44px;height:44px;display:flex;align-items:center;justify-content:center;' + st, glyph('power', 21, c), t['power'])
def avatar(t, s, bg, c): return box(f'width:{s}px;height:{s}px;flex:none;border-radius:50%;background:{bg};color:{c};display:flex;align-items:center;justify-content:center;font-weight:700;font-size:{round(s * .42)}px;line-height:1', t['initial'])
def running(n, t, s, on, c): return btn('position:relative;width:52px;height:52px;display:flex;align-items:center;justify-content:center', app(n, s) + (box(f'position:absolute;bottom:0;left:18px;width:16px;height:3px;border-radius:2px;background:{c}') if on else ''), t[n])

# ---- 1. Meadow: classic two-column menu, full-width bar ----
M = dict(card='#ffffff', ink='#17301f', mut='#55705e', soft='#f0f6ee', line='#d2e0d0', acc='#1d6b3a', accbg='#ddeedd', r=14, r2=9, fold=('#7cc7f2', '#3f93d6'), sh='0 18px 44px rgba(16,48,28,.24)')
def bar1(t, href, start=False):
    return box('position:absolute;left:0;right:0;bottom:0;height:60px;background:#ffffff;color:#17301f;display:flex;align-items:center;padding:0 10px;box-sizing:border-box',
        btn(f'height:44px;padding:0 16px;border-radius:10px;display:flex;align-items:center;gap:10px;font-weight:700;font-size:16px;background:{"#1d6b3a" if start else "#e5f1e4"};color:{"#ffffff" if start else "#1d6b3a"}', logo(28, '#ffffff' if start else '#1d6b3a') + t['menu'])
        + box('display:flex;gap:2px;margin-inline-start:12px;flex:1', ''.join(running(n, t, 34, n == 'files' and not start, '#1d6b3a') for n in ('files', 'web', 'learn', 'note', 'term'))) + tray(t, href, '#17301f', 'margin-inline-end:12px') + txt(t['date'], 'font-size:14px;color:#55705e;margin-inline-end:8px'))
def menu1(t):
    apps = ''.join(btn('display:flex;align-items:center;gap:14px;height:48px;padding:0 10px;border-radius:9px;width:100%;box-sizing:border-box;' + ('background:#ddeedd' if i == 0 else ''), app(n, 34) + txt(t[n], 'font-size:16px')) for i, n in enumerate(['web', 'files', 'learn', 'note', 'photos', 'store', 'term']))
    pl = ''.join(btn('display:flex;align-items:center;gap:12px;height:42px;padding:0 10px;width:100%;box-sizing:border-box', glyph(g, 19, '#1d6b3a') + t[k]) for g, k in [('home', 'home'), ('note', 'docs'), ('down', 'down'), ('image', 'pics'), ('music', 'music')])
    pl2 = ''.join(btn('display:flex;align-items:center;gap:12px;height:42px;padding:0 10px;width:100%;box-sizing:border-box', glyph(g, 19, '#1d6b3a') + t[k]) for g, k in [('gear', 'settings'), ('help', 'help')])
    return box(f'position:absolute;inset-inline-start:10px;bottom:70px;width:540px;box-sizing:border-box;padding:18px;background:#ffffff;color:#17301f;border-radius:16px;border:1px solid #d2e0d0;box-shadow:{M["sh"]}',
        row(12, glyph('search', 20, '#55705e') + txt(t['search'], 'color:#55705e'), 'height:48px;padding:0 16px;background:#f0f6ee;border-radius:10px')
        + box('display:flex;gap:18px;margin-top:16px', box('flex:1', txt(t['most'], 'display:block;font-weight:700;color:#1d6b3a;padding:0 10px 6px') + apps) + box('width:204px;box-sizing:border-box;padding:12px 8px;background:#f0f6ee;border-radius:12px', txt(t['places'], 'display:block;font-weight:700;color:#1d6b3a;padding:0 10px 6px') + pl + box('height:1px;background:#d2e0d0;margin:8px 10px') + pl2))
        + box('display:flex;align-items:center;gap:12px;margin-top:14px;padding:12px 4px 0 4px;border-top:1px solid #d2e0d0', avatar(t, 38, '#1d6b3a', '#ffffff') + txt(t['user'], 'font-weight:600;flex:1') + power(t, '#17301f')))
def login1(t, href):
    return box('position:absolute;left:0;right:0;top:92px;text-align:center;color:#0f2c44', box('font-size:104px;font-weight:700;line-height:1.1', t['time']) + box('font-size:22px;font-weight:500', t['date'])) \
        + box(f'position:absolute;left:530px;top:420px;width:380px;box-sizing:border-box;padding:28px;background:#ffffff;color:#17301f;border-radius:18px;box-shadow:{M["sh"]};display:flex;flex-direction:column;gap:16px',
            row(16, avatar(t, 60, '#1d6b3a', '#ffffff') + box('', box('font-size:20px;font-weight:700;line-height:1.5', t['user']) + box('color:#55705e', t['hello'])))
            + f'<label for="p1" style="font-weight:600;margin-bottom:-8px">{t["pw"]}</label><input id="p1" type="password" value="12345678" style="height:48px;box-sizing:border-box;padding:0 14px;border:1.5px solid #7f9d86;border-radius:10px;font:inherit;background:#fff;color:#17301f">' + btn('height:48px;background:#1d6b3a;color:#ffffff;border-radius:10px;font-weight:700;text-align:center', t['login'])) \
        + box('position:absolute;inset-inline-end:24px;bottom:22px;background:#ffffff;border-radius:12px;display:flex;align-items:center;padding:2px 8px', lang_link(t, href, 'color:#17301f') + power(t, '#17301f'))

# ---- 2. Silk: centred menu, floating bar ----
K = dict(card='#ffffff', ink='#1b2340', mut='#59648a', soft='#f3f5fd', line='#dbe1f5', acc='#3552d4', accbg='#e4e9fd', r=20, r2=12, fold=('#8fa9ff', '#4c6bea'), sh='0 24px 60px rgba(44,62,150,.24)')
def bar2(t, href, start=False):
    sh = 'box-shadow:0 10px 30px rgba(44,62,150,.18)'
    return box(f'position:absolute;bottom:16px;left:50%;transform:translateX(-50%);height:68px;padding:0 10px;box-sizing:border-box;background:#ffffff;border-radius:22px;display:flex;align-items:center;gap:4px;{sh}',
        btn(f'width:52px;height:52px;border-radius:15px;background:{"#3552d4" if start else "#e4e9fd"};display:flex;align-items:center;justify-content:center;margin-inline-end:6px', logo(30, '#ffffff' if start else '#3552d4'), t['menu']) + ''.join(running(n, t, 42, n == 'files' and not start, '#3552d4') for n in ('files', 'web', 'learn', 'photos', 'note', 'music', 'settings'))) \
        + box(f'position:absolute;bottom:16px;inset-inline-end:20px;height:68px;padding:0 18px 0 18px;background:#ffffff;border-radius:22px;display:flex;align-items:center;{sh}', tray(t, href, '#1b2340'))
def menu2(t):
    pins = ''.join(btn('display:flex;flex-direction:column;align-items:center;gap:9px;padding:12px 2px 8px;border-radius:14px;font-size:14px;' + ('background:#f3f5fd' if i == 2 else ''), app(n, 54) + txt(t[n], 'white-space:nowrap')) for i, n in enumerate(['web', 'files', 'learn', 'photos', 'note', 'music', 'sheet', 'cal', 'store', 'settings']))
    rec = ''.join(btn('display:flex;align-items:center;gap:14px;padding:10px;border-radius:14px;background:#f3f5fd', app(n, 40) + box('line-height:1.5', box('font-weight:600', t[a]) + box('font-size:13px;color:#59648a', t[b]))) for n, a, b in [('note', 'r1', 'r1s'), ('photos', 'r2', 'r2s')])
    return box(f'position:absolute;left:50%;transform:translateX(-50%);bottom:100px;width:640px;box-sizing:border-box;padding:26px 28px 16px;background:#ffffff;color:#1b2340;border-radius:26px;box-shadow:{K["sh"]}',
        row(12, glyph('search', 21, '#59648a') + txt(t['search'], 'color:#59648a;font-size:16px'), 'height:54px;padding:0 20px;background:#f3f5fd;border-radius:16px')
        + box('display:flex;justify-content:space-between;align-items:center;margin:20px 4px 8px', txt(t['pinned'], 'font-weight:700;font-size:16px') + btn('color:#3552d4;font-weight:600;height:32px', t['all'])) + box('display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px', pins)
        + txt(t['recent'], 'display:block;font-weight:700;font-size:16px;margin:16px 4px 10px') + box('display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px', rec)
        + box('display:flex;align-items:center;gap:12px;margin-top:18px', avatar(t, 38, '#e4e9fd', '#3552d4') + txt(t['user'], 'font-weight:600;flex:1') + power(t, '#1b2340')))
def login2(t, href):
    return box('position:absolute;left:0;right:0;top:150px;display:flex;flex-direction:column;align-items:center;color:#1b2340',
        box('font-size:112px;font-weight:300;line-height:1.1', t['time']) + box('font-size:21px;margin-bottom:64px', t['date']) + avatar(t, 104, '#ffffff', '#3552d4') + box('font-size:25px;font-weight:700;margin:16px 0 18px', t['user'])
        + box('display:flex;gap:8px;width:360px;box-sizing:border-box;padding:6px;background:#ffffff;border-radius:18px;box-shadow:0 10px 30px rgba(44,62,150,.18)', f'<input id="p2" type="password" aria-label="{t["pw"]}" placeholder="{t["pw"]}" style="flex:1;min-width:0;height:46px;box-sizing:border-box;padding:0 16px;border:0;background:none;font:inherit;font-size:16px;color:#1b2340">' + btn('width:46px;height:46px;border-radius:13px;background:#3552d4;display:flex;align-items:center;justify-content:center', glyph('arrow', 21, '#ffffff', 2, flip=t['dir'] == 'rtl'), t['login']))) \
        + box('position:absolute;inset-inline-end:24px;bottom:22px;background:#ffffff;border-radius:16px;display:flex;align-items:center;padding:2px 8px', lang_link(t, href, 'color:#1b2340') + power(t, '#1b2340'))

# ---- 3. Dawn: dark, search first, side dock ----
D = dict(card='#1c2340', ink='#f2f3fb', mut='#aeb5d6', soft='#151b34', line='#3a4370', acc='#ffc49a', accbg='#3a3658', r=18, r2=11, fold=('#ffc08e', '#e98a6c'), sh='0 24px 60px rgba(4,8,28,.5)')
def shell3(t, href):
    dock = box('position:absolute;inset-inline-start:18px;top:64px;bottom:18px;width:72px;box-sizing:border-box;padding:14px 0;background:#151b34;border-radius:20px;display:flex;flex-direction:column;align-items:center;gap:8px',
        btn('width:48px;height:48px;border-radius:14px;background:#ffc49a;display:flex;align-items:center;justify-content:center;margin-bottom:8px', logo(28, '#151b34'), t['menu']) + ''.join(btn('width:52px;height:52px;display:flex;align-items:center;justify-content:center', app(n, 40), t[n]) for n in ('files', 'web', 'learn', 'photos', 'note', 'term', 'settings')) + power(t, '#f2f3fb', 'margin-top:auto'))
    top = box('position:absolute;left:0;right:0;top:0;height:46px;background:#151b34;color:#f2f3fb;display:grid;grid-template-columns:1fr auto 1fr;align-items:center;padding:0 22px', txt(t['desk'], 'font-weight:600') + txt(t['date']) + box('display:flex;justify-content:flex-end', tray(t, href, '#f2f3fb')))
    return top + dock
def menu3(t):
    key = lambda k: txt(k, 'font-size:13px;line-height:1;padding:7px 9px;border:1px solid #5a648f;border-radius:7px;color:#d5d9ee;direction:ltr')
    res = lambda n, a, b, k, on: btn(f'display:flex;align-items:center;gap:16px;width:100%;box-sizing:border-box;padding:11px 14px;border-radius:13px;{"background:#3a3658" if on else ""}', app(n, 44) + box('flex:1;line-height:1.5', box('font-weight:600;font-size:16px', a) + box(f'font-size:14px;color:{"#d9d3e6" if on else "#aeb5d6"}', b)) + key(k))
    h = lambda s: txt(s, 'display:block;font-size:14px;font-weight:600;color:#ffc49a;margin:14px 14px 6px')
    return box(f'position:absolute;left:410px;top:128px;width:660px;box-sizing:border-box;padding:12px;background:#1c2340;color:#f2f3fb;border:1px solid #3a4370;border-radius:22px;box-shadow:{D["sh"]}',
        row(16, glyph('search', 26, '#ffc49a', 2) + txt(t['query'], 'font-size:26px;font-weight:500;flex:1;line-height:1.5') + key('Esc'), 'padding:10px 14px 16px;border-bottom:1px solid #3a4370')
        + h(t['best']) + res('learn', t['learn'], t['app'], 'Enter', 1) + h(t['ff']) + res('files', t['f1'], t['f1s'], 'Alt 1', 0) + res('note', t['f2'], t['f2s'], 'Alt 2', 0)
        + box('margin-top:12px;padding:16px 18px;border-radius:14px;background:#ffc49a;color:#231d38;display:flex;align-items:center;gap:20px', box('flex:1;line-height:1.6', box('font-size:14px', t['cont']) + box('font-size:18px;font-weight:700', t['lesson']) + row(12, box('flex:1;height:6px;border-radius:3px;background:#e0a07a', box('width:40%;height:6px;border-radius:3px;background:#231d38')) + txt(t['prog'], 'font-size:14px;white-space:nowrap'), 'margin-top:6px')) + btn('height:44px;padding:0 20px;border-radius:11px;background:#231d38;color:#ffffff;font-weight:600', t['go'])))
def login3(t, href):
    return box('position:absolute;inset-inline-start:72px;bottom:64px;color:#ffffff', box('font-size:132px;font-weight:700;line-height:1.1', t['time']) + box('font-size:24px', t['date'])) \
        + box(f'position:absolute;inset-inline-end:72px;bottom:72px;width:380px;box-sizing:border-box;padding:26px;background:#1c2340;border:1px solid #3a4370;color:#f2f3fb;border-radius:22px;box-shadow:{D["sh"]};display:flex;flex-direction:column;gap:16px',
            row(16, avatar(t, 60, '#ffc49a', '#231d38') + box('', box('font-size:20px;font-weight:700;line-height:1.5', t['user']) + box('color:#aeb5d6', t['hello'])))
            + f'<label for="p3" style="font-weight:600;margin-bottom:-8px">{t["pw"]}</label><input id="p3" type="password" value="12345678" style="height:48px;box-sizing:border-box;padding:0 14px;border:1.5px solid #7680ad;border-radius:12px;font:inherit;background:#151b34;color:#fff">' + btn('height:48px;background:#ffc49a;color:#231d38;border-radius:12px;font-weight:700;text-align:center', t['login'])) \
        + box('position:absolute;inset-inline-end:24px;top:20px;background:#151b34;border-radius:14px;display:flex;align-items:center;padding:2px 8px', lang_link(t, href, 'color:#fff') + power(t, '#ffffff'))

names = [('Meadow', 'دشت', 'طرح ۱: دشت / Meadow'), ('Silk', 'ابریشم', 'طرح ۲: ابریشم / Silk'), ('Dawn', 'سپیده‌دم', 'طرح ۳: سپیده‌دم / Dawn')]
wall = ['hills', 'silk', 'dawn']
boards, order, notes = {}, [], {}
for i, (key, fa, head) in enumerate(names):
    for j, (kind, lang) in enumerate([('menu', 'fa'), ('menu', 'en'), ('files', 'fa'), ('files', 'en'), ('login', 'fa'), ('login', 'en')]):
        fn = lambda l: 'Main.dc.html' if (i, kind, l) == (0, 'menu', 'fa') else f'{key}{kind.capitalize()}{l.capitalize()}.dc.html'
        t, href = T[lang], fn('en' if lang == 'fa' else 'fa')
        rtl = lang == 'fa'
        body = {(0, 'menu'): lambda: menu1(t) + bar1(t, href, True), (1, 'menu'): lambda: menu2(t) + bar2(t, href, True), (2, 'menu'): lambda: menu3(t) + shell3(t, href),
                (0, 'files'): lambda: files(t, M, 'left:310px;top:130px') + bar1(t, href), (1, 'files'): lambda: files(t, K, 'left:310px;top:110px') + bar2(t, href), (2, 'files'): lambda: files(t, D, f'left:{270 if rtl else 350}px;top:140px') + shell3(t, href),
                (0, 'login'): lambda: login1(t, href), (1, 'login'): lambda: login2(t, href), (2, 'login'): lambda: login3(t, href)}[(i, kind)]()
        label = {'menu': ('منو', 'Menu'), 'files': ('فایل‌ها', 'Files'), 'login': ('ورود', 'Log in')}[kind][0 if rtl else 1]
        page(fn(lang), f'{fa if rtl else key}: {label}', lang, wall[i], body)
        boards[fn(lang)] = dict(x=j * (W + 80), y=i * 1260, w=W, h=H, title=f'{fa if rtl else key}: {label}', is_interactive=True)
        order.append(fn(lang))
    notes[f't{i}'] = dict(x=0, y=i * 1260 - 240, text=head, kind='title1', maxW=2 * W)
(R / 'canvas.json').write_text(json.dumps({'v': 3, 'createdOnFiles': {'v': 1, 'at': '2026-12-15T23:10:00Z'}, 'title': 'سه طرح برای ظاهر کوچ', 'launch': {'view': 'canvas'}, 'pages': [], 'boards': boards, 'order': order, 'notes': notes, 'designSystems': []}, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(order), order)
