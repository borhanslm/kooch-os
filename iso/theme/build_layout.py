#!/usr/bin/env python3
"""Writes the desktop layout twice, for right-to-left and left-to-right languages.

usage: build_layout.py OUT_ROOT
/usr/share/kooch/layout/{rtl,ltr} hold the files that depend on direction. kooch-layout copies the right set
into the user's settings at log-in, the first time and whenever the language direction changes.
"""
import sys
from pathlib import Path

out = Path(sys.argv[1])
HEAD = '<?xml version="1.0" encoding="UTF-8"?>\n'


def prop(name, value=None, children='', kind=None):
    if value is None:
        return f'<property name="{name}" type="empty">{children}</property>\n'
    if kind is None:
        kind = 'bool' if isinstance(value, bool) else 'int' if isinstance(value, int) else 'double' if isinstance(value, float) else 'string'
    if isinstance(value, bool):
        value = str(value).lower()
    return f'<property name="{name}" type="{kind}" value="{value}">{children}</property>\n'


def array(name, values, kind='int'):
    return f'<property name="{name}" type="array">' + ''.join(f'<value type="{kind}" value="{v}"/>' for v in values) + '</property>\n'


for d in ('rtl', 'ltr'):
    rtl = d == 'rtl'
    base = out / 'usr/share/kooch/layout' / d / '.config/xfce4'
    ch = base / 'xfconf/xfce-perchannel-xml'
    ch.mkdir(parents=True, exist_ok=True)
    (base / 'panel/launcher-1').mkdir(parents=True, exist_ok=True)
    (base / 'panel/launcher-1/kooch-menu.desktop').write_text('[Desktop Entry]\nType=Application\nName=Start\nName[fa]=شروع\nExec=kooch-menu\nIcon=kooch-menu\nStartupNotify=false\n', encoding='utf-8')

    # Top bar, written left to right on screen; mirrored for Persian.
    top = [12, 13, 14, 15, 16, 17]
    if rtl:
        top = top[::-1]
    panel = prop('configver', 2) + '<property name="panels" type="array"><value type="int" value="1"/><value type="int" value="2"/>\n' + prop('dark-mode', True)
    panel += prop('panel-1', None, prop('position', 'p=6;x=0;y=0') + prop('position-locked', True) + prop('length', 100.0) + prop('size', 34, kind='uint') + prop('icon-size', 18, kind='uint') + array('plugin-ids', top))
    # Side dock on the side where reading starts, ending at the bottom edge, just below the top bar.
    panel += prop('panel-2', None, prop('mode', 1, kind='uint') + prop('position', f'p={4 if rtl else 8};x=0;y=0') + prop('position-locked', True) + prop('length', 95.0) + prop('length-adjust', False)
                  + prop('size', 62, kind='uint') + prop('icon-size', 40, kind='uint') + array('plugin-ids', [1, 2, 3]))
    panel += '</property>\n'
    plugins = prop('plugin-1', 'launcher', array('items', ['kooch-menu.desktop'], 'string') + prop('disable-tooltips', True))
    plugins += prop('plugin-2', 'docklike')
    plugins += prop('plugin-3', 'separator', prop('expand', True) + prop('style', 0, kind='uint'))
    plugins += prop('plugin-12', 'separator', prop('expand', True) + prop('style', 0, kind='uint'))
    plugins += prop('plugin-13', 'genmon', prop('command', '/usr/bin/kooch-clock') + prop('use-label', False) + prop('text', '') + prop('update-period', 15000) + prop('enable-single-row', True)
                    + prop('font', ('Vazirmatn' if rtl else 'Inter') + ' Medium 10'))
    plugins += prop('plugin-14', 'separator', prop('expand', True) + prop('style', 0, kind='uint'))
    plugins += prop('plugin-15', 'systray', prop('square-icons', True) + prop('icon-size', 18))
    plugins += prop('plugin-16', 'pulseaudio', prop('enable-keyboard-shortcuts', True))
    plugins += prop('plugin-17', 'xkb', prop('display-type', 2, kind='uint') + prop('display-name', 0, kind='uint') + prop('group-policy', 0, kind='uint'))
    (ch / 'xfce4-panel.xml').write_text(f'{HEAD}<channel name="xfce4-panel" version="1.0">\n{panel}{prop("plugins", None, plugins)}</channel>\n')
    pinned = ['thunar', 'firefox-esr', 'libreoffice-writer', 'org.xfce.ristretto', 'mpv', 'xfce4-terminal', 'xfce-settings-manager']
    (base / 'panel/docklike-2.rc').write_text('[user]\nforceIconSize=true\niconSize=40\nindicatorOrientation=0\nindicatorColorFromTheme=false\ncustomIndicatorColors=true\nindicatorColor=rgb(255,196,154)\ninactiveColor=rgb(118,128,173)\npinned=' + ''.join(f'/usr/share/applications/{p}.desktop;' for p in pinned) + '\n')
    (base / 'panel/genmon-13.rc').write_text(f'Command=/usr/bin/kooch-clock\nUseLabel=0\nText=\nUpdatePeriod=15000\nFont={"Vazirmatn" if rtl else "Inter"} Medium 10\n')

    font = 'Vazirmatn' if rtl else 'Inter'
    general = prop('theme', 'Kooch-Dawn') + prop('title_font', f'{font} Semi-Bold 10') + prop('title_alignment', 'center') + prop('button_layout', 'CMH|O' if rtl else 'O|HMC') + prop('use_compositing', True) + prop('vblank_mode', 'off') + prop('show_frame_shadow', True) + prop('show_popup_shadow', True) + prop('workspace_count', 1) + prop('tile_on_move', True) + prop('snap_to_border', True) + prop('wrap_windows', False) + prop('show_dock_shadow', False)
    (ch / 'xfwm4.xml').write_text(f'{HEAD}<channel name="xfwm4" version="1.0">\n{prop("general", None, general)}</channel>\n')
    xs = prop('Net', None, prop('ThemeName', 'Kooch-Dawn') + prop('IconThemeName', 'Kooch') + prop('EnableEventSounds', False)) + prop('Xft', None, prop('Antialias', 1) + prop('HintStyle', 'hintslight') + prop('RGBA', 'rgb')) \
        + prop('Gtk', None, prop('FontName', f'{font} 10') + prop('MonospaceFontName', 'DejaVu Sans Mono 10') + prop('DecorationLayout', 'close,maximize,minimize:menu' if rtl else 'menu:minimize,maximize,close'))
    (ch / 'xsettings.xml').write_text(f'{HEAD}<channel name="xsettings" version="1.0">\n{xs}</channel>\n')

# The same for both directions
ch = out / 'etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml'
ch.mkdir(parents=True, exist_ok=True)
term = dict(**{'color-background': '#151b34', 'color-foreground': '#f2f3fb', 'color-cursor': '#ffc49a', 'color-selection-background': '#3a3658', 'color-selection-use-default': False, 'font-name': 'DejaVu Sans Mono 11', 'misc-menubar-default': False, 'scrolling-bar': 'TERMINAL_SCROLLBAR_NONE',
               'misc-default-geometry': '90x24', 'color-palette': '#1c2340;#f07a86;#8fd6a3;#ffc49a;#8ab4ff;#c9a3f5;#7fd3e0;#d5d9ee;#46507f;#ff9aa4;#aee8be;#ffd6b8;#adc9ff;#dcc2fa;#a5e6ef;#ffffff'})
(ch / 'xfce4-terminal.xml').write_text(f'{HEAD}<channel name="xfce4-terminal" version="1.0">\n{"".join(prop(k, v) for k, v in term.items())}</channel>\n')
wall = '/usr/share/backgrounds/kooch/dawn.jpg'
screens = ['0'] + [f'{n}' for n in ('Virtual-1', 'Virtual1', 'eDP-1', 'eDP1', 'LVDS-1', 'LVDS1', 'HDMI-1', 'HDMI1', 'HDMI-A-1', 'VGA-1', 'VGA1', 'DVI-D-1', 'DVI-I-1', 'DP-1', 'DP1', 'default')]
mon = ''.join(prop(f'monitor{s}', None, prop('workspace0', None, prop('image-style', 5) + prop('last-image', wall))) for s in screens)
icons = prop('desktop-icons', None, prop('style', 2) + prop('icon-size', 48, kind='uint') + prop('file-icons', None, prop('show-filesystem', False) + prop('show-removable', True) + prop('show-home', True) + prop('show-trash', True)))
(ch / 'xfce4-desktop.xml').write_text(f'{HEAD}<channel name="xfce4-desktop" version="1.0">\n{prop("backdrop", None, prop("screen0", None, mon))}{icons}</channel>\n')
thunar = {'misc-use-csd': True, 'last-menubar-visible': False, 'misc-symbolic-icons-in-sidepane': True, 'misc-symbolic-icons-in-toolbar': True, 'last-side-pane': 'THUNAR_SIDEPANE_TYPE_SHORTCUTS', 'last-icon-view-zoom-level': 'THUNAR_ZOOM_LEVEL_100_PERCENT', 'last-location-bar': 'THUNAR_LOCATION_BAR_TYPE_PATHBAR', 'misc-single-click': False, 'last-window-width': 840, 'last-window-height': 520}
(ch / 'thunar.xml').write_text(f'{HEAD}<channel name="thunar" version="1.0">\n{"".join(prop(k, v) for k, v in thunar.items())}</channel>\n')
print('layout built')
