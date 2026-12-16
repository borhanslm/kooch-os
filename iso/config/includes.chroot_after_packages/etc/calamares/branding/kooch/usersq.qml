import io.calamares.core 1.0
import io.calamares.ui 1.0
import QtQuick
import QtQuick.Controls.Basic
import "names.js" as Names

DPage {
    id: p
    title: dawn.t("حساب شما", "Your account")
    help: dawn.t("با این نام و رمز وارد کوچ می‌شوید. هیچ‌کدام از کامپیوتر بیرون نمی‌رود.", "You sign in to KoochOS with this name and password. Neither leaves this computer.")

    property bool loginEdited: false
    // Errors wait until the person has left the box, and disappear as soon as they are fixed.
    property bool checkPassword: false
    property bool checkRepeat: false
    readonly property bool persianPassword: /[؀-ۿ]/.test(password.text)
    readonly property string switchKeyboard: dawn.t("کیبورد روی فارسی است. Alt و Shift را با هم بزنید و رمز را انگلیسی بنویسید.",
                                                   "The keyboard is set to Persian. Press Alt and Shift together, then type it in English.")
    function onActivate() { focusOn(name.input) }
    function onLeave() {}

    Column {
        width: Math.min(parent.width, 660); spacing: 8
        anchors.left: parent.left

        Grid {
            columns: 2; columnSpacing: 20; rowSpacing: 8
            width: parent.width
            layoutDirection: Qt.LeftToRight
            readonly property int cell: (width - columnSpacing) / 2

            DField {
                id: name
                width: parent.cell
                label: p.dawn.t("نام شما", "Your name")
                help: p.dawn.t("فارسی یا انگلیسی. در صفحه‌ی ورود دیده می‌شود.", "Shown on the sign-in screen.")
                onEdited: text => {
                    config.setFullName(text)
                    if (!p.loginEdited) { login.text = Names.login(text); config.setLoginName(login.text) }
                }
            }
            DField {
                id: login
                width: parent.cell; latin: true
                label: p.dawn.t("نام ورود", "Login name")
                help: p.dawn.t("حروف کوچک انگلیسی، بدون فاصله.", "Lowercase letters, no spaces.")
                error: text !== "" ? config.loginNameStatus : ""
                onEdited: text => { p.loginEdited = text !== ""; config.setLoginName(text) }
            }
            DField {
                id: password
                width: parent.cell; secret: true; latin: true
                label: p.dawn.t("رمز", "Password")
                help: p.dawn.t("دست‌کم ۶ نویسه. برای نصب برنامه هم همین رمز لازم می‌شود.", "At least 6 characters. Also needed to install apps.")
                error: p.persianPassword ? p.switchKeyboard
                     : p.checkPassword && text !== "" && text.length < 6 ? p.dawn.t("این رمز کوتاه است. دست‌کم ۶ نویسه لازم است.", "This is too short. Use at least 6 characters.") : ""
                onEdited: text => { config.setUserPassword(text) }
                input.onActiveFocusChanged: if (!input.activeFocus) p.checkPassword = true
            }
            DField {
                id: repeat
                width: parent.cell; secret: true; latin: true
                label: p.dawn.t("تکرار رمز", "Repeat password")
                error: p.checkRepeat && text !== "" && text !== password.text ? p.dawn.t("با رمز بالا یکی نیست. یک بار دیگر بنویسید.", "This does not match the password. Type it again.") : ""
                help: text !== "" && text === password.text && text.length >= 6 ? p.dawn.t("هر دو یکی است.", "Both match.") : ""
                onEdited: text => { config.setUserPasswordSecondary(text) }
                input.onActiveFocusChanged: if (!input.activeFocus) p.checkRepeat = true
            }
        }

        AbstractButton {
            id: auto
            anchors.left: parent.left
            width: parent.width; height: 48
            checkable: true
            checked: config.doAutoLogin
            onToggled: config.setAutoLogin(checked)
            contentItem: Item {
                Rectangle {
                    id: box
                    width: 22; height: 22; radius: 6
                    anchors { left: parent.left; verticalCenter: parent.verticalCenter }
                    color: auto.checked ? p.dawn.sun : p.dawn.well
                    border { width: auto.visualFocus ? 3 : 2; color: auto.checked || auto.visualFocus ? p.dawn.sun : p.dawn.soft }
                    Text { anchors.centerIn: parent; visible: auto.checked; text: "✓"; color: p.dawn.ink; font { pixelSize: 15; weight: Font.Bold } }
                }
                Text {
                    anchors { left: box.right; leftMargin: 12; verticalCenter: parent.verticalCenter }
                    text: p.dawn.t("موقع روشن شدن رمز نپرس (فقط برای کامپیوتری که دست دیگران نمی‌افتد)", "Sign in without the password (only if nobody else uses this computer)")
                    color: p.dawn.text; font { family: p.dawn.font; pixelSize: 15 }
                }
            }
        }
    }
}
