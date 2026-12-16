// Colours and words shared by every installer page.
// The language is read from the engine's own "Cancel" label, because that is the one thing that
// changes at the moment somebody picks another language on the first page.
import QtQuick
import io.calamares.ui 1.0

QtObject {
    readonly property bool fa: /[؀-ۿ]/.test(ViewManager.quitLabel)
    readonly property string font: fa ? "Vazirmatn" : "Inter"

    readonly property color page: "#1c2340"
    readonly property color well: "#151b34"
    readonly property color raised: "#262e54"
    readonly property color line: "#46507f"
    readonly property color text: "#f2f3fb"
    readonly property color soft: "#b9c0de"
    readonly property color sun: "#ffc49a"
    readonly property color ink: "#231d38"
    readonly property color danger: "#ff9c94"
    readonly property color dangerWell: "#3d2740"

    function t(persian, english) { return fa ? persian : english }
    function digits(n) { return fa ? String(n).replace(/[0-9]/g, d => "۰۱۲۳۴۵۶۷۸۹"[d]) : String(n) }
}
