#!/bin/bash
# Installs two retro looks for KDE Plasma 6 into your home folder:
# Amiga Workbench 3.1 and Silicon Graphics IRIX (4Dwm, Indigo Magic).
# It does NOT change how your desktop looks: it installs the pieces and puts a
# "Switch Look" icon on your desktop. Click that icon to switch.
set -eu
SRC="$(cd "$(dirname "$0")" && pwd)"
W="${WORKBENCH_LOOK_DIR:-$HOME/.local/share/workbench-look}"

need() { command -v "$1" >/dev/null 2>&1 || { echo "Missing: $1 ($2)" >&2; exit 1; }; }
need python3 "Python 3"
need kreadconfig6 "KDE Frameworks 6 command line tools"
need kwriteconfig6 "KDE Frameworks 6 command line tools"
need qdbus6 "Qt 6 D-Bus tools"
need plasma-apply-colorscheme "Plasma 6 workspace"

case "$(plasmashell --version 2>/dev/null)" in
    *" 6."*) ;;
    *) echo "This needs KDE Plasma 6; found: $(plasmashell --version 2>/dev/null || echo none)" >&2; exit 1 ;;
esac

if ! fc-list 2>/dev/null | grep -q "Topaz Unicode KS13"; then
    echo "Note: the Topaz font is not installed, so Workbench titles and the screen bar"
    echo "      will use your normal font. On Debian/Ubuntu: sudo apt install fonts-topaz-unicode"
    echo "      Log out and in after installing a font, then switch."
fi
command -v kdialog >/dev/null 2>&1 || echo "Note: kdialog is not installed; switching works but shows no notification."

mkdir -p "$W"
cp "$SRC/build.py" "$SRC/build_irix.py" "$SRC/workbench-switch" "$SRC/strip-global-menu.py" \
   "$SRC/layout-workbench.js" "$SRC/layout-irix.js" "$W/"
rm -f "$W/layout.js"            # its name in version 1
chmod +x "$W/workbench-switch" "$W/strip-global-menu.py"

python3 "$W/build.py"
python3 "$W/build_irix.py"
rm -rf "$W/__pycache__"
"$W/workbench-switch" --record-originals

launcher() {
    printf '[Desktop Entry]\nType=Application\nName=Switch Look\nComment=Switch between the Workbench, IRIX and classic looks\nExec=%s/workbench-switch\nIcon=preferences-desktop-theme\nTerminal=false\n' "$W" > "$1"
    chmod +x "$1"
}
mkdir -p "$HOME/.local/share/applications"
launcher "$HOME/.local/share/applications/workbench-switch-look.desktop"
DESK="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
if [ -d "$DESK" ]; then
    launcher "$DESK/Switch Look.desktop"
fi

echo
echo "Installed. Click \"Switch Look\" on your desktop (or in the application menu)"
echo "and pick a look: Amiga Workbench, Silicon Graphics IRIX, or your own."
