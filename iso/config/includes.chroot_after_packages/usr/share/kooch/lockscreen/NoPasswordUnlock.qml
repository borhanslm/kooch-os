/*
    KoochOS lock screen for a person without a password (the live session): one button that unlocks.
    Replaces Plasma's NoPasswordUnlock.qml.

    SPDX-License-Identifier: GPL-2.0-or-later
*/

import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

FocusScope {
    id: block
    property var userListModel
    readonly property bool rtl: LayoutMirroring.enabled
    focus: true

    ColumnLayout {
        width: Math.min(parent.width - Kirigami.Units.gridUnit * 2, 360)
        anchors.horizontalCenter: parent.horizontalCenter
        y: Math.round(parent.height * 0.56 - height / 2)
        spacing: 0

        Rectangle {
            Layout.alignment: Qt.AlignHCenter
            implicitWidth: 92; implicitHeight: 92
            radius: 46
            gradient: Gradient {
                GradientStop { position: 0; color: "#FFD3B0" }
                GradientStop { position: 1; color: "#E89A8C" }
            }
            Text {
                anchors.centerIn: parent
                text: (block.userListModel && block.userListModel.count ? block.userListModel.get(0).name : "").trim().charAt(0).toUpperCase()
                color: "#231D38"
                font.family: Kirigami.Theme.defaultFont.family
                font.pixelSize: 40
                font.weight: Font.DemiBold
            }
        }
        Text {
            Layout.alignment: Qt.AlignHCenter
            Layout.topMargin: 14
            text: block.userListModel && block.userListModel.count ? block.userListModel.get(0).name : ""
            color: "#F2F3FB"
            font.family: Kirigami.Theme.defaultFont.family
            font.pixelSize: 19
            font.weight: Font.Medium
        }
        Rectangle {
            id: unlock
            Layout.alignment: Qt.AlignHCenter
            Layout.topMargin: 22
            implicitWidth: Math.max(label.implicitWidth + 64, 180)
            implicitHeight: 50
            radius: 25
            focus: true
            color: press.pressed ? "#F0AA82" : "#FFC49A"
            border.width: activeFocus ? 2 : 0
            border.color: "#F2F3FB"
            RowLayout {
                anchors.centerIn: parent
                spacing: 8
                Kirigami.Icon {
                    implicitWidth: 18; implicitHeight: 18
                    source: "unlock"
                    color: "#231D38"
                    isMask: true
                }
                Text {
                    id: label
                    text: i18nd("plasma_shell_org.kde.plasma.desktop", "Unlock")
                    color: "#231D38"
                    font.family: Kirigami.Theme.defaultFont.family
                    font.pixelSize: 16
                    font.weight: Font.DemiBold
                }
            }
            MouseArea {
                id: press
                anchors.fill: parent
                cursorShape: Qt.PointingHandCursor
                onClicked: Qt.quit()
            }
            Keys.onReturnPressed: Qt.quit()
            Keys.onEnterPressed: Qt.quit()
            Keys.onSpacePressed: Qt.quit()
            Accessible.role: Accessible.Button
            Accessible.name: label.text
        }
    }
    Component.onCompleted: unlock.forceActiveFocus()
}
