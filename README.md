# Workbench look for KDE Plasma 6

Makes a KDE Plasma 6 desktop look like Amiga Workbench 3.1, and switches back
to your normal look with one click. Plasma keeps running underneath, so the
panel, system tray, network, Wayland and all your programs work as before.

![Preview of the window frames, screen bar and icons](preview.png)

## What you get

- **Window frames:** blue title bar on the active window, grey on the others,
  close gadget on the left, zoom and depth gadgets on the right, bevelled borders
  and the size gadget in the bottom-right corner.
- **Colours:** the grey, black, white and blue Workbench palette for all Qt/KDE programs.
- **Screen bar:** a thin white bar across the top that reads, for example,
  `Workbench Screen   729,116,672 graphics mem      11,423,408,128 other mem`,
  followed by the system tray and clock.
- **Icons:** a disk for Home and drives, a drawer for folders, a trashcan and a
  Shell icon. Everything else falls back to Breeze.
- **Fonts:** Topaz for window titles, menus, toolbars and the screen bar, if installed.
- **Backdrop:** plain Workbench grey to start with; pick any picture you like afterwards.
- **Switch Look icon:** toggles between this look and the one you had before.
  Each look remembers its own panels, widgets and wallpaper.

## Requirements

- KDE Plasma 6 (made and tested on Plasma 6.6, Wayland, Kubuntu 26.04)
- Python 3, `kreadconfig6`, `kwriteconfig6`, `qdbus6`
- KWin's Aurorae theme engine (package `kwin-style-aurorae` on Debian/Ubuntu)
- Optional: the Topaz font (`sudo apt install fonts-topaz-unicode`). Log out and
  in after installing it, otherwise running programs do not see the font.
- Optional: `kdialog`, for the small "look is on" notification
- Optional: an Amiga mouse pointer theme named `Amiga-Classic-Red` (available on
  the KDE Store). If it is in `~/.icons`, the switch uses it. Another theme can
  be named with the `WB_CURSOR` environment variable.

## Install

```bash
git clone https://github.com/MilivojKvetnaty/workbench-look.git
cd workbench-look
./install.sh
```

No git? Use **Code → Download ZIP** on the GitHub page, unpack it, and run
`./install.sh` in the unpacked folder.

Installing does not change how your desktop looks. It puts the pieces into your
home folder and a **Switch Look** icon on your desktop and in the application
menu. Click the icon to switch to Workbench; click it again to switch back.

From a terminal:

```bash
~/.local/share/workbench-look/workbench-switch            # toggle
~/.local/share/workbench-look/workbench-switch workbench
~/.local/share/workbench-look/workbench-switch classic
WB_DRY=1 ~/.local/share/workbench-look/workbench-switch   # only print the steps
```

Each switch restarts the panel (the screen goes bare for a second or two) and
logs its steps to `~/.local/share/workbench-look/switch.log`.

## Uninstall

Switch back to your classic look first, then:

```bash
./uninstall.sh
```

## Good to know

- **No global menu, on purpose.** The screen bar does not hold the program
  menus, and a switch never adds a global-menu widget. Removing a global menu
  and adding it again within one login session crashes every running GTK
  program, because the `appmenu-gtk-module` is unloaded from them and then
  called again. This was found the hard way while building this. If you add a
  global menu yourself, it is left out the next time that layout is restored.
- **The depth gadget minimizes.** KWin has no "send to back" button, so the
  rightmost gadget minimizes the window instead.
- **Thick borders.** The size gadget lives in the bottom border, so that border
  is 10 pixels and the sides are 8. KDE ties border thickness to its "window
  border size" setting, which the switch sets to *Very Large* while the
  Workbench look is on and puts back afterwards. A maximized window has no
  borders and so no size gadget.
- **Memory readout.** Both figures are in bytes. "graphics mem" is shared
  memory plus dedicated video memory on cards that report it through
  `mem_info_vram_used` (AMD). Integrated graphics has no memory of its own; its
  buffers live in shared memory. "other mem" is what Linux reports as available
  to programs, which already leaves shared memory out.
- **GTK programs** keep their own theme; only their fonts, icons and pointer follow.
- **Pixel-exact at 100% scale.** The frames are drawn on a pixel grid and look
  best without display scaling.
- **Tested on one machine.** The switch has been run for real on a single
  Kubuntu 26.04 system. The installer and the paths for other distributions
  were checked in a sandbox only. Try `WB_DRY=1` first if you are unsure.

## How it works

`build.py` generates everything as plain SVG and config files: a colour scheme,
an Aurorae window decoration, a small Plasma theme, an icon theme and the
screen-title widget. `workbench-switch` applies or reverts the look with
Plasma's own tools and swaps the panel layout files while the panel is
stopped. `strip-global-menu.py` enforces the safety rule above.

To change colours or gadget shapes, edit `build.py` and run it again.

## Credits

Created by Claude, Anthropic's AI model, in a Claude Code session.

The idea came from a user who wanted their Linux desktop to look like an Amiga.
If you enjoy it and want to say thanks for the idea: jeniik@hezoun.com

All artwork here was drawn from scratch. No original Amiga files are included.
Amiga and Workbench are trademarks of their respective owners; this project is
not affiliated with or endorsed by them. The Topaz font and the pointer theme
are separate projects by their own authors and are not part of this package.

## Licence

Public domain (The Unlicense). See [LICENSE](LICENSE).
