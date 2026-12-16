import QtQuick

Rectangle {
    id: n
    property string text
    property bool danger: false
    Dawn { id: d }
    radius: 12
    color: danger ? d.dangerWell : d.raised
    border { width: danger ? 1 : 0; color: d.danger }
    implicitHeight: t.implicitHeight + 24
    Text {
        id: t
        anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: 16 }
        text: n.text; textFormat: Text.StyledText
        color: n.danger ? "#ffd9d5" : d.text
        font { family: d.font; pixelSize: 15 }
        lineHeight: 1.3; wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignLeft
    }
}
