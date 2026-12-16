import io.calamares.ui 1.0
import QtQuick

Rectangle {
    id: bar
    height: 64
    color: d.page
    LayoutMirroring.enabled: d.fa
    LayoutMirroring.childrenInherit: true
    readonly property int step: ViewManager.currentStepIndex

    Dawn { id: d }
    Rectangle { width: parent.width; height: 1; color: "#2f3861" }

    DButton {
        anchors { left: parent.left; leftMargin: 45; verticalCenter: parent.verticalCenter }
        // While the disk is being written, and on the last page, there is nothing left to cancel.
        visible: bar.step < 5
        enabled: ViewManager.quitEnabled
        text: d.t("انصراف", "Cancel")
        onClicked: ViewManager.quit()
    }
    Text {
        visible: bar.step === 5
        anchors { left: parent.left; leftMargin: 45; verticalCenter: parent.verticalCenter }
        text: d.t("کامپیوتر را خاموش نکنید و لپ‌تاپ را به برق وصل نگه دارید.", "Keep the computer on and plugged in.")
        color: d.soft; font { family: d.font; pixelSize: 14 }
    }
    Row {
        anchors { right: parent.right; rightMargin: 45; verticalCenter: parent.verticalCenter }
        spacing: 12
        visible: bar.step < 5
        DButton {
            visible: bar.step > 0
            enabled: ViewManager.backEnabled
            text: d.t("برگشت", "Back")
            onClicked: ViewManager.back()
        }
        DButton {
            primary: true
            enabled: ViewManager.nextEnabled
            text: bar.step === 0 ? d.t("شروع کنیم", "Get started") : bar.step === 4 ? d.t("نصب کوچ", "Install KoochOS") : d.t("ادامه", "Continue")
            onClicked: ViewManager.next()
        }
    }
}
