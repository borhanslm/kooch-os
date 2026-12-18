import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC
import org.kde.plasma.extras as PlasmaExtras
import org.kde.plasma.private.kicker as Kicker
import org.kde.coreaddons as KCoreAddons
import org.kde.kirigamiaddons.components as KirigamiComponents
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasma5support as P5Support

PlasmoidItem {
    id: root
    readonly property bool fa: Qt.locale().name.indexOf("fa") === 0
    function t(persian, english) { return fa ? persian : english }
    readonly property var pins: appsModel.favoritesModel
    readonly property int cell: Kirigami.Units.gridUnit * 5.6

    Plasmoid.icon: "kooch-menu"
    toolTipMainText: t("منوی کوچ", "Kooch menu")
    toolTipSubText: ""
    hideOnWindowDeactivate: true
    preferredRepresentation: compactRepresentation

    Kicker.RootModel {
        id: appsModel
        autoPopulate: false
        appletInterface: root
        flat: true
        sorted: true
        showSeparators: false
        showTopLevelItems: true
        showAllApps: true
        showAllAppsCategorized: false
        showRecentApps: false
        showRecentDocs: false
        showPowerSession: false
        Component.onCompleted: {
            // One list for every bar, so the pins survive another arrangement of the desktop.
            favoritesModel.initForClient("org.kooch.menu.pins")
            if (!Plasmoid.configuration.pinsReady) {
                // Plasma starts every new list with four programs of its own; ours come in this order.
                favoritesModel.removeFavorite("preferred://browser")
                Plasmoid.configuration.pins.forEach((name, i) => {
                    const id = "applications:" + name
                    if (favoritesModel.isFavorite(id)) favoritesModel.removeFavorite(id)
                    favoritesModel.addFavorite(id, i)
                })
                Plasmoid.configuration.pinsReady = true
            }
        }
    }
    Kicker.RunnerModel { id: runners; appletInterface: root; favoritesModel: appsModel.favoritesModel; mergeResults: true }
    KCoreAddons.KUser { id: user }
    P5Support.DataSource { id: shell; engine: "executable"; onNewData: source => disconnectSource(source) }
    readonly property bool night: Kirigami.ColorUtils.brightnessForColor(Kirigami.Theme.backgroundColor) === Kirigami.ColorUtils.Dark
    Component.onCompleted: appsModel.refresh()

    compactRepresentation: MouseArea {
        id: button
        hoverEnabled: true
        property bool wasOpen: false
        onPressed: wasOpen = root.expanded
        onClicked: root.expanded = !wasOpen
        Kirigami.Icon {
            anchors.centerIn: parent
            width: Math.min(parent.width, parent.height) * 0.86; height: width
            source: "kooch-menu"; active: button.containsMouse
            scale: button.pressed ? 0.92 : 1
            Behavior on scale { NumberAnimation { duration: 90 } }
        }
    }

    fullRepresentation: FocusScope {
        id: page
        Layout.preferredWidth: root.cell * 6 + Kirigami.Units.gridUnit * 2.4
        Layout.preferredHeight: Kirigami.Units.gridUnit * 33
        Layout.minimumWidth: Layout.preferredWidth
        Layout.minimumHeight: Math.min(Layout.preferredHeight, Screen.desktopAvailableHeight - Kirigami.Units.gridUnit * 3)
        Layout.maximumWidth: Layout.preferredWidth
        Layout.maximumHeight: Layout.minimumHeight
        focus: true
        LayoutMirroring.enabled: root.fa
        LayoutMirroring.childrenInherit: true

        property bool all: false
        readonly property bool searching: search.text.trim() !== ""
        readonly property var results: runners.count > 0 ? runners.modelForRow(0) : null
        function run(m, row) { if (m && row >= 0 && m.trigger(row, "", null) !== false) root.expanded = false }

        Connections {
            target: root
            function onExpandedChanged() {
                if (root.expanded) { search.text = ""; page.all = false; search.forceActiveFocus(); grid.currentIndex = -1; grid.positionViewAtBeginning() }
            }
        }

        ColumnLayout {
            anchors { fill: parent; margins: Kirigami.Units.gridUnit }
            spacing: Kirigami.Units.gridUnit * 0.8

            PC.TextField {
                id: search
                Layout.fillWidth: true
                Layout.preferredHeight: Kirigami.Units.gridUnit * 2.7
                focus: true
                leftPadding: Kirigami.Units.gridUnit * (root.fa ? 1 : 2.8); rightPadding: Kirigami.Units.gridUnit * (root.fa ? 2.8 : 1)
                placeholderText: root.t("برنامه، فایل، تنظیمات یا حساب: ۱۲×۸", "Apps, files, settings or a sum: 12*8")
                font.pixelSize: Kirigami.Units.gridUnit * 0.95
                onTextChanged: { runners.query = text; list.currentIndex = 0 }
                background: Rectangle {
                    radius: height / 2; color: Qt.alpha(Kirigami.Theme.backgroundColor, 0.75)
                    Kirigami.Theme.colorSet: Kirigami.Theme.View; Kirigami.Theme.inherit: false
                    border { width: 2; color: search.activeFocus ? Kirigami.Theme.highlightColor : "transparent" }
                }
                Kirigami.Icon {
                    source: "search-symbolic"; width: Kirigami.Units.gridUnit * 1.2; height: width; color: Kirigami.Theme.highlightColor
                    anchors { verticalCenter: parent.verticalCenter; left: parent.left; leftMargin: Kirigami.Units.gridUnit }
                }
                Keys.onPressed: event => {
                    const view = page.searching ? list : grid
                    if (event.key === Qt.Key_Escape) { if (page.searching) text = ""; else if (page.all) page.all = false; else root.expanded = false }
                    else if (event.key === Qt.Key_Down) { if (page.searching) list.incrementCurrentIndex(); else if (grid.currentIndex < 0) grid.currentIndex = 0; else grid.moveCurrentIndexDown() }
                    else if (event.key === Qt.Key_Up) { if (page.searching) list.decrementCurrentIndex(); else grid.moveCurrentIndexUp() }
                    else if (!page.searching && grid.currentIndex >= 0 && event.key === Qt.Key_Right) grid.moveCurrentIndexRight()
                    else if (!page.searching && grid.currentIndex >= 0 && event.key === Qt.Key_Left) grid.moveCurrentIndexLeft()
                    else if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) page.run(view.model, Math.max(0, view.currentIndex))
                    else return
                    event.accepted = true
                }
            }

            RowLayout {
                Layout.fillWidth: true
                visible: !page.searching
                PC.Label { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; font.weight: Font.Bold; text: page.all ? root.t("همه‌ی برنامه‌ها", "All apps") : root.t("سنجاق‌شده", "Pinned") }
                PC.ToolButton { text: page.all ? root.t("برگشت به سنجاق‌شده‌ها", "Back to pinned") : root.t("همه‌ی برنامه‌ها", "All apps"); onClicked: { page.all = !page.all; grid.currentIndex = -1; search.forceActiveFocus() } }
            }

            GridView {
                id: grid
                visible: !page.searching
                Layout.fillWidth: true; Layout.fillHeight: true
                clip: true; boundsBehavior: Flickable.StopAtBounds
                cellWidth: Math.floor(width / 6); cellHeight: root.cell * 0.98
                model: page.all ? (appsModel.count > 0 ? appsModel.modelForRow(0) : null) : root.pins
                currentIndex: -1
                delegate: Item {
                    id: tile
                    required property int index
                    required property var model
                    readonly property string favorite: model.favoriteId ?? ""
                    width: grid.cellWidth; height: grid.cellHeight
                    Rectangle {
                        anchors { fill: parent; margins: 3 }
                        radius: 14
                        color: Kirigami.Theme.highlightColor
                        opacity: mouse.pressed ? 0.34 : mouse.containsMouse || grid.currentIndex === tile.index ? 0.2 : 0
                        Behavior on opacity { NumberAnimation { duration: 110 } }
                    }
                    ColumnLayout {
                        anchors { fill: parent; margins: Kirigami.Units.smallSpacing * 2 }
                        spacing: Kirigami.Units.smallSpacing
                        Kirigami.Icon { Layout.alignment: Qt.AlignHCenter; implicitWidth: Kirigami.Units.gridUnit * 2.7; implicitHeight: implicitWidth; source: tile.model.decoration; animated: false }
                        PC.Label { Layout.fillWidth: true; Layout.fillHeight: true; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignTop; text: tile.model.display ?? ""; elide: Text.ElideRight; wrapMode: Text.Wrap; maximumLineCount: 2; font.pixelSize: Kirigami.Units.gridUnit * 0.74 }
                    }
                    MouseArea {
                        id: mouse
                        anchors.fill: parent; hoverEnabled: true
                        acceptedButtons: Qt.LeftButton | Qt.RightButton
                        onClicked: event => {
                            if (event.button === Qt.LeftButton) return page.run(grid.model, tile.index)
                            menu.favorite = tile.favorite; menu.visualParent = tile; menu.openRelative()
                        }
                    }
                }
            }
            PlasmaExtras.Menu {
                id: menu
                property string favorite
                readonly property bool pinned: favorite !== "" && root.pins.isFavorite(favorite)
                placement: PlasmaExtras.Menu.BottomPosedLeftAlignedPopup
                PlasmaExtras.MenuItem {
                    enabled: menu.favorite !== ""
                    icon: menu.pinned ? "window-unpin" : "window-pin"
                    text: menu.pinned ? root.t("برداشتن از سنجاق‌شده‌ها", "Unpin") : root.t("سنجاق کردن", "Pin")
                    onClicked: menu.pinned ? root.pins.removeFavorite(menu.favorite) : root.pins.addFavorite(menu.favorite, -1)
                }
                PlasmaExtras.MenuItem {
                    // A program's icon on the desktop, as on the old desktop; only names of programs, never a path.
                    enabled: /^(applications:)?[A-Za-z0-9._+@-]+\.desktop$/.test(menu.favorite)
                    icon: "user-desktop"
                    text: root.t("افزودن به میزکار", "Add to desktop")
                    onClicked: { root.expanded = false; shell.connectSource("kooch-desktop-icon '" + menu.favorite + "'") }
                }
            }

            ListView {
                id: list
                visible: page.searching && count > 0
                Layout.fillWidth: true; Layout.fillHeight: true
                clip: true; boundsBehavior: Flickable.StopAtBounds; spacing: 2
                model: page.results
                delegate: Item {
                    id: line
                    required property int index
                    required property var model
                    width: list.width; height: Kirigami.Units.gridUnit * 2.9
                    Rectangle { anchors.fill: parent; radius: 12; color: Kirigami.Theme.highlightColor; opacity: list.currentIndex === line.index ? 0.24 : over.containsMouse ? 0.12 : 0 }
                    RowLayout {
                        anchors { fill: parent; leftMargin: Kirigami.Units.largeSpacing; rightMargin: Kirigami.Units.largeSpacing }
                        spacing: Kirigami.Units.largeSpacing
                        Kirigami.Icon { source: line.model.decoration; implicitWidth: Kirigami.Units.gridUnit * 1.9; implicitHeight: implicitWidth }
                        ColumnLayout {
                            spacing: 0
                            PC.Label { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; elide: Text.ElideRight; text: line.model.display ?? ""; textFormat: Text.PlainText }
                            PC.Label { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; elide: Text.ElideMiddle; visible: text !== ""; text: line.model.description ?? ""; opacity: 0.65; font.pixelSize: Kirigami.Units.gridUnit * 0.68; textFormat: Text.PlainText }
                        }
                    }
                    MouseArea {
                        id: over; anchors.fill: parent; hoverEnabled: true
                        acceptedButtons: Qt.LeftButton | Qt.RightButton
                        onClicked: event => {
                            if (event.button === Qt.LeftButton) return page.run(list.model, line.index)
                            const id = line.model.favoriteId ?? ""
                            if (id === "") return
                            menu.favorite = id; menu.visualParent = line; menu.openRelative()
                        }
                    }
                }
            }
            PC.Label {
                visible: page.searching && list.count === 0
                Layout.fillWidth: true; Layout.fillHeight: true; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; opacity: 0.7
                text: runners.querying ? root.t("در حال جست‌وجو…", "Searching…") : root.t("چیزی پیدا نشد. نام دیگری را امتحان کنید.", "Nothing found. Try another name.")
            }

            Kirigami.Separator { Layout.fillWidth: true; opacity: 0.6 }
            RowLayout {
                Layout.fillWidth: true
                spacing: Kirigami.Units.smallSpacing
                KirigamiComponents.Avatar { source: user.faceIconUrl; name: user.fullName || user.loginName; implicitWidth: Kirigami.Units.gridUnit * 1.9; implicitHeight: implicitWidth }
                PC.Label { Layout.fillWidth: true; Layout.leftMargin: Kirigami.Units.smallSpacing; horizontalAlignment: Text.AlignLeft; text: user.fullName || user.loginName; font.weight: Font.DemiBold; elide: Text.ElideRight }
                PC.ToolButton {
                    icon.name: root.night ? "weather-clear-symbolic" : "weather-clear-night-symbolic"
                    Accessible.name: root.night ? root.t("رنگ روشن", "Light look") : root.t("رنگ تیره", "Dark look")
                    PC.ToolTip.text: Accessible.name; PC.ToolTip.visible: hovered; PC.ToolTip.delay: 400
                    onClicked: shell.connectSource("kooch-look " + (root.night ? "day" : "night"))
                }
                // One power button, like Windows: its menu has sleep, restart and shut down, then lock and log out.
                // The system is asked directly: Plasma's own list of these actions is not built in this menu.
                PC.ToolButton {
                    id: power
                    icon.name: "system-shutdown-symbolic"
                    text: root.t("خاموش", "Power")
                    display: PC.AbstractButton.TextBesideIcon
                    Accessible.name: root.t("خاموش کردن، راه‌اندازی دوباره، خواب", "Shut down, restart, sleep")
                    checkable: true; checked: powerMenu.status === PlasmaExtras.Menu.Open
                    onClicked: powerMenu.openRelative()
                }
                PlasmaExtras.Menu {
                    id: powerMenu
                    visualParent: power
                    placement: PlasmaExtras.Menu.TopPosedRightAlignedPopup
                    function act(command) { root.expanded = false; shell.connectSource(command) }
                    PlasmaExtras.MenuItem { icon: "system-suspend-symbolic"; text: root.t("خواب", "Sleep"); onClicked: powerMenu.act("systemctl suspend") }
                    PlasmaExtras.MenuItem { icon: "system-reboot-symbolic"; text: root.t("راه‌اندازی دوباره", "Restart"); onClicked: powerMenu.act("qdbus6 org.kde.Shutdown /Shutdown org.kde.Shutdown.logoutAndReboot") }
                    PlasmaExtras.MenuItem { icon: "system-shutdown-symbolic"; text: root.t("خاموش کردن", "Shut down"); onClicked: powerMenu.act("qdbus6 org.kde.Shutdown /Shutdown org.kde.Shutdown.logoutAndShutdown") }
                    PlasmaExtras.MenuItem { separator: true }
                    PlasmaExtras.MenuItem { icon: "system-lock-screen-symbolic"; text: root.t("قفل صفحه", "Lock"); onClicked: powerMenu.act("loginctl lock-session") }
                    PlasmaExtras.MenuItem { icon: "system-log-out-symbolic"; text: root.t("خروج از حساب", "Log out"); onClicked: powerMenu.act("qdbus6 org.kde.Shutdown /Shutdown org.kde.Shutdown.logout") }
                }
            }
        }
    }
}
