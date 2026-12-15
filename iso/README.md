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

محیط ساخت یک Debian 13 ساده با بسته‌های فهرست‌شده در `Dockerfile` است و روی هر Debian 13 دیگری هم می‌شود آن را ساخت.
