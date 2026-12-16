// The sun comes up over the mountains as the installation moves forward.
import io.calamares.ui 1.0
import QtQuick

Rectangle {
    id: side
    anchors.fill: parent
    LayoutMirroring.enabled: d.fa
    LayoutMirroring.childrenInherit: true

    readonly property bool narrow: width < 150
    readonly property int step: ViewManager.currentStepIndex
    readonly property var names: [
        d.t("شروع", "Start"), d.t("شهر", "City"), d.t("جای نصب", "Disk"), d.t("حساب شما", "Your account"),
        d.t("بازبینی", "Review"), d.t("نصب", "Install"), d.t("پایان", "Done")]

    Dawn { id: d }
    gradient: Gradient {
        GradientStop { position: 0.0; color: "#121a35" }
        GradientStop { position: 0.55; color: "#2c2f5c" }
        GradientStop { position: 0.78; color: "#86597f" }
        GradientStop { position: 0.92; color: "#f0a98f" }
        GradientStop { position: 1.0; color: "#f0a98f" }
    }
    Rectangle {
        width: 52; height: 52; radius: 26; color: "#ffdcb8"
        anchors.horizontalCenter: parent.horizontalCenter
        // Hidden behind the near ridge at the first step, clear of the far one at the last.
        y: side.height - 44 - side.step * 26
        Behavior on y { NumberAnimation { duration: 700; easing.type: Easing.OutCubic } }
    }
    Image { source: "ridge-far.svg"; width: parent.width; height: 92; anchors.bottom: parent.bottom; sourceSize: Qt.size(width, height) }
    Image { source: "ridge-near.svg"; width: parent.width; height: 60; anchors.bottom: parent.bottom; sourceSize: Qt.size(width, height) }

    Image {
        id: logo
        source: "kooch.svg"; width: 52; height: 52; sourceSize: Qt.size(52, 52)
        anchors { top: parent.top; topMargin: 24; left: parent.left; leftMargin: side.narrow ? 24 : 22 }
    }
    Column {
        anchors { top: logo.bottom; topMargin: 24; left: parent.left; right: parent.right; leftMargin: side.narrow ? 38 : 24 }
        Repeater {
            model: side.names
            Item {
                required property int index
                required property string modelData
                readonly property bool now: index === side.step
                readonly property bool done: index < side.step
                width: parent.width; height: 38
                Rectangle {
                    id: dot
                    width: 22; height: 22; radius: 11
                    anchors { verticalCenter: parent.verticalCenter; left: parent.left }
                    color: now ? d.sun : "transparent"
                    border { width: now ? 0 : 2; color: done ? d.sun : "#7d86b5" }
                    Text {
                        anchors.centerIn: parent
                        text: done ? "✓" : d.digits(index + 1)
                        color: now ? d.ink : done ? d.sun : d.soft
                        font { family: d.font; pixelSize: 12; weight: Font.Bold }
                    }
                }
                Text {
                    visible: !side.narrow
                    anchors { verticalCenter: parent.verticalCenter; left: dot.right; leftMargin: 12 }
                    text: modelData
                    color: now ? d.text : done ? "#d8dcf0" : d.soft
                    font { family: d.font; pixelSize: 15; weight: now ? Font.Bold : Font.Normal }
                }
            }
        }
    }
}
