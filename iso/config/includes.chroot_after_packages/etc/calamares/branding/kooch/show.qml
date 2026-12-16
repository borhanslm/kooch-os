// What people see while the files are copied: things they can use on the first day.
import QtQuick
import io.calamares.ui 1.0

Rectangle {
    id: show
    color: d.page
    LayoutMirroring.enabled: d.fa
    LayoutMirroring.childrenInherit: true

    property int at: 0
    readonly property var slides: [
        { pic: "menu", title: d.t("کلید ویندوز، منوی کوچ را باز می‌کند", "The Windows key opens the Kooch menu"),
          text: d.t("چند حرف از نام برنامه را بنویسید تا پیدا شود؛ فارسی یا انگلیسی فرقی ندارد.", "Type a few letters of an app’s name to find it.") },
        { pic: "files", title: d.t("پوشه‌ها همان جای همیشگی‌اند", "Your folders are where you expect them"),
          text: d.t("دسکتاپ، دانلودها، عکس‌ها و فیلم‌ها. کلید ویندوز و E پنجره‌ی فایل‌ها را باز می‌کند.", "Desktop, Downloads, Pictures and Videos. The Windows key and E opens Files.") },
        { pic: "settings", title: d.t("به‌روزرسانی‌های امنیتی خودکارند", "Security updates install themselves"),
          text: d.t("فایروال هم از روز اول روشن است. کوچ هیچ آماری از شما نمی‌فرستد.", "The firewall is on from day one, and Kooch sends no statistics about you.") },
        { pic: "desktop", title: d.t("آموزشگاه کوچ در راه است", "The Kooch academy is on its way"),
          text: d.t("درس‌های فارسی لینوکس، از صفر تا سطح حرفه‌ای، در نسخه‌های بعدی اضافه می‌شود.", "Linux lessons in Persian, from zero to professional, arrive in a later version.") }
    ]
    readonly property bool installing: ViewManager.currentStepIndex === 5
    onInstallingChanged: at = 0
    function onActivate() {}
    function onLeave() {}

    Dawn { id: d }
    Timer { id: timer; interval: 11000; repeat: true; running: show.installing; onTriggered: show.at = (show.at + 1) % show.slides.length }

    Image {
        id: pic
        anchors { top: parent.top; topMargin: 20; horizontalCenter: parent.horizontalCenter }
        height: Math.min(parent.height - 170, 360); width: height * 1.6
        source: "slides/" + (d.fa ? "fa-" : "en-") + show.slides[show.at].pic + ".jpg"
        smooth: true
        Rectangle { anchors.fill: parent; color: "transparent"; border { width: 1; color: d.line } }
    }
    Column {
        anchors { top: pic.bottom; topMargin: 16; horizontalCenter: parent.horizontalCenter }
        width: Math.min(parent.width - 72, 640); spacing: 6
        Text {
            width: parent.width; text: show.slides[show.at].title; color: d.text
            font { family: d.font; pixelSize: 21; weight: Font.Bold } wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignHCenter
        }
        Text {
            width: parent.width; text: show.slides[show.at].text; color: d.soft
            font { family: d.font; pixelSize: 15 } lineHeight: 1.3; wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignHCenter
        }
    }
    Row {
        anchors { bottom: parent.bottom; bottomMargin: 8; horizontalCenter: parent.horizontalCenter }
        spacing: 8
        Repeater {
            model: show.slides.length
            Rectangle {
                required property int index
                width: index === show.at ? 22 : 8; height: 8; radius: 4
                color: index === show.at ? d.sun : d.line
                MouseArea { anchors.fill: parent; anchors.margins: -6; onClicked: { show.at = parent.index; timer.restart() } }
            }
        }
    }
}
