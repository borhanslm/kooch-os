// KoochOS: Shift and then right Alt also switches the keyboard language (option kooch:ralt_shift, see
// usr/share/X11/xkb/symbols/kooch). A person's own keyboard settings get it only when they still carry Kooch's options.
var c = ConfigFile("kxkbrc");
c.group = "Layout";
var o = c.readEntry("Options");
if (o == "grp:alt_shift_toggle,lv3:ralt_alt" || o == "grp:alt_shift_toggle")
    c.writeEntry("Options", "grp:alt_shift_toggle,lv3:ralt_alt,kooch:ralt_shift");
