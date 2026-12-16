import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami

QQC.ApplicationWindow {
    id: win
    visible: true
    width: 800; height: 660; minimumWidth: 600; minimumHeight: 520
    title: FA ? "ظاهر کوچ" : "Kooch Look"
    color: Kirigami.Theme.backgroundColor
    LayoutMirroring.enabled: FA
    LayoutMirroring.childrenInherit: true
    function t(a, b) { return FA ? a : b }
    readonly property int u: Kirigami.Units.gridUnit
    readonly property color ink: Kirigami.Theme.textColor
    readonly property color sun: Kirigami.Theme.highlightColor

    ColumnLayout {
        anchors { fill: parent; margins: win.u * 1.3 }
        spacing: win.u * 0.8
        RowLayout { T { font.pixelSize: win.u * 1.6; font.weight: Font.Bold; text: win.title }
            QQC.BusyIndicator { visible: look.busy; implicitWidth: win.u * 1.8; implicitHeight: implicitWidth } }

        T { font.weight: Font.Bold; text: win.t("رنگ", "Colours") }
        RowLayout { spacing: win.u * 0.8
            Choice { day: false; name: "kooch"; title: win.t("سپیده‌دم (تیره)", "Dawn (dark)"); chosen: !look.day; onClicked: look.paint(false); Layout.maximumWidth: win.u * 12 }
            Choice { day: true; name: "kooch"; title: win.t("روز (روشن)", "Day (light)"); chosen: look.day; onClicked: look.paint(true); Layout.maximumWidth: win.u * 12 }
            Item { Layout.fillWidth: true }
        }
        T { font.weight: Font.Bold; Layout.topMargin: win.u * 0.4; text: win.t("چیدمان میزکار", "Arrangement") }
        GridLayout { columns: 4; columnSpacing: win.u * 0.8; rowSpacing: columnSpacing
            Choice { name: "kooch"; title: win.t("کوچ", "Kooch"); note: win.t("نوار شناور، برنامه‌ها وسط", "Floating bar, programs in the middle"); chosen: look.layout === name; onClicked: look.arrange(name) }
            Choice { name: "familiar"; title: win.t("آشنا", "Familiar"); note: win.t("منو در گوشه، مثل ویندوزهای قدیمی‌تر", "Menu in the corner, like older Windows"); chosen: look.layout === name; onClicked: look.arrange(name) }
            Choice { name: "dock"; title: win.t("دو نوار", "Two bars"); note: win.t("ساعت بالا، برنامه‌ها پایین", "Clock on top, programs below"); chosen: look.layout === name; onClicked: look.arrange(name) }
            Choice { name: "side"; title: win.t("کناری", "Side"); note: win.t("نوار عمودی؛ برای صفحه‌ی پهن", "Upright bar, for wide screens"); chosen: look.layout === name; onClicked: look.arrange(name) }
        }
        T { visible: look.problem !== ""; color: Kirigami.Theme.negativeTextColor; text: win.t("عوض نشد: ", "It did not change: ") + look.problem }
        T { opacity: 0.75; font.pixelSize: win.u * 0.78; text: win.t("برنامه‌های باز و سنجاق‌شده سر جایشان می‌مانند. هر وقت خواستید می‌توانید برگردید.", "Open and pinned programs stay. You can go back at any time.") }
        Item { Layout.fillHeight: true }
    }

    component T: Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; color: win.ink; wrapMode: Text.Wrap; font.pixelSize: win.u * 0.86; lineHeight: 1.2 }
    // A small drawing of the screen instead of a photo: it stays true when pictures and colours change.
    component Choice: QQC.AbstractButton {
        id: c
        property string name
        property string title
        property string note: ""
        property bool chosen: false
        property bool day: look.day
        readonly property color bar: day ? "#f4f6fd" : "#1c2340"
        Layout.fillWidth: true; Layout.preferredWidth: 1; Layout.alignment: Qt.AlignTop
        hoverEnabled: true; focusPolicy: Qt.StrongFocus; enabled: !look.busy
        Keys.onReturnPressed: clicked()
        Accessible.name: title + ". " + note
        contentItem: ColumnLayout { spacing: win.u * 0.35
            Rectangle {
                id: screen
                Layout.fillWidth: true; Layout.preferredHeight: width * 0.6; radius: 12
                border { width: c.chosen ? 4 : c.hovered || c.visualFocus ? 2 : 1; color: c.chosen || c.visualFocus ? win.sun : Qt.alpha(win.ink, 0.3) }
                gradient: Gradient { GradientStop { position: 0; color: c.day ? "#6f9bcd" : "#16204a" } GradientStop { position: 0.62; color: c.day ? "#f5e0cd" : "#b3738f" } GradientStop { position: 0.64; color: c.day ? "#5d86bd" : "#1b2146" } GradientStop { position: 1; color: c.day ? "#9cc1e4" : "#3a3560" } }
                readonly property real b: height * 0.11
                // bar, then the dots for programs, then the clock
                Rectangle { visible: c.name !== "side"; color: c.bar; radius: c.name === "kooch" ? height / 3 : 0; height: c.name === "dock" ? screen.b * 0.75 : screen.b
                    anchors { left: parent.left; right: parent.right; margins: c.name === "kooch" ? 7 : 4; bottom: c.name === "dock" ? undefined : parent.bottom; top: c.name === "dock" ? parent.top : undefined }
                    Row { spacing: 3; anchors.verticalCenter: parent.verticalCenter; x: c.name === "kooch" ? (parent.width - width) / 2 : FA ? parent.width - width - 5 : 5
                        Repeater { model: c.name === "dock" ? 1 : 5; Rectangle { required property int index; width: screen.b * 0.6; height: width; radius: 3; color: ["#ffc49a", "#de8a1b", "#4b93f7", "#37b3d0", "#a985ea"][FA ? (c.name === "dock" ? 0 : 4 - index) : index] } } }
                    Rectangle { width: screen.b * 1.6; height: 3; radius: 2; color: c.day ? "#1c2340" : "white"; anchors.verticalCenter: parent.verticalCenter; x: c.name === "dock" ? (parent.width - width) / 2 : FA ? 6 : parent.width - width - 6 } }
                Rectangle { visible: c.name === "dock"; color: c.bar; radius: height / 3; height: screen.b * 1.2; width: row.width + 12; anchors { bottom: parent.bottom; bottomMargin: 6; horizontalCenter: parent.horizontalCenter }
                    Row { id: row; spacing: 4; anchors.centerIn: parent; Repeater { model: ["#de8a1b", "#4b93f7", "#37b3d0", "#a985ea"]; Rectangle { required property string modelData; width: screen.b * 0.75; height: width; radius: 3; color: modelData } } } }
                Rectangle { visible: c.name === "side"; color: c.bar; radius: 5; width: screen.b * 1.2; y: 6; height: parent.height - 12; x: FA ? parent.width - width - 6 : 6
                    Column { spacing: 3; y: 5; anchors.horizontalCenter: parent.horizontalCenter; Repeater { model: ["#ffc49a", "#de8a1b", "#4b93f7", "#37b3d0"]; Rectangle { required property string modelData; width: screen.b * 0.65; height: width; radius: 3; color: modelData } } } }
            }
            T { text: c.title; font.weight: c.chosen ? Font.Bold : Font.DemiBold; horizontalAlignment: Text.AlignHCenter }
            T { visible: c.note !== ""; text: c.note; opacity: 0.75; font.pixelSize: win.u * 0.72; horizontalAlignment: Text.AlignHCenter }
        }
        background: Item {}
    }
}
