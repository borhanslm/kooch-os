import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami

QQC.ApplicationWindow {
    id: win
    visible: true
    width: 720; height: 560; minimumWidth: 520; minimumHeight: 460
    title: FA ? "زبان" : "Language"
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

        RowLayout {
            T { font.pixelSize: win.u * 1.6; font.weight: Font.Bold; text: win.title }
            QQC.BusyIndicator { visible: language.busy; implicitWidth: win.u * 1.8; implicitHeight: implicitWidth }
        }
        T { opacity: 0.8; text: win.t("زبان همه‌جای کامپیوتر را با یک کلیک عوض کنید: منوها، پنجره‌ها، تاریخ و عددها.", "Change the language of the whole computer in one click: menus, windows, dates and numbers.") }

        RowLayout {
            Layout.topMargin: win.u * 0.4
            spacing: win.u * 0.8
            Choice { code: "fa"; name: "فارسی"; hello: "سلام"; day: "۲۶ آذر ۱۴۰۵ · ۱۲۳٬۴۵۶ ریال"; rtl: true }
            Choice { code: "en"; name: "English"; hello: "Hello"; day: "December 17, 2026 · 123,456"; rtl: false }
        }

        QQC.CheckBox {
            id: everywhere
            checked: true
            enabled: !language.busy
            text: win.t("صفحه‌ی ورود و پیام‌های سیستم هم عوض شود (رمز مدیر می‌خواهد)", "Also the login screen and system messages (asks for the administrator password)")
        }

        // After a change: the desktop takes the language the next time you come in.
        Rectangle {
            Layout.fillWidth: true
            visible: language.done
            radius: 14
            color: Qt.alpha(win.sun, 0.14)
            border { width: 1; color: Qt.alpha(win.sun, 0.6) }
            implicitHeight: doneRow.implicitHeight + win.u * 1.4
            RowLayout {
                id: doneRow
                anchors { fill: parent; margins: win.u * 0.7 }
                spacing: win.u * 0.6
                Kirigami.Icon { source: "system-log-out"; implicitWidth: win.u * 1.6; implicitHeight: implicitWidth }
                T { text: win.t("ذخیره شد. برای دیدن زبان تازه یک بار خارج و دوباره وارد شوید. صفحه‌ی ورود بعد از روشن شدن دوباره‌ی کامپیوتر عوض می‌شود.", "Saved. Log out and in again to see the new language. The login screen follows after the next restart.") }
                QQC.Button {
                    text: win.t("همین حالا خارج شو", "Log out now")
                    icon.name: "system-log-out"
                    onClicked: language.logout()
                }
            }
        }
        T { visible: language.problem !== ""; color: Kirigami.Theme.negativeTextColor; text: language.problem }

        Item { Layout.fillHeight: true }
        QQC.Button {
            text: win.t("تنظیمات بیشتر زبان و منطقه", "More language and region settings")
            icon.name: "configure"
            onClicked: language.more()
        }
    }

    component T: Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; color: win.ink; wrapMode: Text.Wrap; font.pixelSize: win.u * 0.86; lineHeight: 1.2 }

    component Choice: QQC.AbstractButton {
        id: c
        property string code
        property string name
        property string hello
        property string day
        property bool rtl
        readonly property bool chosen: language.current === code
        Layout.fillWidth: true; Layout.preferredWidth: 1; Layout.preferredHeight: win.u * 9
        hoverEnabled: true; focusPolicy: Qt.StrongFocus; enabled: !language.busy
        Accessible.name: name
        onClicked: language.choose(code, everywhere.checked)
        Keys.onReturnPressed: clicked()
        background: Rectangle {
            radius: 16
            color: c.chosen ? Qt.alpha(win.sun, 0.16) : c.hovered ? Qt.alpha(win.ink, 0.06) : Qt.alpha(win.ink, 0.03)
            border { width: c.chosen ? 3 : c.visualFocus ? 2 : 1; color: c.chosen || c.visualFocus ? win.sun : Qt.alpha(win.ink, 0.22) }
        }
        contentItem: ColumnLayout {
            spacing: win.u * 0.3
            // Each card is written in its own language and direction, whatever the window is in now.
            LayoutMirroring.enabled: c.rtl
            LayoutMirroring.childrenInherit: true
            Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; text: c.name; color: win.ink; font.pixelSize: win.u * 1.5; font.weight: Font.Bold }
            Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; text: c.hello; color: win.ink; opacity: 0.85; font.pixelSize: win.u * 1.1 }
            Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; text: c.day; color: win.ink; opacity: 0.65; font.pixelSize: win.u * 0.8 }
            Item { Layout.fillHeight: true }
            Text {
                Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft
                visible: c.chosen
                text: c.rtl ? "✓ زبان فعلی" : "✓ Current language"
                color: win.ink; font.pixelSize: win.u * 0.8; font.weight: Font.DemiBold
            }
        }
    }
}
