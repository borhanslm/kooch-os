#!/usr/bin/env python3
"""Runs inside the system image: adds our Persian strings to the installed translations.

Existing upstream translations stay; ours fill the gaps and win where we list the same string.
"""
import gettext
import os
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fa import APPS, CATEGORIES, HIDE, MESSAGES  # noqa: E402


def put(path, data):
    """Exchanged in one step, and only when something is different (see kde.py)."""
    data = data.encode() if isinstance(data, str) else data
    if path.exists() and path.read_bytes() == data:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name('.' + path.name + '.kooch')
    tmp.write_bytes(data)
    tmp.chmod(0o644)
    os.replace(tmp, path)


LOCALE = Path('/usr/share/locale')


def read_mo(path):
    """Raw msgid -> msgstr bytes, so plurals and contexts survive untouched."""
    data = path.read_bytes()
    magic = struct.unpack('<I', data[:4])[0]
    e = '<' if magic == 0x950412DE else '>'
    n, ids, strs = struct.unpack(e + '3I', data[8:20])
    out = {}
    for i in range(n):
        il, io = struct.unpack(e + '2I', data[ids + 8 * i:ids + 8 * i + 8])
        sl, so = struct.unpack(e + '2I', data[strs + 8 * i:strs + 8 * i + 8])
        out[data[io:io + il]] = data[so:so + sl]
    return out


def write_mo(path, cat):
    items = sorted(cat.items())
    n = len(items)
    pos = 28 + 16 * n
    ids = strs = blob = b''
    for k, _ in items:
        ids += struct.pack('<2I', len(k), pos + len(blob))
        blob += k + b'\0'
    for _, v in items:
        strs += struct.pack('<2I', len(v), pos + len(blob))
        blob += v + b'\0'
    put(path, struct.pack('<7I', 0x950412DE, 0, n, 28, 28 + 8 * n, 0, pos) + ids + strs + blob)


for domain, extra in MESSAGES.items():
    cat = {}
    for loc in ('fa', 'fa_IR'):
        f = LOCALE / loc / 'LC_MESSAGES' / f'{domain}.mo'
        if f.exists():
            cat.update({k: v for k, v in read_mo(f).items() if v})
    cat.setdefault(b'', b'Content-Type: text/plain; charset=UTF-8\nPlural-Forms: nplurals=2; plural=(n > 1);\n')
    cat.update({k.encode(): v.encode() for k, v in extra.items()})
    target = LOCALE / 'fa_IR/LC_MESSAGES' / f'{domain}.mo'
    write_mo(target, cat)
    with target.open('rb') as fh:  # must load, and must answer
        t = gettext.GNUTranslations(fh)
    k, v = next(iter(extra.items()))
    assert t.gettext(k) == v, domain


def set_key(text, key, value):
    """Sets key in the [Desktop Entry] group only."""
    start = text.index('[' + ('Desktop Entry' if '[Desktop Entry]' in text else text.split('[', 1)[1].split(']')[0]) + ']')
    lead, text = text[:start], text[start:]
    head, sep, rest = text.partition('\n[')
    head = re.sub(rf'^{re.escape(key)}=.*\n?', '', head, flags=re.M).rstrip('\n')
    return lead + f'{head}\n{key}={value}\n' + (f'{sep}{rest}' if sep else '')


missing = []
for name, fa in CATEGORIES.items():
    f = Path(f'/usr/share/desktop-directories/xfce-{name}.directory')
    if f.exists():
        put(f, set_key(set_key(f.read_text(), 'Name[fa]', fa), 'Name[fa_IR]', fa))
for name, (fa, en) in APPS.items():
    f = Path(f'/usr/share/applications/{name}.desktop')
    if not f.exists():
        missing.append(name)
        continue
    t = f.read_text()
    for key in ('Name[fa]', 'Name[fa_IR]'):
        t = set_key(t, key, fa)
    if en:
        t = re.sub(r'^Name\[en[^\]]*\]=.*\n', '', t, flags=re.M)
        t = set_key(t, 'Name', en)
    put(f, t)
for name in HIDE:
    f = Path(f'/usr/share/applications/{name}.desktop')
    if f.exists():
        put(f, set_key(f.read_text(), 'NoDisplay', 'true'))
print('Persian strings added;', 'not installed:', ', '.join(missing) or 'none')
