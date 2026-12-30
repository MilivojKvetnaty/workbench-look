// Plasma desktop script: IRIX desktop. Run by workbench-switch the first time
// the IRIX layout is built, starting from your own ("classic") panels.
// IRIX had no panel at all; yours stay, squared off, so the tray, clock and
// task list are still there. The Toolchest goes where IRIX put it: top left.

var all = panels();
for (var i = 0; i < all.length; i++) {
    try { all[i].floating = 0; } catch (e) {}
}
// no global menu is added here on purpose: see the SAFETY RULE in workbench-switch

var ds = desktops();
for (var i = 0; i < ds.length; i++) {
    // the default IRIX backdrop: solid "sgiLightBlue"
    ds[i].wallpaperPlugin = "org.kde.color";
    ds[i].currentConfigGroup = ["Wallpaper", "org.kde.color", "General"];
    ds[i].writeConfig("Color", "125,158,192");
    var hasChest = false;
    var ws = ds[i].widgets();
    for (var j = 0; j < ws.length; j++) {
        if (ws[j].type == "org.irix.toolchest") {
            hasChest = true;
        }
    }
    if (!hasChest) {
        ds[i].addWidget("org.irix.toolchest", 10, 35, 195, 182);
    }
}
