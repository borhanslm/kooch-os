import QtQuick
import QtQuick.Window
import QtQuick.Layouts
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami
import org.kde.layershell as LayerShell

QtObject {
    id: root
    function t(a, b) { return FA ? a : b }
    function num(n) { return FA ? String(n).replace(/[0-9]/g, c => "۰۱۲۳۴۵۶۷۸۹"[c]) : String(n) }
    readonly property int u: Kirigami.Units.gridUnit
    readonly property bool running: !!guide.task
    readonly property var step: running ? guide.task.steps[guide.at] : null

    // --- what do you want to do?
    property var chooser: QQC.ApplicationWindow {
        id: win
        visible: !root.running
        width: 820; height: 600; minimumWidth: 520; minimumHeight: 420
        title: root.t("نشانم بده", "Show me")
        color: Kirigami.Theme.backgroundColor
        onClosing: Qt.quit()
        LayoutMirroring.enabled: FA
        LayoutMirroring.childrenInherit: true
        ColumnLayout {
            anchors { fill: parent; margins: root.u * 1.3 }
            spacing: root.u * 0.8
            Say { font.pixelSize: root.u * 1.5; font.weight: Font.Bold; text: root.t("چه کاری می‌خواهید انجام دهید؟", "What do you want to do?") }
            Say { opacity: 0.8; text: root.t("انتخاب کنید تا پنجره‌اش باز شود و روی همان صفحه نشانتان بدهم کجا بزنید.", "Choose, and I open the window and show you on the screen where to click.") }
            QQC.TextField {
                id: search
                Layout.fillWidth: true; Layout.preferredHeight: root.u * 2.4; leftPadding: root.u; rightPadding: root.u; focus: true
                placeholderText: root.t("مثلاً چاپگر، وای‌فای یا عکس پس‌زمینه", "For example printer, Wi-Fi or wallpaper")
                background: Rectangle { radius: height / 2; color: Qt.alpha(Kirigami.Theme.textColor, 0.07); border { width: 2; color: search.activeFocus ? Kirigami.Theme.highlightColor : "transparent" } }
            }
            GridView {
                id: grid
                Layout.fillWidth: true; Layout.fillHeight: true; clip: true; boundsBehavior: Flickable.StopAtBounds
                cellWidth: Math.floor(width / Math.max(1, Math.floor(width / (root.u * 15)))); cellHeight: root.u * 4.2
                model: guide.find(search.text)
                QQC.ScrollBar.vertical: QQC.ScrollBar {}
                delegate: Item {
                    id: cell
                    required property var modelData
                    width: grid.cellWidth; height: grid.cellHeight
                    QQC.AbstractButton {
                        id: card
                        anchors { fill: parent; rightMargin: root.u * 0.5; bottomMargin: root.u * 0.5 }
                        hoverEnabled: true; focusPolicy: Qt.StrongFocus; Accessible.name: cell.modelData.title
                        onClicked: guide.start(cell.modelData.id)
                        Keys.onReturnPressed: clicked()
                        background: Rectangle { radius: 15; color: Qt.alpha(card.hovered ? Kirigami.Theme.highlightColor : Kirigami.Theme.textColor, card.hovered ? 0.18 : 0.06); border { width: card.visualFocus ? 2 : 0; color: Kirigami.Theme.highlightColor } }
                        contentItem: RowLayout { spacing: root.u * 0.7
                            Kirigami.Icon { source: cell.modelData.icon; implicitWidth: root.u * 1.9; implicitHeight: implicitWidth; Layout.leftMargin: root.u * 0.5 }
                            Say { text: cell.modelData.title; font.weight: Font.DemiBold; maximumLineCount: 2 } }
                    }
                }
                Say { anchors.centerIn: parent; width: parent.width * 0.8; horizontalAlignment: Text.AlignHCenter; visible: grid.count === 0; text: root.t("برای این کار هنوز راهنما نداریم. کلمه‌ی دیگری را امتحان کنید.", "There is no guide for this yet. Try another word.") }
            }
        }
    }

    // --- the ring: covers the screen, but clicks go through it
    property var ringWindow: Window {
        visible: root.running && !!guide.ring
        color: "transparent"
        flags: Qt.FramelessWindowHint | Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus
        LayerShell.Window.scope: "kooch-guide-ring"
        LayerShell.Window.layer: LayerShell.Window.LayerOverlay
        LayerShell.Window.anchors: LayerShell.Window.AnchorTop | LayerShell.Window.AnchorBottom | LayerShell.Window.AnchorLeft | LayerShell.Window.AnchorRight
        LayerShell.Window.exclusionZone: -1
        LayerShell.Window.keyboardInteractivity: LayerShell.Window.KeyboardInteractivityNone
        Rectangle {
            readonly property var r: guide.ring || { x: 0, y: 0, w: 0, h: 0 }
            x: r.x - 8; y: r.y - 8; width: r.w + 16; height: r.h + 16; radius: 14
            color: "transparent"; border { width: 4; color: "#ffc49a" }
            Rectangle {
                anchors { fill: parent; margins: -7 } radius: 20; color: "transparent"; border { width: 3; color: "#ffc49a" }
                SequentialAnimation on opacity { running: root.running; loops: Animation.Infinite; NumberAnimation { from: 0.9; to: 0.1; duration: 800 } NumberAnimation { from: 0.1; to: 0.9; duration: 800 } }
            }
        }
    }

    // Some buttons are there only sometimes (nothing to update, no Bluetooth), so the search is not announced forever.
    property var looking: Timer { id: looking; interval: 9000 }
    onStepChanged: looking.restart()

    // --- the card with the present step
    property var cardWindow: Window {
        id: cardWin
        visible: root.running
        width: root.u * 21; height: Math.max(1, body.implicitHeight + root.u * 2)
        color: "transparent"
        flags: Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus
        LayerShell.Window.scope: "kooch-guide"
        LayerShell.Window.layer: LayerShell.Window.LayerOverlay
        // At the end of the line, where it covers the least; on the other side when the thing to click is right there.
        readonly property bool inTheWay: {
            const r = guide.ring
            if (!r || r.y + r.h < Screen.height - height - root.u * 5) return false
            return FA ? r.x < width + 40 : r.x + r.w > Screen.width - width - 40
        }
        LayerShell.Window.anchors: LayerShell.Window.AnchorBottom | (FA !== inTheWay ? LayerShell.Window.AnchorLeft : LayerShell.Window.AnchorRight)
        LayerShell.Window.margins.bottom: 12
        LayerShell.Window.margins.left: 16
        LayerShell.Window.margins.right: 16
        LayerShell.Window.keyboardInteractivity: LayerShell.Window.KeyboardInteractivityOnDemand
        Rectangle {
            anchors.fill: parent; radius: 20; color: "#f21c2340"; border { width: 1; color: "#5a679f" }
            LayoutMirroring.enabled: FA
            LayoutMirroring.childrenInherit: true
            ColumnLayout {
                id: body
                anchors { left: parent.left; right: parent.right; top: parent.top; margins: root.u }
                spacing: root.u * 0.6
                RowLayout {
                    Say { color: "#ffc49a"; font.weight: Font.Bold; text: root.running ? guide.task.title : ""; maximumLineCount: 1 }
                    Text { color: "#b9c0de"; font.pixelSize: root.u * 0.75; text: root.running ? root.t("قدم " + root.num(guide.at + 1) + " از " + root.num(guide.task.steps.length), "Step " + (guide.at + 1) + " of " + guide.task.steps.length) : "" }
                }
                Say { color: "white"; font.pixelSize: root.u * 0.95; lineHeight: 1.3; text: root.step ? root.step.text : "" }
                Say { visible: !!root.step && !!root.step.find && !guide.ring && looking.running; color: "#b9c0de"; font.pixelSize: root.u * 0.74; text: root.t("دنبالش می‌گردم…", "Looking for it…") }
                RowLayout {
                    spacing: root.u * 0.4
                    Btn { text: root.t("بستن", "Close"); onClicked: guide.stop() }
                    Item { Layout.fillWidth: true }
                    Btn { visible: guide.at > 0; text: root.t("قبلی", "Back"); onClicked: guide.move(-1) }
                    Btn { main: true; text: root.running && guide.at === guide.task.steps.length - 1 ? root.t("تمام شد", "Done") : root.t("بعدی", "Next"); onClicked: guide.at === guide.task.steps.length - 1 ? guide.stop() : guide.move(1) }
                }
            }
        }
    }

    component Say: Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; color: Kirigami.Theme.textColor; wrapMode: Text.Wrap; elide: Text.ElideRight; font.pixelSize: root.u * 0.86 }
    component Btn: QQC.AbstractButton {
        id: btn
        property bool main: false
        implicitHeight: root.u * 1.9; implicitWidth: Math.max(root.u * 4, lab.implicitWidth + root.u * 1.4); hoverEnabled: true
        background: Rectangle { radius: height / 2; color: btn.main ? (btn.hovered ? "#ffd8bd" : "#ffc49a") : btn.hovered ? "#46507f" : "#2f3968" }
        contentItem: Text { id: lab; text: btn.text; color: btn.main ? "#231d38" : "white"; font.pixelSize: root.u * 0.8; font.weight: Font.DemiBold; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
    }
}
