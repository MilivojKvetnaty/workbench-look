# Workbench and IRIX looks for KDE Plasma 6

Makes a KDE Plasma 6 desktop look like Amiga Workbench 3.1 or like a Silicon
Graphics workstation running IRIX, and switches back to your normal look with
one click. Plasma keeps running underneath, so the panel, system tray, network,
Wayland and all your programs work as before.

![Preview of the Workbench window frames, screen bar and icons](preview.png)

![Preview of the IRIX window frames, Toolchest, colours and icons](preview-irix.png)

Both pictures are drawn by the same code that draws the real thing, but they
are composed off-screen; they are not screenshots of a running desktop.

## Workbench 3.1: what you get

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

## IRIX: what you get

Measured from IRIX 6.5 itself (its resource files and lossless screenshots),
not from other re-creations.

- **4Dwm window frames:** an 8-pixel border with the dithered bevel and the
  engraved resize notches 31 pixels from each corner, a 23-pixel title bar of
  raised tiles, the title in bold oblique Helvetica at the left, the bar-shaped
  window-menu button on the left, minimize and maximize on the right, and no
  close button. The active window is tan (`sgibrightgray`), the others grey
  (`sgilightgray`); nothing else changes between the two.
- **Indigo Magic colours:** light grey windows and menus, darker grey buttons,
  dusty-rose text fields, a black bar for the selected row.
- **Toolchest:** a desktop widget at the top left with Desktop, Selected,
  Internet, Find, System and Help, each posting a menu beside it. The entries
  are the IRIX 6.5 ones, mapped to what KDE has (Customize opens the matching
  System Settings pages, Open Unix Shell opens a terminal, and so on); entries
  with no counterpart are left out.
- **Pointer:** the red arrow of the X cursor font with its white edge, at its
  original 10x16 size. Other pointer shapes come from Breeze.
- **Icons:** folder, home, dumpster and a console on its "magic carpet", drawn
  in the IRIX three-quarter view. Everything else falls back to Breeze.
- **Backdrop:** solid `sgiLightBlue`, the IRIX default.
- **Fonts:** Helvetica bold oblique for titles and menus if you have it,
  otherwise Nimbus Sans or Liberation Sans.

## The Switch Look icon

Asks which look you want: Workbench, IRIX, or the one you had before
("classic"). Each look remembers its own panels, widgets and wallpaper.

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
menu. Click the icon and pick a look.

From a terminal:

```bash
~/.local/share/workbench-look/workbench-switch            # ask
~/.local/share/workbench-look/workbench-switch workbench
~/.local/share/workbench-look/workbench-switch irix
~/.local/share/workbench-look/workbench-switch classic
WB_DRY=1 ~/.local/share/workbench-look/workbench-switch irix   # only print the steps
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
- **IRIX: the window-menu button closes the window.** In 4Dwm a click on it
  opens the window menu and a double click closes the window. KDE can only show
  a theme's own picture on its close, minimize and maximize buttons; its real
  window-menu button always shows the program's icon. So the bar-shaped button
  is KDE's close button: one click closes. The window menu is on a right click
  on the title bar or Alt+F3. If you prefer the true behaviour and can live
  with a program icon in that corner, start the switch with
  `IRIX_MENU_BUTTON=real`.
- **IRIX: what KDE cannot do.** Minimized windows do not become icons on the
  desktop; they stay in your panel's task list. IRIX had no panel; yours is
  kept (squared off) so the tray and clock stay reachable. The notches are
  drawn on every window, though 4Dwm leaves them off fixed-size ones. Buttons
  and scrollbars inside programs are drawn by your Qt widget style, not by
  this package; the old "Windows" style (System Settings, Application Style)
  comes closest to the bevelled Motif look.
- **IRIX colours are gamma-corrected.** IRIX ran its displays with a system
  gamma of 1.7, so the values stored in its screenshots are darker than what
  people saw. The colours here are the as-seen ones; they come out exactly at
  the names in the IRIX resource files (`#aaaaaa`, `#c5c1aa`, `#d3b5b5`). Set
  `GAMMA = 1.0` in `build_irix.py` for the stored values.
- **Workbench: the depth gadget minimizes.** KWin has no "send to back" button, so the
  rightmost gadget minimizes the window instead.
- **Workbench: thick borders.** The size gadget lives in the bottom border, so that border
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
- **Tested on one machine.** The Workbench switch has been run for real on a
  single Kubuntu 26.04 system. The IRIX frames, icons, pointer and Toolchest
  were checked piece by piece (the frames through KDE's own frame renderer,
  the Toolchest in a Plasma test window), and the installer and the paths for
  other distributions in a sandbox. Try `WB_DRY=1` first if you are unsure.

## How it works

`build.py` (Workbench) and `build_irix.py` (IRIX) generate everything as plain
SVG and config files: a colour scheme, an Aurorae window decoration, a small
Plasma theme, an icon theme and a widget each, plus the IRIX pointer.
`workbench-switch` applies or reverts a look with Plasma's own tools and swaps
the panel layout files while the panel is stopped; the first time a look is
used, `layout-workbench.js` or `layout-irix.js` builds its layout from your
own panels. `strip-global-menu.py` enforces the safety rule above.

To change colours or shapes, edit the build script and run it again.

## Credits

Created by Claude, Anthropic's AI model, in a Claude Code session.

The idea came from a user who wanted their Linux desktop to look like an Amiga,
and then like a Silicon Graphics workstation.
If you enjoy it and want to say thanks for the idea: jeniik@hezoun.com

All artwork here was drawn from scratch, from measurements and descriptions. No
original Amiga or IRIX files are included. Amiga, Workbench, Silicon Graphics,
SGI, IRIX and Indigo Magic are trademarks of their respective owners; this
project is not affiliated with or endorsed by them. The Topaz font and the
Amiga pointer theme are separate projects by their own authors and are not
part of this package. The IRIX pointer uses the arrow shape of the X.Org
cursor font.

## Licence

Public domain (The Unlicense). See [LICENSE](LICENSE).
