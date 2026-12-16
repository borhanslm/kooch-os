// A labelled text box with one line under it: help, or what is wrong and how to fix it.
import QtQuick
import QtQuick.Controls.Basic

Column {
    id: f
    property string label
    property string help
    property string error
    property bool secret: false
    property bool latin: false
    property alias text: input.text
    property alias input: input
    signal edited(string text)

    spacing: 6
    Dawn { id: d }
    Text { text: f.label; color: d.text; font { family: d.font; pixelSize: 15; weight: Font.Medium } anchors.left: parent.left }
    TextField {
        id: input
        property bool shown: false
        width: parent.width; height: 42
        leftPadding: 14; rightPadding: 14
        color: d.text
        selectionColor: d.sun; selectedTextColor: d.ink
        font { family: d.font; pixelSize: 16 }
        echoMode: f.secret && !shown ? TextInput.Password : TextInput.Normal
        // Mirrored with the page in Persian, so "right" puts Latin text on the left.
        horizontalAlignment: d.fa && f.latin ? TextInput.AlignRight : TextInput.AlignLeft
        verticalAlignment: TextInput.AlignVCenter
        selectByMouse: true
        Accessible.name: f.label
        onTextEdited: f.edited(text)
        background: Rectangle {
            radius: 11; color: d.well
            border { width: input.activeFocus ? 2 : 1; color: f.error !== "" ? d.danger : input.activeFocus ? d.sun : d.line }
        }
        Text {
            visible: f.secret && input.text !== ""
            anchors { verticalCenter: parent.verticalCenter; right: d.fa ? undefined : parent.right; left: d.fa ? parent.left : undefined; leftMargin: 14; rightMargin: 14 }
            text: input.shown ? d.t("پنهان کن", "Hide") : d.t("نشان بده", "Show")
            color: d.sun; font { family: d.font; pixelSize: 13 }
            MouseArea { anchors.fill: parent; anchors.margins: -10; cursorShape: Qt.PointingHandCursor; onClicked: input.shown = !input.shown }
        }
    }
    Text {
        width: parent.width
        // The line keeps its place when empty, so nothing jumps while typing.
        text: f.error !== "" ? f.error : f.help !== "" ? f.help : " "
        color: f.error !== "" ? d.danger : d.soft
        font { family: d.font; pixelSize: 13 }
        wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignLeft
    }
}
