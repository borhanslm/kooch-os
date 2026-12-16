.pragma library
// Login names must be Latin. Persian spelling leaves the short vowels out, so common first names are
// listed; anything else is spelled letter by letter and the person can correct it on the page.
const known = {
    "محمد": "mohammad", "علی": "ali", "حسین": "hossein", "حسن": "hasan", "رضا": "reza", "مهدی": "mahdi", "امیر": "amir", "احمد": "ahmad",
    "محمود": "mahmoud", "سعید": "saeed", "مجید": "majid", "حمید": "hamid", "حامد": "hamed", "وحید": "vahid", "مسعود": "masoud", "بهروز": "behrouz",
    "بهنام": "behnam", "بهزاد": "behzad", "فرهاد": "farhad", "فرزاد": "farzad", "فرشاد": "farshad", "فرید": "farid", "کاوه": "kaveh", "آرش": "arash",
    "آرمان": "arman", "آرمین": "armin", "آرین": "arian", "سینا": "sina", "پویا": "pouya", "پدرام": "pedram", "پیمان": "peyman", "پرهام": "parham",
    "سهراب": "sohrab", "رستم": "rostam", "سیاوش": "siavash", "داریوش": "dariush", "کوروش": "kourosh", "کورش": "kourosh", "بابک": "babak", "نیما": "nima",
    "میلاد": "milad", "مصطفی": "mostafa", "مرتضی": "morteza", "مجتبی": "mojtaba", "ابراهیم": "ebrahim", "اسماعیل": "esmaeil", "یوسف": "yousef",
    "یعقوب": "yaghoub", "عباس": "abbas", "اکبر": "akbar", "اصغر": "asghar", "جواد": "javad", "هادی": "hadi", "ناصر": "naser", "منصور": "mansour",
    "ایمان": "iman", "احسان": "ehsan", "عرفان": "erfan", "دانیال": "danial", "شهرام": "shahram", "بهرام": "bahram", "برهان": "borhan", "امید": "omid",
    "نوید": "navid", "جمشید": "jamshid", "خسرو": "khosrow", "هومن": "houman", "کیان": "kian", "کیوان": "keyvan", "سامان": "saman", "ساسان": "sasan",
    "زهرا": "zahra", "فاطمه": "fatemeh", "مریم": "maryam", "سارا": "sara", "نرگس": "narges", "لیلا": "leila", "زینب": "zeinab", "معصومه": "masoumeh",
    "سمیه": "somayeh", "مینا": "mina", "نازنین": "nazanin", "الهام": "elham", "الهه": "elaheh", "نسرین": "nasrin", "پروین": "parvin", "شیرین": "shirin",
    "مهسا": "mahsa", "نگار": "negar", "نگین": "negin", "یاسمن": "yasaman", "ستاره": "setareh", "پریسا": "parisa", "پریا": "paria", "سحر": "sahar",
    "سمیرا": "samira", "شادی": "shadi", "شیما": "shima", "رویا": "roya", "ریحانه": "reyhaneh", "مهناز": "mahnaz", "فرشته": "fereshteh", "آیدا": "ayda",
    "آزاده": "azadeh", "هانیه": "hanieh", "کیمیا": "kimia", "ندا": "neda", "زهره": "zohreh", "فریبا": "fariba", "مژگان": "mozhgan", "پگاه": "pegah"
}
const letters = {
    "آ": "a", "ا": "a", "أ": "a", "إ": "e", "ب": "b", "پ": "p", "ت": "t", "ث": "s", "ج": "j", "چ": "ch", "ح": "h", "خ": "kh", "د": "d", "ذ": "z",
    "ر": "r", "ز": "z", "ژ": "zh", "س": "s", "ش": "sh", "ص": "s", "ض": "z", "ط": "t", "ظ": "z", "ع": "a", "غ": "gh", "ف": "f", "ق": "gh", "ک": "k",
    "گ": "g", "ل": "l", "م": "m", "ن": "n", "و": "ou", "ه": "h", "ی": "i", "ئ": "i", "ء": "", "ؤ": "o"
}

function login(full) {
    const first = full.trim().replace(/ي/g, "ی").replace(/ك/g, "ک").replace(/ة/g, "ه").split(/[\s‌]+/)[0] || ""
    const latin = known[first] || first.split("").map(c => c in letters ? letters[c] : c).join("")
    return latin.toLowerCase().normalize("NFD").replace(/[^a-z0-9_-]/g, "").replace(/^[^a-z_]+/, "").slice(0, 30)
}
