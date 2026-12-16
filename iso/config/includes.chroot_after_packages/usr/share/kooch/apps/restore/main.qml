import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami

QQC.ApplicationWindow {
    id: win
    visible: true
    width: 760; height: 620; minimumWidth: 560; minimumHeight: 460
    title: FA ? "دکمه‌ی برگشت" : "Go back"
    color: Kirigami.Theme.backgroundColor
    LayoutMirroring.enabled: FA
    LayoutMirroring.childrenInherit: true
    function t(a, b) { return FA ? a : b }
    readonly property int u: Kirigami.Units.gridUnit
    readonly property color ink: Kirigami.Theme.textColor
    readonly property color sun: Kirigami.Theme.highlightColor
    readonly property color card: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(Kirigami.Theme.textColor, 0.06))
    property string problem: ""
    property bool done: false

    Connections {
        target: restore
        function onFinished(action, ok) {
            win.problem = ok ? "" : win.t("انجام نشد. شاید رمز نوشته نشد؛ دوباره بزنید.", "It did not work. Perhaps the password was not typed; try again.")
            if (ok && action === "back") win.done = true
        }
    }

    ColumnLayout {
        anchors { fill: parent; margins: win.u * 1.3 }
        spacing: win.u * 0.8

        T { font.pixelSize: win.u * 1.6; font.weight: Font.Bold
            text: win.done ? win.t("آماده است؛ کامپیوتر را دوباره راه بیندازید", "Ready; restart the computer") : restore.inside ? win.t("الان در سیستمِ یکی از روزهای قبل هستید", "You are in the system of an earlier day") : win.t("چیزی خراب شد؟ برگردید", "Something broke? Go back") }
        T { opacity: 0.85
            text: win.done ? win.t("بعد از راه‌اندازی دوباره، سیستم همان روزی است که انتخاب کردید. سیستم فعلی هم در فهرست می‌ماند تا اگر پشیمان شدید برگردید.", "After the restart the system is the one of the day you chose. The present one stays in the list, in case you change your mind.")
                : restore.inside ? win.t("اگر همه‌چیز درست است، همین را نگه دارید. اگر نه، کامپیوتر را دوباره راه بیندازید تا به سیستم قبلی برگردد.", "If everything works, keep it. If not, restart the computer and the previous system comes back.")
                : win.t("سیستم و برنامه‌ها به آن روز برمی‌گردند. عکس‌ها، سندها و فایل‌های شخصی شما دست نمی‌خورند.", "The system and programs go back to that day. Your photos, documents and personal files are not touched.") }

        RowLayout {
            visible: win.done || restore.inside !== ""
            spacing: win.u * 0.6
            Pill { visible: win.done; main: true; text: win.t("راه‌اندازی دوباره", "Restart now"); onClicked: restore.restart() }
            Pill { visible: !win.done && restore.inside !== ""; main: true; enabled: restore.busy === ""; text: win.t("همین را نگه دار", "Keep this one"); onClicked: restore.do("back", restore.inside) }
            Pill { visible: !win.done && restore.inside !== ""; text: win.t("برگرد به سیستم قبلی", "Return to the previous system"); onClicked: restore.restart() }
        }
        Rectangle { visible: win.problem !== ""; Layout.fillWidth: true; implicitHeight: bad.implicitHeight + win.u; radius: 12; color: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(Kirigami.Theme.negativeTextColor, 0.28))
            T { id: bad; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: win.u * 0.8 } color: win.ink; text: win.problem } }

        RowLayout {
            visible: restore.possible && !win.done && restore.inside === ""
            T { font.weight: Font.Bold; text: win.t("روزهای نگه‌داشته‌شده", "Days that were kept") }
            QQC.BusyIndicator { visible: restore.busy !== ""; implicitWidth: win.u * 1.6; implicitHeight: implicitWidth }
            Pill { enabled: restore.busy === ""; text: win.t("نگه داشتن همین حالا", "Keep today, now"); onClicked: restore.do("make", "manual") }
        }
        ListView {
            id: list
            visible: restore.possible && !win.done && restore.inside === ""
            Layout.fillWidth: true; Layout.fillHeight: true
            clip: true; spacing: win.u * 0.4; boundsBehavior: Flickable.StopAtBounds
            model: restore.points
            QQC.ScrollBar.vertical: QQC.ScrollBar {}
            delegate: Rectangle {
                id: row
                required property var modelData
                width: ListView.view.width - win.u * 0.7; height: win.u * 3.6; radius: 14; color: win.card
                RowLayout {
                    anchors { fill: parent; leftMargin: win.u; rightMargin: win.u * 0.7 }
                    ColumnLayout { spacing: 2
                        T { text: row.modelData.day + (FA ? "، ساعت " : ", ") + row.modelData.clock; font.weight: Font.DemiBold; maximumLineCount: 1 }
                        T { text: row.modelData.reason; opacity: 0.7; font.pixelSize: win.u * 0.74; maximumLineCount: 1 }
                    }
                    Pill { enabled: restore.busy === ""; text: win.t("برگرد به اینجا", "Go back to this"); onClicked: { sure.point = row.modelData; sure.open() } }
                }
            }
            T { anchors.centerIn: parent; width: parent.width * 0.8; visible: list.count === 0; horizontalAlignment: Text.AlignHCenter; opacity: 0.8
                text: win.t("هنوز روزی نگه داشته نشده است. سیستم هر روز خودش یکی می‌سازد؛ اولی را همین حالا بسازید.", "Nothing has been kept yet. The system makes one every day; make the first one now.") }
        }
        T { visible: !restore.possible; Layout.fillHeight: true; verticalAlignment: Text.AlignVCenter; horizontalAlignment: Text.AlignHCenter; opacity: 0.85
            text: win.t("روی این کامپیوتر در دسترس نیست. دکمه‌ی برگشت وقتی کار می‌کند که کوچ با نسخه‌ی ۰٫۷ یا تازه‌تر و با روش پیشنهادی روی دیسک نصب شده باشد؛ از روی فلش کار نمی‌کند.", "Not available on this computer. It works when KoochOS 0.7 or newer was installed on the disk in the suggested way; it does not work from the USB stick.") }
        T { visible: restore.possible && !win.done; opacity: 0.65; font.pixelSize: win.u * 0.74
            text: win.t("اگر میزکار اصلاً بالا نیامد: موقع روشن شدن، در منوی اول «Go back to an earlier day» را بزنید. این جای پشتیبان‌گیری را نمی‌گیرد؛ اگر خود دیسک خراب شود، این روزها هم از بین می‌روند.", "If the desktop does not start at all: choose “Go back to an earlier day” in the first menu while the computer starts. This does not replace a backup; if the disk itself fails, these days are lost too.") }
    }

    QQC.Popup {
        id: sure
        property var point: ({ day: "", clock: "", id: "" })
        parent: QQC.Overlay.overlay; anchors.centerIn: parent; modal: true; width: Math.min(win.u * 26, win.width - win.u * 2); padding: win.u
        background: Rectangle { radius: 18; color: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(win.ink, 0.08)); border { width: 1; color: Qt.alpha(win.ink, 0.15) } }
        contentItem: ColumnLayout {
            LayoutMirroring.enabled: FA; LayoutMirroring.childrenInherit: true
            spacing: win.u * 0.7
            T { font.pixelSize: win.u * 1.1; font.weight: Font.Bold; text: win.t("برگشت به ", "Go back to ") + sure.point.day + (FA ? "؟" : "?") }
            T { lineHeight: 1.3; opacity: 0.9; text: win.t("برنامه‌ها و تنظیم‌های سیستم که بعد از آن اضافه شده‌اند برداشته می‌شوند. فایل‌های شخصی می‌مانند. برای کامل شدن، کامپیوتر باید دوباره راه‌اندازی شود.", "Programs and system settings added after that are taken away. Personal files stay. The computer must restart to finish.") }
            RowLayout { Layout.alignment: Qt.AlignRight; spacing: win.u * 0.5
                Pill { text: win.t("بماند", "Stay"); onClicked: sure.close() }
                Pill { main: true; text: win.t("برگرد", "Go back"); onClicked: { sure.close(); restore.do("back", sure.point.id) } } }
        }
    }

    component T: Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; color: win.ink; wrapMode: Text.Wrap; elide: Text.ElideRight; font.pixelSize: win.u * 0.86; lineHeight: 1.15 }
    component Pill: QQC.AbstractButton {
        id: pill
        property bool main: false
        implicitHeight: win.u * 2; implicitWidth: Math.max(win.u * 4.4, lab.implicitWidth + win.u * 1.6)
        hoverEnabled: true; focusPolicy: Qt.StrongFocus; opacity: enabled ? 1 : 0.5
        Keys.onReturnPressed: clicked()
        background: Rectangle { radius: height / 2; color: pill.main ? (pill.hovered ? Qt.lighter(win.sun, 1.08) : win.sun) : Qt.tint(win.card, Qt.alpha(win.ink, pill.hovered ? 0.16 : 0.08)); border { width: pill.visualFocus ? 2 : 0; color: win.ink } }
        contentItem: Text { id: lab; text: pill.text; color: pill.main ? Kirigami.Theme.highlightedTextColor : win.ink; font.pixelSize: win.u * 0.82; font.weight: Font.DemiBold; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
    }
}
