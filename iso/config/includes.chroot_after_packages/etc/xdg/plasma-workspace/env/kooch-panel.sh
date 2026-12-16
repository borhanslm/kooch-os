# Read by Plasma before the desktop starts. When the computer loses power soon after a log-in, only half of the description
# of the panel may be on the disk, and the panel would stay empty for ever. A description without a single part in it is
# replaced by the last good one, or thrown away, so that Plasma makes a new panel.
kooch_panel="${XDG_CONFIG_HOME:-$HOME/.config}/plasma-org.kde.plasma.desktop-appletsrc"
if grep -q '^\[Containments\]\[[0-9]*\]\[Applets\]\[[0-9]*\]' "$kooch_panel" 2>/dev/null; then
  cp -p "$kooch_panel" "$kooch_panel.good"
elif [ -e "$kooch_panel" ]; then
  if [ -s "$kooch_panel.good" ]; then cp -p "$kooch_panel.good" "$kooch_panel"; else rm -f "$kooch_panel"; fi
fi
# What the first minute of a session writes goes to the disk without waiting.
(for kooch_wait in 12 15 30; do sleep $kooch_wait; sync -f "$HOME"; done) >/dev/null 2>&1 &
unset kooch_panel
