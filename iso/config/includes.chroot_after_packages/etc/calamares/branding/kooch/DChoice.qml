// A card that can be picked with the mouse or the keyboard.
import QtQuick
import QtQuick.Controls.Basic

AbstractButton {
    id: c
    property bool chosen: false
    property string title
    property string detail
    property string titleFont: d.font
    Dawn { id: d }
    hoverEnabled: true
    focusPolicy: Qt.StrongFocus
    Accessible.role: Accessible.RadioButton
    Accessible.name: title
    Accessible.checked: chosen
    Keys.onReturnPressed: clicked()
    background: Rectangle {
        radius: 13
        color: c.chosen ? "#3a3658" : c.hovered ? "#2d3661" : d.raised
        border { width: c.chosen || c.visualFocus ? 2 : 0; color: c.chosen ? d.sun : d.text }
    }
    contentItem: Item {
        Column {
            anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; leftMargin: 14; rightMargin: 14 }
            spacing: 2
            Text {
                width: parent.width; text: c.title; color: c.chosen ? d.sun : d.text; elide: Text.ElideRight
                font { family: c.titleFont; pixelSize: 16; weight: Font.Bold }
                horizontalAlignment: Text.AlignLeft
            }
            Text {
                width: parent.width; text: c.detail; visible: text !== ""; color: d.soft; elide: Text.ElideRight
                font { family: d.font; pixelSize: 13 }
                horizontalAlignment: Text.AlignLeft
            }
        }
    }
}
