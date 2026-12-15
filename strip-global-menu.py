#!/usr/bin/env python3
"""Copies a Plasma layout file, leaving out any global-menu widget.

usage: strip-global-menu.py SOURCE DESTINATION

Why: restoring a layout that contains the global menu would ADD that widget
to the running session. If a global menu was removed earlier in the same login
session, adding one again crashes every running GTK program. So a layout
switch must never add one.
"""
import re
import sys

MENU = "plugin=org.kde.plasma.appmenu"
APPLET = re.compile(r"^(\[Containments\]\[(\d+)\]\[Applets\]\[(\d+)\])$")


def strip(text):
    groups = []                      # [header or None, [body lines]]
    current = [None, []]
    groups.append(current)
    for line in text.split("\n"):
        if line.startswith("["):
            current = [line, []]
            groups.append(current)
        else:
            current[1].append(line)

    doomed = {}                      # applet group prefix -> (containment, applet)
    for header, body in groups:
        m = APPLET.match(header or "")
        if m and MENU in body:
            doomed[m.group(1)] = (m.group(2), m.group(3))

    kept = []
    for header, body in groups:
        h = header or ""
        if any(h == p or h.startswith(p + "[") for p in doomed):
            continue
        for cont, applet in doomed.values():
            if h == f"[Containments][{cont}][General]":
                for i, line in enumerate(body):
                    if line.startswith("AppletOrder="):
                        ids = [x for x in line.split("=", 1)[1].split(";") if x != applet]
                        body[i] = "AppletOrder=" + ";".join(ids)
        kept.append((header, body))

    out = []
    for header, body in kept:
        if header is not None:
            out.append(header)
        out.extend(body)
    return "\n".join(out), len(doomed)


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    with open(src) as f:
        result, removed = strip(f.read())
    with open(dst, "w") as f:
        f.write(result)
    print(f"layout restored, global-menu widgets left out: {removed}")
