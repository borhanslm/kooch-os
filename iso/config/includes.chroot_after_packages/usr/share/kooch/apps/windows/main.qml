import QtQuick
import QtQuick.Layouts
import QtQuick.Dialogs
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami

QQC.ApplicationWindow {
    id: win
    visible: true
    width: 780; height: 640; minimumWidth: 560; minimumHeight: 480
    title: FA ? "برنامه‌های ویندوز" : "Windows Programs"
    color: Kirigami.Theme.backgroundColor
    LayoutMirroring.enabled: FA
    LayoutMirroring.childrenInherit: true
    function t(a, b) { return FA ? a : b }
    readonly property int u: Kirigami.Units.gridUnit
    readonly property color ink: Kirigami.Theme.textColor
    readonly property color sun: Kirigami.Theme.highlightColor
    readonly property color card: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(ink, 0.06))
    readonly property var file: windows.file
    property var leaving: null

    Connections { target: windows; function onFinished(kind, text) { note.show(kind, text) } }
    FileDialog { id: pick; title: win.t("فایل برنامه‌ی ویندوز", "Windows program file"); nameFilters: ["Windows (*.exe *.msi *.EXE *.MSI)"]; onAccepted: windows.open(selectedFile.toString()) }
    DropArea { anchors.fill: parent; onDropped: d => { if (d.hasUrls && !windows.busy) windows.open(d.urls[0].toString()) } }

    ColumnLayout {
        anchors { fill: parent; margins: win.u * 1.3 }
        spacing: win.u * 0.8

        T { font.pixelSize: win.u * 1.6; font.weight: Font.Bold; text: win.title }
        T { opacity: 0.85; text: win.t("خیلی از برنامه‌های ویندوز اینجا کار می‌کنند، ولی نه همه. برنامه‌ای که نسخه‌ی لینوکس دارد، همیشه با آن نسخه بهتر کار می‌کند.", "Many Windows programs work here, but not all. A program that has a Linux version always works better with that one.") }

        // --- a file was opened
        Rectangle {
            visible: !!win.file; Layout.fillWidth: true; implicitHeight: one.implicitHeight + win.u * 2; radius: 18; color: win.card
            ColumnLayout {
                id: one
                anchors { left: parent.left; right: parent.right; top: parent.top; margins: win.u }
                spacing: win.u * 0.6
                RowLayout {
                    spacing: win.u * 0.8
                    Kirigami.Icon { source: "application-x-ms-dos-executable"; implicitWidth: win.u * 2.6; implicitHeight: implicitWidth }
                    ColumnLayout { spacing: 2
                        T { font.pixelSize: win.u * 1.15; font.weight: Font.Bold; text: win.file ? win.file.name : ""; maximumLineCount: 1 }
                        T { opacity: 0.7; font.pixelSize: win.u * 0.76; text: !win.file ? "" : win.file.maker !== "" ? win.t("سازنده، به گفته‌ی خود فایل: ", "Maker, according to the file itself: ") + win.file.maker : win.t("فایل نمی‌گوید سازنده‌اش کیست", "The file does not say who made it") } }
                }
                T { visible: !!win.file && !win.file.ok; text: win.t("این یک برنامه‌ی ویندوز نیست یا فایلش خراب است.", "This is not a Windows program, or the file is damaged.") }

                Rectangle {
                    visible: !!win.file && !!win.file.better && win.file.ok; Layout.fillWidth: true; implicitHeight: bet.implicitHeight + win.u * 1.4; radius: 14
                    color: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(Kirigami.Theme.positiveTextColor, 0.18))
                    ColumnLayout { id: bet; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: win.u * 0.8 } spacing: win.u * 0.5
                        T { font.weight: Font.Bold; text: win.file && win.file.better ? (win.file.better.app ? win.t("نسخه‌ی لینوکسش در فروشگاه هست: ", "The store has the Linux version: ") : win.t("در کوچ جایگزین دارد: ", "There is a replacement: ")) + win.file.better.title : "" }
                        T { visible: text !== ""; opacity: 0.85; font.pixelSize: win.u * 0.8; text: win.file && win.file.better ? win.file.better.why : "" }
                        Pill { main: true; text: win.t("دیدن در فروشگاه", "Show in the store"); onClicked: windows.store(win.file.better.title) } }
                }
                T { visible: !!win.file && win.file.ok; font.pixelSize: win.u * 0.8; opacity: 0.85
                    text: win.t("🔒 برنامه در فضای بسته‌ی خودش اجرا می‌شود و عکس‌ها و سندهای شما را نمی‌بیند. چیزی که ذخیره کند در پوشه‌ی «" + windows.shared + "» می‌آید. با این حال فقط فایلی را نصب کنید که از سایت اصلی‌اش گرفته‌اید.",
                                "🔒 The program runs closed in and does not see your photos and documents. What it saves goes to the folder “" + windows.shared + "”. Still, install only files from their original site.") }
                RowLayout {
                    spacing: win.u * 0.5
                    Pill { visible: !!win.file && win.file.ok && windows.ready; main: !(win.file && win.file.better); enabled: windows.busy === ""; text: win.t("نصب یا اجرا", "Install or run"); onClicked: windows.install() }
                    Pill { visible: !!win.file && win.file.ok && !windows.ready; main: !(win.file && win.file.better); enabled: windows.busy === ""; text: win.t("اول آماده‌سازی (یک بار، حدود ۱ گیگابایت)", "Get ready first (once, about 1 GB)"); onClicked: windows.fetch() }
                    Pill { enabled: windows.busy === ""; text: win.t("بی‌خیال", "Never mind"); onClicked: windows.forget() }
                }
            }
        }

        RowLayout {
            visible: windows.busy !== ""; spacing: win.u * 0.6
            QQC.BusyIndicator { implicitWidth: win.u * 1.8; implicitHeight: implicitWidth }
            T { text: windows.busy === "wine" ? win.t("در حال گرفتن Wine از Flathub. بسته به اینترنت چند دقیقه طول می‌کشد.", "Getting Wine from Flathub. This takes some minutes.")
                    : windows.busy === "install" ? win.t("نصب‌کننده باز می‌شود؛ مراحلش را تا آخر بروید و ببندیدش.", "The installer opens; go through its steps and close it.") : win.t("در حال حذف…", "Removing…") }
        }

        RowLayout {
            visible: !win.file
            T { font.weight: Font.Bold; text: win.t("نصب‌شده‌ها", "Installed") }
            Pill { visible: windows.programs.length > 0; text: win.t("پوشه‌ی فایل‌ها", "Their files"); onClicked: windows.folder() }
            Pill { main: true; enabled: windows.busy === ""; text: win.t("باز کردن فایل exe یا msi", "Open an exe or msi file"); onClicked: pick.open() }
        }
        ListView {
            id: list
            visible: !win.file; Layout.fillWidth: true; Layout.fillHeight: true
            clip: true; spacing: win.u * 0.4; boundsBehavior: Flickable.StopAtBounds; model: windows.programs
            QQC.ScrollBar.vertical: QQC.ScrollBar {}
            delegate: Rectangle {
                id: row
                required property var modelData
                width: ListView.view.width - win.u * 0.7; height: win.u * 3.8; radius: 14; color: win.card
                RowLayout {
                    anchors { fill: parent; leftMargin: win.u * 0.8; rightMargin: win.u * 0.7 } spacing: win.u * 0.7
                    Kirigami.Icon { source: row.modelData.icon; implicitWidth: win.u * 2.2; implicitHeight: implicitWidth }
                    ColumnLayout { spacing: 2
                        T { text: row.modelData.name; font.weight: Font.DemiBold; maximumLineCount: 1 }
                        T { visible: text !== ""; text: row.modelData.maker; opacity: 0.7; font.pixelSize: win.u * 0.74; maximumLineCount: 1 } }
                    Pill { text: win.t("حذف", "Remove"); enabled: windows.busy === ""; onClicked: { win.leaving = row.modelData; sure.open() } }
                    Pill { main: true; visible: row.modelData.starts > 0; text: win.t("باز کردن", "Open"); onClicked: windows.start(row.modelData.id) }
                }
            }
            T { anchors.centerIn: parent; width: parent.width * 0.8; visible: list.count === 0; horizontalAlignment: Text.AlignHCenter; opacity: 0.8; lineHeight: 1.35
                text: win.t("هنوز برنامه‌ای از ویندوز نصب نشده است.\nفایل exe یا msi را همین‌جا رها کنید، یا رویش دوبار کلیک کنید.", "No Windows program yet.\nDrop an exe or msi file here, or double-click it.") }
        }
        Item { visible: !!win.file; Layout.fillHeight: true }
    }

    Rectangle {
        id: note
        property string kind: ""
        function show(k, text) { kind = k; words.text = text; visible = true; if (k === "bad") hide.stop(); else hide.restart() }
        visible: false; radius: 14; width: parent.width - win.u * 4; height: words.implicitHeight + win.u
        anchors { bottom: parent.bottom; bottomMargin: win.u; horizontalCenter: parent.horizontalCenter }
        color: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(kind === "bad" ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.positiveTextColor, 0.28))
        Text { id: words; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: win.u * 0.7 } horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; color: win.ink; font.pixelSize: win.u * 0.85 }
        Timer { id: hide; interval: 9000; onTriggered: note.visible = false }
        MouseArea { anchors.fill: parent; onClicked: note.visible = false }
    }

    QQC.Popup {
        id: sure
        parent: QQC.Overlay.overlay; anchors.centerIn: parent; modal: true; width: Math.min(win.u * 25, win.width - win.u * 2); padding: win.u
        background: Rectangle { radius: 18; color: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(win.ink, 0.08)); border { width: 1; color: Qt.alpha(win.ink, 0.15) } }
        contentItem: ColumnLayout {
            LayoutMirroring.enabled: FA; LayoutMirroring.childrenInherit: true; spacing: win.u * 0.7
            T { font.pixelSize: win.u * 1.1; font.weight: Font.Bold; text: win.t("حذف ", "Remove ") + (win.leaving ? win.leaving.name : "") + (FA ? "؟" : "?") }
            T { opacity: 0.9; text: win.t("برنامه و تنظیم‌هایش پاک می‌شوند و برنمی‌گردند. فایل‌های پوشه‌ی «" + windows.shared + "» می‌مانند.", "The program and its settings are deleted for good. The files in “" + windows.shared + "” stay.") }
            RowLayout { Layout.alignment: Qt.AlignRight; spacing: win.u * 0.5
                Pill { text: win.t("بماند", "Keep"); onClicked: sure.close() }
                Pill { main: true; text: win.t("حذف کن", "Remove"); onClicked: { sure.close(); windows.remove(win.leaving.id) } } }
        }
    }

    component T: Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; color: win.ink; wrapMode: Text.Wrap; elide: Text.ElideRight; font.pixelSize: win.u * 0.86; lineHeight: 1.2 }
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
