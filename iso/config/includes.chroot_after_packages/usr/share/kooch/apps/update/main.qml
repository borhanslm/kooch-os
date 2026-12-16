import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami
import "../../../plasma/plasmoids/org.kooch.clock/contents/code/jalali.js" as J

QQC.ApplicationWindow {
    id: win
    visible: true
    width: 800; height: 680; minimumWidth: 560; minimumHeight: 480
    title: FA ? "به‌روزرسانی کوچ" : "Kooch Update"
    color: Kirigami.Theme.backgroundColor
    LayoutMirroring.enabled: FA
    LayoutMirroring.childrenInherit: true
    function t(a, b) { return FA ? a : b }
    function num(n) { return FA ? String(n).replace(/\d/g, d => "۰۱۲۳۴۵۶۷۸۹"[d]) : String(n) }
    function day(d) { if (!FA) return d.toLocaleDateString(Qt.locale(), Locale.LongFormat); const j = J.fromDate(d); return J.week[J.weekday(d)] + " " + J.fa(j.d) + " " + J.months[j.m - 1] + " " + J.fa(j.y) }
    readonly property int u: Kirigami.Units.gridUnit
    readonly property color ink: Kirigami.Theme.textColor
    readonly property color sun: Kirigami.Theme.highlightColor
    readonly property color card: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(ink, 0.06))
    readonly property bool working: ["updating", "driver", "firmware"].indexOf(updates.busy) >= 0
    readonly property var kinds: ({ screen: t("کارت گرافیک", "Graphics card"), network: t("کارت شبکه", "Network card"), sound: t("کارت صدا", "Sound card") })
    // level: 0 trouble, 1 waiting, 2 good
    readonly property var now: working ? { level: 1, title: updates.busy === "updating" ? t("در حال به‌روزرسانی", "Updating") : t("در حال نصب درایور", "Installing the driver"), text: t("می‌توانید به کارتان برسید. کامپیوتر را خاموش نکنید.", "You can go on working. Do not turn the computer off.") }
        : updates.busy === "checking" && !updates.known ? { level: 1, title: t("در حال بررسی…", "Checking…"), text: t("سیستم، درایورها و برنامه‌ها.", "System, drivers and programs.") }
        : updates.problem !== "" ? { level: 0, title: t("این بار نشد", "It did not work this time"), text: updates.problem }
        : updates.restartNeeded ? { level: 1, title: t("یک راه‌اندازی دوباره مانده", "One restart to go"), text: t("به‌روزرسانی نصب شده و بعد از راه‌اندازی دوباره کامل می‌شود. عجله‌ای نیست؛ اول کارتان را ذخیره کنید.", "The update is installed and takes effect after a restart. No hurry; save your work first.") }
        : updates.total > 0 ? { level: 1, title: t(num(updates.total) + " به‌روزرسانی آماده است", updates.total === 1 ? "1 update is ready" : updates.total + " updates are ready"), text: t("پیش از شروع، از سیستم یک نقطه‌ی برگشت گرفته می‌شود.", "A restore point of the system is taken before it starts.") }
        : { level: 2, title: t("همه‌چیز به‌روز است", "Everything is up to date"), text: updates.last > 0 ? t("آخرین به‌روزرسانی: ", "Last update: ") + day(new Date(updates.last)) : t("نسخه‌ی کوچ: ", "KoochOS version: ") + num(updates.version) }
    Connections { target: updates; function onMessage(kind, text) { note.show(text) } }

    Flickable {
        anchors.fill: parent; contentHeight: all.implicitHeight + win.u * 2.4; clip: true; boundsBehavior: Flickable.StopAtBounds
        QQC.ScrollBar.vertical: QQC.ScrollBar {}
        ColumnLayout {
            id: all
            anchors { left: parent.left; right: parent.right; top: parent.top; margins: win.u * 1.2 }
            spacing: win.u * 0.7

            Rectangle {
                id: big
                readonly property color tone: [Kirigami.Theme.negativeTextColor, Kirigami.Theme.neutralTextColor, Kirigami.Theme.positiveTextColor][win.now.level]
                Layout.fillWidth: true; implicitHeight: head.implicitHeight + win.u * 2; radius: 20; color: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(tone, 0.16))
                ColumnLayout { id: head; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: win.u * 1.2 } spacing: win.u * 0.5
                    RowLayout { spacing: win.u * 0.7
                        Rectangle { implicitWidth: win.u * 0.9; implicitHeight: implicitWidth; radius: width / 2; color: big.tone }
                        T { font.pixelSize: win.u * 1.45; font.weight: Font.Bold; text: win.now.title }
                        QQC.BusyIndicator { visible: updates.busy !== "" && updates.busy !== "updating"; running: visible; implicitWidth: win.u * 1.6; implicitHeight: implicitWidth } }
                    T { text: win.now.text }
                    QQC.ProgressBar { Layout.fillWidth: true; visible: updates.busy === "updating"; value: updates.progress }
                    Flow { Layout.fillWidth: true; spacing: win.u * 0.5; layoutDirection: FA ? Qt.RightToLeft : Qt.LeftToRight; LayoutMirroring.enabled: false
                        Pill { main: true; visible: updates.restartNeeded && !win.working; text: win.t("راه‌اندازی دوباره", "Restart now"); onClicked: updates.restart() }
                        Pill { main: !updates.restartNeeded; visible: updates.total > 0 && !win.working; enabled: updates.busy === ""; text: win.t("به‌روزرسانی همه", "Update all"); onClicked: updates.all() }
                        Pill { visible: !win.working; enabled: updates.busy === ""; text: win.t("بررسی دوباره", "Check again"); onClicked: updates.look() }
                        Pill { visible: updates.busy === "updating"; text: win.t("انصراف", "Cancel"); onClicked: updates.stop() } } }
            }

            Group { icon: "kooch-menu"; title: win.t("قابلیت‌های تازه‌ی کوچ", "New in KoochOS"); rows: updates.found.kooch; visible: rows.length > 0; open: true
                note: win.t("نسخه‌ی ", "Version ") + win.num(updates.news.version); lines: updates.news.lines }
            Card { visible: updates.missed && updates.known; icon: "kooch-menu"; title: win.t("قابلیت‌های تازه‌ی کوچ", "New in KoochOS")
                text: win.t("این بار نشانی کوچ جواب نداد. بقیه‌ی به‌روزرسانی‌ها سر جایشان هستند؛ بعداً یا با یک اینترنت دیگر دوباره بررسی کنید.", "KoochOS's own address did not answer this time. Everything else works; check again later or on another network.") }
            Group { icon: "security-high"; title: win.t("سیستم و امنیت", "System and security"); rows: updates.found.system
                note: { const n = rows.filter(r => r.security).length; return n > 0 ? win.t(win.num(n) + " اصلاح امنیتی", n + (n === 1 ? " security fix" : " security fixes")) : "" } }
            Group { icon: "cpu"; title: win.t("درایور و سخت‌افزار", "Drivers and hardware"); rows: updates.found.drivers }
            Group { icon: "system-software-install"; title: win.t("برنامه‌های فروشگاه", "Programs from the store"); rows: updates.found.apps }

            // A driver that could be better, and cards that nothing knows
            Repeater {
                model: updates.cards
                Card {
                    id: one
                    required property var modelData
                    icon: modelData.kind === "screen" ? "video-display" : modelData.kind === "network" ? "network-wireless" : "audio-card"
                    title: win.kinds[modelData.kind] + ": " + (modelData.id !== "" ? win.t("درایور سازنده پیدا شد", "the maker has a driver") : win.t("درایور ندارد", "has no driver"))
                    text: "⁨" + modelData.name + "⁩\n" + (modelData.id === "nvidia" ? win.t("برای بازی و کار سه‌بعدی بهتر است. اگر تصویر الان خوب است، لازم نیست. حدود ۱۵۰ مگابایت دانلود دارد.", "Better for games and 3D work. Not needed if the picture is fine now. Downloads about 150 MB.")
                        : modelData.id === "broadcom" ? win.t("وای‌فای بدون این درایور کار نمی‌کند. برای نصبش با کابل یا اینترنت گوشی وصل شوید.", "Wi-Fi does not work without it. Connect by cable or by phone to install it.")
                        : win.t("کوچ این قطعه را نمی‌شناسد. شاید نسخه‌ی تازه‌تر سیستم آن را بشناسد.", "KoochOS does not know this part. A newer version of the system may."))
                    button: modelData.id !== "" && !updates.live ? win.t("نصب درایور", "Install the driver") : ""
                    onPressed: updates.driver(modelData.id)
                }
            }
            Repeater {
                model: updates.found.firmware
                Card {
                    required property var modelData
                    icon: "cpu"; title: win.t("نرم‌افزار داخلی قطعه (Firmware)", "Firmware of the hardware"); button: win.t("نصب", "Install"); onPressed: updates.firmware(modelData.id)
                    text: "⁨" + modelData.name + "  " + modelData.version + "⁩\n" + win.t("از خود سازنده می‌آید. اول لپ‌تاپ را به برق بزنید.", "Comes from the maker. Connect the charger first.")
                }
            }

            Rectangle {
                visible: !updates.live; Layout.fillWidth: true; implicitHeight: sw.implicitHeight + win.u * 1.4; radius: 16; color: win.card
                RowLayout { id: sw; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: win.u } spacing: win.u
                    ColumnLayout { spacing: 2
                        T { font.weight: Font.Bold; text: win.t("نصب خودکار اصلاح‌های امنیتی", "Install security fixes automatically") }
                        T { opacity: 0.8; font.pixelSize: win.u * 0.78; text: win.t("روزی یک بار و بی‌صدا. بقیه‌ی به‌روزرسانی‌ها فقط وقتی شما بزنید نصب می‌شوند، و کامپیوتر هیچ‌وقت خودش خاموش و روشن نمی‌شود.", "Quietly, once a day. Everything else is installed only when you click, and the computer never restarts by itself.") } }
                    QQC.Switch { checked: updates.automatic; enabled: updates.busy === ""; Accessible.name: win.t("نصب خودکار اصلاح‌های امنیتی", "Install security fixes automatically")
                        onToggled: { const want = checked; checked = Qt.binding(() => updates.automatic); updates.setAutomatic(want) } } }
            }
            RowLayout { visible: !updates.live; T { opacity: 0.8; font.pixelSize: win.u * 0.8; text: win.t("بعد از به‌روزرسانی چیزی خراب شد؟", "Did an update break something?") }
                Pill { text: win.t("دکمه‌ی برگشت", "Go back"); onClicked: updates.goBack() } }
        }
    }

    Rectangle {
        id: note
        function show(text) { noteText.text = text; opacity = 1; hide.restart() }
        anchors { bottom: parent.bottom; horizontalCenter: parent.horizontalCenter; bottomMargin: win.u }
        width: Math.min(win.width - win.u * 3, noteText.implicitWidth + win.u * 2); height: noteText.height + win.u * 1.1; radius: 14; opacity: 0; visible: opacity > 0
        color: win.ink; Behavior on opacity { NumberAnimation { duration: 160 } }
        Text { id: noteText; anchors.centerIn: parent; width: Math.min(implicitWidth, win.width - win.u * 5); wrapMode: Text.Wrap; horizontalAlignment: Text.AlignHCenter; color: win.color; font.pixelSize: win.u * 0.84; font.weight: Font.DemiBold }
        Timer { id: hide; interval: 7000; onTriggered: note.opacity = 0 }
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
    component Card: Rectangle {
        id: c
        property string icon; property string title; property string text; property string button
        signal pressed()
        Layout.fillWidth: true; implicitHeight: inner.implicitHeight + win.u * 1.4; radius: 16; color: win.card
        RowLayout { id: inner; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: win.u } spacing: win.u * 0.8
            Kirigami.Icon { source: c.icon; implicitWidth: win.u * 1.9; implicitHeight: implicitWidth }
            ColumnLayout { spacing: 2
                T { font.weight: Font.Bold; text: c.title }
                T { opacity: 0.8; font.pixelSize: win.u * 0.78; text: c.text } }
            Pill { visible: c.button !== ""; enabled: updates.busy === ""; text: c.button; onClicked: c.pressed() } }
    }
    // One kind of update: a line with a number; the names are there for who wants to see them.
    component Group: Rectangle {
        id: g
        property string icon; property string title; property string note; property var rows: []; property var lines: []
        property bool open: false
        readonly property bool some: rows.length > 0
        Layout.fillWidth: true; implicitHeight: body.implicitHeight + win.u * 1.2; radius: 16; color: win.card
        ColumnLayout { id: body; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: win.u } spacing: win.u * 0.35
            QQC.AbstractButton {
                Layout.fillWidth: true; implicitHeight: win.u * 2; enabled: g.some; Accessible.name: g.title; onClicked: g.open = !g.open
                contentItem: RowLayout { spacing: win.u * 0.8
                    Kirigami.Icon { source: g.icon; implicitWidth: win.u * 1.6; implicitHeight: implicitWidth }
                    T { font.weight: Font.Bold; text: g.title }
                    Text { color: Kirigami.Theme.neutralTextColor; font.pixelSize: win.u * 0.76; font.weight: Font.DemiBold; text: g.note; visible: g.some && text !== "" }
                    Text { color: win.ink; opacity: 0.75; font.pixelSize: win.u * 0.8; text: g.some ? win.t(win.num(g.rows.length) + " تا", g.rows.length) : updates.known ? win.t("به‌روز", "Up to date") : "…" }
                    Kirigami.Icon { visible: g.some; source: g.open ? "go-up" : "go-down"; implicitWidth: win.u; implicitHeight: implicitWidth } }
            }
            Repeater { model: g.open ? g.lines : []; T { required property string modelData; text: "•  " + modelData } }
            Repeater { model: g.open && g.lines.length === 0 ? g.rows.slice(0, 80) : []
                RowLayout { id: line; required property var modelData; spacing: win.u * 0.6
                    Text { text: line.modelData.name; color: win.ink; font.weight: Font.DemiBold; font.pixelSize: win.u * 0.76 }
                    T { text: line.modelData.summary; maximumLineCount: 1; elide: Text.ElideRight; opacity: 0.65; font.pixelSize: win.u * 0.7 }
                    Text { visible: line.modelData.security; text: win.t("امنیتی", "Security"); color: Kirigami.Theme.neutralTextColor; font.pixelSize: win.u * 0.7; font.weight: Font.Bold }
                    Text { text: line.modelData.version; color: win.ink; opacity: 0.65; font.pixelSize: win.u * 0.68; elide: Text.ElideRight; Layout.maximumWidth: win.u * 9 } } }
        }
    }
}
