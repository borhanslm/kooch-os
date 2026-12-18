"""Plain words for the pages that still belong to the Calamares engine (disk choice, questions, errors).

Usage: words.py <lang folder of the Calamares source> <output folder>
Writes calamares_fa.ts and calamares_en.ts; the build turns them into .qm files, which Calamares
prefers over its own when they are in /usr/share/calamares/lang.
"""
import sys
import xml.etree.ElementTree as E

P, V, C, G = 'ChoicePage', 'Calamares::ViewManager', 'Config', 'PartitionViewStep'
REVIEW = 'What would you like to do?<br/>You will be able to review and confirm your choices before any change is made to the storage device.'
ERASE = ('<strong>فقط کوچ باشد</strong><br/>همه‌ی این دیسک، با ویندوز و همه‌ی فایل‌هایش، <font color="#ff9c94">پاک می‌شود</font>.',
         '<strong>Only KoochOS</strong><br/>This whole disk, with Windows and every file on it, will be <font color="#ff9c94">erased</font>.')
BESIDE = ('<strong>کوچ کنار سیستم فعلی</strong><br/>ویندوز و فایل‌ها می‌مانند. بخشی از جای خالی دیسک به %1 می‌رسد و موقع روشن شدن انتخاب می‌کنید کدام بالا بیاید.',
          '<strong>KoochOS next to the current system</strong><br/>Windows and your files stay. Part of the free space goes to %1, and you choose between them at start-up.')
REPLACE = ('<strong>جای یکی از بخش‌های دیسک</strong><br/>فقط بخشی که انتخاب می‌کنید پاک می‌شود و %1 جای آن می‌نشیند.',
           '<strong>In place of one partition</strong><br/>Only the partition you choose is erased, and %1 takes its place.')

# (context, English source): (Persian, English or None to keep it). Keep every %1, %2: the engine fills them in order.
# Sentences whose Persian may leave out a %N: the window title says «کوچ», not the Latin product name.
DROP = {('CalamaresWindow', '%1 Installer')}

WORDS = {
    ('CalamaresWindow', '%1 Installer'): ('نصب کوچ', None),
    (P, 'Select storage de&vice:'): ('کوچ کجا نصب شود؟', 'Where should KoochOS go?'),
    (P, 'Current:'): ('الان:', 'Now:'),
    (P, 'After:'): ('بعد از نصب:', 'After installing:'),
    (P, 'Reuse %1 as home partition for %2'): ('پوشه‌های شخصی روی %1 بمانند و در %2 استفاده شوند', 'Keep the personal folders on %1 and use them in %2'),
    (P, '<strong>Select a partition to shrink, then drag the bottom bar to resize</strong>'):
        ('<strong>دستگیره‌ی سفید را بکشید تا سهم هر سیستم معلوم شود.</strong>',
         '<strong>Drag the white handle to share the space.</strong>'),
    (P, '%1 will be shrunk to %2MiB and a new %3MiB partition will be created for %4.'):
        ('برای \u2068%1\u2069: %2 گیگابایت، برای \u2068%4\u2069: %3 گیگابایت', '%1 keeps %2 GB, %4 gets %3 GB'),
    (P, '<strong>Select a partition to install on</strong>'): ('<strong>بخشی را که باید پاک شود انتخاب کنید.</strong>', '<strong>Choose the partition to erase.</strong>'),
    (P, 'An EFI system partition cannot be found anywhere on this system. Please go back and use manual partitioning to set up %1.'):
        ('بخش راه‌انداز (EFI) روی این کامپیوتر پیدا نشد. «تقسیم دستی» را انتخاب کنید و برای %1 یکی بسازید.', None),
    (P, 'The EFI system partition at %1 will be used for starting %2.'): ('راه‌انداز \u2068%2\u2069 در \u2068%1\u2069 نصب می‌شود.', '%2 starts from the EFI partition %1.'),
    (P, 'EFI system partition:'): ('بخش راه‌انداز (EFI):', None),
    (P, 'This storage device does not seem to have an operating system on it. ' + REVIEW):
        ('روی این دیسک سیستم‌عاملی پیدا نشد. یکی را انتخاب کنید.', 'No operating system was found on this disk. Choose one.'),
    (P, 'This storage device has %1 on it. ' + REVIEW): ('روی این دیسک %1 هست. یکی را انتخاب کنید.', 'This disk has %1 on it. Choose one.'),
    (P, 'This storage device already has an operating system on it. ' + REVIEW):
        ('روی این دیسک یک سیستم‌عامل هست. یکی را انتخاب کنید.', 'This disk already has an operating system. Choose one.'),
    (P, 'This storage device has multiple operating systems on it. ' + REVIEW):
        ('روی این دیسک چند سیستم‌عامل هست. یکی را انتخاب کنید.', 'This disk has several operating systems. Choose one.'),
    (P, '<strong>Erase disk</strong><br/>This will <font color="red">delete</font> all data currently present on the selected storage device.'): ERASE,
    (P, '<strong>Install alongside</strong><br/>The installer will shrink a partition to make room for %1.'): BESIDE,
    (P, '<strong>Replace a partition</strong><br/>Replaces a partition with %1.'): REPLACE,
    (P, '<strong>Manual partitioning</strong><br/>You can create or resize partitions yourself.'):
        ('<strong>تقسیم دستی</strong><br/>برای کسانی که می‌دانند پارتیشن چیست.', '<strong>Manual partitioning</strong><br/>For people who know what a partition is.'),
    (P, 'This storage device already has an operating system on it, but the partition table <strong>%1</strong> is different from the needed <strong>%2</strong>.<br/>'):
        ('روی این دیسک یک سیستم‌عامل هست، ولی چیدمان دیسک <strong>%1</strong> است و این کامپیوتر <strong>%2</strong> می‌خواهد.<br/>', None),
    (P, 'This storage device has one of its partitions <strong>mounted</strong>.'):
        ('یکی از بخش‌های این دیسک <strong>در حال استفاده</strong> است. پنجره‌های فایل را ببندید و نصب را دوباره باز کنید.', None),
    (P, 'No swap'): ('بدون حافظه‌ی کمکی', 'No swap'),
    (P, 'Reuse swap'): ('استفاده از حافظه‌ی کمکی موجود', None),
    (P, 'Swap (no Hibernate)'): ('حافظه‌ی کمکی، بدون خواب عمیق', None),
    (P, 'Swap (with Hibernate)'): ('حافظه‌ی کمکی، با خواب عمیق', None),
    (P, 'Swap to file'): ('حافظه‌ی کمکی در یک فایل', None),
    (P, 'Bootloader location:'): ('محل راه‌انداز:', None),
    ('EncryptWidget', 'En&crypt system'): ('دیسک را رمزنگاری کن (بدون رمز، حتی با بیرون آوردن دیسک هم فایل‌ها خوانده نمی‌شوند)', 'Encrypt the disk (files stay unreadable without the password, even if the disk is taken out)'),
    ('EncryptWidget', 'Passphrase'): ('رمز دیسک', 'Disk password'),
    ('EncryptWidget', 'Confirm passphrase'): ('تکرار رمز دیسک', 'Repeat disk password'),
    ('EncryptWidget', 'Please enter the same passphrase in both boxes.'): ('رمز دو خانه یکی نیست.', 'The two passwords do not match.'),
    ('EncryptWidget', 'Password must be a minimum of %1 characters.'): ('رمز باید دست‌کم %1 نویسه باشد.', None),
    (V, 'Continue with Installation?'): ('نصب شروع شود؟', 'Start installing?'),
    (V, 'The %1 installer is about to make changes to your disk in order to install %2.<br/><strong>You will not be able to undo these changes.</strong>'):
        ('نصب‌کننده‌ی %1 از اینجا دیسک را عوض می‌کند تا %2 نصب شود.<br/><strong>این کار برگشت ندارد.</strong>', 'From here the %1 installer changes the disk to install %2.<br/><strong>This cannot be undone.</strong>'),
    (V, '&Install Now'): ('نصب کوچ', 'Install KoochOS'),
    (V, 'Go &Back'): ('برگشت', 'Back'),
    (V, '&Cancel'): ('انصراف', 'Cancel'),
    (V, '&Yes'): ('بله', 'Yes'),
    (V, '&No'): ('نه', 'No'),
    (V, '&Close'): ('بستن', 'Close'),
    (V, 'Cancel Installation?'): ('از نصب بیرون می‌روید؟', 'Leave the installer?'),
    (V, 'Do you really want to cancel the current install process?\nThe installer will quit and all changes will be lost.'):
        ('جواب‌هایی که داده‌اید نگه داشته نمی‌شود. هنوز چیزی روی دیسک عوض نشده است.', 'Your answers will not be kept. Nothing on the disk has changed yet.'),
    (V, 'Installation Failed'): ('نصب کامل نشد', 'The installation did not finish'),
    (C, 'Installation Failed'): ('نصب کامل نشد', 'The installation did not finish'),
    (C, 'Set timezone to %1.'): ('ساعت: %1', 'Clock: %1'),
    (C, 'The system language will be set to %1.'): ('زبان: %1', 'Language: %1'),
    (C, 'The numbers and dates locale will be set to %1.'): ('تاریخ و عددها: %1', 'Dates and numbers: %1'),
    (C, 'Your username is too long.'): ('این نام بلند است. کوتاه‌ترش کنید.', 'This name is too long.'),
    (C, 'Your username must start with a lowercase letter or underscore.'): ('نام ورود باید با حرف کوچک انگلیسی شروع شود.', 'Start with a lowercase letter.'),
    (C, 'Only lowercase letters, numbers, underscore and hyphen are allowed.'): ('فقط حروف کوچک انگلیسی، عدد، خط تیره و زیرخط.', 'Use only lowercase letters, numbers, - and _.'),
    (C, "'%1' is not allowed as username."): ('«%1» را خود سیستم استفاده می‌کند. نام دیگری بنویسید.', '“%1” is used by the system. Choose another name.'),
    (G, 'Gathering system information…'): ('دیسک‌ها بررسی می‌شوند…', 'Looking at the disks…'),
    (G, 'Partitions'): ('دیسک', 'Disk'),
    (G, 'Install %1 <strong>alongside</strong> another operating system'): ('نصب %1 <strong>کنار</strong> سیستم فعلی', None),
    (G, '<strong>Erase</strong> disk and install %1'): ('<strong>پاک کردن</strong> دیسک و نصب %1', None),
    (G, '<strong>Replace</strong> a partition with %1'): ('<strong>جایگزین کردن</strong> یک بخش با %1', None),
    (G, '<strong>Manual</strong> partitioning'): ('<strong>تقسیم دستی</strong>', None),
    (G, 'Install %1 <strong>alongside</strong> another operating system on disk <strong>%2</strong> (%3)'):
        ('%1 <strong>کنار</strong> سیستم فعلی نصب می‌شود؛ روی دیسک %2 (%3).', '%1 will be installed <strong>next to</strong> the current system on disk %2 (%3).'),
    (G, '<strong>Erase</strong> disk <strong>%2</strong> (%3) and install %1'):
        ('%1 نصب می‌شود و <strong>همه‌ی دیسک %2 (%3) پاک می‌شود.</strong>', '%1 will be installed and <strong>the whole disk %2 (%3) will be erased.</strong>'),
    (G, '<strong>Replace</strong> a partition on disk <strong>%2</strong> (%3) with %1'):
        ('%1 جای یک بخش از دیسک %2 (%3) می‌نشیند و <strong>همان بخش پاک می‌شود.</strong>', '%1 takes the place of a partition on disk %2 (%3), and <strong>that partition will be erased.</strong>'),
    (G, '<strong>Manual</strong> partitioning on disk <strong>%1</strong> (%2)'): ('<strong>تقسیم دستی</strong> روی دیسک %1 (%2)', None),
    (G, 'Create a swap file.'): ('ساختن حافظه‌ی کمکی.', None),
    (G, 'No partitions will be changed.'): ('هیچ بخشی عوض نمی‌شود.', None),
    (G, 'There are no partitions to install on.'): ('دیسکی برای نصب پیدا نشد.', 'No disk was found to install on.'),
    ('GeneralRequirements', 'There is not enough drive space. At least %1 GiB is required.'):
        ('<b>دیسک جای کافی ندارد.</b> کوچ دست‌کم %1 گیگابایت جا می‌خواهد.', '<b>There is not enough disk space.</b> KoochOS needs at least %1 GiB.'),
    ('GeneralRequirements', 'The system does not have enough working memory. At least %1 GiB is required.'):
        ('<b>حافظه‌ی این کامپیوتر کم است.</b> کوچ دست‌کم %1 گیگابایت رم می‌خواهد.', '<b>This computer has too little memory.</b> KoochOS needs at least %1 GiB.'),
    ('GeneralRequirements', 'The system is not plugged in to a power source.'):
        ('<b>لپ‌تاپ به برق وصل نیست.</b> پیش از ادامه آن را به برق بزنید.', '<b>The laptop is not plugged in.</b> Connect the charger before you continue.'),
    ('GeneralRequirements', 'The installer is not running with administrator rights.'):
        ('نصب‌کننده دسترسی مدیر ندارد. آن را از آیکون «نصب کوچ» باز کنید.', 'The installer needs administrator rights. Open it from the “Install KoochOS” icon.'),
    ('QObject', 'Unpartitioned space or unknown partition table'): ('جای خالی', 'Empty space'),
    ('PartitionLabelsView', 'Root'): ('کوچ', 'KoochOS'),
    ('PartitionLabelsView', 'Home'): ('پوشه‌های شخصی', None),
    ('PartitionLabelsView', 'EFI system'): ('راه‌انداز', None),
    ('PartitionLabelsView', 'Swap'): ('حافظه‌ی کمکی', None),
    ('PartitionLabelsView', 'New partition for %1'): ('جای تازه برای %1', None),
    ('PartitionLabelsView', 'New partition'): ('بخش تازه', None),
    ('ScanningDialog', 'Scanning storage devices…'): ('دیسک‌ها بررسی می‌شوند…', 'Looking at the disks…'),
    ('ScanningDialog', 'Partitioning…'): ('آماده کردن دیسک…', None),
    ('LocaleQmlViewStep', 'Location'): ('شهر و زبان', 'City and language'),
    ('InitramfsJob', 'Creating initramfs…'): ('آماده کردن برای روشن شدن…', 'Getting ready to start up…'),
    ('UmountJob', 'Unmounting file systems…'): ('تمام کردن کار دیسک…', 'Finishing with the disk…'),
    ('Calamares::ProcessJob', 'Running command %1 in target system…'): ('تنظیم سیستم… (%1)', None),
    ('Calamares::ProcessJob', 'Running command %1…'): ('تنظیم سیستم… (%1)', None),
    ('FillGlobalStorageJob', 'Install %1 on <strong>new</strong> %2 system partition'): ('نصب %1 روی بخش <strong>تازه</strong> از نوع %2', None),
    ('FillGlobalStorageJob', 'Install %1 on <strong>new</strong> %2 system partition with features <em>%3</em>'): ('نصب %1 روی بخش <strong>تازه</strong> از نوع %2 با ویژگی‌های <em>%3</em>', None),
    ('FillGlobalStorageJob', 'Set up <strong>new</strong> %2 partition with mount point <strong>%1</strong>%3'): ('ساختن بخش <strong>تازه</strong> از نوع %2 برای <strong>%1</strong>%3', None),
    ('FillGlobalStorageJob', 'Set up <strong>new</strong> %2 partition with mount point <strong>%1</strong> and features <em>%3</em>'): ('ساختن بخش <strong>تازه</strong> از نوع %2 برای <strong>%1</strong> با ویژگی‌های <em>%3</em>', None),
    ('FillGlobalStorageJob', 'Install %2 on %3 system partition <strong>%1</strong>'): ('نصب %2 روی بخش <strong>%1</strong> از نوع %3', None),
    ('FillGlobalStorageJob', 'Set up %3 partition <strong>%1</strong> with mount point <strong>%2</strong>%4…'): ('استفاده از بخش <strong>%1</strong> از نوع %3 برای <strong>%2</strong>%4', None),
    ('FillGlobalStorageJob', 'Install boot loader on <strong>%1</strong>…'): ('نصب راه‌انداز روی <strong>%1</strong>', None),
}


def holes(s):
    return sorted(set(c for a, c in zip(s, s[1:]) if a == '%' and c.isdigit()))


src, out = sys.argv[1:]
for lang, pick in (('fa', 0), ('en', 1)):
    tree = E.parse(f'{src}/calamares_{lang}.ts')
    left = dict(WORDS)
    for ctx in tree.getroot().findall('context'):
        for m in ctx.findall('message'):
            key = (ctx.find('name').text, m.find('source').text or '')
            if key not in WORDS:
                continue
            left.pop(key, None)
            new = WORDS[key][pick]
            if new is None:
                continue
            assert key in DROP or holes(new) == holes(key[1]), f'placeholders differ: {key}'
            t = m.find('translation')
            t.text = new
            t.attrib.pop('type', None)
    # A missing sentence means the engine changed: stop the build instead of showing old words.
    assert not left, f'not in calamares_{lang}.ts: {list(left)}'
    if lang == 'fa':
        # Qt asks for this word to decide where the side panel and the labels go.
        for name in ('QGuiApplication', 'QApplication'):
            ctx = E.SubElement(tree.getroot(), 'context')
            E.SubElement(ctx, 'name').text = name
            m = E.SubElement(ctx, 'message')
            E.SubElement(m, 'source').text = 'QT_LAYOUT_DIRECTION'
            E.SubElement(m, 'translation').text = 'RTL'
    tree.write(f'{out}/calamares_{lang}.ts', encoding='utf-8', xml_declaration=True)
