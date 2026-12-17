import QtQuick
import QtQuick.Layouts
import QtQuick.Dialogs
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami

QQC.ApplicationWindow {
    id: win
    visible: true
    width: 720; height: 640; minimumWidth: 520; minimumHeight: 460
    title: FA ? "وی‌پی‌ان (فیلترشکن)" : "VPN"
    color: Kirigami.Theme.backgroundColor
    LayoutMirroring.enabled: FA
    LayoutMirroring.childrenInherit: true
    function t(a, b) { return FA ? a : b }
    readonly property int u: Kirigami.Units.gridUnit
    readonly property color ink: Kirigami.Theme.textColor
    readonly property color sun: Kirigami.Theme.highlightColor
    readonly property color good: Kirigami.Theme.positiveTextColor
    readonly property color card: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(ink, 0.06))
    readonly property var on: vpn.items.find(x => x.on)
    readonly property var starting: vpn.items.find(x => x.starting)

    FileDialog {
        id: pick
        title: win.t("فایل VPN را انتخاب کنید", "Choose the VPN file")
        nameFilters: [win.t("فایل‌های VPN (*.ovpn *.conf)", "VPN files (*.ovpn *.conf)"), win.t("همه‌ی فایل‌ها (*)", "All files (*)")]
        onAccepted: vpn.choose(selectedFile.toString())
    }

    Flickable {
        anchors.fill: parent; contentHeight: all.implicitHeight + win.u * 2.4; clip: true; boundsBehavior: Flickable.StopAtBounds
        QQC.ScrollBar.vertical: QQC.ScrollBar {}
        ColumnLayout {
            id: all
            anchors { left: parent.left; right: parent.right; top: parent.top; margins: win.u * 1.2 }
            spacing: win.u * 0.8

            // Now: on or off, in one sentence.
            Rectangle {
                id: big
                Layout.fillWidth: true; implicitHeight: now.implicitHeight + win.u * 2; radius: 20
                readonly property color tone: win.on ? win.good : win.starting ? Kirigami.Theme.neutralTextColor : Qt.alpha(win.ink, 0.45)
                color: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(tone, 0.16))
                ColumnLayout { id: now; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: win.u * 1.2 } spacing: win.u * 0.4
                    RowLayout { spacing: win.u * 0.7
                        Kirigami.Icon { source: win.on ? "network-vpn" : "network-vpn-disconnected"; implicitWidth: win.u * 1.6; implicitHeight: implicitWidth; color: big.tone; isMask: true }
                        T { font.pixelSize: win.u * 1.4; font.weight: Font.Bold
                            text: win.on ? win.t("وی‌پی‌ان روشن است", "VPN is on") : win.starting ? win.t("در حال وصل شدن…", "Connecting…") : win.t("وی‌پی‌ان خاموش است", "VPN is off") }
                        QQC.BusyIndicator { visible: vpn.busy !== "" || !!win.starting; implicitWidth: win.u * 1.6; implicitHeight: implicitWidth } }
                    T { opacity: 0.85
                        text: win.on ? win.t("همه‌ی اینترنت این کامپیوتر از راه «\u2068" + win.on.name + "\u2069» می‌رود.", "All internet of this computer goes through “" + win.on.name + "”.")
                            : vpn.items.length ? win.t("یکی را از فهرست پایین روشن کنید.", "Turn one on in the list below.")
                            : win.t("هنوز وی‌پی‌انی ندارید. فایلی را که فروشنده‌ی VPN به شما داده است اضافه کنید.", "You have no VPN yet. Add the file your VPN provider gave you.") }
                    T { visible: vpn.problem !== ""; color: Kirigami.Theme.negativeTextColor; font.pixelSize: win.u * 0.8; text: vpn.problem }
                    T { visible: vpn.note !== ""; color: win.good; font.pixelSize: win.u * 0.8; text: vpn.note } }
            }

            // Your VPNs: one switch each.
            Repeater {
                model: vpn.items
                Rectangle {
                    id: row
                    required property var modelData
                    property bool asking: false
                    Layout.fillWidth: true; implicitHeight: win.u * 3.4; radius: 14; color: win.card
                    border { width: modelData.on ? 2 : 0; color: win.good }
                    RowLayout { anchors { fill: parent; leftMargin: win.u * 0.9; rightMargin: win.u * 0.6 } spacing: win.u * 0.5
                        ColumnLayout { spacing: 1; Layout.fillWidth: true
                            T { text: row.modelData.name; font.weight: Font.DemiBold; maximumLineCount: 1; elide: Text.ElideRight }
                            T { opacity: 0.65; font.pixelSize: win.u * 0.72; text: row.modelData.kind + " · " + (row.modelData.on ? win.t("روشن", "On") : row.modelData.starting ? win.t("در حال وصل شدن", "Connecting") : win.t("خاموش", "Off")) } }
                        Pill { visible: row.asking; danger: true; text: win.t("بله، پاک کن", "Yes, delete"); onClicked: vpn.remove(row.modelData.uuid) }
                        Pill { visible: row.asking; text: win.t("نه", "No"); onClicked: row.asking = false }
                        QQC.ToolButton { visible: !row.asking; icon.name: "configure"; onClicked: vpn.edit(row.modelData.uuid)
                            Accessible.name: win.t("تنظیم", "Settings"); QQC.ToolTip.text: Accessible.name; QQC.ToolTip.visible: hovered; QQC.ToolTip.delay: 300 }
                        QQC.ToolButton { visible: !row.asking; icon.name: "edit-delete"; enabled: vpn.busy === ""; onClicked: row.asking = true
                            Accessible.name: win.t("پاک کردن", "Delete"); QQC.ToolTip.text: Accessible.name; QQC.ToolTip.visible: hovered; QQC.ToolTip.delay: 300 }
                        QQC.Switch {
                            visible: !row.asking
                            checked: row.modelData.on || row.modelData.starting
                            enabled: vpn.busy === ""
                            Accessible.name: row.modelData.name
                            onToggled: { const want = checked; checked = Qt.binding(() => row.modelData.on || row.modelData.starting); vpn.turn(row.modelData.uuid, want) } } }
                }
            }

            // Add one.
            Rectangle {
                Layout.fillWidth: true; implicitHeight: add.implicitHeight + win.u * 2; radius: 16; color: win.card
                ColumnLayout { id: add; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: win.u * 1.1 } spacing: win.u * 0.6
                    T { font.weight: Font.Bold; text: win.t("افزودن وی‌پی‌ان", "Add a VPN") }

                    ColumnLayout { visible: vpn.ready.path === ""; spacing: win.u * 0.6; Layout.fillWidth: true
                        T { opacity: 0.8; font.pixelSize: win.u * 0.8
                            text: win.t("بیشتر فروشنده‌ها یک فایل OpenVPN (‎.ovpn) یا WireGuard (‎.conf) می‌دهند. همان را اینجا بیاورید.",
                                        "Most providers give an OpenVPN (.ovpn) or WireGuard (.conf) file. Bring it here.") }
                        Flow { Layout.fillWidth: true; spacing: win.u * 0.5
                            Pill { main: true; text: win.t("انتخاب فایل VPN…", "Choose a VPN file…"); onClicked: pick.open() }
                            Pill { text: win.t("نوع‌های دیگر (L2TP، IKEv2، Cisco، SSTP…)", "Other kinds (L2TP, IKEv2, Cisco, SSTP…)"); onClicked: vpn.edit("") } } }

                    ColumnLayout { visible: vpn.ready.path !== ""; spacing: win.u * 0.5; Layout.fillWidth: true
                        T { opacity: 0.8; font.pixelSize: win.u * 0.8
                            text: vpn.ready.kind === "" ? win.t("این فایل VPN شناخته نشد. فایل OpenVPN (‎.ovpn) یا WireGuard (‎.conf) لازم است.", "This is not a VPN file we know. An OpenVPN (.ovpn) or WireGuard (.conf) file is needed.")
                                : (vpn.ready.kind === "openvpn" ? "OpenVPN" : "WireGuard") + win.t(" · آماده‌ی افزودن", " · ready to add") }
                        Label { text: win.t("نام", "Name") }
                        QQC.TextField { id: name; Layout.fillWidth: true; text: vpn.ready.name; enabled: vpn.ready.kind !== "" }
                        Label { visible: vpn.ready.login; text: win.t("نام کاربری (از فروشنده)", "User name (from your provider)") }
                        QQC.TextField { id: user; visible: vpn.ready.login; Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; LayoutMirroring.enabled: false }
                        Label { visible: vpn.ready.login; text: win.t("رمز", "Password") }
                        QQC.TextField { id: pass; visible: vpn.ready.login; Layout.fillWidth: true; echoMode: TextInput.Password; horizontalAlignment: Text.AlignLeft; LayoutMirroring.enabled: false }
                        RowLayout { spacing: win.u * 0.5
                            Pill { main: true; enabled: vpn.ready.kind !== "" && vpn.busy === ""; text: win.t("افزودن", "Add"); onClicked: { vpn.add(name.text, user.text, pass.text); pass.text = "" } }
                            Pill { text: win.t("انصراف", "Cancel"); onClicked: { vpn.cancel(); user.text = ""; pass.text = "" } } } }
                }
            }

            T { opacity: 0.65; font.pixelSize: win.u * 0.74
                text: win.t("وی‌پی‌ان روشن، در نشان شبکه کنار ساعت هم با یک قفل دیده می‌شود. کوچ هیچ VPN یا سروری از خودش ندارد و چیزی را جایی نمی‌فرستد.",
                            "A VPN that is on also shows as a lock on the network sign next to the clock. KoochOS has no VPN or server of its own and sends nothing anywhere.") }
        }
    }

    component T: Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; color: win.ink; wrapMode: Text.Wrap; font.pixelSize: win.u * 0.86; lineHeight: 1.2 }
    component Label: Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; color: win.ink; opacity: 0.8; font.pixelSize: win.u * 0.76 }
    component Pill: QQC.AbstractButton {
        id: pill
        property bool main: false
        property bool danger: false
        implicitHeight: win.u * 2; implicitWidth: Math.max(win.u * 4.4, lab.implicitWidth + win.u * 1.6)
        hoverEnabled: true; focusPolicy: Qt.StrongFocus; opacity: enabled ? 1 : 0.5
        Keys.onReturnPressed: clicked()
        background: Rectangle { radius: height / 2
            color: pill.danger ? Kirigami.Theme.negativeTextColor : pill.main ? (pill.hovered ? Qt.lighter(win.sun, 1.08) : win.sun) : Qt.tint(win.card, Qt.alpha(win.ink, pill.hovered ? 0.16 : 0.08))
            border { width: pill.visualFocus ? 2 : 0; color: win.ink } }
        contentItem: Text { id: lab; text: pill.text; color: pill.main ? "#231d38" : pill.danger ? "white" : win.ink; font.pixelSize: win.u * 0.82; font.weight: Font.DemiBold; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
    }
}
