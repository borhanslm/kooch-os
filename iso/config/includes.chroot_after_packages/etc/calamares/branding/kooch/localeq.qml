import io.calamares.core 1.0
import io.calamares.ui 1.0
import QtQuick
import QtQuick.Controls.Basic
import "cities.js" as Cities

DPage {
    id: p
    scrolls: false
    title: dawn.t("کجا زندگی می‌کنید؟", "Where do you live?")
    help: dawn.t("ساعت کامپیوتر با همین انتخاب تنظیم می‌شود. برای همه‌ی شهرهای ایران، «ایران» را انتخاب کنید.",
                 "The clock is set from this. Choose the nearest city with the same time as yours.")

    property string chosen: config.currentTimezoneCode
    function choose(zone) {
        const cut = zone.indexOf("/")
        config.setCurrentLocation(zone.slice(0, cut), zone.slice(cut + 1))
        // Dates and numbers follow the language, not the country: a Persian speaker in Berlin
        // should not get a German calendar.
        config.currentLCCode = config.currentLanguageCode
        chosen = zone
    }
    function onActivate() {
        config.currentLCCode = config.currentLanguageCode
        chosen = config.currentTimezoneCode
        focusOn(search)
    }
    function onLeave() {}

    Column {
        width: parent.width; height: parent.height; spacing: 14
        TextField {
            id: search
            width: parent.width; height: 42
            leftPadding: 14; rightPadding: 14
            color: p.dawn.text
            placeholderText: p.dawn.t("نام شهر یا کشور، فارسی یا انگلیسی", "City or country")
            placeholderTextColor: "#8e97bf"
            font { family: p.dawn.font; pixelSize: 16 }
            horizontalAlignment: TextInput.AlignLeft
            Accessible.name: p.help
            background: Rectangle { radius: 11; color: p.dawn.well; border { width: search.activeFocus ? 2 : 1; color: search.activeFocus ? p.dawn.sun : p.dawn.line } }
            Keys.onReturnPressed: if (grid.count > 0 && text !== "") p.choose(grid.model[0].zone)
        }
        GridView {
            id: grid
            width: parent.width; height: parent.height - y - 8
            cellWidth: Math.floor((width - 14) / 3); cellHeight: 74
            clip: true; boundsBehavior: Flickable.StopAtBounds
            layoutDirection: p.dawn.fa ? Qt.RightToLeft : Qt.LeftToRight
            LayoutMirroring.enabled: false
            model: Cities.find(search.text, p.chosen, p.dawn.fa)
            ScrollBar.vertical: ScrollBar { policy: grid.contentHeight > grid.height ? ScrollBar.AlwaysOn : ScrollBar.AlwaysOff }
            delegate: Item {
                required property var modelData
                width: grid.cellWidth; height: grid.cellHeight
                DChoice {
                    LayoutMirroring.enabled: p.dawn.fa
                    LayoutMirroring.childrenInherit: true
                    anchors { fill: parent; rightMargin: 10; bottomMargin: 10 }
                    title: modelData.city; detail: modelData.country
                    chosen: modelData.zone === p.chosen
                    onClicked: p.choose(modelData.zone)
                }
            }
        }
        Text {
            visible: grid.count === 0
            width: parent.width; y: 80
            text: p.dawn.t("این شهر در فهرست نیست. شهر بزرگ‌تری با همان ساعت را بنویسید.", "This city is not in the list. Type a bigger city with the same time.")
            color: p.dawn.soft; font { family: p.dawn.font; pixelSize: 15 } wrapMode: Text.WordWrap
            horizontalAlignment: Text.AlignLeft
        }
    }
}
