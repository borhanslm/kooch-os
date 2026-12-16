import QtQuick
import QtQuick.Controls.Basic

AbstractButton {
    id: b
    property bool primary: false
    Dawn { id: d }
    implicitHeight: 42
    implicitWidth: Math.max(96, label.implicitWidth + 44)
    hoverEnabled: true
    focusPolicy: Qt.StrongFocus
    Keys.onReturnPressed: clicked()
    Keys.onEnterPressed: clicked()
    background: Rectangle {
        radius: 12
        color: !b.enabled ? "#222a4c" : b.primary ? (b.hovered || b.down ? "#ffd3b3" : d.sun) : (b.hovered || b.down ? "#333d6b" : d.raised)
        border { width: b.visualFocus ? 2 : 0; color: b.primary ? d.text : d.sun }
    }
    contentItem: Text {
        id: label
        text: b.text
        color: !b.enabled ? "#8e97bf" : b.primary ? d.ink : d.text
        font { family: d.font; pixelSize: 15; weight: b.primary ? Font.Bold : Font.Medium }
        horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
    }
}
