// Page frame: one heading, one line of help, then content that scrolls when the screen is small.
import QtQuick
import QtQuick.Controls.Basic

Rectangle {
    id: page
    property alias dawn: d
    property string title
    property string help
    property bool scrolls: true
    default property alias content: body.data
    readonly property int bodyHeight: height - head.height - 28

    // Each page is a window inside the installer's window, so the keyboard must be sent there first.
    function focusOn(item) { Window.window.requestActivate(); item.forceActiveFocus() }

    color: d.page
    LayoutMirroring.enabled: d.fa
    LayoutMirroring.childrenInherit: true

    Dawn { id: d }

    Column {
        id: head
        anchors { top: parent.top; left: parent.left; right: parent.right; leftMargin: 36; rightMargin: 36; topMargin: 20 }
        spacing: 6
        Text {
            width: parent.width; text: page.title; color: d.text
            font { family: d.font; pixelSize: 25; weight: Font.Bold }
            wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignLeft
        }
        Text {
            width: Math.min(parent.width, 660); text: page.help; visible: text !== ""; color: d.soft
            font { family: d.font; pixelSize: 15 }
            lineHeight: 1.3; wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignLeft
            anchors.left: parent.left
        }
    }
    Flickable {
        id: flick
        anchors { top: head.bottom; topMargin: 20; bottom: parent.bottom; left: parent.left; right: parent.right; leftMargin: 36; rightMargin: 36 }
        contentHeight: body.height
        interactive: page.scrolls && contentHeight > height
        boundsBehavior: Flickable.StopAtBounds
        clip: true
        ScrollBar.vertical: ScrollBar { policy: flick.interactive ? ScrollBar.AlwaysOn : ScrollBar.AlwaysOff }
        Item { id: body; width: flick.width - (flick.interactive ? 16 : 0); height: page.scrolls ? childrenRect.height + 8 : flick.height }
    }
}
