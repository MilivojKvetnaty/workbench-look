#!/usr/bin/env python3
"""Generates the Workbench 3.1 look for KDE Plasma 6 into ~/.local/share.

Pieces: colour scheme, Aurorae window frames, Plasma (panel) theme,
a small icon theme, and the screen-title widget for the top bar.
Re-run after editing to regenerate everything.
"""
import json
import os
from pathlib import Path

HOME = Path.home()
SHARE = HOME / ".local/share"

G = "#aaaaaa"   # Workbench grey
K = "#000000"   # black
W = "#ffffff"   # white
B = "#6688bb"   # Workbench blue
D = "#7b7b7b"   # MagicWB dark grey (icons only)


def rect(x, y, w, h, c):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'


def group(id_, x, y, w, h, base, parts=()):
    """An element whose bounding box is exactly (x, y, w, h); parts are relative."""
    body = [rect(x, y, w, h, base)]
    for (px, py, pw, ph, pc) in parts:
        body.append(rect(x + px, y + py, pw, ph, pc))
    return f'<g id="{id_}">' + "".join(body) + "</g>"


def svg(w, h, body):
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" shape-rendering="crispEdges">\n'
            + "\n".join(body) + "\n</svg>\n")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


# ---------------------------------------------------------------- frames
# BORDER is the visible left/right border, BOTTOM the visible bottom border.
# The bottom border is tall enough to hold the size gadget, which is SIZE_W
# wide.  KWin draws the frame picture under the whole window and the window
# contents cover everything but the borders, so the right-hand pieces of the
# picture are SIZE_W wide (that makes the bottom-right corner piece the size
# of the gadget) while only their outer BORDER pixels ever show.
# Aurorae clamps the theme's borders to a range set by KWin's BorderSize
# (Normal 4-6, Large 6-8, VeryLarge 8-12), so workbench-switch sets
# BorderSize=VeryLarge; BORDER and BOTTOM must stay within 8-12.
TITLE_H, BORDER, BOTTOM, SIZE_W, CW, CH = 22, 8, 10, 18, 40, 20


def size_gadget(fill):
    """Bottom-right corner piece: the Workbench size gadget, SIZE_W x BOTTOM."""
    w, h = SIZE_W, BOTTOM
    parts = [(0, 0, 1, h, K),            # shadow that ends the bottom border
             (1, 0, w - 2, 1, W),        # top highlight
             (1, 0, 1, h - 1, W),        # left highlight
             (w - 1, 0, 1, h, K),        # window's right edge
             (0, h - 1, w, 1, K)]        # window's bottom edge
    # the glyph: a white wedge with a black outline, pointing at the corner
    n = h - 5                            # number of steps
    x0, y0 = 2 + (w - 2 - 2 * n) // 2, 2
    for r in range(n):
        left = 2 * (n - 1 - r)
        parts.append((x0 + left, y0 + r, 2, 1, K))
        if r:
            parts.append((x0 + left + 2, y0 + r, 2 * n - 3 - left, 1, W))
        parts.append((x0 + 2 * n - 1, y0 + r, 1, 1, K))
    parts.append((x0, y0 + n, 2 * n, 1, K))
    return parts


def frame(prefix, ox, oy, fill):
    L, R, BT = BORDER, SIZE_W, BOTTOM
    T = TITLE_H
    p = prefix
    inner = R - BORDER          # where the visible part of the right border starts
    return [
        group(f"{p}-topleft", ox, oy, L, T, fill,
              [(0, 0, L, 1, W), (0, 0, 1, T, W), (1, T - 1, L - 1, 1, K)]),
        group(f"{p}-top", ox + L, oy, CW, T, fill,
              [(0, 0, CW, 1, W), (0, T - 1, CW, 1, K)]),
        group(f"{p}-topright", ox + L + CW, oy, R, T, fill,
              [(0, 0, R, 1, W), (0, T - 1, R, 1, K), (R - 1, 0, 1, T, K)]),
        group(f"{p}-left", ox, oy + T, L, CH, fill,
              [(0, 0, 1, CH, W), (L - 1, 0, 1, CH, K)]),
        group(f"{p}-center", ox + L, oy + T, CW, CH, fill),
        group(f"{p}-right", ox + L + CW, oy + T, R, CH, fill,
              [(inner, 0, 1, CH, W), (R - 1, 0, 1, CH, K)]),
        group(f"{p}-bottomleft", ox, oy + T + CH, L, BT, fill,
              [(0, 0, 1, BT, W), (L - 1, 0, 1, 1, W), (0, BT - 1, L, 1, K)]),
        group(f"{p}-bottom", ox + L, oy + T + CH, CW, BT, fill,
              [(0, 0, CW, 1, W), (0, BT - 1, CW, 1, K)]),
        group(f"{p}-bottomright", ox + L + CW, oy + T + CH, R, BT, fill,
              size_gadget(fill)),
    ]


def decoration_svg():
    body = frame("decoration", 0, 0, B) + frame("decoration-inactive", 80, 0, G)
    for name, x, fill in (("decoration-maximized", 0, B),
                          ("decoration-maximized-inactive", 80, G)):
        body.append(group(f"{name}-center", x, 60, CW, TITLE_H, fill,
                          [(0, 0, CW, 1, W), (0, TITLE_H - 1, CW, 1, K)]))
    return svg(160, 90, body)


def glyph_close(w, h, fill):
    # small white box with a black outline
    return [(7, 6, 8, 10, K), (9, 8, 4, 6, W)]


def glyph_zoom(w, h, fill):
    # large outline with a small white box in its top-left corner
    return [(5, 5, 14, 12, K), (7, 7, 10, 8, fill),
            (5, 5, 8, 7, K), (7, 7, 4, 3, W)]


def glyph_depth(w, h, fill):
    # two overlapping boxes: grey one behind, white one in front
    return [(4, 4, 11, 9, K), (6, 6, 7, 5, G if fill != G else D),
            (9, 9, 11, 9, K), (11, 11, 7, 5, W)]


def button_svg(w, glyph):
    h = TITLE_H
    states = [
        ("active", B, False), ("hover", B, False), ("pressed", G, True),
        ("deactivated", B, False),
        ("inactive", G, False), ("hover-inactive", G, False),
        ("pressed-inactive", B, True), ("deactivated-inactive", G, False),
    ]
    body = []
    for i, (name, fill, pressed) in enumerate(states):
        hi, lo = (K, W) if pressed else (W, K)
        parts = [(0, 0, w, 1, hi), (0, 0, 1, h, hi),
                 (w - 1, 0, 1, h, lo), (0, h - 1, w, 1, lo)]
        parts += glyph(w, h, fill)
        body.append(group(f"{name}-center", 0, i * (h + 2), w, h, fill, parts))
    return svg(w, len(states) * (h + 2), body)


AURORAE_RC = f"""[General]
ActiveTextColor=0,0,0,255
InactiveTextColor=0,0,0,255
UseTextShadow=false
TitleAlignment=Left
TitleVerticalAlignment=Center
Animation=0
Shadow=false

[Layout]
BorderLeft={BORDER}
BorderRight={BORDER}
BorderBottom={BOTTOM}
TitleEdgeTop=0
TitleEdgeBottom=0
TitleEdgeLeft=0
TitleEdgeRight=0
TitleEdgeTopMaximized=0
TitleEdgeBottomMaximized=0
TitleEdgeLeftMaximized=0
TitleEdgeRightMaximized=0
TitleBorderLeft=8
TitleBorderRight=8
TitleHeight={TITLE_H}
ButtonWidth=24
ButtonWidthClose=22
ButtonHeight={TITLE_H}
ButtonSpacing=0
ButtonMarginTop=0
ExplicitButtonSpacer=8
PaddingTop=0
PaddingBottom=0
PaddingLeft=0
PaddingRight=0
"""


def build_aurorae():
    d = SHARE / "aurorae/themes/Workbench31"
    write(d / "decoration.svg", decoration_svg())
    write(d / "close.svg", button_svg(22, glyph_close))
    write(d / "maximize.svg", button_svg(24, glyph_zoom))
    write(d / "restore.svg", button_svg(24, glyph_zoom))
    write(d / "minimize.svg", button_svg(24, glyph_depth))
    write(d / "Workbench31rc", AURORAE_RC)
    write(d / "metadata.desktop",
          "[Desktop Entry]\nName=Workbench 3.1\n"
          "Comment=Amiga Workbench 3.1 style window frames\n"
          "X-KDE-PluginInfo-Name=Workbench31\nX-KDE-PluginInfo-Version=1.0\n"
          "X-KDE-PluginInfo-License=Unlicense\nX-KDE-PluginInfo-EnabledByDefault=true\n")


# ---------------------------------------------------------- colour scheme
def rgb(h):
    h = h.lstrip("#")
    return ",".join(str(int(h[i:i + 2], 16)) for i in (0, 2, 4))


def colour_set(bg, alt, fg="#000000"):
    return {
        "BackgroundNormal": rgb(bg), "BackgroundAlternate": rgb(alt),
        "ForegroundNormal": rgb(fg), "ForegroundInactive": rgb("#444444"),
        "ForegroundActive": rgb("#ffffff"), "ForegroundLink": rgb("#102a6a"),
        "ForegroundVisited": rgb("#4a1a6a"), "ForegroundNegative": rgb("#8a0000"),
        "ForegroundNeutral": rgb("#6a3a00"), "ForegroundPositive": rgb("#004a10"),
        "DecorationFocus": rgb(B), "DecorationHover": rgb(W),
    }


def build_colours():
    sets = {
        "Colors:Window": colour_set(G, "#a0a0a0"),
        "Colors:View": colour_set(G, "#a0a0a0"),
        "Colors:Button": colour_set(G, "#a0a0a0"),
        "Colors:Header": colour_set(G, "#a0a0a0"),
        "Colors:Header][Inactive": colour_set(G, "#a0a0a0"),
        "Colors:Tooltip": colour_set(W, "#eeeeee"),
        "Colors:Selection": colour_set(B, "#5577aa"),
        "Colors:Complementary": {
            **colour_set("#000000", "#222222", "#ffffff"),
            "ForegroundInactive": rgb("#aaaaaa"), "ForegroundLink": rgb("#99bbee"),
            "ForegroundVisited": rgb("#cc99ee"), "ForegroundNegative": rgb("#ff8888"),
            "ForegroundNeutral": rgb("#ffcc66"), "ForegroundPositive": rgb("#88ee88"),
        },
    }
    sets["Colors:Selection"]["ForegroundActive"] = rgb("#ffffff")
    out = []
    for name, vals in sets.items():
        out.append(f"[{name}]")
        out += [f"{k}={v}" for k, v in vals.items()]
        out.append("")
    out += [
        "[ColorEffects:Disabled]", "Color=112,112,112", "ColorAmount=0",
        "ColorEffect=0", "ContrastAmount=0.55", "ContrastEffect=1",
        "IntensityAmount=0", "IntensityEffect=0", "",
        "[ColorEffects:Inactive]", "ChangeSelectionColor=false", "Color=112,112,112",
        "ColorAmount=0", "ColorEffect=0", "ContrastAmount=0", "ContrastEffect=0",
        "Enable=false", "IntensityAmount=0", "IntensityEffect=0", "",
        "[General]", "ColorScheme=Workbench31", "Name=Workbench 3.1",
        "shadeSortColumn=false", "",
        "[KDE]", "contrast=7", "",
        "[WM]", f"activeBackground={rgb(B)}", f"activeBlend={rgb(B)}",
        "activeForeground=0,0,0", f"inactiveBackground={rgb(G)}",
        f"inactiveBlend={rgb(G)}", "inactiveForeground=0,0,0", "",
    ]
    write(SHARE / "color-schemes/Workbench31.colors", "\n".join(out))


# ------------------------------------------------------------ plasma theme
def nine(prefix, ox, oy, fill, t, tl_col, br_col, outline=None, size=24):
    """Bevelled 9-slice. t = border thickness (1, or 2 with an outline ring)."""
    p = (prefix + "-") if prefix else ""
    c = size
    def edge(kind):
        # returns parts for an edge/corner of thickness t
        parts = []
        horiz = kind in ("top", "bottom")
        col = tl_col if kind in ("top", "left") else br_col
        length = c
        if outline:
            if kind == "top":
                parts = [(0, 0, length, 1, outline), (0, 1, length, 1, col)]
            elif kind == "bottom":
                parts = [(0, 0, length, 1, col), (0, 1, length, 1, outline)]
            elif kind == "left":
                parts = [(0, 0, 1, length, outline), (1, 0, 1, length, col)]
            else:
                parts = [(0, 0, 1, length, col), (1, 0, 1, length, outline)]
        else:
            parts = [(0, 0, length, 1, col)] if horiz else [(0, 0, 1, length, col)]
        return parts
    def corner(kind):
        if outline:
            inner = {"topleft": (1, 1, tl_col), "topright": (0, 1, tl_col),
                     "bottomleft": (1, 0, tl_col), "bottomright": (0, 0, br_col)}[kind]
            return [(0, 0, 2, 2, outline), (inner[0], inner[1], 1, 1, inner[2])]
        col = tl_col if kind in ("topleft", "topright", "bottomleft") else br_col
        if kind == "topright" or kind == "bottomleft":
            col = tl_col if kind == "topright" else br_col
        return [(0, 0, 1, 1, col)]
    x0, x1, x2 = ox, ox + t, ox + t + c
    y0, y1, y2 = oy, oy + t, oy + t + c
    return [
        group(p + "topleft", x0, y0, t, t, fill, corner("topleft")),
        group(p + "top", x1, y0, c, t, fill, edge("top")),
        group(p + "topright", x2, y0, t, t, fill, corner("topright")),
        group(p + "left", x0, y1, t, c, fill, edge("left")),
        group(p + "center", x1, y1, c, c, fill),
        group(p + "right", x2, y1, t, c, fill, edge("right")),
        group(p + "bottomleft", x0, y2, t, t, fill, corner("bottomleft")),
        group(p + "bottom", x1, y2, c, t, fill, edge("bottom")),
        group(p + "bottomright", x2, y2, t, t, fill, corner("bottomright")),
    ]


def panel_svg():
    body = nine("", 0, 0, G, 1, W, K)                       # generic: raised grey
    # top screen bar: white with a black line underneath
    body += [group("north-center", 40, 0, 24, 24, W),
             group("north-bottom", 40, 24, 24, 1, K)]
    # bottom bar: grey with a white highlight on top
    body += [group("south-top", 80, 0, 24, 1, W),
             group("south-center", 80, 1, 24, 24, G)]
    return svg(120, 40, body)


def build_plasma_theme():
    d = SHARE / "plasma/desktoptheme/Workbench"
    dialog = svg(40, 40, nine("", 0, 0, G, 2, W, K, outline=K))
    tooltip = svg(40, 40, nine("", 0, 0, W, 1, K, K))
    files = {
        "widgets/panel-background.svg": panel_svg(),
        "widgets/background.svg": dialog,
        "dialogs/background.svg": dialog,
        "widgets/tooltip.svg": tooltip,
    }
    for rel, text in files.items():
        for variant in ("", "opaque/", "translucent/"):
            write(d / (variant + rel), text)
    meta = {
        "KPackageStructure": "Plasma/Theme",
        "KPlugin": {
            "Id": "Workbench", "Name": "Workbench",
            "Description": "Flat Amiga Workbench 3.1 style panels and popups",
            "Category": "Plasma Theme", "License": "Unlicense", "Version": "1.0",
        },
        "X-Plasma-API": "5.0",
    }
    write(d / "metadata.json", json.dumps(meta, indent=2) + "\n")
    write(d / "plasmarc",
          "[ContrastEffect]\nenabled=false\n\n[BlurBehindEffect]\nenabled=false\n")


# ------------------------------------------------------------------- icons
def icon(parts, polys=()):
    body = []
    for item in parts:
        if item[0] == "poly":
            _, pts, fill = item
            body.append(f'<polygon points="{pts}" fill="{fill}"/>')
        else:
            body.append(rect(*item))
    return svg(32, 32, body)


def icon_disk():
    p = [("poly", "3,3 26,3 29,6 29,29 3,29", K),
         ("poly", "4,4 25.6,4 28,6.4 28,28 4,28", B),
         (4, 4, 21, 1, W), (4, 4, 1, 24, W),          # highlight
         (27, 7, 1, 21, "#334466"), (5, 27, 23, 1, "#334466"),  # shade
         (9, 4, 14, 9, K), (10, 4, 12, 8, G),         # metal shutter
         (10, 4, 12, 1, W), (10, 4, 1, 8, W),
         (17, 5, 3, 6, K),                            # shutter slot
         (7, 16, 18, 12, K), (8, 17, 16, 11, W),      # label
         (10, 19, 12, 1, G), (10, 21, 12, 1, G), (10, 23, 12, 1, G),
         (10, 25, 8, 1, G),
         (5, 25, 1, 2, K)]                            # write-protect notch
    return icon(p)


def icon_drawer():
    p = [("poly", "6,5 26,5 30,10 2,10", K),          # open top, seen from above
         ("poly", "6.8,6 25.2,6 28,9.5 4,9.5", W),
         (8, 7, 16, 2, D),
         (2, 10, 28, 17, K), (3, 11, 26, 15, G),      # drawer front
         (3, 11, 26, 1, W), (3, 11, 1, 15, W),
         (28, 12, 1, 14, D), (4, 25, 25, 1, D),
         (6, 14, 20, 9, K), (7, 15, 18, 7, G),        # inset panel
         (7, 21, 18, 1, W), (24, 15, 1, 7, W),
         (12, 17, 8, 3, K), (13, 18, 6, 1, W)]        # handle
    return icon(p)


def icon_trash(full=False):
    p = []
    if full:
        p += [("poly", "10,8 12,2 16,5 19,1 22,8", K),
              ("poly", "11.5,8 12.8,3.8 16,6.3 18.8,3 20.5,8", W)]
    else:
        p += [(13, 3, 6, 3, K), (14, 4, 4, 2, G)]     # lid handle
    p += [(7, 6 if not full else 8, 18, 3, K),
          (8, 7 if not full else 9, 16, 1, W),        # lid
          ("poly", "8,10 24,10 22.5,29 9.5,29", K),
          ("poly", "9.1,11 22.9,11 21.6,28 10.4,28", G),
          (10, 11, 1, 17, W),
          (12, 12, 1, 15, K), (13, 12, 1, 15, W),     # ribs
          (16, 12, 1, 15, K), (17, 12, 1, 15, W),
          (20, 12, 1, 15, K), (21, 12, 1, 15, D)]
    return icon(p)


def icon_shell():
    p = [(2, 5, 28, 22, K), (3, 6, 26, 20, G),
         (3, 6, 26, 4, B), (3, 10, 26, 1, K),         # title bar
         (3, 6, 4, 4, W), (4, 7, 2, 2, K),            # close gadget
         (7, 6, 1, 4, K),
         (24, 6, 1, 4, K), (25, 6, 4, 4, W), (26, 7, 2, 2, G),
         # "1>" prompt
         (6, 14, 1, 1, K), (7, 13, 1, 7, K), (6, 20, 3, 1, K),
         (11, 14, 1, 1, K), (12, 15, 1, 1, K), (13, 16, 1, 1, K), (14, 17, 1, 1, K),
         (13, 18, 1, 1, K), (12, 19, 1, 1, K), (11, 20, 1, 1, K),
         (17, 13, 4, 8, B)]                           # cursor block
    return icon(p)


ICON_LINKS = {
    "places": {
        "folder": ["inode-directory", "folder-open", "folder-documents",
                   "folder-download", "folder-downloads", "folder-music",
                   "folder-sound", "folder-pictures", "folder-images",
                   "folder-image", "folder-videos", "folder-video",
                   "folder-desktop", "user-desktop", "folder-templates",
                   "folder-publicshare", "folder-public", "folder-text",
                   "folder-favorites", "folder-development", "folder-script"],
        "user-home": ["folder-home"],
        "user-trash": [],
        "user-trash-full": [],
    },
    "devices": {
        "drive-harddisk": ["drive-harddisk-root", "drive-harddisk-solidstate",
                           "drive-removable-media", "drive-removable-media-usb",
                           "drive-removable-media-usb-pendrive", "media-floppy",
                           "media-flash", "media-flash-sd-mmc"],
    },
    "apps": {"utilities-terminal": []},
}


def build_icons():
    d = SHARE / "icons/Workbench"
    art = {"folder": icon_drawer(), "user-home": icon_disk(),
           "user-trash": icon_trash(False), "user-trash-full": icon_trash(True),
           "drive-harddisk": icon_disk(), "utilities-terminal": icon_shell()}
    for ctx, names in ICON_LINKS.items():
        cdir = d / ctx / "scalable"
        cdir.mkdir(parents=True, exist_ok=True)
        for name, links in names.items():
            (cdir / f"{name}.svg").write_text(art[name])
            for ln in links:
                target = cdir / f"{ln}.svg"
                if target.is_symlink() or target.exists():
                    target.unlink()
                target.symlink_to(f"{name}.svg")
    ctx_names = {"places": "Places", "devices": "Devices", "apps": "Applications"}
    idx = ["[Icon Theme]", "Name=Workbench",
           "Comment=A few Amiga Workbench style icons on top of Breeze",
           "Inherits=breeze,hicolor",
           "Directories=" + ",".join(f"{c}/scalable" for c in ICON_LINKS), ""]
    for c in ICON_LINKS:
        idx += [f"[{c}/scalable]", "Size=48", "MinSize=8", "MaxSize=512",
                "Type=Scalable", f"Context={ctx_names[c]}", ""]
    write(d / "index.theme", "\n".join(idx))


# -------------------------------------------------------------- plasmoid
MEM_READOUT_QML = r"""import QtQuick
import org.kde.plasma.plasma5support as P5Support

// Amiga-style memory readout for the screen bar, in bytes, US digit grouping.
//   graphics mem = video memory in use on cards that report it, plus shared
//                  memory (Shmem). Integrated graphics has no memory of its
//                  own; its buffers live in shared memory.
//   other mem    = memory still available to programs (MemAvailable).
Item {
    id: readout
    property string text: ""
    readonly property string command:
        "cat /proc/meminfo /sys/class/drm/card*/device/mem_info_vram_used 2>/dev/null"

    function commas(n) {
        return Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
    }

    function parse(out) {
        var shared = -1, avail = -1, vram = 0;
        var lines = out.split("\n");
        for (var i = 0; i < lines.length; i++) {
            var m = lines[i].match(/^(\w+):\s+(\d+) kB/);
            if (m) {
                if (m[1] === "Shmem") {
                    shared = Number(m[2]) * 1024;
                } else if (m[1] === "MemAvailable") {
                    avail = Number(m[2]) * 1024;
                }
            } else if (/^\d+$/.test(lines[i])) {
                vram += Number(lines[i]);       // dedicated video memory, bytes
            }
        }
        if (shared < 0 || avail < 0) {
            return "";
        }
        return commas(vram + shared) + " graphics mem"
             + "      " + commas(avail) + " other mem";
    }

    P5Support.DataSource {
        engine: "executable"
        connectedSources: [readout.command]
        interval: 2000
        onNewData: (source, data) => {
            var t = readout.parse(data["stdout"] || "");
            if (t !== "") {
                readout.text = t;
            }
        }
    }
}
"""

PLASMOID_QML = r"""import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.kirigami as Kirigami

// The text on the left of an Amiga screen bar: screen name plus memory readout.
PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation

    MemReadout {
        id: mem
    }

    fullRepresentation: Item {
        Layout.minimumWidth: label.implicitWidth + 16
        Layout.preferredWidth: label.implicitWidth + 16
        Layout.maximumWidth: label.implicitWidth + 16

        Text {
            id: label
            anchors.left: parent.left
            anchors.leftMargin: 8
            anchors.verticalCenter: parent.verticalCenter
            text: "Workbench Screen" + (mem.text !== "" ? "   " + mem.text : "")
            color: Kirigami.Theme.textColor
            font.family: "Topaz Unicode KS13"
            font.pixelSize: 16
            renderType: Text.NativeRendering
        }
    }
}
"""


def build_plasmoid():
    d = SHARE / "plasma/plasmoids/org.workbench.screentitle"
    meta = {
        "KPackageStructure": "Plasma/Applet",
        "KPlugin": {
            "Id": "org.workbench.screentitle", "Name": "Workbench Screen Title",
            "Description": "Screen name and memory readout, like an Amiga screen bar",
            "Category": "System Information", "Icon": "computer",
            "License": "Unlicense", "Version": "1.1",
        },
        "X-Plasma-API-Minimum-Version": "6.0",
    }
    write(d / "metadata.json", json.dumps(meta, indent=2) + "\n")
    write(d / "contents/ui/main.qml", PLASMOID_QML)
    write(d / "contents/ui/MemReadout.qml", MEM_READOUT_QML)


if __name__ == "__main__":
    build_colours()
    build_aurorae()
    build_plasma_theme()
    build_icons()
    build_plasmoid()
    print("Workbench look generated under", SHARE)
