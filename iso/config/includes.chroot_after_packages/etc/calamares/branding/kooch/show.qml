import QtQuick 2.0
import calamares.slideshow 1.0

Presentation {
    id: presentation
    Rectangle { anchors.fill: parent; color: "#1c2340" }
    Column {
        anchors.centerIn: parent
        width: parent.width * 0.8
        spacing: 18
        Text {
            width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap
            color: "#f2f3fb"; font.family: "Vazirmatn"; font.pixelSize: 30; font.bold: true
            text: "کوچ در حال نصب است"
        }
        Text {
            width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap
            color: "#d5d9ee"; font.family: "Vazirmatn"; font.pixelSize: 18
            text: "تا پایان کار، کامپیوتر را خاموش نکن و لپ‌تاپ را به برق وصل نگه دار."
        }
        Text {
            width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap
            color: "#aeb5d6"; font.family: "Inter"; font.pixelSize: 16
            text: "Installing KoochOS. Keep the computer switched on and plugged in."
        }
    }
    function onActivate() {}
    function onLeave() {}
}
