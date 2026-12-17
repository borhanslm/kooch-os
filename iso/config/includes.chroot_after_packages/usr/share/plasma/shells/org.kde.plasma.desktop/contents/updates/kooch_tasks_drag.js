// KoochOS: every icon of the task bar can be dragged to any place, pinned or open.
// Plasma runs this once for each person, the next time the desktop starts.
var all = panels();
for (var i = 0; i < all.length; i++) {
    var inside = all[i].widgets();
    for (var k = 0; k < inside.length; k++) {
        var w = inside[k];
        if (w.type === "org.kde.plasma.icontasks" || w.type === "org.kde.plasma.taskmanager") {
            w.currentConfigGroup = ["General"];
            w.writeConfig("sortingStrategy", 1);
            w.writeConfig("separateLaunchers", false);
        }
    }
}
