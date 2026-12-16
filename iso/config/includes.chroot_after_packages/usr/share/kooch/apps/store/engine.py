"""Installing, removing and updating. Flathub programs belong to the person and need no password;
Debian packages change the whole computer, so PackageKit asks for the password itself."""
import subprocess
from pathlib import Path

import gi

gi.require_version('Flatpak', '1.0')
gi.require_version('PackageKitGlib', '1.0')
from gi.repository import Flatpak, Gio, GLib  # noqa: E402
from gi.repository import PackageKitGlib as Pk  # noqa: E402

REPO = Path('/etc/flatpak/remotes.d/flathub.flatpakrepo')

missed = False  # KoochOS's own list could not be read the last time


class Cancelled(Exception):
    pass


def user_flatpak():
    inst = Flatpak.Installation.new_user(None)
    if not any(r.get_name() == 'flathub' for r in inst.list_remotes(None)):
        # The address and the signing key come with KoochOS, so every file is checked against that key.
        remote = Flatpak.Remote.new_from_file('flathub', GLib.Bytes.new(REPO.read_bytes()))
        inst.add_remote(remote, True, None)
    return inst


def refresh_flathub(force=False):
    inst = user_flatpak()
    remote = inst.get_remote_by_name('flathub', None)
    stamp = remote.get_appstream_timestamp(None).get_path()
    age = GLib.get_real_time() / 1e6 - Path(stamp).stat().st_mtime if stamp and Path(stamp).exists() else 1e12
    if force or age > 86400:
        inst.update_appstream_sync('flathub', None, None)
        return True
    return False


def installed():
    """{(source, reference)} of everything that is on the computer."""
    out = set()
    try:
        for inst in [user_flatpak()] + list(Flatpak.get_system_installations(None)):
            for ref in inst.list_installed_refs_by_kind(Flatpak.RefKind.APP, None):
                out.add(('flathub', ref.format_ref()))
    except GLib.Error as e:
        print('flatpak:', e.message)
    names = subprocess.run(['dpkg-query', '-W', '-f=${db:Status-Status} ${Package}\n'], capture_output=True, text=True).stdout
    out.update(('debian', line.split()[1]) for line in names.splitlines() if line.startswith('installed '))
    return out


def permissions(ref):
    """What a Flathub program may touch, as short codes; the window turns them into sentences."""
    text = user_flatpak().fetch_remote_metadata_sync('flathub', Flatpak.Ref.parse(ref), None).get_data().decode()
    k = GLib.KeyFile()
    k.load_from_data(text, len(text.encode()), GLib.KeyFileFlags.NONE)

    def values(key):
        try:
            return k.get_string_list('Context', key)
        except GLib.Error:
            return []
    roots = {f.split(':')[0] for f in values('filesystems') if not f.startswith('!')}
    out = []
    if roots & {'host', 'home', '~'}:
        out.append('files')
    elif any(f.startswith('xdg-') and not f.startswith(('xdg-run', 'xdg-config', 'xdg-data')) for f in roots):
        out.append('some-files')
    if 'all' in values('devices'):
        out.append('devices')
    if 'pulseaudio' in values('sockets'):
        out.append('sound')
    if 'network' in values('shared'):
        out.append('network')
    return out


def flatpak_run(inst, setup, progress, cancel):
    tx = Flatpak.Transaction.new_for_installation(inst, cancel)
    done = {'n': 0, 'all': 1}

    def ready(tx):
        done['all'] = max(1, len(tx.get_operations()))
        return True

    def new(tx, op, p):
        p.set_update_frequency(400)
        p.connect('changed', lambda p: progress((done['n'] + p.get_progress() / 100) / done['all']))

    def finished(tx, op, commit, result):
        done['n'] += 1
        progress(done['n'] / done['all'])
    tx.connect('ready', ready)
    tx.connect('new-operation', new)
    tx.connect('operation-done', finished)
    setup(tx)
    tx.run(cancel)


def pk_progress(progress):
    def step(p, kind, *data):
        if kind == Pk.ProgressType.PERCENTAGE and 0 <= p.get_percentage() <= 100:
            progress(p.get_percentage() / 100)
    return step


def quiet(*a):
    pass


def pk_find(task, names, cancel, installed=False):
    flag = Pk.FilterEnum.INSTALLED if installed else Pk.FilterEnum.NOT_INSTALLED
    res = task.resolve(1 << flag | 1 << Pk.FilterEnum.ARCH, names, cancel, quiet)
    return [p.get_id() for p in res.get_package_array()]


def check(res):
    err = res.get_error_code()
    if err:
        if err.get_code() in (Pk.ErrorEnum.NOT_AUTHORIZED, Pk.ErrorEnum.TRANSACTION_CANCELLED):
            raise Cancelled()
        raise RuntimeError(err.get_details())


def install(source, ref, progress, cancel):
    if source == 'flathub':
        flatpak_run(user_flatpak(), lambda tx: tx.add_install('flathub', ref, None), progress, cancel)
        return
    task = Pk.Task()
    ids = pk_find(task, [ref], cancel)
    if not ids:
        raise RuntimeError(f'{ref}: not in the list of packages')
    check(task.install_packages_sync(ids[:1], cancel, pk_progress(progress)))


def remove(source, ref, progress, cancel):
    if source == 'flathub':
        flatpak_run(user_flatpak(), lambda tx: tx.add_uninstall(ref), progress, cancel)
        return
    task = Pk.Task()
    ids = pk_find(task, [ref], cancel, installed=True)
    check(task.remove_packages_sync(ids, True, False, cancel, pk_progress(progress)))


def updates(cancel, strict=False):
    """(system packages, Flathub programs) that have something newer. strict: no internet is an error, not "nothing new"."""
    global missed
    missed = False
    task = Pk.Task()
    try:
        check(task.refresh_cache(False, cancel, quiet))
    except (GLib.Error, RuntimeError) as e:
        why = e.message if isinstance(e, GLib.Error) else str(e)
        # KoochOS's own address may be blocked somewhere; everything that comes from Debian must go on.
        missed = 'kooch-updates' in why and 'debian.org' not in why
        if strict and not missed:
            raise
        print('refresh:', e)
    res = task.get_updates(0, cancel, quiet)
    system = [{'id': p.get_id(), 'name': p.get_name(), 'version': p.get_version(), 'summary': p.get_summary() or '',
               'security': p.get_info() == Pk.InfoEnum.SECURITY} for p in res.get_package_array()]
    apps = [{'id': r.format_ref(), 'name': r.get_appdata_name() or r.get_name(), 'version': r.get_appdata_version() or '', 'summary': '', 'security': False}
            for r in user_flatpak().list_installed_refs_for_update(cancel)]
    return system, apps


def update_all(system, apps, progress, cancel):
    parts = bool(system) + bool(apps)
    if apps:
        def setup(tx):
            for a in apps:
                tx.add_update(a, None, None)
        flatpak_run(user_flatpak(), setup, lambda f: progress(f / parts), cancel)
    if system:
        check(Pk.Task().update_packages_sync(system, cancel, pk_progress(lambda f: progress((bool(apps) + f) / parts))))


def launch(source, ref, desktop):
    if source == 'flathub':
        subprocess.Popen(['flatpak', 'run', ref.split('/')[1]], start_new_session=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return
    # The program's own name first, then whatever launcher its package brought.
    files = subprocess.run(['dpkg-query', '-L', ref], capture_output=True, text=True).stdout.split()
    for name in [desktop + '.desktop'] + [Path(f).name for f in files if f.startswith('/usr/share/applications/') and f.endswith('.desktop')]:
        info = Gio.DesktopAppInfo.new(name)
        if info:
            info.launch([], None)
            return
    raise RuntimeError('no launcher')
