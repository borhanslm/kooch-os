.pragma library
// Solar Hijri <-> Gregorian, 33-year cycle arithmetic, correct for 1343-1472 (1964-2093).
const months = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور", "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]
const week = ["شنبه", "یکشنبه", "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه"]
// Official holidays with a fixed date in the solar calendar. Religious ones follow the moon and are not listed.
const holidays = { "1/1": "نوروز", "1/2": "نوروز", "1/3": "نوروز", "1/4": "نوروز", "1/12": "روز جمهوری اسلامی", "1/13": "روز طبیعت", "3/14": "درگذشت آیت‌الله خمینی", "3/15": "قیام ۱۵ خرداد", "11/22": "پیروزی انقلاب", "12/29": "ملی شدن صنعت نفت" }

function div(a, b) { return Math.floor(a / b) }
function fromDate(date) {
    const gd = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    const y = date.getFullYear(), m = date.getMonth() + 1, d = date.getDate()
    const g = m > 2 ? y + 1 : y
    let days = 355666 + 365 * y + div(g + 3, 4) - div(g + 99, 100) + div(g + 399, 400) + d + gd[m - 1]
    let jy = -1595 + 33 * div(days, 12053); days %= 12053
    jy += 4 * div(days, 1461); days %= 1461
    if (days > 365) { jy += div(days - 1, 365); days = (days - 1) % 365 }
    return days < 186 ? { y: jy, m: 1 + div(days, 31), d: 1 + days % 31 } : { y: jy, m: 7 + div(days - 186, 30), d: 1 + (days - 186) % 30 }
}
function leap(y) { return [1, 5, 9, 13, 17, 22, 26, 30].indexOf(((y % 33) + 33) % 33) >= 0 }
function length(y, m) { return m < 7 ? 31 : m < 12 ? 30 : leap(y) ? 30 : 29 }
function toDate(y, m, d) {
    // Start near the right day and step to it; simple, and fast enough for one month.
    let date = new Date(y + 621, 2, 21 + (m < 7 ? (m - 1) * 31 : 186 + (m - 7) * 30) + d - 1, 12)
    for (let i = 0; i < 6; i++) {
        const j = fromDate(date)
        const off = (y - j.y) * 10000 + (m - j.m) * 100 + (d - j.d)
        if (off === 0) break
        date = new Date(date.getFullYear(), date.getMonth(), date.getDate() + (off > 0 ? 1 : -1), 12)
    }
    return date
}
function weekday(date) { return (date.getDay() + 1) % 7 }
function fa(n) { return String(n).replace(/[0-9]/g, c => "۰۱۲۳۴۵۶۷۸۹"[c]) }
function two(n) { return n < 10 ? "0" + n : String(n) }
