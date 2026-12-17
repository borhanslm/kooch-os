// Runs inside the desktop. "want" is set by main.py: kooch, familiar, dock or side.
// Open programs, the pinned ones and the pins of the menu stay; only the bars are arranged anew.
var pinned = ["applications:org.kde.dolphin.desktop", "applications:firefox-esr.desktop", "applications:libreoffice-writer.desktop", "applications:org.kde.gwenview.desktop", "applications:org.kooch.store.desktop", "applications:systemsettings.desktop"];
var old = panels();
for (var i = 0; i < old.length; i++) {
    var inside = old[i].widgets();
    for (var k = 0; k < inside.length; k++)
        if (inside[k].type === "org.kde.plasma.icontasks") {
            inside[k].currentConfigGroup = ["General"];
            var kept = inside[k].readConfig("launchers", "");
            if (kept && String(kept) !== "") pinned = String(kept).split(",");
        }
}

function menu(bar) {
    var m = bar.addWidget("org.kooch.menu");
    m.currentConfigGroup = ["General"];
    m.writeConfig("pinsReady", true);
    m.currentConfigGroup = ["Shortcuts"];
    m.writeConfig("global", "Alt+F1");
}
function tasks(bar) {
    var t = bar.addWidget("org.kde.plasma.icontasks");
    t.currentConfigGroup = ["General"];
    t.writeConfig("launchers", pinned);
    t.writeConfig("sortingStrategy", 1);
    t.writeConfig("separateLaunchers", false);
}
function add(bar, names) { for (var n = 0; n < names.length; n++) bar.addWidget(names[n]); }

var unit = 2 * Math.ceil(gridUnit * 3 / 2);
var bar = new Panel;
if (want === "kooch") {
    bar.location = "bottom"; bar.floating = true; bar.height = unit;
    add(bar, ["org.kde.plasma.panelspacer"]); menu(bar); tasks(bar);
    add(bar, ["org.kde.plasma.panelspacer", "org.kde.plasma.systemtray", "org.kooch.clock"]);
} else if (want === "familiar") {
    bar.location = "bottom"; bar.floating = false; bar.height = unit;
    menu(bar); tasks(bar);
    add(bar, ["org.kde.plasma.panelspacer", "org.kde.plasma.systemtray", "org.kooch.clock"]);
} else if (want === "side") {
    bar.location = side; bar.floating = true; bar.height = Math.round(unit * 1.25);
    menu(bar); tasks(bar);
    add(bar, ["org.kde.plasma.panelspacer", "org.kde.plasma.systemtray", "org.kooch.clock"]);
} else {
    bar.location = "top"; bar.floating = false; bar.height = Math.round(unit * 0.72);
    menu(bar);
    add(bar, ["org.kde.plasma.appmenu", "org.kde.plasma.panelspacer", "org.kooch.clock", "org.kde.plasma.panelspacer", "org.kde.plasma.systemtray"]);
    var dock = new Panel;
    dock.location = "bottom"; dock.floating = true; dock.alignment = "center"; dock.lengthMode = "fit"; dock.hiding = "dodgewindows"; dock.height = Math.round(unit * 1.25);
    tasks(dock);
}
for (i = 0; i < old.length; i++) old[i].remove();
