// صفحه‌ی «زبان کوچ» در تنظیمات: دو کارت بزرگ، هر کدام به زبان و جهت خودش.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    id: root
    function t(fa, en) { return kcm.persian ? fa : en }

    ColumnLayout {
        spacing: Kirigami.Units.largeSpacing

        QQC2.Label {
            Layout.fillWidth: true
            wrapMode: Text.Wrap
            text: root.t("زبان همه‌جای کامپیوتر را با یک کلیک عوض کنید: منوها، پنجره‌ها، تاریخ و عددها.",
                         "Change the language of the whole computer in one click: menus, windows, dates and numbers.")
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: Kirigami.Units.largeSpacing
            Choice { code: "fa"; name: "فارسی"; hello: "سلام"; day: "۲۶ آذر ۱۴۰۵ · ۱۲۳٬۴۵۶ ریال"; rtl: true }
            Choice { code: "en"; name: "English"; hello: "Hello"; day: "December 17, 2026 · 123,456"; rtl: false }
        }

        QQC2.CheckBox {
            id: everywhere
            checked: true
            enabled: !kcm.busy
            text: root.t("صفحه‌ی ورود و پیام‌های سیستم هم عوض شود (رمز مدیر می‌خواهد)",
                         "Also the login screen and system messages (asks for the administrator password)")
        }

        QQC2.BusyIndicator { visible: kcm.busy; running: kcm.busy }

        Kirigami.InlineMessage {
            Layout.fillWidth: true
            visible: kcm.done
            type: Kirigami.MessageType.Positive
            text: root.t("ذخیره شد. برای دیدن زبان تازه یک بار خارج و دوباره وارد شوید. صفحه‌ی ورود بعد از روشن شدن دوباره‌ی کامپیوتر عوض می‌شود.",
                         "Saved. Log out and in again to see the new language. The login screen follows after the next restart.")
            actions: [
                Kirigami.Action {
                    text: root.t("همین حالا خارج شو", "Log out now")
                    icon.name: "system-log-out"
                    onTriggered: kcm.logout()
                }
            ]
        }
        Kirigami.InlineMessage {
            Layout.fillWidth: true
            visible: kcm.done && kcm.loginKept
            type: Kirigami.MessageType.Warning
            text: root.t("زبان صفحه‌ی ورود عوض نشد (رمز مدیر وارد نشد). بقیه عوض شد.",
                         "The login screen kept its language (no administrator password). Everything else changed.")
        }
    }

    component Choice: QQC2.AbstractButton {
        id: c
        property string code
        property string name
        property string hello
        property string day
        property bool rtl
        readonly property bool chosen: kcm.current === code
        Layout.fillWidth: true
        Layout.preferredWidth: 1
        Layout.preferredHeight: Kirigami.Units.gridUnit * 8
        hoverEnabled: true
        enabled: !kcm.busy
        padding: Kirigami.Units.gridUnit
        Accessible.name: name
        onClicked: kcm.choose(code, everywhere.checked)
        background: Rectangle {
            radius: Kirigami.Units.cornerRadius * 3
            color: c.chosen ? Qt.alpha(Kirigami.Theme.highlightColor, 0.18)
                 : c.hovered ? Qt.alpha(Kirigami.Theme.textColor, 0.06) : Qt.alpha(Kirigami.Theme.textColor, 0.03)
            border.width: c.chosen ? 3 : c.visualFocus ? 2 : 1
            border.color: c.chosen || c.visualFocus ? Kirigami.Theme.highlightColor : Qt.alpha(Kirigami.Theme.textColor, 0.22)
        }
        contentItem: ColumnLayout {
            // هر کارت به زبان و جهت خودش نوشته می‌شود، هر زبانی که صفحه الان داشته باشد.
            LayoutMirroring.enabled: c.rtl
            LayoutMirroring.childrenInherit: true
            spacing: Kirigami.Units.smallSpacing
            QQC2.Label { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; text: c.name; font.pixelSize: Kirigami.Units.gridUnit * 1.5; font.weight: Font.Bold }
            QQC2.Label { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; text: c.hello; opacity: 0.85; font.pixelSize: Kirigami.Units.gridUnit * 1.1 }
            QQC2.Label { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; text: c.day; opacity: 0.65 }
            Item { Layout.fillHeight: true }
            QQC2.Label {
                Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft
                visible: c.chosen
                text: c.rtl ? "✓ زبان فعلی" : "✓ Current language"
                font.weight: Font.DemiBold
            }
        }
    }
}
