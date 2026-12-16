import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami

QQC.ApplicationWindow {
    id: win
    visible: true
    width: 1120; height: 700; minimumWidth: 720; minimumHeight: 520
    title: FA ? "فروشگاه کوچ" : "Kooch Store"
    color: Kirigami.Theme.backgroundColor
    LayoutMirroring.enabled: FA
    LayoutMirroring.childrenInherit: true
    function t(a, b) { return FA ? a : b }
    function num(n) { return FA ? String(n).replace(/[0-9]/g, c => "۰۱۲۳۴۵۶۷۸۹"[c]) : String(n) }
    readonly property int u: Kirigami.Units.gridUnit
    readonly property color sun: Kirigami.Theme.highlightColor
    readonly property color ink: Kirigami.Theme.textColor
    readonly property color card: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(Kirigami.Theme.textColor, 0.06))

    property string page: startPage        // home, swap, packages, mine, updates or a category
    property string detail: ""
    property string query: ""
    property int fresh: 0                  // counts up whenever installed programs change, so the lists look again
    readonly property var groupList: store.groups()
    readonly property var rows: {
        fresh; store.state
        if (store.count === 0 || page === "updates") return []
        if (page === "swap" || page === "packages") return []
        if (query !== "") return store.search(query)
        return page === "home" ? store.front() : page === "mine" ? store.mine() : store.group(page)
    }
    function go(p) { page = p; detail = ""; if (p === "updates" && !store.updates.known) store.checkUpdates() }
    Component.onCompleted: if (page === "updates") store.checkUpdates()

    Connections {
        target: store
        function onInstalledChanged() { win.fresh++ }
        function onMessage(kind, text) { note.kind = kind; note.text = (FA ? "\u200f" : "") + text; note.open = true; hide.restart() }
    }

    RowLayout {
        anchors.fill: parent
        spacing: 0

        // --- side bar
        Rectangle {
            Layout.fillHeight: true; Layout.preferredWidth: win.u * 13
            Kirigami.Theme.colorSet: Kirigami.Theme.View; Kirigami.Theme.inherit: false
            color: Kirigami.Theme.backgroundColor
            ColumnLayout {
                anchors { fill: parent; margins: win.u * 0.7 }
                spacing: 1
                T { text: win.title; font.pixelSize: win.u * 1.15; font.weight: Font.Bold; Layout.margins: win.u * 0.4 }
                Repeater {
                    model: [{ id: "home", name: win.t("خانه", "Home"), icon: "go-home-symbolic" }, { id: "swap", name: win.t("جایش چی؟", "Instead of…"), icon: "exchange-positions" }]
                    SideItem { required property var modelData; entry: modelData }
                }
                Item { Layout.preferredHeight: win.u * 0.5 }
                Repeater { model: win.groupList; SideItem { required property var modelData; entry: modelData } }
                Item { Layout.preferredHeight: win.u * 0.5 }
                Repeater {
                    model: [{ id: "packages", name: win.t("پکیج‌ها", "Packages"), icon: "package-x-generic" }, { id: "mine", name: win.t("نصب‌شده‌ها", "Installed"), icon: "view-list-details-symbolic" }, { id: "updates", name: win.t("به‌روزرسانی", "Updates"), icon: "update-none-symbolic" }]
                    SideItem { required property var modelData; entry: modelData }
                }
                Item { Layout.fillHeight: true }
            }
        }

        // --- page
        ColumnLayout {
            Layout.fillWidth: true; Layout.fillHeight: true
            Layout.margins: win.u
            spacing: win.u * 0.8

            RowLayout {
                Layout.fillWidth: true
                visible: win.page !== "updates"
                QQC.ToolButton { visible: win.detail !== ""; icon.name: FA ? "go-next" : "go-previous"; text: win.t("برگشت", "Back"); onClicked: win.detail = "" }
                QQC.TextField {
                    id: search
                    text: startWords
                    Layout.fillWidth: true; Layout.preferredHeight: win.u * 2.4
                    leftPadding: win.u; rightPadding: win.u
                    focus: true
                    placeholderText: win.page === "swap" ? win.t("در ویندوز از چه برنامه‌ای استفاده می‌کردید؟ مثلاً فتوشاپ", "Which program did you use on Windows? For example Photoshop")
                                   : win.page === "packages" ? win.t("نام پکیج، مثلاً nginx یا git", "Package name, for example nginx or git")
                                   : win.t("دنبال چه برنامه‌ای هستید؟ مثلاً تلگرام", "What are you looking for? For example Telegram")
                    background: Rectangle { radius: height / 2; color: win.card; border { width: 2; color: search.activeFocus ? win.sun : "transparent" } }
                    onTextChanged: wait.restart()
                    Timer { id: wait; interval: 220; onTriggered: { win.query = search.text.trim(); win.detail = "" } }
                    Keys.onEscapePressed: if (win.detail) win.detail = ""; else text = ""
                }
            }

            StackLayout {
                Layout.fillWidth: true; Layout.fillHeight: true
                currentIndex: store.count === 0 && win.page !== "updates" ? 0 : win.detail !== "" ? 1 : win.page === "swap" ? 2 : win.page === "packages" ? 3 : win.page === "updates" ? 4 : 5

                // 0: first start
                ColumnLayout {
                    Item { Layout.fillHeight: true }
                    QQC.BusyIndicator { Layout.alignment: Qt.AlignHCenter; visible: store.state === "loading"; implicitWidth: win.u * 3; implicitHeight: implicitWidth }
                    T { horizontalAlignment: Text.AlignHCenter; font.pixelSize: win.u * 0.95
                        text: store.state === "loading" ? win.t("فهرست برنامه‌ها آماده می‌شود. بار اول چند دقیقه طول می‌کشد.", "Getting the list of programs. The first time takes a few minutes.")
                                                        : win.t("فهرست برنامه‌ها نرسید. اینترنت را بررسی کنید و فروشگاه را دوباره باز کنید.", "The list did not arrive. Check the internet and open the store again.") }
                    Item { Layout.fillHeight: true }
                }

                // 1: one program
                Loader { active: win.detail !== ""; sourceComponent: Detail { cid: win.detail } }

                // 2: instead of
                ListView {
                    id: swaps
                    clip: true; spacing: win.u * 0.7; boundsBehavior: Flickable.StopAtBounds
                    model: { win.fresh; return win.page === "swap" && store.count > 0 ? store.swap(win.query) : [] }
                    QQC.ScrollBar.vertical: QQC.ScrollBar {}
                    readonly property var fits: ({
                        same: [win.t("خودش هست", "The same program"), Kirigami.Theme.positiveTextColor], builtin: [win.t("از قبل نصب است", "Already installed"), Kirigami.Theme.positiveTextColor], good: [win.t("جایگزین خوب", "Good replacement"), Kirigami.Theme.positiveTextColor],
                        web: [win.t("نسخه‌ی وب", "Web version"), Kirigami.Theme.neutralTextColor], partial: [win.t("تا حدی", "Partly"), Kirigami.Theme.neutralTextColor], weak: [win.t("ضعیف", "Weak"), Kirigami.Theme.negativeTextColor], none: [win.t("ندارد یا لازم نیست", "None, or not needed"), Kirigami.Theme.disabledTextColor] })
                    delegate: Rectangle {
                        id: swap
                        required property var modelData
                        width: ListView.view.width - win.u * 0.8; height: body.implicitHeight + win.u * 1.6; radius: 16; color: win.card
                        ColumnLayout {
                            id: body
                            anchors { left: parent.left; right: parent.right; top: parent.top; margins: win.u * 0.8 }
                            spacing: win.u * 0.5
                            RowLayout {
                                T { text: swap.modelData.win; font.pixelSize: win.u * 1.05; font.weight: Font.Bold }
                                Rectangle { implicitWidth: fit.implicitWidth + 20; implicitHeight: fit.implicitHeight + 8; radius: height / 2; color: Qt.alpha(fit.color, 0.15)
                                    Text { id: fit; anchors.centerIn: parent; text: swaps.fits[swap.modelData.fit][0]; color: swaps.fits[swap.modelData.fit][1]; font.pixelSize: win.u * 0.72; font.weight: Font.DemiBold } }
                            }
                            T { text: swap.modelData.text; opacity: 0.85; font.pixelSize: win.u * 0.82; lineHeight: 1.25 }
                            Repeater { model: swap.modelData.apps; AppRow { required property var modelData; app: modelData; Layout.fillWidth: true; inner: true } }
                        }
                    }
                    T { anchors.centerIn: parent; width: parent.width * 0.8; horizontalAlignment: Text.AlignHCenter; visible: swaps.count === 0; opacity: 0.8
                        text: win.t("این برنامه را هنوز بررسی نکرده‌ایم. نامش را در «خانه» جست‌وجو کنید.", "We have not looked at this program yet. Search for it in “Home”.") }
                }

                // 3: packages
                ColumnLayout {
                    spacing: win.u * 0.6
                    T { visible: win.query === ""; opacity: 0.8; font.pixelSize: win.u * 0.85
                        text: win.t("ده‌ها هزار ابزار و سرویس از مخزن رسمی دبیان. اگر نمی‌دانید پکیج چیست، اینجا کاری ندارید.", "Tens of thousands of tools and services from Debian. If you do not know what a package is, you do not need this page.") }
                    ListView {
                        Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 4; boundsBehavior: Flickable.StopAtBounds
                        model: { win.fresh; return win.page === "packages" && win.query !== "" ? store.packages(win.query) : [] }
                        QQC.ScrollBar.vertical: QQC.ScrollBar {}
                        delegate: Rectangle {
                            id: pk
                            required property var modelData
                            width: ListView.view.width - win.u * 0.8; height: win.u * 3; radius: 12; color: win.card
                            RowLayout {
                                anchors { fill: parent; leftMargin: win.u * 0.8; rightMargin: win.u * 0.5 }
                                ColumnLayout { spacing: 0
                                    T { text: pk.modelData.id; font.weight: Font.DemiBold; font.pixelSize: win.u * 0.85; maximumLineCount: 1 }
                                    T { text: pk.modelData.summary; opacity: 0.7; font.pixelSize: win.u * 0.72; maximumLineCount: 1 }
                                }
                                Act { key: "pkg:" + pk.modelData.id; have: pk.modelData.installed; canOpen: false; onInstall: store.package(pk.modelData.id, true); onRemove: ask.show(pk.modelData.id, () => store.package(pk.modelData.id, false)) }
                            }
                        }
                    }
                }

                // 4: updates
                ColumnLayout {
                    id: up
                    spacing: win.u * 0.8
                    readonly property int total: store.updates.system.length + store.updates.apps.length
                    readonly property var job: store.jobs["updates"]
                    T { font.pixelSize: win.u * 1.4; font.weight: Font.Bold
                        text: up.job ? win.t("در حال به‌روزرسانی", "Updating") : store.checking ? win.t("در حال بررسی…", "Checking…") : !store.updates.known ? win.t("به‌روزرسانی", "Updates")
                            : up.total === 0 ? win.t("همه‌چیز به‌روز است", "Everything is up to date") : win.t(win.num(up.total) + " به‌روزرسانی آماده است", up.total + " updates are ready") }
                    T { opacity: 0.8; font.pixelSize: win.u * 0.85; text: win.t("سیستم، برنامه‌ها و اصلاح‌های امنیتی با هم.", "System, programs and security fixes together.") }
                    Rectangle {
                        visible: store.restartNeeded && !up.job; Layout.fillWidth: true; implicitHeight: again.implicitHeight + win.u * 1.2; radius: 14
                        color: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(Kirigami.Theme.neutralTextColor, 0.18))
                        RowLayout { id: again; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: win.u * 0.8 }
                            T { text: win.t("یک به‌روزرسانی مهم نصب شده و بعد از راه‌اندازی دوباره کامل می‌شود. عجله‌ای نیست؛ اول کارتان را ذخیره کنید.", "An important update is installed and takes effect after a restart. No hurry; save your work first.") }
                            Pill { text: win.t("راه‌اندازی دوباره", "Restart now"); onClicked: store.restart() } }
                    }
                    QQC.ProgressBar { Layout.fillWidth: true; visible: !!up.job; value: up.job ? up.job.progress : 0 }
                    RowLayout {
                        Pill { main: true; visible: up.total > 0 && !up.job; text: win.t("به‌روزرسانی همه", "Update all"); onClicked: store.updateAll() }
                        Pill { visible: !up.job; enabled: !store.checking; text: win.t("بررسی دوباره", "Check again"); onClicked: store.checkUpdates() }
                    }
                    ListView {
                        Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 4; boundsBehavior: Flickable.StopAtBounds
                        model: store.updates.apps.concat(store.updates.system)
                        QQC.ScrollBar.vertical: QQC.ScrollBar {}
                        delegate: Rectangle {
                            id: line
                            required property var modelData
                            width: ListView.view.width - win.u * 0.8; height: win.u * 2.4; radius: 10; color: win.card
                            RowLayout { anchors { fill: parent; leftMargin: win.u * 0.8; rightMargin: win.u * 0.8 }
                                Text { text: line.modelData.name; color: win.ink; font.weight: Font.DemiBold; font.pixelSize: win.u * 0.8 }
                                T { text: line.modelData.summary; maximumLineCount: 1; opacity: 0.65; font.pixelSize: win.u * 0.72 }
                                Text { visible: line.modelData.security; text: win.t("امنیتی", "Security"); color: Kirigami.Theme.neutralTextColor; font.pixelSize: win.u * 0.72; font.weight: Font.Bold }
                                Text { text: line.modelData.version; color: win.ink; opacity: 0.65; font.pixelSize: win.u * 0.7; elide: Text.ElideRight; Layout.maximumWidth: win.u * 10 }
                            }
                        }
                    }
                }

                // 5: lists of programs
                ColumnLayout {
                    spacing: win.u * 0.7
                    T { font.pixelSize: win.u * 1.15; font.weight: Font.Bold
                        text: win.query !== "" ? win.t("نتیجه‌ی جست‌وجوی «" + win.query + "»", "Results for “" + win.query + "”") : win.page === "home" ? win.t("پرطرفدارها", "Popular") : win.page === "mine" ? win.t("روی این کامپیوتر", "On this computer")
                            : (win.groupList.find(g => g.id === win.page) || { name: "" }).name }
                    T { visible: store.state === "offline"; color: Kirigami.Theme.neutralTextColor; font.pixelSize: win.u * 0.8; text: win.t("به Flathub وصل نشد؛ فعلاً برنامه‌های دبیان نشان داده می‌شوند.", "Flathub could not be reached; Debian programs are shown.") }
                    GridView {
                        id: grid
                        Layout.fillWidth: true; Layout.fillHeight: true; clip: true; boundsBehavior: Flickable.StopAtBounds
                        readonly property int columns: Math.max(1, Math.floor(width / (win.u * 19)))
                        cellWidth: Math.floor((width - win.u * 0.7) / columns); cellHeight: win.u * 5.2
                        model: win.rows
                        QQC.ScrollBar.vertical: QQC.ScrollBar {}
                        delegate: Item { id: cell; required property var modelData; width: grid.cellWidth; height: grid.cellHeight
                            AppRow { anchors { fill: parent; rightMargin: win.u * 0.6; bottomMargin: win.u * 0.6 } app: cell.modelData } }
                        T { anchors.centerIn: parent; width: parent.width * 0.8; horizontalAlignment: Text.AlignHCenter; visible: grid.count === 0 && win.query !== ""; opacity: 0.8; font.pixelSize: win.u * 0.9
                            text: win.t("چیزی پیدا نشد. نام انگلیسی را امتحان کنید، یا اگر برنامه‌ی ویندوزی است «جایش چی؟» را ببینید.", "Nothing found. If it is a Windows program, look at “Instead of…”.") }
                    }
                }
            }
        }
    }

    // --- message at the bottom
    Rectangle {
        id: note
        property string kind; property alias text: noteText.text; property bool open: false
        anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: open ? win.u * 1.2 : -height }
        width: Math.min(parent.width - win.u * 4, noteText.implicitWidth + win.u * 2); height: noteText.implicitHeight + win.u; radius: 14
        color: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(kind === "bad" ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.positiveTextColor, 0.28))
        Behavior on anchors.bottomMargin { NumberAnimation { duration: 180; easing.type: Easing.OutCubic } }
        Text { id: noteText; anchors { fill: parent; margins: win.u * 0.5 } horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; color: win.ink; font.pixelSize: win.u * 0.85; wrapMode: Text.Wrap }
        Timer { id: hide; interval: 7000; onTriggered: note.open = false }
        MouseArea { anchors.fill: parent; onClicked: note.open = false }
    }
    Sheet {
        id: ask
        property var then
        function show(name, f) { head = win.t("«" + name + "» حذف شود؟", "Remove “" + name + "”?"); then = f; open() }
        body: win.t("تنظیمات و فایل‌های شخصی برنامه می‌ماند و بعداً می‌توانید دوباره نصبش کنید.", "Its settings and your files stay, and you can install it again later.")
        no: win.t("نگهش دار", "Keep"); yes: win.t("حذف کن", "Remove")
        onAccepted: then()
    }

    // --- parts
    component T: Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; color: win.ink; wrapMode: Text.Wrap; elide: Text.ElideRight; font.pixelSize: win.u * 0.82 }
    component Sheet: QQC.Popup {
        id: sheet
        property string head; property string body; property string yes; property string no
        signal accepted()
        parent: QQC.Overlay.overlay; anchors.centerIn: parent; modal: true; width: Math.min(win.u * 26, win.width - win.u * 2); padding: win.u
        background: Rectangle { radius: 18; color: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(win.ink, 0.08)); border { width: 1; color: Qt.alpha(win.ink, 0.15) } }
        contentItem: ColumnLayout {
            LayoutMirroring.enabled: FA; LayoutMirroring.childrenInherit: true
            spacing: win.u * 0.7
            T { text: sheet.head; font.pixelSize: win.u * 1.1; font.weight: Font.Bold }
            T { text: sheet.body; lineHeight: 1.3; opacity: 0.9 }
            RowLayout { Layout.alignment: Qt.AlignRight; spacing: win.u * 0.5
                Pill { text: sheet.no; onClicked: sheet.close() }
                Pill { main: true; text: sheet.yes; onClicked: { sheet.close(); sheet.accepted() } } }
        }
    }
    component Pill: QQC.AbstractButton {
        id: pill
        property bool main: false
        implicitHeight: win.u * 1.9; implicitWidth: Math.max(win.u * 4.4, lab.implicitWidth + win.u * 1.6)
        hoverEnabled: true; focusPolicy: Qt.StrongFocus; opacity: enabled ? 1 : 0.5
        Keys.onReturnPressed: clicked()
        background: Rectangle { radius: height / 2; color: pill.main ? (pill.hovered ? Qt.lighter(win.sun, 1.08) : win.sun) : Qt.tint(win.card, Qt.alpha(win.ink, pill.hovered ? 0.16 : 0.08)); border { width: pill.visualFocus ? 2 : 0; color: win.ink } }
        contentItem: Text { id: lab; text: pill.text; color: pill.main ? "#231d38" : win.ink; font.pixelSize: win.u * 0.8; font.weight: Font.DemiBold; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
    }
    component SideItem: QQC.AbstractButton {
        id: side
        property var entry
        readonly property bool now: win.page === entry.id
        Layout.fillWidth: true; implicitHeight: win.u * 2; hoverEnabled: true; focusPolicy: Qt.StrongFocus
        Accessible.name: entry.name
        onClicked: { search.text = ""; win.query = ""; win.go(entry.id) }
        Keys.onReturnPressed: clicked()
        background: Rectangle { radius: 11; color: side.now ? Qt.alpha(win.sun, 0.22) : side.hovered ? Qt.alpha(win.ink, 0.08) : "transparent"; border { width: side.visualFocus ? 2 : 0; color: win.sun } }
        contentItem: RowLayout { spacing: win.u * 0.6
            Kirigami.Icon { source: side.entry.icon; implicitWidth: win.u * 1.2; implicitHeight: implicitWidth; Layout.leftMargin: win.u * 0.4 }
            T { text: side.entry.name; maximumLineCount: 1; font.weight: side.now ? Font.Bold : Font.Normal } }
    }
    // Install, Open or progress; the same everywhere
    component Act: RowLayout {
        id: act
        property string key
        property bool have: false
        property bool canOpen: true
        property bool big: false
        signal install(); signal remove(); signal open()
        readonly property var job: store.jobs[key]
        spacing: win.u * 0.4
        Pill { visible: !act.job && !act.have; main: true; text: win.t("نصب", "Install"); onClicked: act.install() }
        Pill { visible: !act.job && act.have && act.canOpen; main: act.big; text: win.t("باز کردن", "Open"); onClicked: act.open() }
        Pill { visible: !act.job && act.have && (act.big || !act.canOpen); text: win.t("حذف", "Remove"); onClicked: act.remove() }
        Item {
            visible: !!act.job; implicitWidth: win.u * 5.2; implicitHeight: win.u * 1.9
            Rectangle { anchors.fill: parent; radius: height / 2; color: Qt.alpha(win.sun, 0.2); clip: true
                Rectangle { height: parent.height; radius: height / 2; color: Qt.alpha(win.sun, 0.6); width: Math.max(height, parent.width * (act.job ? act.job.progress : 0)); anchors.left: parent.left; Behavior on width { NumberAnimation { duration: 250 } } }
                Text { anchors.centerIn: parent; color: win.ink; font.pixelSize: win.u * 0.75; font.weight: Font.Bold
                    text: hov.hovered ? win.t("انصراف", "Cancel") : !act.job || act.job.progress < 0.01 ? win.t("آماده‌سازی…", "Preparing…") : win.num(Math.round(act.job.progress * 100)) + (FA ? "٪" : "%") } }
            HoverHandler { id: hov }
            TapHandler { gesturePolicy: TapHandler.ReleaseWithinBounds; onTapped: store.cancel(act.key) }
        }
    }
    component Trust: RowLayout {
        id: trust
        property var app
        readonly property bool sure: app.source === "debian" || !!app.verified
        spacing: 5
        Rectangle { implicitWidth: 8; implicitHeight: 8; radius: 4; color: label.color }
        Text { id: label; text: trust.app.source === "debian" ? win.t("مخزن رسمی دبیان", "Debian") : trust.app.verified ? win.t("تأییدشده‌ی سازنده", "Verified maker") : win.t("بسته‌بندی دیگران", "Packaged by others"); color: trust.sure ? Kirigami.Theme.positiveTextColor : Kirigami.Theme.neutralTextColor; font.pixelSize: win.u * 0.68 }
    }
    component AppRow: Rectangle {
        id: row
        property var app
        property bool inner: false
        implicitHeight: win.u * 4.6; radius: 16
        color: inner ? Qt.alpha(win.ink, over.hovered ? 0.1 : 0.05) : over.hovered ? Qt.tint(win.card, Qt.alpha(win.sun, 0.1)) : win.card
        Behavior on color { ColorAnimation { duration: 110 } }
        HoverHandler { id: over }
        MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: win.detail = row.app.id }
        RowLayout {
            anchors { fill: parent; margins: win.u * 0.7 }
            spacing: win.u * 0.7
            Kirigami.Icon { source: row.app.icon; fallback: "application-x-executable"; implicitWidth: win.u * 2.9; implicitHeight: implicitWidth }
            ColumnLayout { spacing: 1
                T { text: row.app.name; font.pixelSize: win.u * 0.9; font.weight: Font.Bold; maximumLineCount: 1 }
                T { text: row.app.summary; opacity: 0.75; font.pixelSize: win.u * 0.72; maximumLineCount: 1 }
                Trust { app: row.app }
            }
            Act { key: row.app.id; have: row.app.installed; onInstall: store.install(row.app.id); onOpen: store.open(row.app.id) }
        }
    }
    component Detail: QQC.ScrollView {
        id: det
        property string cid
        readonly property var app: { win.fresh; return store.app(cid) }
        property var perms: null
        // One more look only when both are true: not confirmed by its maker, and wide access.
        readonly property bool risky: app.source === "flathub" && !app.verified && !!perms && perms.some(p => p.level === 2)
        contentWidth: availableWidth
        Component.onCompleted: store.loadPermissions(cid)
        Connections { target: store; function onDetailsReady(id, rows) { if (id === det.cid) det.perms = rows } }
        ColumnLayout {
            width: det.availableWidth - win.u * 0.8
            spacing: win.u
            RowLayout {
                spacing: win.u
                Kirigami.Icon { source: det.app.icon; fallback: "application-x-executable"; implicitWidth: win.u * 5; implicitHeight: implicitWidth }
                ColumnLayout { spacing: 4
                    T { text: det.app.name; font.pixelSize: win.u * 1.4; font.weight: Font.Bold }
                    T { visible: det.app.name !== det.app.real; text: det.app.real; opacity: 0.7 }
                    T { text: det.app.summary; opacity: 0.85; font.pixelSize: win.u * 0.88 }
                    Trust { app: det.app }
                }
                Act { big: true; key: det.app.id; have: det.app.installed; onInstall: det.risky ? warn.open() : store.install(det.app.id); onOpen: store.open(det.app.id); onRemove: ask.show(det.app.name, () => store.remove(det.app.id)) }
            }
            ListView {
                visible: det.app.shots.length > 0
                Layout.fillWidth: true; Layout.preferredHeight: win.u * 14; orientation: ListView.Horizontal; spacing: win.u * 0.6; clip: true
                LayoutMirroring.enabled: false; layoutDirection: FA ? Qt.RightToLeft : Qt.LeftToRight
                model: det.app.shots
                delegate: Image { id: shot; required property string modelData; height: win.u * 14; width: status === Image.Ready ? implicitWidth * height / implicitHeight : height * 1.6; source: modelData; asynchronous: true; smooth: true
                    Rectangle { anchors.fill: parent; visible: shot.status !== Image.Ready; radius: 12; color: win.card } }
            }
            Rectangle {
                Layout.fillWidth: true; implicitHeight: pc.implicitHeight + win.u * 1.4; radius: 16; color: win.card
                ColumnLayout { id: pc; anchors { left: parent.left; right: parent.right; top: parent.top; margins: win.u * 0.7 } spacing: win.u * 0.35
                    T { text: win.t("این برنامه به چه چیزی دسترسی دارد؟", "What can this program use?"); font.weight: Font.Bold; font.pixelSize: win.u * 0.88 }
                    T { visible: det.perms === null; text: win.t("در حال بررسی…", "Checking…"); opacity: 0.7 }
                    T { visible: det.perms !== null && det.perms.length === 0; text: win.t("دسترسی خاصی نمی‌خواهد.", "It asks for nothing special."); opacity: 0.7 }
                    Repeater { model: det.perms || []
                        RowLayout { id: perm; required property var modelData; spacing: win.u * 0.4
                            Rectangle { implicitWidth: 9; implicitHeight: 9; radius: 5; color: [Kirigami.Theme.positiveTextColor, Kirigami.Theme.neutralTextColor, Kirigami.Theme.negativeTextColor][perm.modelData.level] }
                            T { text: perm.modelData.text } } }
                }
            }
            // Descriptions are mostly English: the paragraph follows its own language, not the window's.
            Text { Layout.fillWidth: true; visible: text !== ""; LayoutMirroring.enabled: false; horizontalAlignment: /[؀-ۿ]/.test(text) ? Text.AlignRight : Text.AlignLeft; text: det.app.description; textFormat: Text.RichText; color: win.ink; opacity: 0.9; font.pixelSize: win.u * 0.82; wrapMode: Text.Wrap }
            T { opacity: 0.65; font.pixelSize: win.u * 0.74; text: [det.app.developer ? win.t("سازنده: ", "Maker: ") + det.app.developer : "", det.app.license ? win.t("مجوز: ", "Licence: ") + det.app.license : ""].filter(s => s).join("\n") }
        }
        Sheet {
            id: warn
            head: win.t("قبل از نصب بدانید", "Before you install")
            body: win.t("این بسته را خود سازنده‌ی برنامه منتشر نکرده و دسترسی زیادی هم می‌خواهد. خیلی از برنامه‌های معروف همین‌طورند، ولی اگر نمی‌شناسیدش نصب نکنید.", "This package was not published by the program’s maker, and it asks for wide access. Many well-known programs are like this, but do not install it if you do not know it.")
            no: win.t("نصب نکن", "Do not install"); yes: win.t("نصب کن", "Install")
            onAccepted: store.install(det.cid)
        }
    }
}
