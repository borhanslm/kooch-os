import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami

QQC.ApplicationWindow {
    id: win
    visible: true
    width: 760; height: 700; minimumWidth: 560; minimumHeight: 480
    title: FA ? "اینترنت" : "Internet"
    color: Kirigami.Theme.backgroundColor
    LayoutMirroring.enabled: FA
    LayoutMirroring.childrenInherit: true
    function t(a, b) { return FA ? a : b }
    readonly property int u: Kirigami.Units.gridUnit
    readonly property color ink: Kirigami.Theme.textColor
    readonly property color sun: Kirigami.Theme.highlightColor
    readonly property color card: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(ink, 0.06))
    readonly property var buttons: ({ radio: t("وای‌فای را روشن کن", "Turn Wi-Fi on"), again: t("دوباره وصل شو", "Connect again"), login: t("صفحه‌ی ورود", "Log-in page"), dns: t("DNS دیگر را امتحان کن", "Try another DNS") })

    Flickable {
        anchors.fill: parent; contentHeight: all.implicitHeight + win.u * 2.4; clip: true; boundsBehavior: Flickable.StopAtBounds
        QQC.ScrollBar.vertical: QQC.ScrollBar {}
        ColumnLayout {
            id: all
            anchors { left: parent.left; right: parent.right; top: parent.top; margins: win.u * 1.2 }
            spacing: win.u * 0.8

            Rectangle {
                Layout.fillWidth: true; implicitHeight: now.implicitHeight + win.u * 2; radius: 20
                readonly property color tone: [Kirigami.Theme.negativeTextColor, Kirigami.Theme.neutralTextColor, Kirigami.Theme.positiveTextColor][internet.state.level]
                id: big; color: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(tone, 0.16))
                ColumnLayout { id: now; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: win.u * 1.2 } spacing: win.u * 0.5
                    RowLayout { spacing: win.u * 0.7
                        Rectangle { implicitWidth: win.u * 0.9; implicitHeight: implicitWidth; radius: width / 2; color: big.tone }
                        T { font.pixelSize: win.u * 1.45; font.weight: Font.Bold; text: internet.state.title }
                        QQC.BusyIndicator { visible: internet.busy; implicitWidth: win.u * 1.6; implicitHeight: implicitWidth } }
                    T { text: internet.state.text }
                    T { visible: internet.problem !== ""; color: Kirigami.Theme.negativeTextColor; font.pixelSize: win.u * 0.76; text: internet.problem }
                    RowLayout { spacing: win.u * 0.5
                        Pill { visible: internet.state.button !== ""; main: true; enabled: !internet.busy; text: win.buttons[internet.state.button] || ""; onClicked: internet.press(internet.state.button) }
                        Pill { enabled: !internet.busy; text: win.t("بررسی دوباره", "Check again"); onClicked: internet.look() } } }
            }

            Rectangle {
                Layout.fillWidth: true; implicitHeight: sw.implicitHeight + win.u * 1.4; radius: 16; color: win.card
                RowLayout { id: sw; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: win.u } spacing: win.u
                    ColumnLayout { spacing: 2
                        T { font.weight: Font.Bold; text: win.t("تعویض خودکار", "Automatic switch") }
                        T { opacity: 0.8; font.pixelSize: win.u * 0.78; text: win.t("اگر وای‌فای وصل باشد ولی اینترنت نداشته باشد، کوچ بعد از حدود نیم دقیقه سراغ شبکه‌ی بعدی شما می‌رود. برای فهمیدنش، گاهی از یک سرور دبیان می‌پرسد «هستی؟»؛ چیز دیگری فرستاده نمی‌شود.",
                                                                                         "When a Wi-Fi is connected but has no internet, Kooch moves to your next network after about half a minute. To know it, a Debian server is asked now and then “are you there?”; nothing else is sent.") } }
                    QQC.Switch { id: toggle; checked: internet.switching; enabled: !internet.busy; Accessible.name: win.t("تعویض خودکار", "Automatic switch")
                        onToggled: { const want = checked; checked = Qt.binding(() => internet.switching); internet.setSwitching(want) } } }
            }

            Rectangle {
                Layout.fillWidth: true; implicitHeight: vp.implicitHeight + win.u * 1.4; radius: 16; color: win.card
                RowLayout { id: vp; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: win.u } spacing: win.u
                    Kirigami.Icon { source: "network-vpn"; implicitWidth: win.u * 1.6; implicitHeight: implicitWidth }
                    ColumnLayout { spacing: 2
                        T { font.weight: Font.Bold; text: win.t("وی‌پی‌ان (فیلترشکن)", "VPN") }
                        T { opacity: 0.8; font.pixelSize: win.u * 0.78; text: win.t("روشن و خاموش کردن، و افزودن از فایلی که فروشنده داده است.", "Turn it on or off, and add one from your provider's file.") } }
                    Pill { main: true; text: win.t("باز کردن", "Open"); onClicked: internet.vpn() } }
            }

            RowLayout { T { font.weight: Font.Bold; text: win.t("وای‌فای‌های شما، به ترتیب", "Your Wi-Fi networks, in order") }
                Pill { text: win.t("تنظیم کامل شبکه", "All network settings"); onClicked: internet.settings() } }
            T { visible: internet.networks.length === 0 && !internet.busy; opacity: 0.75; text: win.t("هنوز به وای‌فایی وصل نشده‌اید. از نشان شبکه کنار ساعت شروع کنید.", "No Wi-Fi was used yet. Start from the network sign next to the clock.") }
            Repeater {
                model: internet.networks
                Rectangle {
                    id: row
                    required property var modelData
                    required property int index
                    Layout.fillWidth: true; implicitHeight: win.u * 3; radius: 14; color: win.card; border { width: modelData.active ? 2 : 0; color: win.sun }
                    RowLayout { anchors { fill: parent; leftMargin: win.u * 0.9; rightMargin: win.u * 0.6 } spacing: win.u * 0.5
                        T { text: row.modelData.name; font.weight: Font.DemiBold; maximumLineCount: 1; elide: Text.ElideRight }
                        Text { color: win.ink; opacity: 0.7; font.pixelSize: win.u * 0.74; text: row.modelData.active ? win.t("وصل", "Connected") : row.modelData.signal > 0 ? win.t("در دسترس", "In reach") : win.t("اینجا نیست", "Not here") }
                        Pill { visible: !row.modelData.active && row.modelData.signal > 0; enabled: !internet.busy; text: win.t("وصل شو", "Connect"); onClicked: internet.use(row.modelData.uuid) }
                        QQC.ToolButton { icon.name: "go-up"; enabled: !internet.busy && row.index > 0; onClicked: internet.raiseNetwork(row.index, -1); Accessible.name: win.t("بالاتر", "Earlier") }
                        QQC.ToolButton { icon.name: "go-down"; enabled: !internet.busy && row.index < internet.networks.length - 1; onClicked: internet.raiseNetwork(row.index, 1); Accessible.name: win.t("پایین‌تر", "Later") } }
                }
            }

            T { Layout.topMargin: win.u * 0.4; font.weight: Font.Bold; text: win.t("نام‌یاب این شبکه (DNS)", "Name service of this network (DNS)"); visible: internet.connected }
            Flow {
                visible: internet.connected; Layout.fillWidth: true; spacing: win.u * 0.5; layoutDirection: FA ? Qt.RightToLeft : Qt.LeftToRight; LayoutMirroring.enabled: false
                Repeater { model: internet.names
                    Pill { required property var modelData; main: internet.dns === modelData.id; enabled: !internet.busy; text: modelData.name; onClicked: internet.setDns(modelData.id)
                        QQC.ToolTip.text: modelData.note; QQC.ToolTip.visible: hovered; QQC.ToolTip.delay: 300 } }
            }
            T { visible: internet.connected; opacity: 0.75; font.pixelSize: win.u * 0.76
                text: { const x = internet.names.find(n => n.id === internet.dns); return x ? x.name + ": " + x.note : win.t("DNS دلخواه خودتان", "Your own DNS") } }
        }
    }

    component T: Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; color: win.ink; wrapMode: Text.Wrap; font.pixelSize: win.u * 0.86; lineHeight: 1.2 }
    component Pill: QQC.AbstractButton {
        id: pill
        property bool main: false
        implicitHeight: win.u * 2; implicitWidth: Math.max(win.u * 4.4, lab.implicitWidth + win.u * 1.6)
        hoverEnabled: true; focusPolicy: Qt.StrongFocus; opacity: enabled ? 1 : 0.5
        Keys.onReturnPressed: clicked()
        background: Rectangle { radius: height / 2; color: pill.main ? (pill.hovered ? Qt.lighter(win.sun, 1.08) : win.sun) : Qt.tint(win.card, Qt.alpha(win.ink, pill.hovered ? 0.16 : 0.08)); border { width: pill.visualFocus ? 2 : 0; color: win.ink } }
        contentItem: Text { id: lab; text: pill.text; color: pill.main ? "#231d38" : win.ink; font.pixelSize: win.u * 0.82; font.weight: Font.DemiBold; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
    }
}
