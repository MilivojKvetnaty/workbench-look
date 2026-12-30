#!/bin/bash
# Removes the retro looks. Switch back to your classic look first.
set -eu
W="${WORKBENCH_LOOK_DIR:-$HOME/.local/share/workbench-look}"
SHARE="$HOME/.local/share"

case "$(kreadconfig6 --file kdeglobals --group General --key ColorScheme)" in
    Workbench31|IrixIndigoMagic)
        echo "A retro look is still active." >&2
        echo "Click \"Switch Look\" and pick Classic (or run $W/workbench-switch classic), then run this again." >&2
        exit 1 ;;
esac

DESK="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
rm -f "$DESK/Switch Look.desktop" "$SHARE/applications/workbench-switch-look.desktop"
rm -rf "$SHARE/color-schemes/Workbench31.colors" \
       "$SHARE/aurorae/themes/Workbench31" \
       "$SHARE/plasma/desktoptheme/Workbench" \
       "$SHARE/plasma/plasmoids/org.workbench.screentitle" \
       "$SHARE/icons/Workbench" \
       "$SHARE/color-schemes/IrixIndigoMagic.colors" \
       "$SHARE/aurorae/themes/Irix4Dwm" \
       "$SHARE/plasma/desktoptheme/Irix" \
       "$SHARE/plasma/plasmoids/org.irix.toolchest" \
       "$SHARE/icons/Irix" \
       "$SHARE/icons/Irix-Pointer" \
       "$W"
echo "Retro looks removed."
