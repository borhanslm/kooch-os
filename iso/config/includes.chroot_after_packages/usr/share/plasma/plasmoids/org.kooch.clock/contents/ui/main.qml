import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC
import org.kde.kirigami as Kirigami
import "../code/jalali.js" as J

PlasmoidItem {
    id: root
    readonly property bool fa: Qt.locale().name.indexOf("fa") === 0
    property date now: new Date()
    readonly property var today: J.fromDate(now)
    readonly property string time: num(J.two(now.getHours()) + ":" + J.two(now.getMinutes()))
    readonly property string day: fa ? J.week[J.weekday(now)] + " " + J.fa(today.d) + " " + J.months[today.m - 1] : Qt.formatDate(now, "ddd d MMM")
    function num(s) { return fa ? J.fa(s) : String(s) }

    Timer { interval: 1000 * (60 - root.now.getSeconds()) + 50; running: true; repeat: true; onTriggered: root.now = new Date() }
    // After sleep the timer is late, so the clock also looks whenever the mouse comes near.
    toolTipMainText: time
    toolTipSubText: fa ? day + " " + J.fa(today.y) + "\n\u2066" + Qt.locale("en_US").toString(now, "d MMMM yyyy") + "\u2069" : Qt.formatDate(now, Qt.DefaultLocaleLongDate)
    preferredRepresentation: compactRepresentation

    compactRepresentation: MouseArea {
        hoverEnabled: true
        onEntered: root.now = new Date()
        onClicked: root.expanded = !root.expanded
        readonly property bool upright: Plasmoid.formFactor === PlasmaCore.Types.Vertical
        readonly property bool thin: !upright && height < Kirigami.Units.gridUnit * 2.2
        Layout.minimumWidth: upright ? 0 : col.implicitWidth + Kirigami.Units.largeSpacing * 2
        Layout.maximumWidth: upright ? -1 : Layout.minimumWidth
        Layout.minimumHeight: upright ? col.implicitHeight + Kirigami.Units.largeSpacing * 2 : 0
        GridLayout {
            id: col
            anchors.centerIn: parent
            columns: parent.thin ? 2 : 1
            rowSpacing: 0; columnSpacing: Kirigami.Units.largeSpacing
            LayoutMirroring.enabled: root.fa
            PC.Label { Layout.alignment: Qt.AlignHCenter; text: root.time; font.weight: Font.DemiBold; font.pixelSize: Kirigami.Units.gridUnit * 0.86 }
            PC.Label { Layout.alignment: Qt.AlignHCenter; text: col.parent.upright && root.fa ? J.fa(root.today.d) + " " + J.months[root.today.m - 1] : root.day; font.pixelSize: Kirigami.Units.gridUnit * (col.parent.upright ? 0.6 : 0.68); opacity: 0.85 }
        }
    }

    fullRepresentation: Item {
        id: cal
        Layout.preferredWidth: Kirigami.Units.gridUnit * 19
        Layout.preferredHeight: Kirigami.Units.gridUnit * 23
        Layout.minimumWidth: Layout.preferredWidth
        Layout.minimumHeight: Layout.preferredHeight
        LayoutMirroring.enabled: root.fa
        LayoutMirroring.childrenInherit: true
        property int year: root.fa ? root.today.y : root.now.getFullYear()
        property int month: root.fa ? root.today.m : root.now.getMonth() + 1
        readonly property int days: root.fa ? J.length(year, month) : new Date(year, month, 0).getDate()
        readonly property date first: root.fa ? J.toDate(year, month, 1) : new Date(year, month - 1, 1, 12)
        readonly property int lead: root.fa ? J.weekday(first) : (first.getDay() + 6) % 7
        function move(n) { let k = year * 12 + month - 1 + n; year = Math.floor(k / 12); month = k % 12 + 1 }
        function home() { year = root.fa ? root.today.y : root.now.getFullYear(); month = root.fa ? root.today.m : root.now.getMonth() + 1 }
        Connections { target: root; function onExpandedChanged() { root.now = new Date(); cal.home() } }

        ColumnLayout {
            anchors { fill: parent; margins: Kirigami.Units.largeSpacing }
            spacing: Kirigami.Units.largeSpacing
            PC.Label { text: root.time; font.pixelSize: Kirigami.Units.gridUnit * 2.6; font.weight: Font.Light; Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft }
            PC.Label { text: root.toolTipSubText; Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; opacity: 0.8; lineHeight: 1.25 }
            RowLayout {
                Layout.fillWidth: true
                PC.Label {
                    Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; font.weight: Font.Bold; font.pixelSize: Kirigami.Units.gridUnit
                    text: root.fa ? J.months[cal.month - 1] + " " + J.fa(cal.year) : Qt.locale().standaloneMonthName(cal.month - 1) + " " + cal.year
                }
                PC.ToolButton { icon.name: "go-jump-today"; onClicked: cal.home(); PC.ToolTip.text: root.fa ? "امروز" : "Today"; PC.ToolTip.visible: hovered; Accessible.name: PC.ToolTip.text }
                PC.ToolButton { icon.name: root.fa ? "go-next" : "go-previous"; onClicked: cal.move(-1); Accessible.name: root.fa ? "ماه قبل" : "Previous month" }
                PC.ToolButton { icon.name: root.fa ? "go-previous" : "go-next"; onClicked: cal.move(1); Accessible.name: root.fa ? "ماه بعد" : "Next month" }
            }
            GridLayout {
                columns: 7; rowSpacing: 2; columnSpacing: 2
                Layout.fillWidth: true; Layout.fillHeight: true
                Repeater {
                    model: root.fa ? ["ش", "ی", "د", "س", "چ", "پ", "ج"] : ["M", "T", "W", "T", "F", "S", "S"]
                    PC.Label { required property string modelData; text: modelData; opacity: 0.6; Layout.fillWidth: true; Layout.preferredWidth: 10; horizontalAlignment: Text.AlignHCenter }
                }
                Repeater {
                    model: 42
                    Item {
                        required property int index
                        readonly property int d: index - cal.lead + 1
                        readonly property bool real: d >= 1 && d <= cal.days
                        readonly property bool isToday: real && d === (root.fa ? root.today.d : root.now.getDate()) && cal.month === (root.fa ? root.today.m : root.now.getMonth() + 1) && cal.year === (root.fa ? root.today.y : root.now.getFullYear())
                        readonly property string holiday: root.fa && real ? (J.holidays[cal.month + "/" + d] || "") : ""
                        readonly property bool off: root.fa ? index % 7 === 6 || holiday !== "" : index % 7 === 6
                        Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 10
                        Rectangle {
                            anchors.centerIn: parent; width: Math.min(parent.width, parent.height); height: width; radius: width / 2
                            color: parent.isToday ? Kirigami.Theme.highlightColor : hover.hovered && parent.real ? Qt.alpha(Kirigami.Theme.highlightColor, 0.2) : "transparent"
                        }
                        PC.Label {
                            anchors.centerIn: parent; visible: parent.real; text: root.num(parent.d)
                            color: parent.isToday ? Kirigami.Theme.highlightedTextColor : parent.off ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.textColor
                            font.weight: parent.isToday ? Font.Bold : Font.Normal
                        }
                        HoverHandler { id: hover }
                        PC.ToolTip.text: holiday
                        PC.ToolTip.visible: hover.hovered && holiday !== ""
                    }
                }
            }
        }
    }
}
