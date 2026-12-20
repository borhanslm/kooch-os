<div align="center">

<img src="docs/screenshots/logo.png" width="112" alt="کوچ">

# کوچ · KoochOS

**سیستم‌عامل لینوکسی برای فارسی‌زبان‌ها؛ برای کسی که از ویندوز می‌آید.**

فارسی در همه‌جا · راست‌به‌چپِ درست · سریع روی لپ‌تاپ‌های ۴ گیگابایتی · بی‌هوش‌مصنوعی و بی‌ردیابی

<img alt="Debian 13" src="https://img.shields.io/badge/Debian-13_trixie-A81D33?style=flat-square&logo=debian&logoColor=fff">
<img alt="KDE Plasma 6" src="https://img.shields.io/badge/KDE_Plasma-6.3-1D99F3?style=flat-square&logo=kde&logoColor=fff">
<img alt="Qt / QML" src="https://img.shields.io/badge/Qt_6-QML-41CD52?style=flat-square&logo=qt&logoColor=fff">
<img alt="Python" src="https://img.shields.io/badge/Python-PyQt6-3776AB?style=flat-square&logo=python&logoColor=fff">
<img alt="License" src="https://img.shields.io/badge/license-GPL--3.0-informational?style=flat-square">
<img alt="Status" src="https://img.shields.io/badge/status-0.9_testing-orange?style=flat-square">

**[دانلود فایل نصب کوچ ۰٫۹ (آزمایشی)](https://github.com/borhanslm/kooch-os/releases/tag/v0.9-test)** · [راهنمای ساخت فلش](docs/TRY_ON_LAPTOP.md) · [گزارش مشکل](https://github.com/borhanslm/kooch-os/issues/new)

برای رایانه‌های ۶۴ بیتی Intel و AMD، هر سه بخش را دانلود و طبق راهنما به یک فایل ISO تبدیل کنید.

<img src="docs/screenshots/menu.jpg" width="100%" alt="میزکار و منوی کوچ">

</div>

<div dir="rtl">

## کوچ چیست؟

کوچ یک توزیع لینوکس بر پایه‌ی **دبیان ۱۳** و **KDE Plasma 6** است که از اول برای فارسی‌زبان‌ها ساخته شده است: از صفحه‌ی نصب تا آخرین پنجره‌ی تنظیمات، فارسی و راست‌به‌چپ است، و هر جا لینوکس سخت بوده، کوچ یک پنجره‌ی ساده با زبان روزمره گذاشته است.

اسمش از «کوچ» آمده: کوچ کردن از ویندوز، بی‌دردسر.

## چه چیزهایی دارد

### فارسی، واقعاً در همه‌جا
- **بیش از ۱۲٬۰۰۰ جمله‌ی تازه** برای برنامه‌های KDE ترجمه شده است، با واژه‌های یکدست («فایل‌ها» نه «دلفین»، «دستگاه» نه «افزاره»). ترجمه‌ها بعد از هر به‌روزرسانی KDE خودکار دوباره اعمال می‌شوند.
- تاریخ شمسی در ساعت، صفحه‌ی قفل و «به‌روزرسانی کوچ».
- صفحه‌کلید فارسی با Alt+Shift به هر ترتیبی که بزنید؛ و صفحه‌ی **«زبان کوچ»** در تنظیمات: فارسی یا انگلیسی برای همه‌جای کامپیوتر، با یک کلیک.

### میزکاری آشنا برای کسی که از ویندوز می‌آید
- منوی کوچ با برنامه‌های سنجاق‌شده، جست‌وجو و حساب‌کتاب (۱۲×۸)، یک دکمه‌ی «خاموش» با خواب و راه‌اندازی دوباره، و «افزودن به میزکار» برای هر برنامه.
- «ظاهر کوچ»: چهار چیدمان میزکار و دو رنگ روشن و تیره، در یک پنجره.
- صفحه‌ی قفل، صفحه‌ی شروع و منوی راه‌اندازیِ خودِ کوچ؛ هیچ نوشته‌ی انگلیسی و صفحه‌ی سیاهی بین روشن کردن و میزکار.

### پنجره‌های ساده به جای فرمان
| پنجره | کار |
|---|---|
| **فروشگاه کوچ** | برنامه‌ها از مخزن دبیان و Flathub، با نام و توضیح فارسی |
| **به‌روزرسانی کوچ** | سیستم، امنیت، برنامه‌ها و درایورها (NVIDIA، Broadcom، Firmware) در یک صفحه؛ به‌روزرسانی‌های خود کوچ امضاشده‌اند |
| **وی‌پی‌ان (فیلترشکن)** | OpenVPN، WireGuard، Cisco AnyConnect، L2TP، SSTP، IKEv2 و **لینک‌های V2Ray** (vless، vmess، trojan، ss، hysteria2) با sing-box؛ هر کدام با یک کلید |
| **اینترنت** | می‌گوید مشکل از مودم است، از اینترنت یا از DNS، و اگر وای‌فای اینترنت نداشت خودش سراغ شبکه‌ی بعدی می‌رود |
| **دکمه‌ی برگشت** | برگشتن کل سیستم به یک روز قبل (عکس‌های Btrfs)، بی‌آنکه فایل‌های شخصی دست بخورند |
| **برنامه‌های ویندوز** | نصب و اجرای exe و msi در فضای بسته، با پیشنهاد نسخه‌ی لینوکسیِ همان برنامه |
| **بررسی سخت‌افزار** | گرافیک، وای‌فای، صدا، دوربین، باتری، خواب… یکی‌یکی، و یک گزارش فارسی |
| **باتری** | سلامت باتری و «محافظت از باتری» (حالت نگه‌داری لپ‌تاپ‌های Lenovo) |
| **ماوس و تاچ‌پد** | سرعت، دست چپ، کشیدن صفحه، اندازه‌ی نشانگر |

### نصب بی‌ترس
- نصب کنار ویندوز با یک دستگیره برای تقسیم جا؛ فایل‌های ویندوز دست نمی‌خورند.
- Secure Boot، و **رمزگذاری کامل دیسک** با صفحه‌ی رمزِ گرافیکی و فارسی.

<table>
<tr>
<td><img src="docs/screenshots/lock-screen.jpg" alt="صفحه‌ی قفل"></td>
<td><img src="docs/screenshots/store.jpg" alt="فروشگاه کوچ"></td>
</tr>
<tr>
<td><img src="docs/screenshots/vpn.jpg" alt="وی‌پی‌ان"></td>
<td><img src="docs/screenshots/install-next-to-windows.jpg" alt="نصب کنار ویندوز"></td>
</tr>
<tr>
<td><img src="docs/screenshots/look.jpg" alt="ظاهر کوچ"></td>
<td><img src="docs/screenshots/battery.jpg" alt="باتری"></td>
</tr>
</table>

## اصول

- **بی هوش مصنوعی و بی ردیابی.** کوچ چیزی را جایی نمی‌فرستد؛ گزارش‌ها فقط روی همان کامپیوتر ساخته می‌شوند.
- **سبک.** حداقل ۴ گیگابایت حافظه؛ برنامه‌های پس‌زمینه‌ای که لازم نیستند روشن نمی‌شوند.
- **دبیانِ واقعی زیرش.** هر چه برای دبیان هست، برای کوچ هم هست.

## وضعیت

نسخه‌ی **۰٫۹** در حال آزمایش روی سخت‌افزار واقعی است. نقشه‌ی راه: [docs/ROADMAP.md](docs/ROADMAP.md) · سند محصول: [docs/SPEC.md](docs/SPEC.md)

به‌روزرسانی‌های کوچ از مخزن امضاشده‌ی [kooch-updates](https://github.com/borhanslm/kooch-updates) می‌آیند.

## ساختن تصویر نصب

راهنما در [iso/README.md](iso/README.md) است. کوتاهش: روی دبیان ۱۳ با `live-build`:

```
cd iso && sudo bash build.sh
```

</div>

---

## English

[Download the 0.9 test ISO for x86-64](https://github.com/borhanslm/kooch-os/releases/tag/v0.9-test) · Join all three parts and verify the checksum before use.

**KoochOS** is a Debian 13 + KDE Plasma 6 distribution made for Persian speakers moving from Windows: Persian and right-to-left everywhere, from the installer to the last settings page, and simple windows where Linux used to need a terminal.

- **12,000+ new Persian translations** for KDE applications, re-applied automatically after every KDE update; Jalali dates; one-click Persian/English switch in Settings.
- **Kooch apps:** Store (Debian + Flathub), Update (system, security, drivers; signed Kooch updates), VPN (OpenVPN, WireGuard, Cisco, L2TP, SSTP, IKEv2 and V2Ray links through sing-box), Internet doctor, system restore points (Btrfs), Windows apps (sandboxed Wine), Hardware check, Battery protection, Mouse & touchpad, Look.
- **Installer:** next to Windows, Secure Boot, full-disk encryption with a graphical Persian password screen.
- **Principles:** no AI, no telemetry; runs on 4 GB laptops.

Status: **0.9, testing on real hardware.** Code is GPL-3.0-or-later; the Vazirmatn font is SIL OFL 1.1; sing-box is GPL-3.0 (official release, see `iso/vendor/sing-box.sh`).

## Contributors · مشارکت‌کنندگان

- [Borhan Soleiman Mohammadi](https://github.com/borhanslm) — Creator and maintainer of KoochOS.
- [Codex](https://github.com/codex) — OpenAI coding assistant that helped prepare the 0.9 release, write the download guide and make the build and test scripts portable.

برای مشارکت در آزمایش کوچ، [راهنمای اجرای آزمایشی](docs/TRY_ON_LAPTOP.md) را بخوانید و [مشکل‌های دستگاهتان را گزارش کنید](https://github.com/borhanslm/kooch-os/issues/new).
