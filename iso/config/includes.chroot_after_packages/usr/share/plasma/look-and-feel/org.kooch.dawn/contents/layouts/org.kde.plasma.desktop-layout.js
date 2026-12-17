// One floating bar at the bottom: menu and open programs in the middle, status and clock at the end.
// Plasma mirrors it by itself for Persian.
var all = desktops();
for (var i = 0; i < all.length; i++) {
    all[i].wallpaperPlugin = "org.kde.image";
    all[i].currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    all[i].writeConfig("Image", "file:///usr/share/wallpapers/KoochDawn/");
}

var bar = new Panel;
bar.location = "bottom";
bar.floating = true;
bar.height = 2 * Math.ceil(gridUnit * 3 / 2);

bar.addWidget("org.kde.plasma.panelspacer");

var menu = bar.addWidget("org.kooch.menu");
menu.currentConfigGroup = ["Shortcuts"];
menu.writeConfig("global", "Alt+F1");

var tasks = bar.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
// Any icon can be dragged to any place, pinned or open: manual order, pinned and open ones mixed.
tasks.writeConfig("sortingStrategy", 1);
tasks.writeConfig("separateLaunchers", false);
tasks.writeConfig("launchers", ["applications:org.kde.dolphin.desktop", "applications:firefox-esr.desktop", "applications:libreoffice-writer.desktop", "applications:org.kde.gwenview.desktop", "applications:org.kooch.store.desktop", "applications:systemsettings.desktop"]);

bar.addWidget("org.kde.plasma.panelspacer");
bar.addWidget("org.kde.plasma.systemtray");
bar.addWidget("org.kooch.clock");
