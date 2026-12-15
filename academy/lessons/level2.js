// Level 2: the comfortable user.
export default [
  {
    id: 'search',
    level: 2,
    title: 'خواندن و پیدا کردن',
    intro: 'سیستم اتفاق‌ها را در فایل‌هایی به نام گزارش (Log) می‌نویسد. این فایل‌ها بلندند، پس باید بلد باشی فقط قسمت لازم را ببینی.',
    pairs: [['Ctrl+F', 'grep'], ['جست‌وجو در Explorer', 'find']],
    setup: `mkdir -p logs Documents/ghadimi/1398
for i in $(seq 1 200); do
  case $i in 47|112|163) echo "$i ERROR disk is almost full";; *) echo "$i INFO service is running";; esac
done > logs/system.log
echo "رمز گنج: انار" > Documents/ghadimi/1398/ganj.txt`,
    steps: [
      { say: 'فقط چند خط اول `logs/system.log` را ببین.', hint: '`head` یعنی سر فایل.', solution: 'head logs/system.log', check: "cmd '^head .*system.log' && ok" },
      { say: 'حالا ۵ خط آخرش را ببین.', hint: '`tail -n 5` و بعد نام فایل.', solution: 'tail -n 5 logs/system.log', check: "cmd '^tail .*5.*system.log' && ok" },
      { say: 'از بین ۲۰۰ خط، فقط خط‌های `ERROR` را بیرون بکش.', hint: '`grep` اول متن را می‌گیرد، بعد نام فایل را.', solution: 'grep ERROR logs/system.log', check: "cmd 'grep ' && ok && out ERROR && ! out INFO" },
      { say: 'فایلی به نام `ganj.txt` جایی در خانه‌ات هست. پیدایش کن.', hint: '`find ~ -name ganj.txt`', solution: 'find ~ -name ganj.txt', check: "cmd '^find ' && out 'ganj.txt'" },
      { say: 'داخلش را بخوان.', hint: 'نشانی‌ای را که پیدا شد به `cat` بده. با کلید Tab نشانی کامل می‌شود.', solution: 'cat ~/Documents/ghadimi/1398/ganj.txt', check: 'ok && out انار' },
    ],
    quiz: { q: 'نام فایل یادت نیست، ولی می‌دانی داخلش کلمه‌ی «بیمه» هست. کدام کمک می‌کند؟', options: ['`grep -r بیمه ~`', '`find ~ -name بیمه`', '`head بیمه`'], answer: 0, why: '`grep` داخل فایل‌ها را می‌گردد و `find` نام آن‌ها را. `-r` یعنی پوشه‌های داخلی هم گشته شوند.' },
  },
  {
    id: 'pipes',
    level: 2,
    title: 'وصل کردن دستورها',
    intro: 'قدرت اصلی ترمینال اینجاست: دستورهای کوچک را با لوله (Pipe) یعنی علامت `|` به هم وصل می‌کنی. خروجی هر دستور، ورودی دستور بعدی می‌شود.',
    pairs: [['Sort در Excel', 'sort'], ['Remove Duplicates', 'uniq']],
    setup: 'printf "نان\\nشیر\\nنان\\nپنیر\\nشیر\\nنان\\nچای\\n" > kharid.txt',
    steps: [
      { say: 'فهرست `kharid.txt` را بخوان.', hint: '`cat kharid.txt`', solution: 'cat kharid.txt', check: "cmd '^cat .*kharid.txt' && ok" },
      { say: 'با یک لوله، تعداد خط‌هایش را بشمار.', hint: '`wc -l` خط‌ها را می‌شمارد: `cat kharid.txt | wc -l`', solution: 'cat kharid.txt | wc -l', check: "cmd '[|] *wc +-l' && ok" },
      { say: 'مرتبش کن و تکراری‌ها را حذف کن.', hint: '`uniq` فقط تکراری‌های پشت سر هم را می‌بیند، پس اول `sort` لازم است: `sort kharid.txt | uniq`', solution: 'sort kharid.txt | uniq', check: "cmd 'sort .*([|] *uniq|-u)' && ok && [ \"$(grep -c . <<<\"$OUT\")\" = 4 ]" },
      { say: 'بشمار هر چیز چند بار آمده و پرتکرارترین را بالا بیاور.', hint: 'سه دستور پشت هم: `sort kharid.txt | uniq -c | sort -rn`', solution: 'sort kharid.txt | uniq -c | sort -rn', check: "cmd 'uniq +-c.*[|] *sort' && ok && head -1 <<<\"$OUT\" | grep -q '3 نان'" },
      { say: 'فهرست بدون تکرار را در فایل `tamiz.txt` ذخیره کن.', hint: 'آخر دستور مرحله‌ی سوم، `> tamiz.txt` بگذار.', solution: 'sort kharid.txt | uniq > tamiz.txt', check: '[ "$(sort $H/tamiz.txt 2>/dev/null)" = "$(sort -u $H/kharid.txt)" ]' },
    ],
    quiz: { q: 'در `ls | wc -l` علامت `|` چه کار می‌کند؟', options: ['خروجی `ls` را در فایل می‌نویسد', 'خروجی `ls` را به `wc` می‌دهد', 'دو دستور را بی‌ارتباط اجرا می‌کند'], answer: 1, why: 'پس نتیجه، تعداد چیزهای داخل پوشه است.' },
  },
  {
    id: 'permissions',
    level: 2,
    title: 'چه کسی اجازه دارد؟',
    intro: 'هر فایل سه نوع دسترسی (Permission) دارد: خواندن `r`، نوشتن `w` و اجرا `x`. این سه برای صاحب فایل، گروه و بقیه جدا تعیین می‌شوند. اسکریپتی که تازه می‌سازی هم تا اجازه‌ی اجرا ندهی، با نامش اجرا نمی‌شود.',
    pairs: [['Properties > Security', 'ls -l'], ['پسوند exe', 'دسترسی x']],
    setup: 'printf "#!/bin/bash\\necho \\"سلام از اسکریپت!\\"\\n" > salam.sh; echo "1234" > ramz.txt; chmod 644 salam.sh ramz.txt',
    steps: [
      { say: 'فایل‌ها را با جزئیات ببین.', hint: '`ls -l`. ستون اول دسترسی‌هاست.', solution: 'ls -l', check: "cmd '^ls .*-[a-zA-Z]*l' && ok" },
      { say: 'سعی کن `salam.sh` را اجرا کنی. قرار است خطا بدهد.', hint: 'برای اجرای فایل همین پوشه `./` لازم است: `./salam.sh`', solution: './salam.sh', check: "cmd 'salam.sh' && [ \"$RC\" = 126 ]" },
      { say: 'اجازه‌ی اجرا را به آن بده.', hint: '`chmod +x salam.sh`', solution: 'chmod +x salam.sh', check: '[ -x $H/salam.sh ]' },
      { say: 'دوباره اجرایش کن.', hint: '`./salam.sh`', solution: './salam.sh', check: "cmd 'salam.sh' && ok && out 'سلام از اسکریپت'" },
      { say: 'کاری کن که `ramz.txt` را فقط خودت بتوانی بخوانی و بنویسی.', hint: 'خواندن ۴ است و نوشتن ۲، جمعشان ۶. بقیه صفر: `chmod 600 ramz.txt`', solution: 'chmod 600 ramz.txt', check: '[ "$(stat -c %a $H/ramz.txt)" = 600 ]' },
    ],
    quiz: { q: 'دسترسی `-rw-r--r--` یعنی چه؟', options: ['همه می‌توانند بنویسند', 'هیچ‌کس نمی‌تواند بخواند', 'صاحبش می‌خواند و می‌نویسد، بقیه فقط می‌خوانند'], answer: 2, why: 'بعد از خط اول، سه حرف برای صاحب فایل، سه حرف برای گروه و سه حرف برای بقیه است.' },
  },
  {
    id: 'processes',
    level: 2,
    title: 'برنامه‌های در حال اجرا',
    intro: 'به هر برنامه‌ی در حال اجرا پردازه (Process) می‌گویند. اینجا با `sleep` تمرین می‌کنیم که فقط چند ثانیه منتظر می‌ماند.',
    pairs: [['End task', 'kill'], ['بستن برنامه‌ی گیرکرده', 'Ctrl+C']],
    steps: [
      { say: '`sleep 900` را اجرا کن. ترمینال منتظر می‌ماند. با Ctrl+C یا دکمه‌ی «توقف» آزادش کن.', hint: 'اول `sleep 900` و Enter، بعد Ctrl+C.', solution: 'sleep 900', interrupt: true, check: "cmd '^sleep ' && [ \"$RC\" = 130 ]" },
      { say: '`sleep 500` را در پس‌زمینه اجرا کن تا ترمینال آزاد بماند.', hint: 'آخر دستور `&` بگذار.', solution: 'sleep 500 &', check: "running 'sleep 500'" },
      { say: 'کارهای پس‌زمینه را ببین.', hint: '`jobs`', solution: 'jobs', check: "cmd '^jobs' && out Running" },
      { say: 'کار شماره‌ی ۱ را ببند.', hint: 'شماره‌ی کار با `%` می‌آید: `kill %1`', solution: 'kill %1', check: "! running 'sleep 500'" },
    ],
    quiz: { q: 'برنامه‌ای در ترمینال گیر کرده است. اول چه می‌کنی؟', options: ['کامپیوتر را خاموش می‌کنم', 'Ctrl+C می‌زنم', 'ترمینال را دوباره نصب می‌کنم'], answer: 1, why: 'Ctrl+C از برنامه می‌خواهد همان لحظه تمام شود.' },
  },
];
