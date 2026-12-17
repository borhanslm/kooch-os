// KoochOS: Alt+Shift with the right Alt key also leaves the Persian keyboard.
// Only a person's own keyboard settings that still carry the old option are changed.
var c = ConfigFile("kxkbrc");
c.group = "Layout";
if (c.readEntry("Options") == "grp:alt_shift_toggle")
    c.writeEntry("Options", "grp:alt_shift_toggle,lv3:ralt_alt");
