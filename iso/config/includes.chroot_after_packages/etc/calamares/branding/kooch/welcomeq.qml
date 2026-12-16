import io.calamares.core 1.0
import io.calamares.ui 1.0
import QtQuick

DPage {
    id: p
    title: dawn.t("کوچ را روی این کامپیوتر نصب کنیم", "Let’s install KoochOS on this computer")
    help: dawn.t("چند سؤال ساده می‌پرسیم. تا وقتی در صفحه‌ی بازبینی دکمه‌ی «نصب کوچ» را نزنید، هیچ چیزی روی دیسک عوض نمی‌شود.",
                 "We ask a few simple questions. Nothing on the disk changes until you press “Install KoochOS” on the review page.")

    function pick(english) {
        const m = config.languagesModel
        for (let i = 0; i < m.rowCount(); i++) {
            const names = [0, 256, 257, 258].map(r => String(m.data(m.index(i, 0), r))).join(" ")
            if (names.indexOf(english) >= 0) { config.localeIndex = i; return }
        }
        console.warn("language not found:", english)
    }

    Column {
        width: parent.width; spacing: 24

        Row {
            spacing: 14; anchors.left: parent.left
            Repeater {
                model: [{ name: "فارسی", key: "Persian", fa: true, font: "Vazirmatn" }, { name: "English", key: "English", fa: false, font: "Inter" }]
                DChoice {
                    required property var modelData
                    width: 180; height: 64
                    chosen: p.dawn.fa === modelData.fa
                    title: modelData.name; titleFont: modelData.font
                    onClicked: p.pick(modelData.key)
                }
            }
        }

        DNote {
            width: parent.width
            text: p.dawn.t("<b>اول از فایل‌های مهم نسخه‌ی پشتیبان بگیرید.</b><br/>کوچ می‌تواند کنار ویندوز نصب شود یا جای آن را بگیرد. انتخابش با شماست، ولی کار با دیسک همیشه کمی خطر دارد.",
                           "<b>Back up your important files first.</b><br/>KoochOS can be installed next to Windows or replace it. You decide, but changing a disk always carries some risk.")
        }

        // Only shown when something is missing.
        Column {
            width: parent.width; spacing: 10
            Repeater {
                model: config.unsatisfiedRequirements
                DNote {
                    required property string negatedText
                    required property bool mandatory
                    width: parent.width
                    danger: mandatory
                    text: negatedText
                }
            }
        }
    }
}
