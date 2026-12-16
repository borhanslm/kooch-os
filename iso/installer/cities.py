# zone | city fa | city en | country fa | country en
L='''Asia/Tehran|ایران|Iran|تهران و همه‌ی شهرها|Tehran and every city
Asia/Kabul|کابل|Kabul|افغانستان|Afghanistan
Asia/Dushanbe|دوشنبه|Dushanbe|تاجیکستان|Tajikistan
Asia/Dubai|دبی|Dubai|امارات|UAE
Europe/Istanbul|استانبول|Istanbul|ترکیه|Turkey
Europe/Berlin|برلین|Berlin|آلمان|Germany
Europe/London|لندن|London|بریتانیا|United Kingdom
America/Toronto|تورنتو|Toronto|کانادا|Canada
America/Los_Angeles|لس‌آنجلس|Los Angeles|آمریکا|United States
America/New_York|نیویورک|New York|آمریکا|United States
America/Vancouver|ونکوور|Vancouver|کانادا|Canada
Europe/Stockholm|استکهلم|Stockholm|سوئد|Sweden
Europe/Paris|پاریس|Paris|فرانسه|France
Europe/Amsterdam|آمستردام|Amsterdam|هلند|Netherlands
Europe/Vienna|وین|Vienna|اتریش|Austria
Australia/Sydney|سیدنی|Sydney|استرالیا|Australia
Australia/Melbourne|ملبورن|Melbourne|استرالیا|Australia
Asia/Tashkent|تاشکند|Tashkent|ازبکستان|Uzbekistan
Asia/Samarkand|سمرقند|Samarkand|ازبکستان|Uzbekistan
Asia/Baghdad|بغداد|Baghdad|عراق|Iraq
Asia/Qatar|دوحه|Doha|قطر|Qatar
Asia/Kuwait|کویت|Kuwait City|کویت|Kuwait
Asia/Muscat|مسقط|Muscat|عمان|Oman
Asia/Bahrain|منامه|Manama|بحرین|Bahrain
Asia/Riyadh|ریاض|Riyadh|عربستان|Saudi Arabia
Asia/Yerevan|ایروان|Yerevan|ارمنستان|Armenia
Asia/Tbilisi|تفلیس|Tbilisi|گرجستان|Georgia
Asia/Baku|باکو|Baku|آذربایجان|Azerbaijan
Asia/Ashgabat|عشق‌آباد|Ashgabat|ترکمنستان|Turkmenistan
Asia/Karachi|کراچی|Karachi|پاکستان|Pakistan
Asia/Kolkata|دهلی|Delhi|هند|India
Asia/Kuala_Lumpur|کوالالامپور|Kuala Lumpur|مالزی|Malaysia
Asia/Singapore|سنگاپور|Singapore|سنگاپور|Singapore
Asia/Bangkok|بانکوک|Bangkok|تایلند|Thailand
Asia/Shanghai|شانگهای|Shanghai|چین|China
Asia/Tokyo|توکیو|Tokyo|ژاپن|Japan
Asia/Seoul|سئول|Seoul|کره‌ی جنوبی|South Korea
Asia/Beirut|بیروت|Beirut|لبنان|Lebanon
Asia/Damascus|دمشق|Damascus|سوریه|Syria
Europe/Moscow|مسکو|Moscow|روسیه|Russia
Europe/Oslo|اسلو|Oslo|نروژ|Norway
Europe/Copenhagen|کپنهاگ|Copenhagen|دانمارک|Denmark
Europe/Helsinki|هلسینکی|Helsinki|فنلاند|Finland
Europe/Zurich|زوریخ|Zurich|سوئیس|Switzerland
Europe/Brussels|بروکسل|Brussels|بلژیک|Belgium
Europe/Rome|رم|Rome|ایتالیا|Italy
Europe/Madrid|مادرید|Madrid|اسپانیا|Spain
Europe/Lisbon|لیسبون|Lisbon|پرتغال|Portugal
Europe/Dublin|دوبلین|Dublin|ایرلند|Ireland
Europe/Athens|آتن|Athens|یونان|Greece
Europe/Warsaw|ورشو|Warsaw|لهستان|Poland
Europe/Prague|پراگ|Prague|چک|Czechia
Europe/Budapest|بوداپست|Budapest|مجارستان|Hungary
Europe/Bucharest|بخارست|Bucharest|رومانی|Romania
Europe/Kyiv|کی‌یف|Kyiv|اوکراین|Ukraine
America/Chicago|شیکاگو|Chicago|آمریکا، هیوستون و دالاس هم|United States, also Houston and Dallas
America/Denver|دنور|Denver|آمریکا|United States
America/Edmonton|ادمونتون|Edmonton|کانادا، کلگری هم|Canada, also Calgary
America/Winnipeg|وینیپگ|Winnipeg|کانادا|Canada
America/Halifax|هلیفکس|Halifax|کانادا|Canada
America/Sao_Paulo|سائوپائولو|Sao Paulo|برزیل|Brazil
Australia/Perth|پرت|Perth|استرالیا|Australia
Australia/Brisbane|بریزبن|Brisbane|استرالیا|Australia
Australia/Adelaide|آدلاید|Adelaide|استرالیا|Australia
Pacific/Auckland|اوکلند|Auckland|نیوزیلند|New Zealand
Africa/Cairo|قاهره|Cairo|مصر|Egypt
Africa/Johannesburg|ژوهانسبورگ|Johannesburg|آفریقای جنوبی|South Africa'''
import sys,json
zones=sorted(l.split('\t')[2].strip() for l in open(sys.argv[1]) if l[0]!='#')
rows=[l.split('|') for l in L.split('\n')]
bad=[r[0] for r in rows if r[0] not in zones]; assert not bad, bad
assert all(len(r)==5 for r in rows)
rest=[z for z in zones if z not in {r[0] for r in rows}]
open(sys.argv[2],'w',encoding='utf-8',newline='\n').write('''.pragma library
// Cities Persian speakers live in, nearest first; every other time zone is found by its English name.
// [zone, Persian, English, Persian country, English country]
const main = [
'''+',\n'.join('    '+json.dumps(r,ensure_ascii=False) for r in rows)+'''
]
const rest = "'''+' '.join(rest)+'''".split(" ")

function plain(s) { return s.toLowerCase().replace(/[\\u200c_\\s]+/g, "").replace(/ي/g, "ی").replace(/ك/g, "ک").replace(/آ/g, "ا") }

function name(zone, fa) {
    const r = main.find(r => r[0] === zone)
    return r ? (fa ? r[1] : r[2]) : zone
}

// Typed text may be in either language. Without text: the chosen city, if it is an unusual one, then the main list.
function find(text, chosen, fa) {
    const q = plain(text)
    const card = r => ({ zone: r[0], city: fa ? r[1] : r[2], country: fa ? r[3] : r[4] })
    const other = z => ({ zone: z, city: z.slice(z.lastIndexOf("/") + 1).replace(/_/g, " "), country: z.slice(0, z.lastIndexOf("/")).replace(/_/g, " ") })
    if (q === "") return (rest.indexOf(chosen) >= 0 ? [other(chosen)] : []).concat(main.map(card))
    // Any Iranian city leads to Iran.
    const iran = q.length > 2 && "اصفهان مشهد شیراز تبریز کرج قم اهواز کرمانشاه ارومیه رشت زاهدان همدان کرمان یزد اردبیل بندرعباس اراک زنجان سنندج قزوین خرماباد گرگان ساری بوشهر بیرجند ایلام شهرکرد سمنان یاسوج کیش tehran isfahan esfahan mashhad shiraz tabriz karaj qom ahvaz kermanshah urmia rasht kerman yazd kish".split(" ").some(c => c.indexOf(q) === 0)
    return main.filter(r => r.some(s => plain(s).indexOf(q) >= 0) || (iran && r[0] === "Asia/Tehran")).map(card)
        .concat(rest.filter(z => plain(z).indexOf(q) >= 0).map(other))
}
''')
print(len(rows),len(rest))
