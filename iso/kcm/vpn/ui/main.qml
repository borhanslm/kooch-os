// صفحه‌ی «وی‌پی‌ان» در تنظیمات: یک دکمه‌ی بزرگ به پنجره‌ی ساده‌ی وی‌پی‌ان کوچ.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    function t(fa, en) { return kcm.persian ? fa : en }

    ColumnLayout {
        spacing: Kirigami.Units.largeSpacing * 2

        Kirigami.Icon {
            Layout.alignment: Qt.AlignHCenter
            Layout.topMargin: Kirigami.Units.gridUnit * 2
            source: "network-vpn"
            implicitWidth: Kirigami.Units.gridUnit * 5
            implicitHeight: implicitWidth
        }
        QQC2.Label {
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
            font.pixelSize: Kirigami.Units.gridUnit * 1.4
            font.weight: Font.Bold
            text: t("وی‌پی‌ان (فیلترشکن)", "VPN")
        }
        QQC2.Label {
            Layout.fillWidth: true
            Layout.maximumWidth: Kirigami.Units.gridUnit * 28
            Layout.alignment: Qt.AlignHCenter
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.Wrap
            opacity: 0.85
            text: t("فایلی را که فروشنده‌ی VPN داده است (‎.ovpn یا ‎.conf) اضافه کنید و با یک کلید روشن و خاموشش کنید.",
                    "Add the file your VPN provider gave you (.ovpn or .conf) and turn it on or off with one switch.")
        }
        QQC2.Button {
            Layout.alignment: Qt.AlignHCenter
            icon.name: "network-vpn"
            text: t("باز کردن وی‌پی‌ان", "Open VPN")
            highlighted: true
            onClicked: kcm.open()
        }
        QQC2.Button {
            Layout.alignment: Qt.AlignHCenter
            flat: true
            text: t("تنظیم پیشرفته‌ی شبکه", "Advanced network settings")
            onClicked: kcm.advanced()
        }
    }
}
