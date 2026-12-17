import QtQuick
import QtQuick.Layouts
import QtQuick.Shapes
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami

QQC.ApplicationWindow {
    id: win
    visible: true
    width: 760; height: 700; minimumWidth: 520; minimumHeight: 440
    title: FA ? "ماوس و تاچ‌پد" : "Mouse and Touchpad"
    color: Kirigami.Theme.backgroundColor
    LayoutMirroring.enabled: FA
    LayoutMirroring.childrenInherit: true
    function t(a, b) { return FA ? a : b }
    readonly property int u: Kirigami.Units.gridUnit
    readonly property color ink: Kirigami.Theme.textColor
    readonly property color sun: Kirigami.Theme.highlightColor
    readonly property var now: mouse.now
    readonly property var can: mouse.can

    QQC.ScrollView {
        id: scroll
        anchors.fill: parent
        contentWidth: availableWidth

        ColumnLayout {
            width: scroll.availableWidth - win.u * 2.6
            x: win.u * 1.3
            spacing: win.u * 0.8

            T { Layout.topMargin: win.u * 1.3; font.pixelSize: win.u * 1.6; font.weight: Font.Bold; text: win.title }

            // ---- Mouse
            Card {
                visible: mouse.hasMouse
                title: win.t("ماوس", "Mouse")
                icon: "input-mouse"
                Speed { side: "mouse"; visible: win.can["mouse.speed"] }
                Toggle { side: "mouse"; key: "left"; visible: win.can["mouse.left"]
                    title: win.t("برای دست چپ", "For the left hand")
                    note: win.t("جای دکمه‌ی چپ و راست عوض می‌شود.", "The left and right buttons swap places.") }
                Toggle { side: "mouse"; key: "natural"; visible: win.can["mouse.natural"]
                    title: win.t("چرخ برعکس، مثل گوشی", "Reverse wheel, like a phone")
                    note: win.t("با چرخاندن به پایین، صفحه پایین می‌آید.", "Rolling down moves the page down.") }
                Scroll { side: "mouse" }
            }

            // ---- Touchpad
            Card {
                visible: mouse.hasTouchpad
                title: win.t("تاچ‌پد", "Touchpad")
                icon: "input-touchpad"
                Speed { side: "touchpad"; visible: win.can["touchpad.speed"] }
                Toggle { side: "touchpad"; key: "tap"; visible: win.can["touchpad.tap"]
                    title: win.t("یک ضربه یعنی کلیک", "Tap to click")
                    note: win.t("لازم نیست دکمه‌ی تاچ‌پد را فشار دهید. دو انگشت: کلیک راست.", "No need to press the touchpad. Two fingers: right click.") }
                Toggle { side: "touchpad"; key: "typing"; visible: win.can["touchpad.typing"]
                    title: win.t("موقع تایپ کار نکند", "Off while typing")
                    note: win.t("کف دست، نشانگر را جابه‌جا نمی‌کند.", "Your palm does not move the pointer.") }
                Toggle { side: "touchpad"; key: "natural"; visible: win.can["touchpad.natural"]
                    title: win.t("کشیدن طبیعی، مثل گوشی", "Natural scrolling, like a phone")
                    note: win.t("دو انگشت را بالا ببرید، صفحه بالا می‌رود.", "Move two fingers up and the page goes up.") }
                Scroll { side: "touchpad" }
            }

            Card {
                visible: !mouse.hasMouse && !mouse.hasTouchpad
                title: win.t("ماوسی پیدا نشد", "No mouse found")
                icon: "input-mouse"
                T { opacity: 0.8; text: win.t("ماوس یا تاچ‌پد را وصل کنید؛ این صفحه خودش به‌روز می‌شود.", "Connect a mouse or touchpad; this page updates by itself.") }
            }

            // ---- Pointer
            Card {
                title: win.t("نشانگر", "Pointer")
                icon: "edit-select"
                T { font.weight: Font.DemiBold; text: win.t("اندازه", "Size") }
                RowLayout {
                    spacing: win.u * 0.6
                    Repeater {
                        model: [[24, win.t("معمولی", "Normal")], [32, win.t("بزرگ", "Large")], [48, win.t("خیلی بزرگ", "Very large")]]
                        QQC.AbstractButton {
                            id: size
                            required property var modelData
                            readonly property bool chosen: win.now.size === modelData[0]
                            Layout.preferredWidth: win.u * 6.5; Layout.preferredHeight: win.u * 5.5
                            hoverEnabled: true; focusPolicy: Qt.StrongFocus
                            Accessible.name: modelData[1]
                            onClicked: mouse.size(modelData[0])
                            Keys.onReturnPressed: clicked()
                            background: Rectangle {
                                radius: 12
                                color: size.chosen ? Qt.alpha(win.sun, 0.16) : size.hovered ? Qt.alpha(win.ink, 0.06) : "transparent"
                                border { width: size.chosen ? 2 : 1; color: size.chosen || size.visualFocus ? win.sun : Qt.alpha(win.ink, 0.25) }
                            }
                            contentItem: ColumnLayout {
                                spacing: 4
                                Item { Layout.fillWidth: true; Layout.fillHeight: true
                                    Arrow { anchors.centerIn: parent; s: size.modelData[0] } }
                                T { text: size.modelData[1]; horizontalAlignment: Text.AlignHCenter; font.weight: size.chosen ? Font.Bold : Font.Normal }
                            }
                        }
                    }
                    Item { Layout.fillWidth: true }
                }
                Line {
                    title: win.t("تکان بده تا پیدا شود", "Shake to find it")
                    note: win.t("اگر نشانگر را گم کردید، ماوس را تند تکان دهید تا بزرگ شود.", "Lost the pointer? Shake the mouse quickly and it grows.")
                    QQC.Switch { checked: win.now.shake; onToggled: mouse.shake(checked); Accessible.name: parent.title }
                }
            }

            // ---- Double click
            Card {
                title: win.t("دوبار کلیک", "Double click")
                icon: "input-mouse-click-left"
                RowLayout {
                    spacing: win.u
                    ColumnLayout {
                        Layout.fillWidth: true
                        T { text: win.t("اگر دوبار کلیک‌هایتان گرفته نمی‌شود، آن را آهسته‌تر کنید.", "If your double clicks are missed, make it slower.") ; opacity: 0.8 }
                        RowLayout {
                            T { Layout.fillWidth: false; text: win.t("تند", "Fast"); opacity: 0.7 }
                            QQC.Slider {
                                id: dbl
                                Layout.fillWidth: true
                                from: 200; to: 900; stepSize: 50
                                value: win.now.double
                                onMoved: dblSave.restart()
                                Accessible.name: win.t("سرعت دوبار کلیک", "Double click speed")
                                Timer { id: dblSave; interval: 400; onTriggered: mouse.double(dbl.value) }
                            }
                            T { Layout.fillWidth: false; text: win.t("آهسته", "Slow"); opacity: 0.7 }
                        }
                    }
                    // A target that answers only to a double click at the chosen speed.
                    Rectangle {
                        id: target
                        property double last: 0
                        property bool lit: false
                        Layout.preferredWidth: win.u * 6; Layout.preferredHeight: win.u * 4.4
                        radius: 14
                        color: lit ? Qt.alpha(win.sun, 0.85) : Qt.alpha(win.ink, 0.07)
                        border { width: 1; color: Qt.alpha(win.ink, 0.25) }
                        Behavior on color { ColorAnimation { duration: Kirigami.Units.shortDuration } }
                        T { anchors.centerIn: parent; width: parent.width - 12; horizontalAlignment: Text.AlignHCenter; font.pixelSize: win.u * 0.75
                            color: target.lit ? "#231D38" : win.ink
                            text: target.lit ? win.t("درست بود!", "That worked!") : win.t("اینجا دوبار کلیک کنید", "Double click here") }
                        MouseArea {
                            anchors.fill: parent
                            onPressed: {
                                const now = Date.now();
                                if (now - target.last <= dbl.value) { target.lit = !target.lit; target.last = 0 } else target.last = now;
                            }
                        }
                    }
                }
            }

            RowLayout {
                Layout.bottomMargin: win.u * 1.3
                spacing: win.u * 0.6
                QQC.Button { text: win.t("تنظیمات بیشتر ماوس", "More mouse settings"); icon.name: "configure"; onClicked: mouse.more("kcm_mouse") }
                QQC.Button { visible: mouse.hasTouchpad; text: win.t("تنظیمات بیشتر تاچ‌پد", "More touchpad settings"); icon.name: "configure"; onClicked: mouse.more("kcm_touchpad") }
                Item { Layout.fillWidth: true }
            }
        }
    }

    component T: Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; color: win.ink; wrapMode: Text.Wrap; font.pixelSize: win.u * 0.86; lineHeight: 1.2 }

    component Card: Rectangle {
        id: card
        property string title
        property string icon
        default property alias body: inner.data
        Layout.fillWidth: true
        implicitHeight: inner.implicitHeight + win.u * 2
        radius: 16
        color: Qt.alpha(win.ink, 0.045)
        border { width: 1; color: Qt.alpha(win.ink, 0.10) }
        ColumnLayout {
            id: inner
            anchors { fill: parent; margins: win.u }
            spacing: win.u * 0.7
            RowLayout {
                spacing: win.u * 0.5
                Kirigami.Icon { source: card.icon; implicitWidth: win.u * 1.4; implicitHeight: implicitWidth }
                T { text: card.title; font.pixelSize: win.u * 1.05; font.weight: Font.Bold }
            }
        }
    }

    // A title and a sentence on one side, the control on the other.
    component Line: RowLayout {
        id: line
        property string title
        property string note
        default property alias control: holder.data
        Layout.fillWidth: true
        spacing: win.u
        ColumnLayout {
            Layout.fillWidth: true
            spacing: 2
            T { text: line.title; font.weight: Font.DemiBold }
            T { visible: line.note !== ""; text: line.note; opacity: 0.72; font.pixelSize: win.u * 0.76 }
        }
        Item { id: holder; implicitWidth: childrenRect.width; implicitHeight: childrenRect.height }
    }

    component Toggle: Line {
        id: tg
        property string side
        property string key
        QQC.Switch {
            checked: win.now[tg.side + "." + tg.key]
            onToggled: mouse.set(tg.side + "." + tg.key, checked)
            Accessible.name: tg.title
        }
    }

    component Speed: ColumnLayout {
        id: sp
        property string side
        Layout.fillWidth: true
        spacing: 2
        T { font.weight: Font.DemiBold; text: win.t("سرعت نشانگر", "Pointer speed") }
        RowLayout {
            T { Layout.fillWidth: false; text: win.t("کند", "Slow"); opacity: 0.7 }
            QQC.Slider {
                id: s
                Layout.fillWidth: true
                from: -1; to: 1; stepSize: 0.1
                value: win.now[sp.side + ".speed"]
                onMoved: save.restart()
                Accessible.name: win.t("سرعت نشانگر", "Pointer speed")
                Timer { id: save; interval: 250; onTriggered: mouse.set(sp.side + ".speed", s.value) }
            }
            T { Layout.fillWidth: false; text: win.t("تند", "Fast"); opacity: 0.7 }
        }
    }

    component Scroll: ColumnLayout {
        id: sc
        property string side
        Layout.fillWidth: true
        spacing: 2
        T { font.weight: Font.DemiBold; text: win.t("سرعت کشیدن صفحه", "Scrolling speed") }
        RowLayout {
            T { Layout.fillWidth: false; text: win.t("کند", "Slow"); opacity: 0.7 }
            QQC.Slider {
                id: s
                Layout.fillWidth: true
                from: 0.3; to: 3; stepSize: 0.1
                value: win.now[sc.side + ".scroll"]
                onMoved: save.restart()
                Accessible.name: win.t("سرعت کشیدن صفحه", "Scrolling speed")
                Timer { id: save; interval: 250; onTriggered: mouse.set(sc.side + ".scroll", s.value) }
            }
            T { Layout.fillWidth: false; text: win.t("تند", "Fast"); opacity: 0.7 }
        }
    }

    // The arrow of the pointer, drawn at the size it will have.
    component Arrow: Shape {
        property int s: 24
        width: s * 0.72; height: s
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            strokeColor: win.ink === "#000000" ? "white" : Qt.darker(win.ink, 4)
            strokeWidth: 1.5
            fillColor: win.ink
            joinStyle: ShapePath.RoundJoin
            startX: 0; startY: 0
            PathLine { x: 0; y: s * 0.86 }
            PathLine { x: s * 0.22; y: s * 0.66 }
            PathLine { x: s * 0.38; y: s }
            PathLine { x: s * 0.50; y: s * 0.95 }
            PathLine { x: s * 0.34; y: s * 0.62 }
            PathLine { x: s * 0.64; y: s * 0.62 }
            PathLine { x: 0; y: 0 }
        }
    }

    // A mouse plugged in or taken out shows up without opening the window again.
    Timer { interval: 3000; running: win.active; repeat: true; onTriggered: mouse.refresh() }
}
