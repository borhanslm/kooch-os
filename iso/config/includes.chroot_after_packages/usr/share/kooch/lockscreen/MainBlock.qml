/*
    KoochOS lock screen: the person, the password and the two actions.
    Replaces Plasma's MainBlock.qml (same properties and signals that LockScreenUi.qml and the virtual keyboard use).
    Drawn with Kooch's own colours, so no theme can turn it blue or grey.

    SPDX-License-Identifier: GPL-2.0-or-later
*/

import QtQuick
import QtQuick.Layouts
import QtQuick.Controls.Basic as B
import org.kde.kirigami as Kirigami
import org.kde.kscreenlocker 1.0 as ScreenLocker

FocusScope {
    id: block

    readonly property alias mainPasswordBox: passwordBox
    property bool lockScreenUiVisible: false
    property bool showPassword: false
    property var userListModel
    property string notificationMessage
    property string userName: ""
    property string userImage: ""
    // The virtual keyboard keeps this line of the screen in view.
    property int visibleBoundary: form.y + form.height + Kirigami.Units.largeSpacing
    property alias actionItems: actions.data
    // Where the avatar starts; the clock keeps its distance from it.
    readonly property int formTop: form.y

    signal passwordResult(string password)

    readonly property color ink: "#231D38"
    readonly property color peach: "#FFC49A"
    readonly property color text: "#F2F3FB"
    readonly property color soft: "#C9CEE6"
    readonly property color alarm: "#FF8B82"
    readonly property bool rtl: LayoutMirroring.enabled

    function startLogin() {
        const password = passwordBox.text;
        submit.forceActiveFocus();
        passwordResult(password);
    }
    function playHighlightAnimation() { message.flash(); }

    ColumnLayout {
        id: form
        width: Math.min(parent.width - Kirigami.Units.gridUnit * 2, 360)
        anchors.horizontalCenter: parent.horizontalCenter
        y: Math.round(parent.height * 0.56 - height / 2)
        spacing: 0

        // The person: their photo, or the first letter of their name on a dawn-coloured circle.
        Item {
            Layout.alignment: Qt.AlignHCenter
            implicitWidth: 92; implicitHeight: 92
            Rectangle {
                anchors.fill: parent
                radius: width / 2
                visible: !photo.visible
                gradient: Gradient {
                    GradientStop { position: 0; color: "#FFD3B0" }
                    GradientStop { position: 1; color: "#E89A8C" }
                }
                Text {
                    anchors.centerIn: parent
                    text: block.userName.trim().charAt(0).toUpperCase()
                    color: block.ink
                    font.family: Kirigami.Theme.defaultFont.family
                    font.pixelSize: 40
                    font.weight: Font.DemiBold
                }
            }
            Kirigami.ShadowedImage {
                id: photo
                anchors.fill: parent
                radius: width / 2
                source: block.userImage
                visible: block.userImage !== "" && status === Image.Ready
                fillMode: Image.PreserveAspectCrop
                sourceSize: Qt.size(184, 184)
                border.width: 2
                border.color: Qt.rgba(1, 1, 1, 0.35)
            }
        }

        Text {
            Layout.alignment: Qt.AlignHCenter
            Layout.topMargin: 14
            Layout.maximumWidth: form.width
            text: block.userName
            elide: Text.ElideRight
            color: block.text
            font.family: Kirigami.Theme.defaultFont.family
            font.pixelSize: 19
            font.weight: Font.Medium
        }

        // The password, with the unlock button inside the same rounded box.
        B.TextField {
            id: passwordBox
            Layout.fillWidth: true
            Layout.topMargin: 22
            implicitHeight: 50
            focus: true
            enabled: !authenticator.graceLocked
            echoMode: block.showPassword ? TextInput.Normal : TextInput.Password
            passwordCharacter: "●"
            placeholderText: i18nd("plasma_shell_org.kde.plasma.desktop", "Password")
            placeholderTextColor: Qt.rgba(1, 1, 1, 0.55)
            color: block.text
            selectionColor: block.peach
            selectedTextColor: block.ink
            font.family: Kirigami.Theme.defaultFont.family
            font.pixelSize: 16
            // Mirrored by itself in Persian, so it starts on the right there.
            horizontalAlignment: Text.AlignLeft
            verticalAlignment: Text.AlignVCenter
            leftPadding: block.rtl ? 50 + 34 : 22
            rightPadding: block.rtl ? 22 : 50 + 34
            // In Qt the cursor blinks only when focused; here it is also what wakes the screen, so it follows visibility.
            cursorVisible: visible
            background: Rectangle {
                radius: height / 2
                color: Qt.rgba(1, 1, 1, passwordBox.activeFocus ? 0.16 : 0.12)
                border.width: passwordBox.activeFocus ? 2 : 1
                border.color: passwordBox.activeFocus ? block.peach : Qt.rgba(1, 1, 1, 0.28)
                Behavior on color { ColorAnimation { duration: Kirigami.Units.shortDuration } }
            }

            onAccepted: if (block.lockScreenUiVisible) block.startLogin()

            Connections {
                target: root
                function onClearPassword() {
                    passwordBox.forceActiveFocus();
                    passwordBox.text = "";
                    passwordBox.text = Qt.binding(() => PasswordSync.password);
                }
                function onNotificationRepeated() { block.playHighlightAnimation(); }
            }

            // Shows what was typed, for people who are unsure of the keyboard language.
            Item {
                id: eye
                width: 34; height: 34
                anchors.verticalCenter: parent.verticalCenter
                anchors.right: submit.left
                anchors.rightMargin: 2
                visible: passwordBox.text.length > 0
                Kirigami.Icon {
                    anchors.centerIn: parent
                    width: 18; height: 18
                    source: block.showPassword ? "password-show-off" : "password-show-on"
                    color: block.soft
                    isMask: true
                }
                MouseArea {
                    anchors.fill: parent
                    cursorShape: Qt.PointingHandCursor
                    onClicked: { block.showPassword = !block.showPassword; passwordBox.forceActiveFocus(); }
                }
                Accessible.role: Accessible.Button
                Accessible.name: i18nd("plasma_shell_org.kde.plasma.desktop", "Show password")
            }

            Rectangle {
                id: submit
                width: 40; height: 40
                radius: 20
                anchors.verticalCenter: parent.verticalCenter
                anchors.right: parent.right
                anchors.rightMargin: 5
                activeFocusOnTab: true
                color: press.pressed ? "#F0AA82" : block.peach
                opacity: passwordBox.text.length > 0 || activeFocus ? 1 : 0.55
                border.width: activeFocus ? 2 : 0
                border.color: block.text
                Behavior on opacity { NumberAnimation { duration: Kirigami.Units.shortDuration } }
                Kirigami.Icon {
                    anchors.centerIn: parent
                    width: 20; height: 20
                    source: block.rtl ? "go-previous" : "go-next"
                    color: block.ink
                    isMask: true
                }
                MouseArea {
                    id: press
                    anchors.fill: parent
                    cursorShape: Qt.PointingHandCursor
                    onClicked: block.startLogin()
                }
                Keys.onReturnPressed: block.startLogin()
                Keys.onEnterPressed: block.startLogin()
                Accessible.role: Accessible.Button
                Accessible.name: i18nd("plasma_shell_org.kde.plasma.desktop", "Unlock")
            }
        }
        Binding {
            target: PasswordSync
            property: "password"
            value: passwordBox.text
        }

        // Caps Lock, a wrong password, a message from the system.
        Text {
            id: message
            Layout.fillWidth: true
            Layout.topMargin: 10
            Layout.preferredHeight: Math.max(implicitHeight, 20)
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.WordWrap
            text: block.notificationMessage
            color: block.alarm
            font.family: Kirigami.Theme.defaultFont.family
            font.pixelSize: 15
            function flash() { blink.restart(); }
            SequentialAnimation {
                id: blink
                NumberAnimation { target: message; property: "opacity"; to: 0.2; duration: 120 }
                NumberAnimation { target: message; property: "opacity"; to: 1; duration: 200 }
            }
        }

        Row {
            id: actions
            Layout.alignment: Qt.AlignHCenter
            Layout.topMargin: 14
            spacing: 10
        }
    }
}
