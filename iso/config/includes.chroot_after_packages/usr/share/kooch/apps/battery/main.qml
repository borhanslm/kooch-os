import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami

QQC.ApplicationWindow {
    id: win
    visible: true
    width: 620; height: 560; minimumWidth: 480; minimumHeight: 440
    title: FA ? "باتری" : "Battery"
    color: Kirigami.Theme.backgroundColor
    LayoutMirroring.enabled: FA
    LayoutMirroring.childrenInherit: true
    function t(a, b) { return FA ? a : b }
    function n(x) { return FA ? String(x).replace(/[0-9]/g, d => "۰۱۲۳۴۵۶۷۸۹"[d]) : String(x) }
    readonly property int u: Kirigami.Units.gridUnit
    readonly property color ink: Kirigami.Theme.textColor
    readonly property color sun: Kirigami.Theme.highlightColor
    readonly property color card: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(ink, 0.06))
    readonly property var s: battery.info
    readonly property bool has: s.charge !== undefined && s.charge !== null
    readonly property color healthTone: !s.health ? win.ink : s.health >= 80 ? Kirigami.Theme.positiveTextColor : s.health >= 60 ? Kirigami.Theme.neutralTextColor : Kirigami.Theme.negativeTextColor

    ColumnLayout {
        anchors { left: parent.left; right: parent.right; top: parent.top; margins: win.u * 1.2 }
        spacing: win.u * 0.8

        T { visible: !win.has; text: win.t("این کامپیوتر باتری ندارد.", "This computer has no battery.") }

        // How full, and how worn.
        Rectangle {
            visible: win.has
            Layout.fillWidth: true; implicitHeight: now.implicitHeight + win.u * 2; radius: 20; color: win.card
            ColumnLayout { id: now; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: win.u * 1.2 } spacing: win.u * 0.5
                RowLayout { spacing: win.u
                    T { Layout.fillWidth: false; font.pixelSize: win.u * 2.4; font.weight: Font.Bold; text: win.n(win.s.charge ?? 0) + "٪" }
                    T { opacity: 0.8; text: win.s.state === "Charging" ? win.t("در حال شارژ", "Charging") : win.s.state === "Full" ? win.t("پر", "Full")
                                         : win.s.state === "Discharging" ? win.t("با باتری کار می‌کند", "On battery") : win.t("به شارژر وصل است", "On the charger") } }
                Rectangle { Layout.fillWidth: true; implicitHeight: win.u * 0.6; radius: height / 2; color: Qt.alpha(win.ink, 0.12)
                    Rectangle { width: parent.width * (win.s.charge ?? 0) / 100; height: parent.height; radius: height / 2; color: win.sun
                        anchors.right: FA ? parent.right : undefined; anchors.left: FA ? undefined : parent.left } }
                T { visible: !!win.s.health; color: win.healthTone; font.weight: Font.DemiBold
                    text: win.t("سلامت باتری: ", "Battery health: ") + win.n(win.s.health ?? 0) + "٪" + (win.s.cycles ? win.t("، " + win.n(win.s.cycles) + " بار شارژ", ", " + win.s.cycles + " charge cycles") : "") }
                T { visible: !!win.s.health; opacity: 0.75; font.pixelSize: win.u * 0.78
                    text: (win.s.health ?? 100) >= 80 ? win.t("باتری هنوز بیشتر گنجایش اولش را دارد.", "The battery still holds most of its first capacity.")
                        : (win.s.health ?? 100) >= 60 ? win.t("باتری کمی فرسوده است. محافظت از باتری فرسودگی را کندتر می‌کند.", "The battery is somewhat worn. Battery protection slows the wear.")
                        : win.t("باتری فرسوده است و کمتر از ۶۰٪ گنجایش اولش را دارد. اگر لپ‌تاپ بیشتر وقت‌ها به شارژر وصل است، محافظت از باتری را روشن کنید.",
                                "The battery is worn and holds less than 60% of its first capacity. If the laptop is mostly on the charger, turn battery protection on.") }
            }
        }

        // Battery protection.
        Rectangle {
            visible: win.has
            Layout.fillWidth: true; implicitHeight: pr.implicitHeight + win.u * 1.8; radius: 16; color: win.card
            RowLayout { id: pr; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: win.u * 1.1 } spacing: win.u
                ColumnLayout { spacing: 3; Layout.fillWidth: true
                    T { font.weight: Font.Bold; text: win.t("محافظت از باتری", "Battery protection") }
                    T { opacity: 0.8; font.pixelSize: win.u * 0.8
                        text: win.s.kind === "none" ? win.t("این لپ‌تاپ این قابلیت را ندارد (یا لینوکس هنوز آن را نمی‌شناسد).", "This laptop does not have it (or Linux does not know it yet).")
                            : win.t("باتری فقط تا حدود " + win.n(win.s.limit) + "٪ شارژ می‌شود، تا وقتی لپ‌تاپ بیشتر وقت‌ها به شارژر وصل است دیرتر فرسوده شود. پیش از سفر خاموشش کنید تا پر شود.",
                                    "The battery is charged only to about " + win.s.limit + "%, so it wears out more slowly when the laptop is mostly on the charger. Turn it off before a trip to charge it fully.") } }
                QQC.Switch {
                    enabled: win.s.kind !== "none" && !battery.busy
                    checked: !!win.s.on
                    Accessible.name: win.t("محافظت از باتری", "Battery protection")
                    onToggled: { const want = checked; checked = Qt.binding(() => !!win.s.on); battery.protect(want) } }
            }
        }
        T { visible: battery.problem !== ""; color: Kirigami.Theme.negativeTextColor; font.pixelSize: win.u * 0.8; text: battery.problem }
    }

    component T: Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; color: win.ink; wrapMode: Text.Wrap; font.pixelSize: win.u * 0.9; lineHeight: 1.2 }
}
