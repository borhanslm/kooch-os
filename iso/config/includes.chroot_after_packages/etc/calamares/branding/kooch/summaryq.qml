import io.calamares.core 1.0
import io.calamares.ui 1.0
import QtQuick
import "cities.js" as Cities

DPage {
    id: p
    title: dawn.t("همه چیز درست است؟", "Is everything right?")
    help: dawn.t("این آخرین صفحه پیش از نصب است. برای عوض کردن هر کدام، «برگشت» را بزنید.", "This is the last page before installing. Press “Back” to change anything.")

    property bool erases: false
    property bool locked: false
    property string person
    property string login
    // The engine does not call onActivate on this page, so the step number is the signal.
    readonly property bool active: ViewManager.currentStepIndex === 4
    onActiveChanged: if (active) {
        const choice = Global.value("partitionChoices")
        erases = !!choice && (choice.install === "erase" || choice.install === "replace")
        locked = !!Global.value("enableLuksAutomatedPartitioning")
        person = Global.value("fullname") || ""
        login = Global.value("username") || ""
    }
    // In Persian every line reads from the right, also when it begins with "KoochOS" or a disk name.
    function line(s) { return (dawn.fa ? "\u200f" : "") + s.replace(/[A-Z][A-Za-z]+\/[A-Za-z_\/]+/, z => Cities.name(z, dawn.fa)).replace(/\/dev\/[a-z0-9]+/g, "\u2066$&\u2069") }

    Column {
        width: parent.width; spacing: 12

        DNote {
            visible: p.erases
            width: parent.width; danger: true
            text: p.dawn.t("<b>فایل‌هایی که روی بخش انتخاب‌شده هستند پاک می‌شوند و برنمی‌گردند.</b><br/>اگر چیزی را لازم دارید، همین حالا «انصراف» را بزنید و اول نسخه‌ی پشتیبان بگیرید.",
                           "<b>The files on the part of the disk you chose will be erased for good.</b><br/>If you need any of them, press “Cancel” now and back them up first.")
        }
        DNote {
            visible: p.locked
            width: parent.width
            text: p.dawn.t("<b>دیسک رمزگذاری می‌شود.</b> هر بار که کامپیوتر روشن می‌شود، رمز دیسک پرسیده می‌شود. اگر این رمز را فراموش کنید، فایل‌ها برنمی‌گردند؛ آن را جایی امن بنویسید.",
                           "<b>The disk will be encrypted.</b> Its password is asked every time the computer starts. If you forget it, the files cannot be recovered; write it down somewhere safe.")
        }
        DNote {
            width: parent.width
            text: p.line(p.dawn.t("<b>حساب:</b> " + p.person + " (نام ورود: " + p.login + ")", "<b>Account:</b> " + p.person + " (login name: " + p.login + ")"))
        }
        Repeater {
            model: config.summaryModel
            Rectangle {
                id: row
                required property string title
                required property string message
                readonly property var lines: message.split(/<br ?\/?>/).filter(s => s.trim() !== "")
                property bool open: lines.length <= 3
                visible: message !== ""
                width: parent.width; height: visible ? inner.implicitHeight + 28 : 0
                radius: 13; color: p.dawn.raised
                Column {
                    id: inner
                    anchors { left: parent.left; right: parent.right; top: parent.top; margins: 16; topMargin: 14 }
                    spacing: 6
                    Text { text: row.title; color: p.dawn.soft; font { family: p.dawn.font; pixelSize: 13 } anchors.left: parent.left }
                    Text {
                        width: parent.width
                        text: (row.open ? row.lines : row.lines.slice(0, 1)).map(p.line).join("<br/>")
                        textFormat: Text.StyledText; color: p.dawn.text
                        font { family: p.dawn.font; pixelSize: 15 }
                        lineHeight: 1.35; wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignLeft
                    }
                    Text {
                        visible: !row.open
                        anchors.left: parent.left
                        text: p.dawn.t("جزئیات فنی را نشان بده", "Show technical details")
                        color: p.dawn.sun; font { family: p.dawn.font; pixelSize: 13 }
                        MouseArea { anchors.fill: parent; anchors.margins: -8; cursorShape: Qt.PointingHandCursor; onClicked: row.open = true }
                    }
                }
            }
        }
    }
}
