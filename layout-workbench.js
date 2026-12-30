// Plasma desktop script: Workbench screen bar on top, plain grey backdrop.
// Run by workbench-switch the first time the Workbench layout is built.

var all = panels();
var hasTop = false;
for (var i = 0; i < all.length; i++) {
    if (all[i].location == "top") {
        hasTop = true;
    }
}

if (!hasTop) {
    // tray and clock move up into the screen bar
    for (var i = 0; i < all.length; i++) {
        var p = all[i];
        try { p.floating = 0; } catch (e) {}
        var ws = p.widgets();
        for (var j = 0; j < ws.length; j++) {
            var t = ws[j].type;
            if (t == "org.kde.plasma.systemtray" || t == "org.kde.plasma.digitalclock") {
                ws[j].remove();
            }
        }
    }

    var bar = new Panel;
    bar.location = "top";
    bar.height = 24;
    try { bar.floating = 0; } catch (e) {}
    bar.addWidget("org.workbench.screentitle");
    // no global menu here on purpose: see the SAFETY RULE in workbench-switch
    bar.addWidget("org.kde.plasma.panelspacer");
    bar.addWidget("org.kde.plasma.systemtray");
    var clock = bar.addWidget("org.kde.plasma.digitalclock");
    clock.currentConfigGroup = ["Appearance"];
    clock.writeConfig("autoFontAndSize", false);
    clock.writeConfig("fontFamily", "Topaz Unicode KS13");
    clock.writeConfig("fontSize", 12);
    clock.writeConfig("fontWeight", 400);
    clock.writeConfig("showDate", false);
}

var ds = desktops();
for (var i = 0; i < ds.length; i++) {
    ds[i].wallpaperPlugin = "org.kde.color";
    ds[i].currentConfigGroup = ["Wallpaper", "org.kde.color", "General"];
    ds[i].writeConfig("Color", "170,170,170");
}
