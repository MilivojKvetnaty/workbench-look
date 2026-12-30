#!/usr/bin/env python3
"""Generates a Silicon Graphics IRIX look for KDE Plasma 6 into ~/.local/share.

Pieces: 4Dwm window frames (Aurorae), the Indigo Magic colour scheme, a Plasma
(panel) theme, a few icons, the red X pointer and a Toolchest desktop widget.
Everything is drawn here from measurements of IRIX 6.5; nothing is copied
from it. Re-run after editing to regenerate everything.
"""
import json
import shutil
import struct
import subprocess
from pathlib import Path

import build as wb          # shared helpers and the icon alias table

HOME = Path.home()
SHARE = HOME / ".local/share"

# An SGI framebuffer value is not what you saw: IRIX ran its displays with a
# system gamma of 1.7, so a stored grey of #808080 looked like #aaaaaa (which
# is exactly what the X resources call it: "sgilightgray"). Colours measured
# from IRIX screenshots are stored values; seen() turns them into what the
# monitor showed. Set GAMMA to 1.0 for the darker, uncorrected colours.
GAMMA = 1.7


def seen(stored):
    v = [int(stored[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return "#" + "".join("%02x" % round(255 * c ** (1 / GAMMA)) for c in v)


K = "#000000"
W = "#ffffff"
BG = seen("#c1c1c1")            # BasicBackground: windows, menus, menu bars
BG_HI = seen("#e8e8e8")         # bevel highlight on it
BG_LO = seen("#707070")         # bevel shadow on it
BUTTON = seen("#999999")        # buttons, lists, scrollbars
ROSE = seen("#b98e8e")          # text fields
DECAL = seen("#272727")         # the little menu pictogram in the Toolchest
DESKTOP = "#7d9ec0"             # sgiLightBlue, the default solid backdrop
# window frames: (fill, highlight, shadow)
FRAME = {
    "active": (seen("#a59f80"), seen("#dad7ca"), seen("#5b5746")),
    "inactive": (seen("#808080"), seen("#c6c6c6"), seen("#424242")),
}


# ------------------------------------------------------------ pixel canvas
class Canvas:
    """A small pixel image that is written out as SVG rectangles."""

    def __init__(self, w, h, fill):
        self.w, self.h = w, h
        self.px = [[fill] * w for _ in range(h)]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def dither(self, x, y, w, h, a, b):
        """50% checkerboard of a and b, as 4Dwm draws its soft bevels."""
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, a if (xx + yy) % 2 == 0 else b)

    def outline(self, x, y, w, h, c):
        self.rect(x, y, w, 1, c)
        self.rect(x, y + h - 1, w, 1, c)
        self.rect(x, y, 1, h, c)
        self.rect(x + w - 1, y, 1, h, c)

    def element(self, id_, sx, sy, w, h, ox, oy):
        """SVG group for the (sx, sy, w, h) part, drawn at (ox, oy)."""
        count = {}
        for y in range(h):
            for x in range(w):
                c = self.px[sy + y][sx + x]
                count[c] = count.get(c, 0) + 1
        base = max(count, key=count.get)
        body = [wb.rect(ox, oy, w, h, base)]
        open_runs = {}                       # (x, width, colour) -> [y0, rows]
        for y in range(h + 1):
            runs = set()
            if y < h:
                x = 0
                while x < w:
                    c = self.px[sy + y][sx + x]
                    x2 = x
                    while x2 < w and self.px[sy + y][sx + x2] == c:
                        x2 += 1
                    if c != base:
                        runs.add((x, x2 - x, c))
                    x = x2
            for key in [k for k in open_runs if k not in runs]:
                y0, n = open_runs.pop(key)
                body.append(wb.rect(ox + key[0], oy + y0, key[1], n, key[2]))
            for key in sorted(runs):         # sorted: same file every run
                if key in open_runs:
                    open_runs[key][1] += 1
                else:
                    open_runs[key] = [y, 1]
        return f'<g id="{id_}">' + "".join(body) + "</g>"


def slices(prefix, cv, left, top, right, bottom, ox, oy):
    """Cuts a canvas into the nine pieces of a KDE frame picture."""
    cw, ch = cv.w - left - right, cv.h - top - bottom
    spec = [("topleft", 0, 0, left, top), ("top", left, 0, cw, top),
            ("topright", cv.w - right, 0, right, top),
            ("left", 0, top, left, ch), ("center", left, top, cw, ch),
            ("right", cv.w - right, top, right, ch),
            ("bottomleft", 0, cv.h - bottom, left, bottom),
            ("bottom", left, cv.h - bottom, cw, bottom),
            ("bottomright", cv.w - right, cv.h - bottom, right, bottom)]
    p = prefix + "-" if prefix else ""
    return [cv.element(p + n, x, y, w, h, ox + x, oy + y)
            for n, x, y, w, h in spec if w > 0 and h > 0]


def tile(cv, x, y, w, h, fill, hi, lo, pressed=False):
    """A raised 4Dwm tile: 1px solid plus 1px dithered bevel."""
    a, b = (lo, hi) if pressed else (hi, lo)
    cv.rect(x, y, w, h, fill)
    cv.dither(x + 1, y + 1, w - 2, 1, a, fill)
    cv.dither(x + 1, y + 1, 1, h - 2, a, fill)
    cv.dither(x + 1, y + h - 2, w - 2, 1, b, fill)
    cv.dither(x + w - 2, y + 1, 1, h - 2, b, fill)
    cv.rect(x, y, w, 1, a)
    cv.rect(x, y, 1, h, a)
    cv.rect(x, y + h - 1, w, 1, b)
    cv.rect(x + w - 1, y, 1, h, b)
    cv.set(x, y + h - 1, a)
    cv.set(x + w - 1, y, a)


# --------------------------------------------------------- 4Dwm window frames
# Measured from IRIX 6.5: an 8px border (1 black, a 6px bevelled band, 1 inner
# line), a 23px title bar between black lines, 24x23 button tiles, and an
# engraved notch across the band 31px from every corner.
BORDER = 8                      # needs KWin's BorderSize=Large (range 6-8)
BAND = 6
TITLE_H = 23
BTN_W = 24
TOP = BORDER + TITLE_H + 1      # 32: where the window contents start
NOTCH = 30                      # the notch is pixels 30 and 31 from an edge
# The picture's own margins are wider than the real borders: KWin draws the
# picture under the whole window and the contents cover the middle, so only
# the outer BORDER pixels of the side and bottom pieces ever show. The wide
# margins make the corner pieces big enough to hold the notches (and, top
# left, the left end of the title tile).
M_LEFT, M_RIGHT, M_BOTTOM = 34, 32, 32
CW, CH = 40, 40


def band_colour(i, x, y, fill, hi, lo):
    """Band cross-section, i = 0 at its lit edge to 5 at its shaded edge."""
    if i == 0:
        return hi
    if i == 1:
        return hi if (x + y) % 2 == 0 else fill
    if i in (2, 3):
        return fill
    return lo if (x + y) % 2 == 0 else fill


def frame_canvas(fill, hi, lo):
    """A whole (small) window frame, to be cut into nine pieces."""
    w, h = M_LEFT + CW + M_RIGHT, TOP + CH + M_BOTTOM
    cv = Canvas(w, h, fill)
    for y in range(h):
        for x in range(w):
            dl, dt, dr, db = x, y, w - 1 - x, h - 1 - y
            d = min(dl, dt, dr, db)
            if d == 0:
                c = K                                   # outline
            elif d <= BAND:
                # top and left strips are lit on the outside, bottom and
                # right strips on the inside
                i = d - 1 if d in (dt, dl) else BAND - d
                c = band_colour(i, x, y, fill, hi, lo)
            elif d == BORDER - 1:
                # inner line: black, but shadow-coloured left of the contents
                c = lo if (dl == d and TOP <= y <= h - BORDER - 1) else K
            else:
                continue
            cv.px[y][x] = c
    # title bar: the tile under the window-menu button, then the title tile
    tile(cv, BORDER, BORDER, BTN_W, TITLE_H, fill, hi, lo)
    x0, x1 = BORDER + BTN_W, w - BORDER
    cv.rect(x0, BORDER, x1 - x0, TITLE_H, fill)
    cv.rect(x0, BORDER, x1 - x0, 1, hi)
    cv.dither(x0 + 1, BORDER + 1, x1 - x0 - 1, 1, hi, fill)
    cv.dither(x0 + 1, BORDER + TITLE_H - 2, x1 - x0 - 1, 1, lo, fill)
    cv.rect(x0, BORDER + TITLE_H - 1, x1 - x0, 1, lo)
    cv.dither(x0 + 1, BORDER + 1, 1, TITLE_H - 2, hi, fill)
    cv.rect(x0, BORDER, 1, TITLE_H - 1, hi)
    cv.rect(BORDER, TOP - 1, w - 2 * BORDER, 1, K)      # line under the title
    # corner handles: an engraved line (shadow, then highlight) across the band
    for a in (NOTCH, w - NOTCH - 2):
        for y in list(range(1, 1 + BAND)) + list(range(h - 1 - BAND, h - 1)):
            cv.set(a, y, lo)
            cv.set(a + 1, y, hi)
    for a in (NOTCH, h - NOTCH - 2):
        for x in list(range(1, 1 + BAND)) + list(range(w - 1 - BAND, w - 1)):
            cv.set(x, a, lo)
            cv.set(x, a + 1, hi)
    return cv


def maximized_canvas(fill, hi, lo):
    cv = Canvas(CW, TITLE_H + 1, fill)
    cv.rect(0, 0, CW, 1, hi)
    cv.dither(0, 1, CW, 1, hi, fill)
    cv.dither(0, TITLE_H - 2, CW, 1, lo, fill)
    cv.rect(0, TITLE_H - 1, CW, 1, lo)
    cv.rect(0, TITLE_H, CW, 1, K)
    return cv


def decoration_svg():
    body = []
    for state, ox in (("active", 0), ("inactive", 120)):
        fill, hi, lo = FRAME[state]
        prefix = "decoration" if state == "active" else "decoration-inactive"
        body += slices(prefix, frame_canvas(fill, hi, lo),
                       M_LEFT, TOP, M_RIGHT, M_BOTTOM, ox, 0)
        name = "decoration-maximized" + ("" if state == "active" else "-inactive")
        body.append(maximized_canvas(fill, hi, lo).element(
            name + "-center", 0, 0, CW, TITLE_H + 1, ox, 120))
    return wb.svg(240, 150, body)


def glyph(cv, x, y, w, h, colour=K):
    """4Dwm glyph: a 1px outline with a 1px drop shadow at (+1, +1)."""
    cv.outline(x, y, w, h, colour)
    cv.rect(x + w, y + 1, 1, h, colour)
    cv.rect(x + 1, y + h, w, 1, colour)


def glyph_menu(cv, x0):
    glyph(cv, x0 + 3, 9, 16, 4)


def glyph_minimize(cv, x0):
    glyph(cv, x0 + 9, 9, 4, 4)


def glyph_maximize(cv, x0):
    glyph(cv, x0 + 4, 3, 14, 16)


def button_svg(draw, lead=0):
    """lead: extra columns on the left carrying the title tile's right bevel."""
    w, h = BTN_W + lead, TITLE_H
    states = [("active", "active", False), ("hover", "active", False),
              ("pressed", "active", True), ("deactivated", "active", False),
              ("inactive", "inactive", False), ("hover-inactive", "inactive", False),
              ("pressed-inactive", "inactive", True),
              ("deactivated-inactive", "inactive", False)]
    body = []
    for i, (name, state, pressed) in enumerate(states):
        fill, hi, lo = FRAME[state]
        cv = Canvas(w, h, fill)
        if lead:
            cv.rect(0, 0, lead, 1, hi)
            cv.dither(0, 1, lead - 1, h - 2, lo, fill)
            cv.rect(lead - 1, 1, 1, h - 1, lo)
            cv.rect(0, h - 1, lead, 1, lo)
        tile(cv, lead, 0, BTN_W, h, fill, hi, lo, pressed)
        draw(cv, lead)
        body.append(cv.element(f"{name}-center", 0, 0, w, h, 0, i * (h + 2)))
    return wb.svg(w, len(states) * (h + 2), body)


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
BorderBottom={BORDER}
TitleEdgeTop={BORDER}
TitleEdgeBottom=1
TitleEdgeLeft={BORDER}
TitleEdgeRight={BORDER}
TitleEdgeTopMaximized=0
TitleEdgeBottomMaximized=1
TitleEdgeLeftMaximized=0
TitleEdgeRightMaximized=0
TitleBorderLeft=14
TitleBorderRight=6
TitleHeight={TITLE_H}
ButtonWidth={BTN_W}
ButtonWidthClose={BTN_W}
ButtonWidthMenu={BTN_W}
ButtonWidthMaximizeRestore={BTN_W}
ButtonWidthMinimize={BTN_W + 2}
ButtonHeight={TITLE_H}
ButtonSpacing=0
ButtonMarginTop=0
ButtonMarginTopMaximized=0
ExplicitButtonSpacer=0
PaddingTop=0
PaddingBottom=0
PaddingLeft=0
PaddingRight=0
"""


def build_aurorae():
    d = SHARE / "aurorae/themes/Irix4Dwm"
    wb.write(d / "decoration.svg", decoration_svg())
    # 4Dwm has no close button. The window-menu button's picture is installed
    # as KDE's "close" button, the only way to show it (see README).
    wb.write(d / "close.svg", button_svg(glyph_menu))
    wb.write(d / "minimize.svg", button_svg(glyph_minimize, lead=2))
    wb.write(d / "maximize.svg", button_svg(glyph_maximize))
    wb.write(d / "restore.svg", button_svg(glyph_maximize))
    wb.write(d / "Irix4Dwmrc", AURORAE_RC)
    wb.write(d / "metadata.desktop",
             "[Desktop Entry]\nName=IRIX 4Dwm\n"
             "Comment=Silicon Graphics 4Dwm style window frames\n"
             "X-KDE-PluginInfo-Name=Irix4Dwm\nX-KDE-PluginInfo-Version=1.0\n"
             "X-KDE-PluginInfo-License=Unlicense\nX-KDE-PluginInfo-EnabledByDefault=true\n")


# ---------------------------------------------------------- colour scheme
def colour_set(bg, alt, fg=K, **more):
    rgb = wb.rgb
    s = {
        "BackgroundNormal": rgb(bg), "BackgroundAlternate": rgb(alt),
        "ForegroundNormal": rgb(fg), "ForegroundInactive": rgb("#555555"),
        "ForegroundActive": rgb("#5680ab"), "ForegroundLink": rgb("#102a8a"),
        "ForegroundVisited": rgb("#5a1a7a"), "ForegroundNegative": rgb("#a00000"),
        "ForegroundNeutral": rgb("#7a4a00"), "ForegroundPositive": rgb("#005a10"),
        "DecorationFocus": rgb("#5680ab"), "DecorationHover": rgb(W),
    }
    s.update({k: rgb(v) for k, v in more.items()})
    return s


def build_colours():
    rgb = wb.rgb
    light = dict(ForegroundInactive="#999999", ForegroundActive="#ffffff",
                 ForegroundLink="#99bbee", ForegroundVisited="#cc99ee",
                 ForegroundNegative="#ff8888", ForegroundNeutral="#ffcc66",
                 ForegroundPositive="#88ee88")
    act, inact = FRAME["active"][0], FRAME["inactive"][0]
    sets = {
        "Colors:Window": colour_set(BG, "#cccccc"),
        # text fields are dusty rose in IRIX
        "Colors:View": colour_set(ROSE, "#c9abab"),
        "Colors:Button": colour_set(BUTTON, "#b0b0b0"),
        "Colors:Header": colour_set(BG, "#cccccc"),
        "Colors:Header][Inactive": colour_set(BG, "#cccccc"),
        "Colors:Tooltip": colour_set("#ffffbf", "#f0f0b0"),
        # a selected list row is a black bar with grey text
        "Colors:Selection": colour_set(K, "#222222", BUTTON, **light),
        "Colors:Complementary": colour_set("#2f2f2f", "#3a3a3a", W, **light),
    }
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
        "[General]", "ColorScheme=IrixIndigoMagic", "Name=IRIX Indigo Magic",
        "shadeSortColumn=false", "",
        "[KDE]", "contrast=7", "",
        "[WM]", f"activeBackground={rgb(act)}", f"activeBlend={rgb(act)}",
        "activeForeground=0,0,0", f"inactiveBackground={rgb(inact)}",
        f"inactiveBlend={rgb(inact)}", "inactiveForeground=0,0,0", "",
    ]
    wb.write(SHARE / "color-schemes/IrixIndigoMagic.colors", "\n".join(out))


# ------------------------------------------------------------ plasma theme
def raised_box(fill, hi, lo, size=24, outline=None):
    """A Motif-style raised box with a 2px bevel, as a nine-piece picture."""
    t = 3 if outline else 2
    n = size + 2 * t
    cv = Canvas(n, n, fill)
    o = 1 if outline else 0
    if outline:
        cv.outline(0, 0, n, n, outline)
    for i in range(2):
        a = o + i
        cv.rect(a, a, n - 2 * a, 1, hi)
        cv.rect(a, a, 1, n - 2 * a, hi)
        cv.rect(a, n - 1 - a, n - 2 * a, 1, lo)
        cv.rect(n - 1 - a, a, 1, n - 2 * a, lo)
        cv.set(a, n - 1 - a, hi)
        cv.set(n - 1 - a, a, hi)
    return wb.svg(n, n, slices("", cv, t, t, t, t, 0, 0))


def build_plasma_theme():
    d = SHARE / "plasma/desktoptheme/Irix"
    box = raised_box(BG, BG_HI, BG_LO)
    tip = wb.svg(40, 40, wb.nine("", 0, 0, "#ffffbf", 1, K, K))
    files = {
        "widgets/panel-background.svg": box,
        "widgets/background.svg": box,
        "dialogs/background.svg": box,
        "widgets/tooltip.svg": tip,
    }
    for rel, text in files.items():
        for variant in ("", "opaque/", "translucent/"):
            wb.write(d / (variant + rel), text)
    meta = {
        "KPackageStructure": "Plasma/Theme",
        "KPlugin": {
            "Id": "Irix", "Name": "IRIX",
            "Description": "Raised grey Motif-style panels and popups, as on IRIX",
            "Category": "Plasma Theme", "License": "Unlicense", "Version": "1.0",
        },
        "X-Plasma-API": "5.0",
    }
    wb.write(d / "metadata.json", json.dumps(meta, indent=2) + "\n")
    wb.write(d / "plasmarc",
             "[ContrastEffect]\nenabled=false\n\n[BlurBehindEffect]\nenabled=false\n")


# ------------------------------------------------------------------- icons
# IRIX icons are flat-shaded polygons with black outlines in a three-quarter
# view whose "horizontal" lines rise one pixel for every two across.
class Iso:
    def __init__(self, ox, oy, k, kz=None):
        self.ox, self.oy, self.k, self.kz = ox, oy, k, kz or k

    def p(self, u, v, z=0):
        """u runs up to the right, v down to the right, z straight up."""
        return (round(self.ox + 2 * self.k * (u + v), 2),
                round(self.oy + self.k * (v - u) - self.kz * z, 2))

    def poly(self, pts, fill, stroke=K, sw=1.3):
        s = " ".join("%g,%g" % self.p(*q) for q in pts)
        st = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ""
        return f'<polygon points="{s}" fill="{fill}"{st}/>'

    def line(self, pts, stroke=K, sw=1.3):
        s = " ".join("%g,%g" % self.p(*q) for q in pts)
        return (f'<polyline points="{s}" fill="none" stroke="{stroke}" '
                f'stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>')

    def box(self, u0, u1, v0, v1, z0, z1, top, left, front):
        return [
            self.poly([(u0, v0, z0), (u0, v1, z0), (u0, v1, z1), (u0, v0, z1)], left),
            self.poly([(u0, v1, z0), (u1, v1, z0), (u1, v1, z1), (u0, v1, z1)], front),
            self.poly([(u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)], top),
        ]

    def shadow(self, u0, u1, v0, v1, dx=3.5, dy=2.5):
        pts = [self.p(u0, v0), self.p(u1, v0), self.p(u1, v1), self.p(u0, v1)]
        s = " ".join("%g,%g" % (x + dx, y + dy) for x, y in pts)
        return f'<polygon points="{s}" fill="#000000" fill-opacity="0.35"/>'


def icon_svg(body):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" '
            'viewBox="0 0 64 64">\n' + "\n".join(body) + "\n</svg>\n")


def icon_folder(home=False):
    iso = Iso(5, 53, 2.15, 2.3)
    body = [iso.shadow(0, 10, 0, 2.4)]
    # back leaf with its tab, then the shorter front leaf
    body += iso.box(0, 10, 0, 1.1, 0, 11, "#dfe6f0", "#7f8ca3", "#a9b6c9")
    body += iso.box(0.7, 4.3, 0, 1.1, 11, 12.5, "#dfe6f0", "#7f8ca3", "#a9b6c9")
    body += iso.box(0, 10, 1.1, 2.4, 0, 9.4, "#eef2f8", "#8f9cb3", "#c3cede")
    if home:
        v = 2.4
        body.append(iso.poly([(3.6, v, 2.0), (6.4, v, 2.0), (6.4, v, 5.0), (3.6, v, 5.0)], W, sw=1))
        body.append(iso.poly([(3.0, v, 5.0), (7.0, v, 5.0), (5.0, v, 7.6)], "#c8302a", sw=1))
        body.append(iso.poly([(4.6, v, 2.0), (5.4, v, 2.0), (5.4, v, 3.8), (4.6, v, 3.8)], "#5680ab", sw=0.8))
    return icon_svg(body)


def icon_dumpster(full=False):
    iso = Iso(7, 47, 1.65, 2.0)
    teal, dark, lite = "#388e8e", "#266464", "#5fb0b0"
    body = [iso.shadow(0, 10, 0, 6)]
    # the open lid leans back behind the bin
    body.append(iso.poly([(0, 0, 6), (10, 0, 6), (10, -1.6, 10.2), (0, -1.6, 10.2)], lite))
    body += iso.box(0, 10, 0, 6, 0, 6, "#173c3c", dark, teal)
    if full:
        paper = [[(1.4, 2.4, 6), (4.6, 2.4, 6), (5.4, 2.4, 10.8), (2.0, 2.4, 9.6)],
                 [(4.8, 3.6, 6), (8.4, 3.6, 6), (8.0, 3.6, 9.4), (5.6, 3.6, 11.0)],
                 [(1.6, 4.8, 6), (4.4, 4.8, 6), (3.6, 4.8, 8.6)]]
        for pts, col in zip(paper, (W, "#e4e4e4", "#ffffbf")):
            body.append(iso.poly(pts, col, sw=1))
    # the rim nearest the viewer goes over whatever is inside
    body.append(iso.line([(0, 0, 6), (0, 6, 6), (10, 6, 6)], sw=2.2))
    # ribs on the front, and two wheels
    for u in (2.5, 5, 7.5):
        body.append(iso.line([(u, 6, 0.6), (u, 6, 5.4)], stroke=dark, sw=1))
    for u in (1.2, 8.8):
        x, y = iso.p(u, 6, 0)
        body.append(f'<ellipse cx="{x}" cy="{y + 1.2}" rx="2.2" ry="2.6" fill="{K}"/>')
    return icon_svg(body)


def icon_console():
    iso = Iso(7, 41, 1.38, 1.8)
    case, side, top = "#d8d2bc", "#a39d86", "#eeeadb"
    body = [iso.shadow(-1, 9, -1, 9.5)]
    # the "magic carpet" every IRIX program icon sits on
    body += iso.box(-1, 9, -1, 9.5, 0, 0.5, W, "#b0b0b0", "#d0d0d0")
    body += iso.box(2.2, 5.8, 2.4, 6.0, 0.5, 3.0, top, side, case)      # stand
    body += iso.box(0.4, 7.6, 1.0, 7.0, 3.0, 10.6, top, side, case)     # monitor
    v = 7.0
    body.append(iso.poly([(1.1, v, 3.9), (6.9, v, 3.9), (6.9, v, 9.9), (1.1, v, 9.9)], "#16245a", sw=1))
    for z, u1, col in ((8.8, 4.8, "#7fe07f"), (7.6, 6.0, "#e0e0e0"), (6.4, 3.6, "#e0e0e0")):
        body.append(iso.line([(1.8, v, z), (u1, v, z)], stroke=col, sw=1.1))
    return icon_svg(body)


ICON_LINKS = {
    "places": {k: wb.ICON_LINKS["places"][k]
               for k in ("folder", "user-home", "user-trash", "user-trash-full")},
    "apps": {"utilities-terminal": []},
}


def build_icons():
    d = SHARE / "icons/Irix"
    art = {"folder": icon_folder(), "user-home": icon_folder(home=True),
           "user-trash": icon_dumpster(False), "user-trash-full": icon_dumpster(True),
           "utilities-terminal": icon_console()}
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
    ctx_names = {"places": "Places", "apps": "Applications"}
    idx = ["[Icon Theme]", "Name=IRIX",
           "Comment=A few Silicon Graphics style icons on top of Breeze",
           "Inherits=breeze,hicolor",
           "Directories=" + ",".join(f"{c}/scalable" for c in ICON_LINKS), ""]
    for c in ICON_LINKS:
        idx += [f"[{c}/scalable]", "Size=48", "MinSize=8", "MaxSize=512",
                "Type=Scalable", f"Context={ctx_names[c]}", ""]
    wb.write(d / "index.theme", "\n".join(idx))


# ----------------------------------------------------------------- pointer
# IRIX used the plain arrow of the X cursor font, in red with a white edge.
# These are that font's 8x14 "left_ptr" shape and its 10x16 mask.
ARROW = ["#.......", "##......", "###.....", "####....", "#####...",
         "######..", "#######.", "########", "#####...", "##.##...",
         "#...##..", "....##..", ".....##.", ".....##."]
ARROW_MASK = ["##........", "###.......", "####......", "#####.....",
              "######....", "#######...", "########..", "#########.",
              "##########", "##########", "#######...", "###.####..",
              "##..####..", ".....####.", ".....####.", "......##.."]


def xcursor(path, images):
    """Writes an X cursor file; images are (nominal, w, h, xhot, yhot, argb)."""
    pos = 16 + 12 * len(images)
    toc = body = b""
    for nominal, w, h, xhot, yhot, px in images:
        toc += struct.pack("<III", 0xfffd0002, nominal, pos)
        chunk = struct.pack("<IIIIIIIII", 36, 0xfffd0002, nominal, 1, w, h, xhot, yhot, 50)
        chunk += struct.pack("<%dI" % (w * h), *px)
        body += chunk
        pos += len(chunk)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"Xcur" + struct.pack("<III", 16, 0x10000, len(images)) + toc + body)


def build_pointer():
    d = SHARE / "icons/Irix-Pointer"
    images = []
    # 24 is KDE's default pointer size; it gets the arrow at its true size
    for nominal, scale in ((24, 1), (48, 2), (72, 3)):
        w, h = 10 * scale, 16 * scale
        px = []
        for y in range(h):
            for x in range(w):
                mx, my = x // scale, y // scale
                red = (1 <= mx <= 8 and 1 <= my <= 14 and ARROW[my - 1][mx - 1] == "#")
                px.append(0xffff0000 if red else
                          0xffffffff if ARROW_MASK[my][mx] == "#" else 0)
        images.append((nominal, w, h, scale, scale, px))
    xcursor(d / "cursors/left_ptr", images)
    for alias in ("default", "arrow", "top_left_arrow"):
        link = d / "cursors" / alias
        if link.is_symlink() or link.exists():
            link.unlink()
        link.symlink_to("left_ptr")
    base = "breeze_cursors" if Path("/usr/share/icons/breeze_cursors").is_dir() else "default"
    wb.write(d / "index.theme",
             "[Icon Theme]\nName=IRIX Pointer\n"
             "Comment=The red X arrow of an IRIX desktop; other shapes come from "
             f"{base}\nInherits={base}\n")


# --------------------------------------------------------------- Toolchest
def have(*tools):
    return all(shutil.which(t) for t in tools)


def first_tool(*tools):
    for t in tools:
        if shutil.which(t):
            return t
    return None


def kcm_modules():
    try:
        out = subprocess.run(["kcmshell6", "--list"], capture_output=True,
                             text=True, timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return set()
    return {line.split()[0] for line in out.splitlines() if line.startswith("kcm")}


def chest_menus():
    """The IRIX 6.5 Toolchest, entry by entry, mapped to what this desktop
    has. Entries without an equivalent here are left out."""
    kcms = kcm_modules()
    qdbus = first_tool("qdbus6", "qdbus-qt6", "qdbus")
    term = first_tool("konsole", "x-terminal-emulator", "xterm")
    files = first_tool("dolphin")

    def kcm(label, module):
        return (label, f"kcmshell6 {module}") if module in kcms else None

    def cmd(label, command, *needs):
        return (label, command) if command and have(*needs) else None

    def dbus(label, args):
        return (label, f"{qdbus} {args}") if qdbus else None

    browser = ("sh -c 'b=$(xdg-settings get default-web-browser 2>/dev/null); "
               "gtk-launch \"${b%.desktop}\" 2>/dev/null || x-www-browser || "
               "xdg-open about:blank'")
    logout = "org.kde.LogoutPrompt /LogoutPrompt org.kde.LogoutPrompt."
    chest = [
        ("Desktop", [
            ("Access Files", [
                cmd("In my Home Directory", 'xdg-open "$HOME"', "xdg-open"),
                cmd("By Remote Login", f"{files} remote:/", files or "-"),
            ]),
            ("Shared Resources", [
                cmd("On This Workstation", "xdg-open /", "xdg-open"),
                cmd("On a Remote Workstation", f"{files} smb:/", files or "-"),
            ]),
            ("Customize", [
                kcm("Windows", "kcm_kwinoptions"), kcm("Desktop", "kcm_workspace"),
                kcm("Icon Views", "kcm_icons"), kcm("Sounds", "kcm_soundtheme"),
                kcm("Utilities", "kcm_componentchooser"),
                kcm("System Alerts", "kcm_notifications"), "-",
                kcm("Background", "kcm_wallpaper"), kcm("Color Schemes", "kcm_colors"),
                kcm("Screen Saver", "kcm_screenlocker"), "-",
                kcm("Mouse", "kcm_mouse"), kcm("Keyboard", "kcm_keyboard"),
                kcm("Accessibility", "kcm_access"), kcm("Language", "kcm_regionandlang"),
            ]),
            dbus("Extra Desks", "org.kde.kglobalaccel /component/kwin "
                 "org.kde.kglobalaccel.Component.invokeShortcut 'Grid View'"),
            kcm("Control Audio", "kcm_pulseaudio"),
            cmd("Empty Dumpster", "ktrash6 --empty", "ktrash6"), "-",
            cmd("Start ScreenSaver", "loginctl lock-session", "loginctl"),
            cmd("Open Unix Shell", term, term or "-"), "-",
            dbus("Log Out", logout + "promptLogout"),
        ]),
        ("Selected", []),
        ("Internet", [
            cmd("Open Web Browser", browser, "xdg-settings"),
        ]),
        ("Find", [
            cmd("Search For Files", "kfind", "kfind"),
            dbus("File QuickFind", "org.kde.krunner /App org.kde.krunner.App.display"), "-",
            dbus("Icon Catalog", "org.kde.plasmashell /PlasmaShell "
                 "org.kde.PlasmaShell.activateLauncherMenu"),
        ]),
        ("System", [
            cmd("System Manager", "systemsettings", "systemsettings"),
            cmd("Process Manager", "plasma-systemmonitor", "plasma-systemmonitor"),
            cmd("Filesystem Manager", "partitionmanager", "partitionmanager"),
            kcm("Printer Manager", "kcm_printer_manager"),
            cmd("Software Manager", "plasma-discover", "plasma-discover"), "-",
            kcm("Display Properties", "kcm_kscreen"),
            ("Utilities", [cmd("Start New Console", term, term or "-")]), "-",
            dbus("Restart System", logout + "promptReboot"),
            dbus("Shut Down System", logout + "promptShutDown"),
        ]),
        ("Help", [
            cmd("Info Search", "khelpcenter", "khelpcenter"), "-",
            kcm("Hints & Shortcuts", "kcm_keys"), "-",
            cmd("Man Pages", "khelpcenter man:/", "khelpcenter"),
        ]),
    ]

    def tidy(items):
        out = []
        for it in items:
            if it is None:
                continue
            if it == "-":
                if out and out[-1] != "-":
                    out.append(it)
                continue
            if isinstance(it[1], list):
                sub = tidy(it[1])
                if sub:
                    out.append((it[0], sub))
            else:
                out.append(it)
        while out and out[-1] == "-":
            out.pop()
        return out

    return [(name, tidy(items)) for name, items in chest]


def qml_str(s):
    return json.dumps(s)


def menu_label(s):
    return qml_str(s.replace("&", "&&"))      # a single & would mark a shortcut key


def menu_items_qml(items, ident, indent):
    """Menu entries as QML; a submenu is a Menu parented to its entry."""
    pad = " " * indent
    out = []
    for n, it in enumerate(items):
        if it == "-":
            out.append(f"{pad}PlasmaExtras.MenuItem {{ separator: true }}")
        elif isinstance(it[1], list):
            sid = f"{ident}s{n}"
            out.append(f"{pad}PlasmaExtras.MenuItem {{")
            out.append(f"{pad}    id: {sid}")
            out.append(f"{pad}    text: {menu_label(it[0])}")
            out.append(f"{pad}    property var sub: PlasmaExtras.Menu {{")
            out.append(f"{pad}        visualParent: {sid}.action")
            out += menu_items_qml(it[1], sid, indent + 8)
            out.append(f"{pad}    }}")
            out.append(f"{pad}}}")
        else:
            out.append(f"{pad}PlasmaExtras.MenuItem {{ text: {menu_label(it[0])}; "
                       f"onClicked: root.run({qml_str(it[1])}) }}")
    return out


def font_family():
    """Helvetica if it is installed, otherwise its nearest free relative."""
    try:
        out = subprocess.run(["fc-list", ":", "family"], capture_output=True,
                             text=True, timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        out = ""
    names = {n.strip() for line in out.splitlines() for n in line.split(",")}
    for fam in ("Helvetica", "Nimbus Sans", "Liberation Sans", "DejaVu Sans"):
        if fam in names:
            return fam
    return "sans-serif"


CHEST_BUTTON_QML = r"""import QtQuick

// One Toolchest entry: a raised strip with the label and the menu pictogram.
Item {
    id: button
    property string label
    property bool armed: false
    signal pressed()

    width: parent ? parent.width : 193
    height: 26

    Rectangle { anchors.fill: parent; color: "@BG@" }
    Rectangle { width: parent.width; height: 1; color: button.armed ? "@LO@" : "@HI@" }
    Rectangle { width: parent.width; height: 1; y: parent.height - 1; color: button.armed ? "@HI@" : "@LO@" }

    Text {
        x: 14
        anchors.verticalCenter: parent.verticalCenter
        text: button.label
        color: "black"
        font.family: "@FONT@"
        font.pixelSize: 14
        font.bold: true
        font.italic: true
    }

    // an 11x4 box over an 11x10 box, each outlined, with a 1px drop shadow
    Item {
        x: parent.width - 12 - 12
        y: 5
        width: 12
        height: 16
        Repeater {
            model: [{y: 0, h: 4}, {y: 5, h: 10}]
            Item {
                required property var modelData
                y: modelData.y
                width: 12
                height: modelData.h + 1
                Rectangle { x: 1; y: 1; width: 11; height: parent.height - 1; color: "@DECAL@" }
                Rectangle {
                    width: 11; height: parent.height - 1
                    color: "@BG@"; border.color: "@DECAL@"; border.width: 1
                }
            }
        }
    }

    MouseArea {
        anchors.fill: parent
        acceptedButtons: Qt.LeftButton | Qt.RightButton
        onPressed: button.pressed()
    }
}
"""

CHEST_MAIN_QML = r"""import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.extras as PlasmaExtras
import org.kde.plasma.plasma5support as P5Support

// The IRIX Toolchest: a small stack of buttons, each posting a menu beside it.
PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground

    readonly property int chestWidth: 195
    readonly property int chestHeight: 1 + 23 + 1 + @COUNT@ * 26 + 1

    P5Support.DataSource {
        id: launcher
        engine: "executable"
        connectedSources: []
        onNewData: (source, data) => disconnectSource(source)
    }
    // Start a program detached from the panel process. The trailing comment
    // makes every request unique, so the same entry can be used twice.
    function run(command) {
        launcher.connectSource("setsid -f sh -c " + quote(command)
                               + " >/dev/null 2>&1 # " + Date.now());
    }
    function quote(s) {
        return "'" + s.replace(/'/g, "'\\''") + "'";
    }

    fullRepresentation: Item {
        Layout.minimumWidth: root.chestWidth
        Layout.minimumHeight: root.chestHeight
        Layout.preferredWidth: root.chestWidth
        Layout.preferredHeight: root.chestHeight

        Rectangle {
            width: root.chestWidth
            height: root.chestHeight
            color: "black"

            Column {
                x: 1
                y: 1
                width: parent.width - 2

                // title bar, as 4Dwm draws it for a window that is not active
                Rectangle {
                    width: parent.width
                    height: 23
                    color: "@WM@"
                    Rectangle { width: parent.width; height: 1; color: "@WM_HI@" }
                    Rectangle { width: 1; height: parent.height; color: "@WM_HI@" }
                    Rectangle { width: parent.width; height: 1; y: parent.height - 1; color: "@WM_LO@" }
                    Rectangle { width: 1; height: parent.height; x: parent.width - 1; color: "@WM_LO@" }
                    Text {
                        x: 14
                        anchors.verticalCenter: parent.verticalCenter
                        text: "Toolchest"
                        color: "black"
                        font.family: "@FONT@"
                        font.pixelSize: 14
                        font.bold: true
                        font.italic: true
                    }
                }
                Rectangle { width: parent.width; height: 1; color: "black" }

@BUTTONS@
            }
        }

        // The menus live inside the representation: Plasma builds it as a
        // separate component, so the buttons are only visible from in here.
@MENUS@
    }
}
"""


def build_toolchest():
    d = SHARE / "plasma/plasmoids/org.irix.toolchest"
    chest = chest_menus()
    buttons, menus = [], []
    for n, (name, items) in enumerate(chest):
        buttons += [
            f"                ChestButton {{",
            f"                    id: chest{n}",
            f"                    label: {qml_str(name)}",
            f"                    armed: menu{n}.status === PlasmaExtras.Menu.Open",
            f"                    onPressed: menu{n}.openRelative()",
            f"                }}",
        ]
        menus += [
            f"    PlasmaExtras.Menu {{",
            f"        id: menu{n}",
            f"        visualParent: chest{n}",
            f"        placement: PlasmaExtras.Menu.RightPosedTopAlignedPopup",
        ]
        if items:
            menus += menu_items_qml(items, f"menu{n}", 8)
        else:
            # "Selected" fills itself from the selected icon in IRIX
            menus.append('        PlasmaExtras.MenuItem { text: "No icon is selected"; enabled: false }')
        menus.append("    }")
    wm, wm_hi, wm_lo = FRAME["inactive"]
    subst = {"@BG@": BG, "@HI@": BG_HI, "@LO@": BG_LO, "@DECAL@": DECAL,
             "@WM@": wm, "@WM_HI@": wm_hi, "@WM_LO@": wm_lo,
             "@FONT@": font_family(), "@COUNT@": str(len(chest)),
             "@BUTTONS@": "\n".join(buttons), "@MENUS@": "\n".join(menus)}

    def fill(text):
        for k, v in subst.items():
            text = text.replace(k, v)
        return text

    meta = {
        "KPackageStructure": "Plasma/Applet",
        "KPlugin": {
            "Id": "org.irix.toolchest", "Name": "IRIX Toolchest",
            "Description": "The Toolchest of an IRIX desktop: Desktop, Selected, "
                           "Internet, Find, System and Help menus",
            "Category": "Application Launchers", "Icon": "start-here-kde",
            "License": "Unlicense", "Version": "1.0",
        },
        "X-Plasma-API-Minimum-Version": "6.0",
    }
    wb.write(d / "metadata.json", json.dumps(meta, indent=2) + "\n")
    wb.write(d / "contents/ui/main.qml", fill(CHEST_MAIN_QML))
    wb.write(d / "contents/ui/ChestButton.qml", fill(CHEST_BUTTON_QML))


if __name__ == "__main__":
    build_colours()
    build_aurorae()
    build_plasma_theme()
    build_icons()
    build_pointer()
    build_toolchest()
    print("IRIX look generated under", SHARE)
