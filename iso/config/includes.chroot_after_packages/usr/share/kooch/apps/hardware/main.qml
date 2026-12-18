import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami

QQC.ApplicationWindow {
    id: win
    visible: true
    width: 760; height: 760; minimumWidth: 560; minimumHeight: 500
    title: FA ? "بررسی سخت‌افزار" : "Hardware check"
    color: Kirigami.Theme.backgroundColor
    LayoutMirroring.enabled: FA
    LayoutMirroring.childrenInherit: true
    function t(a, b) { return FA ? a : b }
    readonly property int u: Kirigami.Units.gridUnit
    readonly property color ink: Kirigami.Theme.textColor
    readonly property color sun: Kirigami.Theme.highlightColor
    readonly property color card: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(ink, 0.06))
    function tone(state) {
        return state === "good" ? Kirigami.Theme.positiveTextColor : state === "warn" ? Kirigami.Theme.neutralTextColor
             : state === "bad" ? Kirigami.Theme.negativeTextColor : state === "ask" ? win.sun : Qt.alpha(win.ink, 0.4)
    }
    readonly property int problems: check.rows.filter(r => r.state === "bad" || r.state === "warn").length
    readonly property int waiting: check.rows.filter(r => r.state === "ask").length

    Flickable {
        anchors.fill: parent; contentHeight: all.implicitHeight + win.u * 2.4; clip: true; boundsBehavior: Flickable.StopAtBounds
        QQC.ScrollBar.vertical: QQC.ScrollBar {}
        ColumnLayout {
            id: all
            anchors { left: parent.left; right: parent.right; top: parent.top; margins: win.u * 1.2 }
            spacing: win.u * 0.6

            // The computer, and how far the check has come.
            Rectangle {
                Layout.fillWidth: true; implicitHeight: head.implicitHeight + win.u * 2; radius: 20
                color: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(win.problems ? Kirigami.Theme.neutralTextColor : Kirigami.Theme.positiveTextColor, 0.14))
                ColumnLayout { id: head; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: win.u * 1.2 } spacing: win.u * 0.35
                    RowLayout { spacing: win.u * 0.6
                        T { font.pixelSize: win.u * 1.35; font.weight: Font.Bold; text: check.model }
                        QQC.BusyIndicator { visible: check.busy; implicitWidth: win.u * 1.5; implicitHeight: implicitWidth } }
                    T { opacity: 0.75; font.pixelSize: win.u * 0.78; text: check.summary }
                    T { text: check.busy ? win.t("در حال بررسی…", "Checking…")
                              : win.waiting ? win.t("چند بخش جواب شما را می‌خواهد؛ پایین‌تر ببینید.", "A few parts need your answer; see below.")
                              : win.problems ? win.t("بیشتر بخش‌ها کار می‌کنند. ایرادها را پایین‌تر ببینید.", "Most parts work. See the problems below.")
                              : win.t("همه‌ی بخش‌ها کار می‌کنند.", "Every part works.") } }
            }

            Repeater {
                model: check.rows
                Rectangle {
                    id: row
                    required property var modelData
                    Layout.fillWidth: true; implicitHeight: line.implicitHeight + win.u * 1.3; radius: 14; color: win.card
                    RowLayout {
                        id: line
                        anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; leftMargin: win.u; rightMargin: win.u }
                        spacing: win.u * 0.7
                        Item {
                            implicitWidth: win.u * 2; implicitHeight: win.u * 2
                            Kirigami.Icon { anchors.fill: parent; source: row.modelData.icon }
                            Rectangle {
                                width: win.u * 0.75; height: width; radius: width / 2; color: win.tone(row.modelData.state)
                                anchors { right: parent.right; bottom: parent.bottom; margins: -2 }
                                border { width: 2; color: win.card }
                            }
                        }
                        ColumnLayout { Layout.fillWidth: true; spacing: 2
                            T { font.weight: Font.DemiBold; text: row.modelData.title; opacity: row.modelData.state === "none" ? 0.6 : 1 }
                            T { visible: text !== ""; opacity: 0.72; font.pixelSize: win.u * 0.76; text: row.modelData.text } }
                        Pill { visible: row.modelData.action !== ""; main: true; text: row.modelData.action; onClicked: check.act(row.modelData.key) }
                        Pill { visible: !!row.modelData.open; text: row.modelData.open || ""; onClicked: check.battery() }
                        Pill { visible: row.modelData.ask === true; text: win.t("بله، کار کرد", "Yes, it works"); onClicked: check.tell(row.modelData.key, true) }
                        Pill { visible: row.modelData.ask === true; text: win.t("نه", "No"); onClicked: check.tell(row.modelData.key, false) }
                    }
                }
            }

            RowLayout { Layout.topMargin: win.u * 0.4; spacing: win.u * 0.5
                Pill { main: true; enabled: !check.busy; text: win.t("ساختن گزارش", "Make the report"); onClicked: check.report() }
                Pill { enabled: !check.busy; text: win.t("بررسی دوباره", "Check again"); onClicked: check.look() }
                Pill { visible: check.saved !== ""; text: win.t("باز کردن پوشه", "Open the folder"); onClicked: check.show() } }
            T { visible: check.saved !== ""; color: Kirigami.Theme.positiveTextColor; font.pixelSize: win.u * 0.78
                text: win.t("گزارش ذخیره شد: ", "The report was saved: ") + "⁨" + check.saved + "⁩" }
            T { opacity: 0.6; font.pixelSize: win.u * 0.72
                text: win.t("گزارش فقط روی همین کامپیوتر ذخیره می‌شود و چیزی جایی فرستاده نمی‌شود. اگر خواستید، فایلش را برای سازندگان کوچ بفرستید؛ شماره‌ی سریال و نشانی شبکه در آن نیست.",
                            "The report is only saved on this computer and nothing is sent anywhere. If you like, send the file to the KoochOS makers; it holds no serial numbers or network addresses.") }
        }
    }

    component T: Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; color: win.ink; wrapMode: Text.Wrap; font.pixelSize: win.u * 0.86; lineHeight: 1.2 }
    component Pill: QQC.AbstractButton {
        id: pill
        property bool main: false
        implicitHeight: win.u * 2; implicitWidth: Math.max(win.u * 4, lab.implicitWidth + win.u * 1.6)
        hoverEnabled: true; focusPolicy: Qt.StrongFocus; opacity: enabled ? 1 : 0.5
        Keys.onReturnPressed: clicked()
        background: Rectangle { radius: height / 2; color: pill.main ? (pill.hovered ? Qt.lighter(win.sun, 1.08) : win.sun) : Qt.tint(win.card, Qt.alpha(win.ink, pill.hovered ? 0.16 : 0.08)); border { width: pill.visualFocus ? 2 : 0; color: win.ink } }
        contentItem: Text { id: lab; text: pill.text; color: pill.main ? "#231d38" : win.ink; font.pixelSize: win.u * 0.82; font.weight: Font.DemiBold; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
    }
}
