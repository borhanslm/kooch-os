import QtQuick

Image {
    id: root
    property int stage
    source: "file:///usr/share/backgrounds/kooch/dawn.jpg"
    fillMode: Image.PreserveAspectCrop
    Rectangle { anchors.fill: parent; color: "#10152f"; opacity: 0.35 }
    Image {
        id: logo
        anchors.centerIn: parent
        source: "file:///usr/share/icons/Kooch/scalable/apps/kooch-menu.svg"
        width: 112; height: 112; sourceSize: Qt.size(224, 224)
    }
    Rectangle {
        anchors { horizontalCenter: parent.horizontalCenter; top: logo.bottom; topMargin: 44 }
        width: 200; height: 5; radius: 3; color: "#40ffffff"
        Rectangle {
            height: parent.height; radius: 3; color: "#ffc49a"
            width: parent.width * Math.min(1, root.stage / 6)
            Behavior on width { NumberAnimation { duration: 350; easing.type: Easing.OutCubic } }
        }
    }
}
