#!/usr/bin/env python3
"""Builds the "Kooch-Dawn" look into an includes tree.

usage: build_theme.py ARC_DARK_DIR GRESOURCE_DIR OUT_ROOT
GTK and window colours are derived from Arc-Dark (GPL-3+, see the installed copyright file);
window borders, icons and layouts are our own.
"""
import colorsys
import re
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from glyphs import APP, G  # noqa: E402

arc, res, out = map(Path, sys.argv[1:4])
theme = out / 'usr/share/themes/Kooch-Dawn'
icons = out / 'usr/share/icons/Kooch'
CARD, SOFT, LINE, INK, MUTED, ACCENT, ON_ACCENT = '#1c2340', '#151b34', '#3a4370', '#f2f3fb', '#aeb5d6', '#ffc49a', '#231d38'


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


# ---- Colours: every grey goes onto the navy scale, every Arc blue becomes the peach accent ----
RAMP = [(0, '#0a0e20'), (.13, '#10152a'), (.21, SOFT), (.255, CARD), (.29, '#222a4c'), (.33, '#2a3258'), (.37, LINE), (.42, '#46507f'),
        (.55, '#7680ad'), (.70, MUTED), (.80, '#d5d9ee'), (.87, INK), (1, '#ffffff')]


def recolour(r, g, b):
    h, light, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    if .52 < h < .66 and s > .38:  # accent family
        base = rgb(ACCENT)
        f = (light - .604)
        return tuple(round(c + (255 - c) * min(f * 1.6, 1)) if f > 0 else round(c * (1 + f * 1.1)) for c in base)
    if s > .38 and .05 < light < .95:
        return r, g, b  # warnings, errors and so on keep their meaning
    for (x0, c0), (x1, c1) in zip(RAMP, RAMP[1:]):
        if light <= x1:
            t = (light - x0) / (x1 - x0)
            return tuple(round(a + (b2 - a) * t) for a, b2 in zip(rgb(c0), rgb(c1)))
    return 255, 255, 255


def css_colours(css):
    css = re.sub(r'#([0-9a-fA-F]{6})\b', lambda m: '#%02x%02x%02x' % recolour(*rgb('#' + m[1])), css)
    return re.sub(r'rgba\((\d+), (\d+), (\d+), ([\d.]+)\)', lambda m: 'rgba(%d, %d, %d, %s)' % (*recolour(int(m[1]), int(m[2]), int(m[3])), m[4]), css)


def dark_text_on_accent(css):
    """White text on the light peach accent would be unreadable."""
    def fix(m):
        body = m[2]
        if re.search(r'background(-color|-image)?:[^;]*#5294e2', body):
            body = re.sub(r'(?<![-\w])color: #(ffffff|a9caf1|d3dae3)', 'color: ' + 'KOOCH_ON_ACCENT', body)
        return m[1] + '{' + body + '}'
    return re.sub(r'([^{}]+)\{([^{}]*)\}', fix, css)


gtk = theme / 'gtk-3.0'
(gtk / 'assets').mkdir(parents=True, exist_ok=True)
css = (res / 'arc-theme__gtk-main-dark.css').read_text()
css = css_colours(dark_text_on_accent(css)).replace('KOOCH_ON_ACCENT', ON_ACCENT)
for f in res.glob('assets__*.png'):
    name = f.name[len('assets__'):]
    im = Image.open(f).convert('RGBA')
    ticked = re.match(r'(checkbox|radio)-(checked|mixed)(-dark)?(@2)?\.png', name)
    px = []
    for r, g, b, a in im.getdata():
        if a and ticked and min(r, g, b) > 200:
            px.append((*rgb(ON_ACCENT), a))
        else:
            px.append((*recolour(r, g, b), a) if a else (0, 0, 0, 0))
    im.putdata(px)
    im.save(gtk / 'assets' / name)
(gtk / 'gtk.css').write_text(css + (HERE / 'extra.css').read_text())
shutil.copy(gtk / 'gtk.css', gtk / 'gtk-dark.css')
(theme / 'index.theme').write_text('[Desktop Entry]\nType=X-GNOME-Metatheme\nName=Kooch-Dawn\nComment=KoochOS dawn theme\n\n[X-GNOME-Metatheme]\nGtkTheme=Kooch-Dawn\nMetacityTheme=Kooch-Dawn\nIconTheme=Kooch\n')

# ---- Window borders, drawn four times larger and scaled down ----
xfwm = theme / 'xfwm4'
xfwm.mkdir(parents=True, exist_ok=True)
TH, RAD, S = 36, 11, 4
EDGE = rgb(LINE) + (255,)


def save(im, name):
    im.save(xfwm / f'{name}.png')


for state, bar in (('active', rgb(SOFT)), ('inactive', rgb('#1a203a'))):
    bar += (255,)
    strip = Image.new('RGBA', (8, TH), bar)
    ImageDraw.Draw(strip).line([(0, 0), (8, 0)], fill=EDGE)
    for i in range(1, 6):
        save(strip, f'title-{i}-{state}')
    corner = Image.new('RGBA', (RAD * S, TH * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(corner)
    d.rounded_rectangle([0, 0, RAD * S * 4, TH * S * 2], RAD * S, fill=bar, outline=EDGE, width=S)
    corner = corner.resize((RAD, TH), Image.LANCZOS)
    save(corner, f'top-left-{state}')
    save(corner.transpose(Image.FLIP_LEFT_RIGHT), f'top-right-{state}')
    for side, size in (('left', (1, 8)), ('right', (1, 8)), ('bottom', (8, 1)), ('bottom-left', (1, 1)), ('bottom-right', (1, 1))):
        save(Image.new('RGBA', size, EDGE), f'{side}-{state}')


def button(kind, ink, pill=None, bar=SOFT):
    w = 34
    # Opaque on the title-bar colour: without compositing, X11 knows no half-transparent edge.
    im = Image.new('RGBA', (w * S, TH * S), rgb(bar) + (255,))
    d = ImageDraw.Draw(im)
    d.line([(0, 0), (w * S, 0)], fill=EDGE, width=S)
    cx, cy, r = w * S // 2, TH * S // 2, 5 * S
    if pill:
        d.rounded_rectangle([4 * S, 5 * S, (w - 4) * S, (TH - 5) * S], 7 * S, fill=rgb(pill) + (255,))
    c, lw = rgb(ink) + (255,), round(1.6 * S)
    if kind == 'close':
        d.line([cx - r, cy - r, cx + r, cy + r], fill=c, width=lw)
        d.line([cx - r, cy + r, cx + r, cy - r], fill=c, width=lw)
    elif kind == 'hide':
        d.line([cx - r, cy, cx + r, cy], fill=c, width=lw)
    elif kind == 'maximize':
        d.rounded_rectangle([cx - r, cy - r, cx + r, cy + r], 2 * S, outline=c, width=lw)
    elif kind == 'maximize-toggled':
        d.rounded_rectangle([cx - r, cy - r + 3 * S, cx + r - 3 * S, cy + r], 2 * S, outline=c, width=lw)
        d.line([cx - r + 4 * S, cy - r, cx + r, cy - r, cx + r, cy + r - 4 * S], fill=c, width=lw)
    return im.resize((w, TH), Image.LANCZOS)


for kind in ('close', 'hide', 'maximize', 'maximize-toggled'):
    save(button(kind, '#d5d9ee'), f'{kind}-active')
    save(button(kind, '#7680ad', bar='#1a203a'), f'{kind}-inactive')
    save(button(kind, '#ffffff', '#c8434f' if kind == 'close' else '#2f3863'), f'{kind}-prelight')
    save(button(kind, '#ffffff', '#a3313d' if kind == 'close' else LINE), f'{kind}-pressed')
blank = Image.new('RGBA', (24, TH), (0, 0, 0, 0))
for kind in ('menu', 'shade', 'stick', 'shade-toggled', 'stick-toggled'):
    for state in ('active', 'inactive', 'pressed', 'prelight'):
        save(blank, f'{kind}-{state}')
(xfwm / 'themerc').write_text(f'''active_text_color={INK}
inactive_text_color=#8d95bb
title_shadow_active=false
title_shadow_inactive=false
full_width_title=true
show_app_icon=true
button_offset=4
button_spacing=0
title_vertical_offset_active=0
title_vertical_offset_inactive=0
title_horizontal_offset=6
shadow_delta_x=0
shadow_delta_y=-4
shadow_delta_width=0
shadow_delta_height=2
shadow_opacity=45
frame_border_top=1
''')

# ---- Icons: one rounded tile per core application, peach folders; everything else is inherited ----
def tile(name, inner=''):
    g, a, b = APP[name]
    fill = '#fff' if g == 'play' else 'none'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64"><defs><linearGradient id="a" x1=".2" y1="0" x2=".8" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs>'
            f'<rect x="3" y="3" width="58" height="58" rx="15" fill="url(#a)"/><g transform="translate(14.6 14.6) scale(1.45)" fill="{fill}" stroke="#fff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="{G[g]}"/></g>{inner}</svg>')


def folder(glyph=None):
    mark = f'<g transform="translate(21 25) scale(.92)" fill="none" stroke="#8f4a37" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="{G[glyph]}"/></g>' if glyph else ''
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64"><defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffc08e"/><stop offset="1" stop-color="#e98a6c"/></linearGradient></defs>'
            f'<path d="M4 16a5 5 0 015-5h13c2 0 3 .6 4.200 2l3.800 4h25a5 5 0 015 5v26H4z" fill="#d97758"/><path d="M4 25a4 4 0 014-4h48a4 4 0 014 4v24a5 5 0 01-5 5H9a5 5 0 01-5-5z" fill="url(#a)"/>{mark}</svg>')


G.update({
    'printer': 'M7 8V3h10v5M5 8h14a2 2 0 012 2v6h-4v5H7v-5H3v-6a2 2 0 012-2z', 'bluetooth': 'M7 8l10 8-5 4V4l5 4L7 16', 'network': 'M12 3v6M5 15h14M5 15v3M12 9v6M19 15v3M3.500 18h3v3h-3zM10.500 18h3v3h-3zM17.500 18h3v3h-3zM10 3h4v3h-4z',
    'sound': 'M5 9.500h3L12 6v12l-4-3.500H5zM15.500 9.500c1.300 1.500 1.300 3.500 0 5', 'screen': 'M3 5h18v12H3zM9 21h6M12 17v4', 'keyboard': 'M2.500 6h19v12h-19zM6 10h.01M10 10h.01M14 10h.01M18 10h.01M7 14h10', 'mouse': 'M12 3a5 5 0 015 5v8a5 5 0 01-10 0V8a5 5 0 015-5zM12 7v3',
    'palette': 'M12 3a9 9 0 100 18c1.500 0 2-1 1.500-2-.6-1.300.2-2.500 1.700-2.500H18a3 3 0 003-3C21 7 17 3 12 3zM7.500 11h.01M10 7.500h.01M14.500 7.500h.01', 'bell': 'M6 16V11a6 6 0 0112 0v5l2 2H4zM10 21h4', 'battery': 'M3 8h15v8H3zM21 11v2M10.500 9.500l-2 3h3l-2 3',
    'window': 'M3 5h18v14H3zM3 9h18', 'grid': 'M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z', 'pulse': 'M3 12h4l2.500-6 4 12 2.500-6h5', 'camera': 'M4 8h4l1.500-2.500h5L16 8h4v11H4zM12 10.500a3 3 0 100 6 3 3 0 000-6z', 'zip': 'M5 3h14v18H5zM12 3v2M12 7v2M12 11v2M10.500 15h3v3h-3z',
    'shield': 'M12 3l8 3v6c0 5-3.500 8-8 9-4.500-1-8-4-8-9V6z', 'clock': 'M12 3a9 9 0 100 18 9 9 0 000-18zM12 7v5l3.500 2', 'person': 'M12 4a4 4 0 100 8 4 4 0 000-8zM4.500 20c1-7 14-7 15 0', 'slides': 'M3 4h18v12H3zM12 16v4M8 20h8M7 12l3-3 2.500 2L17 7.500', 'pencil': 'M4 20l1-4L16 5l3 3L8 19z', 'usb': 'M7 11h10v8a2 2 0 01-2 2H9a2 2 0 01-2-2zM9 11V4h6v7M11 7h.01M13 7h.01',
    'scan': 'M4 14h16v6H4zM5 14L17 5M8 17h.01', 'zoom': 'M11 4a7 7 0 100 14 7 7 0 000-14zM16 16l4.500 4.500M11 8v6M8 11h6', 'ear': 'M8 18a3 3 0 006 0c0-3 4-4 4-8a6 6 0 00-12 0M10 10a2 2 0 014 0c0 2-2 2-2 4', 'disk': 'M12 3a9 9 0 100 18 9 9 0 000-18zM12 3v9l6.500 6', 'rec': 'M3 6h12v12H3zM15 10.500l6-3v9l-6-3', 'undo': 'M4 12a8 8 0 108-8c-3 0-5 1-7 3.500M4 4v4h4',
    'globe': 'M12 3a9 9 0 100 18 9 9 0 000-18zM3 12h18M12 3c3.500 3 3.500 15 0 18M12 3c-3.500 3-3.500 15 0 18',
    'update': 'M20 12a8 8 0 11-2.600-5.900M20.300 3v4h-4M12 16V8.500M8.800 11.500L12 8.300l3.200 3.200',
    'winapps': 'M4 5h16v14H4zM4 9h16M8 12.500h3v3H8zM13 12.500h3v3h-3z',
    'hint': 'M5 3.500l14 8-6 1.800-2.800 5.700zM17 17l3 3M20 5.500l1-1M12.500 3V1.800',
    'phone': 'M7 3h10a1.500 1.500 0 011.500 1.500v15A1.500 1.500 0 0117 21H7a1.500 1.500 0 01-1.500-1.500v-15A1.500 1.500 0 017 3zM11 18h2',
    'share': 'M6 12a2 2 0 100 .01M17 6a2 2 0 100 .01M17 18a2 2 0 100 .01M8 11l7-4M8 13l7 4',
})
BLUE, TEAL, ROSE, VIOLET, SLATE, AMBER, GREEN = ('#4b93f7', '#2463d9'), ('#37b3d0', '#157d9f'), ('#ee6f93', '#cb3f6b'), ('#a985ea', '#7a54c9'), ('#93a0b5', '#647089'), ('#f6b64a', '#de8a1b'), ('#1fb795', '#0a8570')
MORE = {  # tile name: (glyph, colours, icon names)
    'draw': ('pencil', AMBER, ['libreoffice-draw']), 'slides': ('slides', ('#f08a5d', '#d55a34'), ['libreoffice-impress']), 'office': ('note', SLATE, ['libreoffice-startcenter', 'libreoffice-main']), 'math': ('calc', VIOLET, ['libreoffice-math']),
    'pdf': ('note', ROSE, ['okular', 'org.kde.okular', 'atril', 'evince']), 'zip': ('zip', AMBER, ['ark', 'org.kde.ark', 'engrampa', 'file-roller']), 'music': ('music', ROSE, ['elisa', 'org.kde.elisa', 'org.gnome.Rhythmbox3', 'rhythmbox', 'multimedia-audio-player']), 'camera': ('camera', TEAL, ['kamoso', 'org.kde.kamoso', 'spectacle', 'org.kde.spectacle', 'guvcview', 'camera-web', 'camera-photo', 'applets-screenshooter', 'org.xfce.screenshooter']),
    'rec': ('rec', ROSE, ['simplescreenrecorder']), 'tasks': ('pulse', GREEN, ['org.kde.plasma-systemmonitor', 'org.xfce.taskmanager', 'utilities-system-monitor']), 'printer': ('printer', SLATE, ['printer', 'system-config-printer', 'printer-printing', 'cups']), 'bt': ('bluetooth', BLUE, ['blueman', 'blueman-device', 'bluetooth', 'preferences-system-bluetooth']),
    'net': ('network', TEAL, ['preferences-system-network', 'network-workgroup']), 'sound': ('sound', VIOLET, ['multimedia-volume-control', 'org.pulseaudio.pavucontrol', 'preferences-desktop-sound']), 'screen': ('screen', BLUE, ['org.xfce.settings.display', 'video-display', 'preferences-desktop-display']),
    'keyboard': ('keyboard', SLATE, ['org.xfce.settings.keyboard', 'preferences-desktop-keyboard', 'input-keyboard', 'onboard']), 'mouse': ('mouse', SLATE, ['org.xfce.settings.mouse', 'preferences-desktop-mouse', 'input-mouse', 'mousetweaks']), 'look': ('palette', ROSE, ['org.xfce.settings.appearance', 'preferences-desktop-theme', 'org.xfce.settings.color', 'preferences-color']),
    'bell': ('bell', AMBER, ['org.xfce.notification', 'preferences-system-notifications', 'xfce4-notifyd']), 'power': ('battery', GREEN, ['org.xfce.powermanager', 'xfce4-power-manager-settings', 'preferences-system-power']), 'window': ('window', BLUE, ['org.xfce.xfwm4', 'org.xfce.xfwm4-tweaks', 'org.xfce.workspaces', 'preferences-system-windows']),
    'panel': ('grid', VIOLET, ['org.xfce.panel', 'org.xfce.appfinder', 'applications-other', 'menulibre']), 'wall': ('image', TEAL, ['org.xfce.xfdesktop', 'preferences-desktop-wallpaper']), 'defaults': ('gear', SLATE, ['org.xfce.settings.default-applications', 'org.xfce.settings.editor', 'org.xfce.terminal-settings', 'preferences-desktop-default-applications', 'applications-system']),
    'session': ('clock', VIOLET, ['org.xfce.session', 'xfsm-logout', 'preferences-system-time']), 'a11y': ('ear', BLUE, ['org.xfce.settings.accessibility', 'preferences-desktop-accessibility', 'orca']), 'usb': ('usb', SLATE, ['org.xfce.volman', 'drive-removable-media', 'media-removable', 'drive-removable-media-usb']),
    'shield': ('shield', GREEN, ['gufw', 'security-high', 'org.xfce.ScreenSaver', 'xfce4-screensaver', 'preferences-desktop-screensaver']), 'undo': ('undo', TEAL, ['kooch-restore']), 'globe': ('globe', GREEN, ['kooch-internet']), 'update': ('update', BLUE, ['kooch-update']), 'winapps': ('winapps', BLUE, ['kooch-windows']), 'hint': ('hint', AMBER, ['kooch-guide']), 'phone': ('phone', BLUE, ['kdeconnect']), 'scan': ('scan', SLATE, ['org.kde.skanpage', 'skanpage', 'org.gnome.SimpleScan', 'simple-scan', 'scanner']), 'zoom': ('zoom', TEAL, ['magnus']), 'disk': ('disk', VIOLET, ['filelight', 'partitionmanager', 'org.gnome.baobab', 'baobab', 'disk-usage-analyzer']),
    'find': ('search', BLUE, ['org.xfce.catfish', 'catfish', 'system-search']), 'user': ('person', TEAL, ['mugshot', 'avatar-default', 'system-users', 'user-info']), 'sunset': ('clock', AMBER, ['kclock', 'org.kde.kclock', 'redshift']), 'deb': ('zip', TEAL, ['gdebi', 'application-x-deb', 'application-vnd.debian.binary-package']), 'clip': ('note', AMBER, ['org.xfce.panel.clipman', 'xfce4-clipman-plugin']),
}
LOGO = '<path d="M3 28L19 9L26 17"/><path d="M19 29L35 10L47 24"/>'
kooch_menu = (f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64"><rect x="2" y="2" width="60" height="60" rx="16" fill="{ACCENT}"/>'
              f'<g transform="translate(9.500 16.500) scale(.9)" fill="none" stroke="{SOFT}" stroke-width="7">{LOGO}</g></svg>')
APPS = {
    'web': ['firefox-esr', 'firefox', 'web-browser', 'org.xfce.webbrowser', 'internet-web-browser'],
    'files': ['org.kde.dolphin', 'org.xfce.thunar', 'Thunar', 'thunar', 'system-file-manager', 'org.xfce.filemanager'],
    'learn': ['kooch-academy'],
    'note': ['org.kde.kate', 'kate', 'org.xfce.mousepad', 'mousepad', 'accessories-text-editor', 'libreoffice-writer', 'text-editor'],
    'sheet': ['libreoffice-calc'],
    'photos': ['org.kde.gwenview', 'gwenview', 'org.xfce.ristretto', 'ristretto', 'multimedia-photo-viewer', 'image-viewer'],
    'term': ['org.kde.konsole', 'konsole', 'org.xfce.terminal', 'org.xfce.terminalemulator', 'utilities-terminal', 'xfce4-terminal'],
    'store': ['plasmadiscover', 'org.kde.discover', 'muondiscover', 'synaptic', 'system-software-install'],
    'play': ['haruna', 'org.kde.haruna', 'mpv', 'multimedia-video-player'],
    'calc': ['org.kde.kcalc', 'kcalc', 'galculator', 'accessories-calculator'],
    'settings': ['systemsettings', 'org.xfce.settings.manager', 'preferences-system', 'preferences-desktop', 'xfce4-settings'],
}
PLACES = {None: ['folder', 'inode-directory'], 'home': ['user-home', 'folder-home'], 'note': ['folder-documents'], 'down': ['folder-download', 'folder-downloads'],
          'image': ['folder-pictures'], 'music': ['folder-music'], 'film': ['folder-videos'], 'screen': ['user-desktop', 'folder-desktop'], 'share': ['folder-publicshare', 'folder-remote'], 'pencil': ['folder-templates']}
(icons / 'scalable/apps').mkdir(parents=True, exist_ok=True)
(icons / 'scalable/places').mkdir(parents=True, exist_ok=True)
for key, names in APPS.items():
    for n in names:
        (icons / 'scalable/apps' / f'{n}.svg').write_text(tile(key))
for key, (glyph, colours, names) in MORE.items():
    APP[key] = (glyph, *colours)
    for n in names:
        (icons / 'scalable/apps' / f'{n}.svg').write_text(tile(key))


def line_icon(paths, fill=False):
    # The desktop writes its own text colour into this style sheet; it works only for things that carry the class themselves.
    paths = re.sub(r'<(path|circle|rect) ', r'<\1 class="ColorScheme-Text" fill="none" stroke="currentColor" ', paths)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><defs><style type="text/css" id="current-color-scheme">.ColorScheme-Text { color:#f2f3fb; }</style></defs>'
            f'<g stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{paths}</g></svg>')


# Tray icons: thin white lines that match the top bar
status = icons / 'scalable/status'
status.mkdir(parents=True, exist_ok=True)
arcs = ['M9.500 17c1.500-1 3.500-1 5 0', 'M6 13.500c3.500-3 8.500-3 12 0', 'M2.500 9.500c5.500-5 13.500-5 19 0']
for lit, names in ((0, ['nm-signal-0', 'nm-signal-00', 'nm-no-connection']), (1, ['nm-signal-25']), (2, ['nm-signal-50', 'nm-signal-75']), (3, ['nm-signal-100', 'nm-device-wireless'])):
    body = ''.join(f'<path d="{a}" opacity="{1 if i < lit else .3}"/>' for i, a in enumerate(arcs)) + '<path d="M12 20.500h.01" stroke-width="2.600"/>'
    if 'nm-no-connection' in names:
        (status / 'nm-no-connection.svg').write_text(line_icon(body + '<path d="M4 4l16 16"/>'))
        names = [n for n in names if n != 'nm-no-connection']
    for n in names:
        (status / f'{n}.svg').write_text(line_icon(body))
        (status / f'{n}-secure.svg').write_text(line_icon(body))
for n in ('nm-device-wired', 'nm-device-wired-secure', 'nm-adhoc', 'nm-device-wwan'):
    (status / f'{n}.svg').write_text(line_icon(f'<path d="{G["network"]}"/>'))
moon = '<path d="M19.500 14.500A8 8 0 119.500 4.500a6.300 6.300 0 0010 10z"/>'
for n in ('redshift-status-on', 'redshift-status-day'):
    (status / f'{n}.svg').write_text(line_icon(moon))
(status / 'redshift-status-off.svg').write_text(line_icon(moon + '<path d="M4 4l16 16"/>'))
speaker = '<path d="M4 9.500h3.500L12 6v12l-4.500-3.500H4z"/>'
for n, extra in (('muted', '<path d="M16 9.500l5 5M21 9.500l-5 5"/>'), ('low', '<path d="M15.500 9.500c1.300 1.500 1.300 3.500 0 5"/>'), ('medium', '<path d="M15.500 9.500c1.300 1.500 1.300 3.500 0 5"/>'), ('high', '<path d="M15.500 9.500c1.300 1.500 1.300 3.500 0 5M18.500 7c2.600 3 2.600 7 0 10"/>')):
    for suffix in ('', '-symbolic', '-panel'):
        (status / f'audio-volume-{n}{suffix}.svg').write_text(line_icon(speaker + extra))
bin_body = '<path d="M14 20h36l-3 34a5 5 0 01-5 4.500H22a5 5 0 01-5-4.500z" fill="url(#a)"/><path d="M10 14h44M25 14V8h14v6" fill="none" stroke="#d5d9ee" stroke-width="4" stroke-linecap="round"/>'
bin_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64"><defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9c1e0"/><stop offset="1" stop-color="#7680ad"/></linearGradient></defs>' + bin_body + '%s</svg>'
(icons / 'scalable/places').mkdir(parents=True, exist_ok=True)
(icons / 'scalable/places/user-trash.svg').write_text(bin_svg % '<path d="M26 28v20M38 28v20" stroke="#4a5380" stroke-width="3.500" stroke-linecap="round"/>')
(icons / 'scalable/places/user-trash-full.svg').write_text(bin_svg % '<path d="M24 38h16M24 46h16" stroke="#4a5380" stroke-width="3.500" stroke-linecap="round"/>')
# The log-in picture is clipped to a circle, so it is drawn edge to edge.
(icons / 'scalable/apps/avatar-default.svg').write_text(tile('user').replace('x="3" y="3" width="58" height="58" rx="15"', 'width="64" height="64"'))
APP['install'] = ('down', '#ffb98a', '#d9694f')
for n in ('install-debian', 'calamares'):
    (icons / 'scalable/apps' / f'{n}.svg').write_text(tile('install'))
(icons / 'scalable/apps/kooch-menu.svg').write_text(kooch_menu)
for key, names in PLACES.items():
    for n in names:
        (icons / 'scalable/places' / f'{n}.svg').write_text(folder(key))
(icons / 'index.theme').write_text('[Icon Theme]\nName=Kooch\nComment=KoochOS icons\nInherits=breeze-dark,breeze,hicolor\nFollowsColorScheme=true\nDirectories=scalable/apps,scalable/places,scalable/status\n\n'
                                   '[scalable/apps]\nSize=64\nMinSize=16\nMaxSize=512\nType=Scalable\nContext=Applications\n\n[scalable/places]\nSize=64\nMinSize=16\nMaxSize=512\nType=Scalable\nContext=Places\n\n[scalable/status]\nSize=24\nMinSize=16\nMaxSize=512\nType=Scalable\nContext=Status\n')

# ---- Boot menu picture ----
wall = Image.open(HERE / 'dawn.jpg')
boot = wall.resize((1067, 600), Image.LANCZOS).crop((133, 0, 933, 600)).convert('RGBA')
logo = Image.new('RGBA', (800 * S, 600 * S), (0, 0, 0, 0))
d = ImageDraw.Draw(logo)
for pts in ([(3, 28), (19, 9), (26, 17)], [(19, 29), (35, 10), (47, 24)]):
    d.line([((345 + x * 2.2) * S, (95 + y * 2.2) * S) for x, y in pts], fill=(255, 255, 255, 255), width=round(15 * S), joint='curve')
# A dark plate behind the list, or the text drowns in the pink sky. Its place matches boot_menu in live-theme/theme.txt.
d.rounded_rectangle((124 * S, 246 * S, 676 * S, 512 * S), radius=20 * S, fill=(17, 22, 48, 225))
boot.alpha_composite(logo.resize((800, 600), Image.LANCZOS))
grub = out / 'boot-splash.png'
boot.convert('RGB').save(grub)
Image.new('RGB', (8, 8), '#ffc49a').save(out / 'select_c.png')
doc = out / 'usr/share/doc/kooch-theme'
doc.mkdir(parents=True, exist_ok=True)
shutil.copy(arc / 'copyright', doc / 'copyright.arc-theme')
print('theme built')
