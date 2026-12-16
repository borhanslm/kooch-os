#!/usr/bin/python3
"""Automatic switch. Runs as a service only when the user turned it on.

NetworkManager itself asks a Debian server now and then whether the internet answers (90-kooch-switch.conf). It already
prefers a cable or a phone that works over one that does not. What it never does is leave a Wi-Fi that is connected but
has no internet: that is the work of this program. It sleeps until NetworkManager reports a change.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import net  # noqa: E402
from gi.repository import Gio, GLib  # noqa: E402

PATIENCE, REST = 25, 600   # seconds without internet before leaving; seconds before a failed network is tried again
NONE, PORTAL, LIMITED, FULL = 1, 2, 3, 4
bus = Gio.bus_get_sync(Gio.BusType.SYSTEM)
failed = {}
waiting = None


def say(text):
    print(text, flush=True)


def call(method):
    return bus.call_sync('org.freedesktop.NetworkManager', '/org/freedesktop/NetworkManager', 'org.freedesktop.NetworkManager', method, None, None, Gio.DBusCallFlags.NONE, 30000, None).unpack()[0]


def consider():
    """Called some time after the internet went away."""
    global waiting
    waiting = None
    now = net.active()
    if not now or not now['wifi']:
        return False
    if call('CheckConnectivity') in (FULL, PORTAL):  # a log-in page is for the user to fill in
        return False
    failed[now['uuid']] = time.monotonic()
    others = [x for x in net.saved() if x['signal'] > 0 and x['uuid'] != now['uuid'] and time.monotonic() - failed.get(x['uuid'], -REST) >= REST]
    if not others:
        say('no other known network in reach')
        later(60)
        return False
    for x in others:
        say(f'no internet, trying another network ({x["signal"]}%)')
        if net.nm('connection', 'up', 'uuid', x['uuid'], wait=60).returncode == 0:
            time.sleep(3)
            if call('CheckConnectivity') == FULL:
                say('the internet works here')
                return False
        failed[x['uuid']] = time.monotonic()
    say('none of them has internet; back to the first')
    net.nm('connection', 'up', 'uuid', now['uuid'], wait=60)
    later(120)
    return False


def later(seconds):
    global waiting
    if waiting is None:
        waiting = GLib.timeout_add_seconds(seconds, consider)


def noticed(_bus, _sender, _path, _iface, _signal, args):
    global waiting
    state = args.unpack()[1].get('Connectivity')
    if state in (NONE, LIMITED):
        later(PATIENCE)
    elif state in (FULL, PORTAL) and waiting is not None:
        GLib.source_remove(waiting)
        waiting = None


bus.signal_subscribe('org.freedesktop.NetworkManager', 'org.freedesktop.DBus.Properties', 'PropertiesChanged', '/org/freedesktop/NetworkManager', 'org.freedesktop.NetworkManager', Gio.DBusSignalFlags.NONE, noticed)
if call('CheckConnectivity') in (NONE, LIMITED):
    later(PATIENCE)
GLib.MainLoop().run()
