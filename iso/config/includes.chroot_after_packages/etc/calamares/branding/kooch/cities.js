.pragma library
// Cities Persian speakers live in, nearest first; every other time zone is found by its English name.
// [zone, Persian, English, Persian country, English country]
const main = [
    ["Asia/Tehran", "ایران", "Iran", "تهران و همه‌ی شهرها", "Tehran and every city"],
    ["Asia/Kabul", "کابل", "Kabul", "افغانستان", "Afghanistan"],
    ["Asia/Dushanbe", "دوشنبه", "Dushanbe", "تاجیکستان", "Tajikistan"],
    ["Asia/Dubai", "دبی", "Dubai", "امارات", "UAE"],
    ["Europe/Istanbul", "استانبول", "Istanbul", "ترکیه", "Turkey"],
    ["Europe/Berlin", "برلین", "Berlin", "آلمان", "Germany"],
    ["Europe/London", "لندن", "London", "بریتانیا", "United Kingdom"],
    ["America/Toronto", "تورنتو", "Toronto", "کانادا", "Canada"],
    ["America/Los_Angeles", "لس‌آنجلس", "Los Angeles", "آمریکا", "United States"],
    ["America/New_York", "نیویورک", "New York", "آمریکا", "United States"],
    ["America/Vancouver", "ونکوور", "Vancouver", "کانادا", "Canada"],
    ["Europe/Stockholm", "استکهلم", "Stockholm", "سوئد", "Sweden"],
    ["Europe/Paris", "پاریس", "Paris", "فرانسه", "France"],
    ["Europe/Amsterdam", "آمستردام", "Amsterdam", "هلند", "Netherlands"],
    ["Europe/Vienna", "وین", "Vienna", "اتریش", "Austria"],
    ["Australia/Sydney", "سیدنی", "Sydney", "استرالیا", "Australia"],
    ["Australia/Melbourne", "ملبورن", "Melbourne", "استرالیا", "Australia"],
    ["Asia/Tashkent", "تاشکند", "Tashkent", "ازبکستان", "Uzbekistan"],
    ["Asia/Samarkand", "سمرقند", "Samarkand", "ازبکستان", "Uzbekistan"],
    ["Asia/Baghdad", "بغداد", "Baghdad", "عراق", "Iraq"],
    ["Asia/Qatar", "دوحه", "Doha", "قطر", "Qatar"],
    ["Asia/Kuwait", "کویت", "Kuwait City", "کویت", "Kuwait"],
    ["Asia/Muscat", "مسقط", "Muscat", "عمان", "Oman"],
    ["Asia/Bahrain", "منامه", "Manama", "بحرین", "Bahrain"],
    ["Asia/Riyadh", "ریاض", "Riyadh", "عربستان", "Saudi Arabia"],
    ["Asia/Yerevan", "ایروان", "Yerevan", "ارمنستان", "Armenia"],
    ["Asia/Tbilisi", "تفلیس", "Tbilisi", "گرجستان", "Georgia"],
    ["Asia/Baku", "باکو", "Baku", "آذربایجان", "Azerbaijan"],
    ["Asia/Ashgabat", "عشق‌آباد", "Ashgabat", "ترکمنستان", "Turkmenistan"],
    ["Asia/Karachi", "کراچی", "Karachi", "پاکستان", "Pakistan"],
    ["Asia/Kolkata", "دهلی", "Delhi", "هند", "India"],
    ["Asia/Kuala_Lumpur", "کوالالامپور", "Kuala Lumpur", "مالزی", "Malaysia"],
    ["Asia/Singapore", "سنگاپور", "Singapore", "سنگاپور", "Singapore"],
    ["Asia/Bangkok", "بانکوک", "Bangkok", "تایلند", "Thailand"],
    ["Asia/Shanghai", "شانگهای", "Shanghai", "چین", "China"],
    ["Asia/Tokyo", "توکیو", "Tokyo", "ژاپن", "Japan"],
    ["Asia/Seoul", "سئول", "Seoul", "کره‌ی جنوبی", "South Korea"],
    ["Asia/Beirut", "بیروت", "Beirut", "لبنان", "Lebanon"],
    ["Asia/Damascus", "دمشق", "Damascus", "سوریه", "Syria"],
    ["Europe/Moscow", "مسکو", "Moscow", "روسیه", "Russia"],
    ["Europe/Oslo", "اسلو", "Oslo", "نروژ", "Norway"],
    ["Europe/Copenhagen", "کپنهاگ", "Copenhagen", "دانمارک", "Denmark"],
    ["Europe/Helsinki", "هلسینکی", "Helsinki", "فنلاند", "Finland"],
    ["Europe/Zurich", "زوریخ", "Zurich", "سوئیس", "Switzerland"],
    ["Europe/Brussels", "بروکسل", "Brussels", "بلژیک", "Belgium"],
    ["Europe/Rome", "رم", "Rome", "ایتالیا", "Italy"],
    ["Europe/Madrid", "مادرید", "Madrid", "اسپانیا", "Spain"],
    ["Europe/Lisbon", "لیسبون", "Lisbon", "پرتغال", "Portugal"],
    ["Europe/Dublin", "دوبلین", "Dublin", "ایرلند", "Ireland"],
    ["Europe/Athens", "آتن", "Athens", "یونان", "Greece"],
    ["Europe/Warsaw", "ورشو", "Warsaw", "لهستان", "Poland"],
    ["Europe/Prague", "پراگ", "Prague", "چک", "Czechia"],
    ["Europe/Budapest", "بوداپست", "Budapest", "مجارستان", "Hungary"],
    ["Europe/Bucharest", "بخارست", "Bucharest", "رومانی", "Romania"],
    ["Europe/Kyiv", "کی‌یف", "Kyiv", "اوکراین", "Ukraine"],
    ["America/Chicago", "شیکاگو", "Chicago", "آمریکا، هیوستون و دالاس هم", "United States, also Houston and Dallas"],
    ["America/Denver", "دنور", "Denver", "آمریکا", "United States"],
    ["America/Edmonton", "ادمونتون", "Edmonton", "کانادا، کلگری هم", "Canada, also Calgary"],
    ["America/Winnipeg", "وینیپگ", "Winnipeg", "کانادا", "Canada"],
    ["America/Halifax", "هلیفکس", "Halifax", "کانادا", "Canada"],
    ["America/Sao_Paulo", "سائوپائولو", "Sao Paulo", "برزیل", "Brazil"],
    ["Australia/Perth", "پرت", "Perth", "استرالیا", "Australia"],
    ["Australia/Brisbane", "بریزبن", "Brisbane", "استرالیا", "Australia"],
    ["Australia/Adelaide", "آدلاید", "Adelaide", "استرالیا", "Australia"],
    ["Pacific/Auckland", "اوکلند", "Auckland", "نیوزیلند", "New Zealand"],
    ["Africa/Cairo", "قاهره", "Cairo", "مصر", "Egypt"],
    ["Africa/Johannesburg", "ژوهانسبورگ", "Johannesburg", "آفریقای جنوبی", "South Africa"]
]
const rest = "Africa/Abidjan Africa/Accra Africa/Addis_Ababa Africa/Algiers Africa/Asmara Africa/Bamako Africa/Bangui Africa/Banjul Africa/Bissau Africa/Blantyre Africa/Brazzaville Africa/Bujumbura Africa/Casablanca Africa/Ceuta Africa/Conakry Africa/Dakar Africa/Dar_es_Salaam Africa/Djibouti Africa/Douala Africa/El_Aaiun Africa/Freetown Africa/Gaborone Africa/Harare Africa/Juba Africa/Kampala Africa/Khartoum Africa/Kigali Africa/Kinshasa Africa/Lagos Africa/Libreville Africa/Lome Africa/Luanda Africa/Lubumbashi Africa/Lusaka Africa/Malabo Africa/Maputo Africa/Maseru Africa/Mbabane Africa/Mogadishu Africa/Monrovia Africa/Nairobi Africa/Ndjamena Africa/Niamey Africa/Nouakchott Africa/Ouagadougou Africa/Porto-Novo Africa/Sao_Tome Africa/Tripoli Africa/Tunis Africa/Windhoek America/Adak America/Anchorage America/Anguilla America/Antigua America/Araguaina America/Argentina/Buenos_Aires America/Argentina/Catamarca America/Argentina/Cordoba America/Argentina/Jujuy America/Argentina/La_Rioja America/Argentina/Mendoza America/Argentina/Rio_Gallegos America/Argentina/Salta America/Argentina/San_Juan America/Argentina/San_Luis America/Argentina/Tucuman America/Argentina/Ushuaia America/Aruba America/Asuncion America/Atikokan America/Bahia America/Bahia_Banderas America/Barbados America/Belem America/Belize America/Blanc-Sablon America/Boa_Vista America/Bogota America/Boise America/Cambridge_Bay America/Campo_Grande America/Cancun America/Caracas America/Cayenne America/Cayman America/Chihuahua America/Ciudad_Juarez America/Costa_Rica America/Coyhaique America/Creston America/Cuiaba America/Curacao America/Danmarkshavn America/Dawson America/Dawson_Creek America/Detroit America/Dominica America/Eirunepe America/El_Salvador America/Fort_Nelson America/Fortaleza America/Glace_Bay America/Goose_Bay America/Grand_Turk America/Grenada America/Guadeloupe America/Guatemala America/Guayaquil America/Guyana America/Havana America/Hermosillo America/Indiana/Indianapolis America/Indiana/Knox America/Indiana/Marengo America/Indiana/Petersburg America/Indiana/Tell_City America/Indiana/Vevay America/Indiana/Vincennes America/Indiana/Winamac America/Inuvik America/Iqaluit America/Jamaica America/Juneau America/Kentucky/Louisville America/Kentucky/Monticello America/Kralendijk America/La_Paz America/Lima America/Lower_Princes America/Maceio America/Managua America/Manaus America/Marigot America/Martinique America/Matamoros America/Mazatlan America/Menominee America/Merida America/Metlakatla America/Mexico_City America/Miquelon America/Moncton America/Monterrey America/Montevideo America/Montserrat America/Nassau America/Nome America/Noronha America/North_Dakota/Beulah America/North_Dakota/Center America/North_Dakota/New_Salem America/Nuuk America/Ojinaga America/Panama America/Paramaribo America/Phoenix America/Port-au-Prince America/Port_of_Spain America/Porto_Velho America/Puerto_Rico America/Punta_Arenas America/Rankin_Inlet America/Recife America/Regina America/Resolute America/Rio_Branco America/Santarem America/Santiago America/Santo_Domingo America/Scoresbysund America/Sitka America/St_Barthelemy America/St_Johns America/St_Kitts America/St_Lucia America/St_Thomas America/St_Vincent America/Swift_Current America/Tegucigalpa America/Thule America/Tijuana America/Tortola America/Whitehorse America/Yakutat Antarctica/Casey Antarctica/Davis Antarctica/DumontDUrville Antarctica/Macquarie Antarctica/Mawson Antarctica/McMurdo Antarctica/Palmer Antarctica/Rothera Antarctica/Syowa Antarctica/Troll Antarctica/Vostok Arctic/Longyearbyen Asia/Aden Asia/Almaty Asia/Amman Asia/Anadyr Asia/Aqtau Asia/Aqtobe Asia/Atyrau Asia/Barnaul Asia/Bishkek Asia/Brunei Asia/Chita Asia/Colombo Asia/Dhaka Asia/Dili Asia/Famagusta Asia/Gaza Asia/Hebron Asia/Ho_Chi_Minh Asia/Hong_Kong Asia/Hovd Asia/Irkutsk Asia/Jakarta Asia/Jayapura Asia/Jerusalem Asia/Kamchatka Asia/Kathmandu Asia/Khandyga Asia/Krasnoyarsk Asia/Kuching Asia/Macau Asia/Magadan Asia/Makassar Asia/Manila Asia/Nicosia Asia/Novokuznetsk Asia/Novosibirsk Asia/Omsk Asia/Oral Asia/Phnom_Penh Asia/Pontianak Asia/Pyongyang Asia/Qostanay Asia/Qyzylorda Asia/Sakhalin Asia/Srednekolymsk Asia/Taipei Asia/Thimphu Asia/Tomsk Asia/Ulaanbaatar Asia/Urumqi Asia/Ust-Nera Asia/Vientiane Asia/Vladivostok Asia/Yakutsk Asia/Yangon Asia/Yekaterinburg Atlantic/Azores Atlantic/Bermuda Atlantic/Canary Atlantic/Cape_Verde Atlantic/Faroe Atlantic/Madeira Atlantic/Reykjavik Atlantic/South_Georgia Atlantic/St_Helena Atlantic/Stanley Australia/Broken_Hill Australia/Darwin Australia/Eucla Australia/Hobart Australia/Lindeman Australia/Lord_Howe Europe/Andorra Europe/Astrakhan Europe/Belgrade Europe/Bratislava Europe/Busingen Europe/Chisinau Europe/Gibraltar Europe/Guernsey Europe/Isle_of_Man Europe/Jersey Europe/Kaliningrad Europe/Kirov Europe/Ljubljana Europe/Luxembourg Europe/Malta Europe/Mariehamn Europe/Minsk Europe/Monaco Europe/Podgorica Europe/Riga Europe/Samara Europe/San_Marino Europe/Sarajevo Europe/Saratov Europe/Simferopol Europe/Skopje Europe/Sofia Europe/Tallinn Europe/Tirane Europe/Ulyanovsk Europe/Vaduz Europe/Vatican Europe/Vilnius Europe/Volgograd Europe/Zagreb Indian/Antananarivo Indian/Chagos Indian/Christmas Indian/Cocos Indian/Comoro Indian/Kerguelen Indian/Mahe Indian/Maldives Indian/Mauritius Indian/Mayotte Indian/Reunion Pacific/Apia Pacific/Bougainville Pacific/Chatham Pacific/Chuuk Pacific/Easter Pacific/Efate Pacific/Fakaofo Pacific/Fiji Pacific/Funafuti Pacific/Galapagos Pacific/Gambier Pacific/Guadalcanal Pacific/Guam Pacific/Honolulu Pacific/Kanton Pacific/Kiritimati Pacific/Kosrae Pacific/Kwajalein Pacific/Majuro Pacific/Marquesas Pacific/Midway Pacific/Nauru Pacific/Niue Pacific/Norfolk Pacific/Noumea Pacific/Pago_Pago Pacific/Palau Pacific/Pitcairn Pacific/Pohnpei Pacific/Port_Moresby Pacific/Rarotonga Pacific/Saipan Pacific/Tahiti Pacific/Tarawa Pacific/Tongatapu Pacific/Wake Pacific/Wallis".split(" ")

function plain(s) { return s.toLowerCase().replace(/[\u200c_\s]+/g, "").replace(/ي/g, "ی").replace(/ك/g, "ک").replace(/آ/g, "ا") }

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
