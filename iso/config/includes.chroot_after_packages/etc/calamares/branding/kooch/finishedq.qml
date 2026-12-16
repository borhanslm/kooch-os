import io.calamares.core 1.0
import io.calamares.ui 1.0
import QtQuick

DPage {
    id: p
    readonly property bool failed: config.failed
    title: failed ? dawn.t("نصب کامل نشد", "The installation did not finish") : dawn.t("کوچ آماده است", "KoochOS is ready")
    help: failed ? dawn.t("کوچ هنوز از روی فلش کار می‌کند. یک بار دیگر نصب را اجرا کنید. اگر دوباره نشد، متن زیر را برای پشتیبانی بفرستید.",
                          "KoochOS still runs from the USB stick. Run the installer once more. If it fails again, send the text below to support.")
                 : dawn.t("کامپیوتر را دوباره روشن کنید. وقتی صفحه خاموش شد، فلش را بیرون بکشید تا کوچ از روی دیسک بالا بیاید.",
                          "Restart the computer. When the screen goes dark, pull out the USB stick so that KoochOS starts from the disk.")
    function onActivate() { if (!failed) focusOn(restart) }
    function onLeave() {}

    Column {
        width: parent.width; spacing: 24
        DNote {
            visible: p.failed
            width: parent.width; danger: true
            text: config.failureMessage + "<br/>" + config.failureDetails
        }
        Row {
            spacing: 14; anchors.left: parent.left
            DButton {
                id: restart
                primary: !p.failed; visible: !p.failed
                text: p.dawn.t("دوباره روشن کن", "Restart now")
                onClicked: config.doRestart(true)
            }
            DButton {
                text: p.failed ? p.dawn.t("بستن نصب‌کننده", "Close the installer") : p.dawn.t("فعلاً از روی فلش ادامه بده", "Keep using the USB stick")
                onClicked: ViewManager.quit()
            }
        }
        DNote {
            visible: !p.failed
            width: parent.width
            text: p.dawn.t("<b>بعد از ورود:</b> کلید ویندوز منوی کوچ را باز می‌کند و Alt+Shift زبان کیبورد را عوض می‌کند.",
                           "<b>Once you are in:</b> the Windows key opens the Kooch menu, and Alt+Shift switches the keyboard language.")
        }
    }
}
