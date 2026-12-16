# ساخت و آزمایش ISO

همه‌ی کار داخل یک لینوکس WSL به نام `kooch-build` انجام می‌شود که روی درایو F است. هیچ فایل پروژه‌ای روی C نوشته نمی‌شود.

| جا | محتوا |
|---|---|
| `F:\kooch\wsl` | محیط ساخت، فایل‌های موقت و حافظه‌ی نهان بسته‌ها |
| `F:\kooch\out` | ISO، فهرست بسته‌ها، گزارش ساخت و عکس‌های آزمایش |

ساخت:

```powershell
wsl -d kooch-build -u root -- bash /mnt/d/kooch-os/iso/build.sh
```

آزمایش در ماشین مجازی (رم به مگابایت و تعداد هسته):

```powershell
wsl -d kooch-build -u root -- node /mnt/d/kooch-os/iso/test-vm.mjs 2048 2
```

امتحان کردن مثل یک کامپیوتر جدا، در یک پنجره‌ی ویندوز (با دیسک مجازی خودش؛ `new` دیسک را از نو خالی می‌کند):

```powershell
wsl -d kooch-build -u root -- bash /mnt/d/kooch-os/iso/try.sh
```

## نصب‌کننده

موتور Calamares است و صفحه‌ها مال خود ماست: `config/includes.chroot_after_packages/etc/calamares/branding/kooch/*.qml`. صفحه‌ی دیسک در خود موتور است؛ متن‌هایش در `installer/words.py` و ظاهرش در `stylesheet.qss` عوض می‌شود. فهرست شهرها با `installer/cities.py` ساخته می‌شود. `installer/fake-windows.sh` دیسکی شبیه کامپیوتر ویندوزی می‌سازد تا نصب کنار ویندوز آزمایش شود.

## صفحه‌ی ورود

`usr/bin/kooch-greeter`. اگر با خطا بسته شود، `kooch-greeter-session` صفحه‌ی ساده‌ی GTK را باز می‌کند. دیدنش بدون خروج از حساب: `kooch-greeter --demo` (رمز: kooch).

محیط ساخت یک Debian 13 ساده با بسته‌های فهرست‌شده در `Dockerfile` است و روی هر Debian 13 دیگری هم می‌شود آن را ساخت.
