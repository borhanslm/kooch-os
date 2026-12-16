import QtQuick
import QtQuick.Window
import QtQuick.Layouts
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami

Window {
    id: win
    visible: true
    visibility: Window.FullScreen
    color: "transparent"
    flags: Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
    title: FA ? "میانبرهای کیبورد" : "Keyboard shortcuts"
    readonly property int u: Math.max(11, Math.min(height / 47, width / 64))

    Rectangle {
        anchors.fill: parent; color: "#0f1530"; opacity: shown ? 0.93 : 0
        property bool shown: false
        Component.onCompleted: shown = true
        Behavior on opacity { NumberAnimation { duration: 160 } }
        MouseArea { anchors.fill: parent; onClicked: Qt.quit() }
    }
    Item { focus: true; Keys.onPressed: event => { if (event.key !== Qt.Key_Meta && event.key !== Qt.Key_Super_L) Qt.quit() } }

    ColumnLayout {
        anchors.centerIn: parent
        width: Math.min(parent.width - win.u * 4, win.u * 72)
        spacing: win.u * 1.6
        LayoutMirroring.enabled: FA
        LayoutMirroring.childrenInherit: true
        Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; text: win.title; color: "white"; font.pixelSize: win.u * 1.9; font.weight: Font.Bold }
        GridLayout {
            Layout.fillWidth: true
            columns: win.width > 900 ? 2 : 1; columnSpacing: win.u * 3; rowSpacing: win.u * 1.6
            Repeater {
                model: groups
                ColumnLayout {
                    required property var modelData
                    Layout.fillWidth: true; Layout.preferredWidth: 10; Layout.alignment: Qt.AlignTop
                    spacing: win.u * 0.42
                    Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; text: FA ? modelData.fa : modelData.en; color: "#ffc49a"; font.pixelSize: win.u * 1.1; font.weight: Font.Bold; bottomPadding: 4 }
                    Repeater {
                        model: modelData.keys
                        RowLayout {
                            required property var modelData
                            Layout.fillWidth: true
                            Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; text: FA ? modelData[1] : modelData[2]; color: "#e9ecfa"; font.pixelSize: win.u * 0.95 }
                            Row {
                                spacing: 6; layoutDirection: Qt.LeftToRight
                                LayoutMirroring.enabled: false; LayoutMirroring.childrenInherit: true
                                Repeater {
                                    model: modelData[0]
                                    Rectangle {
                                        required property string modelData
                                        width: Math.max(height, cap.implicitWidth + win.u * 0.9); height: win.u * 1.65; radius: 7
                                        color: "#2b3462"; border { width: 1; color: "#56629c" }
                                        Text { id: cap; anchors.centerIn: parent; text: modelData === "Win" ? "⊞" : modelData; color: "white"; font.pixelSize: win.u * 0.82; font.weight: Font.DemiBold }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; color: "#aeb5d6"; font.pixelSize: win.u * 0.85
            text: FA ? "⊞ همان کلید ویندوز است. برای بستن، هر کلیدی را بزنید." : "⊞ is the Windows key. Press any key to close." }
    }
}
