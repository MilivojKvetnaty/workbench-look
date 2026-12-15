#!/bin/bash
# Removes the Workbench look. Switch back to your classic look first.
set -eu
W="${WORKBENCH_LOOK_DIR:-$HOME/.local/share/workbench-look}"
SHARE="$HOME/.local/share"

if [ "$(kreadconfig6 --file kdeglobals --group General --key ColorScheme)" = "Workbench31" ]; then
    echo "The Workbench look is still active." >&2
    echo "Click \"Switch Look\" (or run $W/workbench-switch classic), then run this again." >&2
    exit 1
fi

DESK="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
rm -f "$DESK/Switch Look.desktop" "$SHARE/applications/workbench-switch-look.desktop"
rm -rf "$SHARE/color-schemes/Workbench31.colors" \
       "$SHARE/aurorae/themes/Workbench31" \
       "$SHARE/plasma/desktoptheme/Workbench" \
       "$SHARE/plasma/plasmoids/org.workbench.screentitle" \
       "$SHARE/icons/Workbench" \
       "$W"
echo "Workbench look removed."
