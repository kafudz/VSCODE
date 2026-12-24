#!/usr/bin/env python3
"""Static sanity checks for MyTheme (no GTK installation required).

Usage: scripts/check.py [path/to/MyTheme]

Checks
  * GTK3/GTK4 CSS: balanced braces, terminated comments, every @colour used is
    defined, well-formed declarations with known property names (typos fail),
    no colour literals outside the @define-color palette, and the dark/light
    pair is structurally identical (only palette values may differ).
  * Active copies (gtk.css, gtk-2.0/gtkrc) match the committed dark variant.
  * GTK2 rc: balanced braces, every style is applied and every class line
    refers to an existing style.
  * settings.ini templates parse and contain a [Settings] section.
  * border-radius values are 0, 2px, 50% or 9999px (squares, 2px corners,
    circles and pills).
  * the RustFM and Folnix widget-name selectors are present in both GTK3 variants
    (RustFM styles by widget name, not by class -- see README.md).
  * index.theme parses and names the directory it sits in.
  * switch-mode.sh and PKGBUILD (when present) pass `bash -n`.
Exit status is non-zero if any check fails.
"""
import configparser
import re
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "MyTheme")
errors = []


def err(msg):
    errors.append(msg)
    print(f"FAIL {msg}")


def strip_comments(text, name):
    if text.count("/*") != text.count("*/"):
        err(f"{name}: unterminated comment")
    return re.sub(r"/\*.*?\*/", "", text, flags=re.S)


def colourless(text):
    return re.sub(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)", "COLOR", text)


KNOWN_PROPS = {
    "background", "background-color", "background-image", "background-size",
    "background-repeat", "background-position", "border", "border-top",
    "border-bottom", "border-left", "border-right", "border-color",
    "border-bottom-color", "border-radius", "box-shadow", "caret-color",
    "color", "font-family", "font-size", "font-weight", "margin",
    "margin-left", "margin-right", "margin-top", "margin-bottom",
    "min-height", "min-width", "outline", "outline-offset", "padding",
    "padding-left", "padding-right", "padding-top", "padding-bottom",
    "border-width", "border-style", "border-top-color", "border-left-color",
    "border-right-color", "border-top-left-radius", "border-top-right-radius",
    "border-bottom-left-radius", "border-bottom-right-radius", "text-shadow",
    "opacity", "transition",
}


def lint_css(css, name):
    """Declaration-level lint: shape of every declaration, known property
    names, balanced parentheses, no duplicate property within one rule, and no
    colour literals outside the @define-color palette."""
    body = re.sub(r"@define-color[^;]*;", "", css)
    if re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", body):
        err(f"{name}: colour literal outside the @define-color palette "
            "(use a palette colour so dark/light cannot drift apart)")
    for selector, decls in re.findall(r"([^{}]+)\{([^{}]*)\}", body):
        sel = " ".join(selector.split())
        seen = set()
        for decl in filter(str.strip, decls.split(";")):
            if ":" not in decl:
                err(f"{name}: malformed declaration {decl.strip()!r} in `{sel}`")
                continue
            prop, value = (s.strip() for s in decl.split(":", 1))
            if not value or value.count("(") != value.count(")"):
                err(f"{name}: bad value for {prop!r} in `{sel}`")
            if not (prop in KNOWN_PROPS or prop.startswith("-Gtk") or prop.startswith("-gtk-")):
                err(f"{name}: unknown property {prop!r} in `{sel}`")
            if prop in seen:
                err(f"{name}: property {prop!r} set twice in `{sel}`")
            seen.add(prop)
        if not sel:
            err(f"{name}: rule with empty selector")


for d in ("gtk-3.0", "gtk-4.0"):
    variants = {}
    for v in ("dark", "light"):
        path = root / d / f"gtk-{v}.css"
        name = f"{d}/gtk-{v}.css"
        raw = path.read_text()
        css = strip_comments(raw, name)
        if css.count("{") != css.count("}"):
            err(f"{name}: unbalanced braces")
        lint_css(css, name)
        defined = set(re.findall(r"@define-color\s+(\w+)", css))
        used = set(re.findall(r"@(\w+)", re.sub(r"@define-color", "", css)))
        for missing in sorted(used - defined):
            err(f"{name}: @{missing} is used but never defined")
        for unused in sorted(n for n in defined - used if n.startswith("my_")):
            print(f"note {name}: @{unused} is defined but never used")
        variants[v] = raw
    # Comments (e.g. the "Dark/Light variant" header) are allowed to differ.
    if colourless(strip_comments(variants["dark"], d)) != colourless(strip_comments(variants["light"], d)):
        err(f"{d}: dark and light variants differ in more than colour values")
    if (root / d / "gtk.css").read_text() != variants["dark"]:
        err(f"{d}/gtk.css is not identical to gtk-dark.css (commit the dark variant as default)")

rc_dark = root / "gtk-2.0" / "gtkrc-dark"
rc_light = root / "gtk-2.0" / "gtkrc-light"
if (root / "gtk-2.0" / "gtkrc").read_text() != rc_dark.read_text():
    err("gtk-2.0/gtkrc is not identical to gtkrc-dark")
if colourless(rc_dark.read_text()).splitlines()[1:] != colourless(rc_light.read_text()).splitlines()[1:]:
    err("gtk-2.0: gtkrc-dark and gtkrc-light differ in more than colour values")
for rc in (rc_dark, rc_light):
    text = re.sub(r"#.*", "", rc.read_text())
    if text.count("{") != text.count("}"):
        err(f"gtk-2.0/{rc.name}: unbalanced braces")
    if text.count('"') % 2:
        err(f"gtk-2.0/{rc.name}: unbalanced quotes")
    styles = set(re.findall(r'^\s*style\s+"([^"]+)"', text, flags=re.M))
    applied = re.findall(r'^\s*(?:class|widget|widget_class)\s+"[^"]+"\s+style\s+"([^"]+)"', text, flags=re.M)
    for s in sorted(set(applied) - styles):
        err(f"gtk-2.0/{rc.name}: class line uses undefined style {s!r}")
    for s in sorted(styles - set(applied) - set(re.findall(r'style\s+"[^"]+"\s*=\s*"([^"]+)"', text))):
        err(f"gtk-2.0/{rc.name}: style {s!r} is never applied")

for ini in sorted((root / "user-config").glob("gtk-*/settings.ini")):
    cp = configparser.ConfigParser(interpolation=None)
    try:
        cp.read_string(ini.read_text())
    except configparser.Error as exc:
        err(f"{ini.relative_to(root)}: {exc}")
        continue
    if not cp.has_section("Settings"):
        err(f"{ini.relative_to(root)}: missing [Settings] section")

for d in ("gtk-3.0", "gtk-4.0"):
    for v in ("dark", "light"):
        name = f"{d}/gtk-{v}.css"
        css = strip_comments((root / d / f"gtk-{v}.css").read_text(), name)
        for value in re.findall(r"border-radius:\s*([^;]+);", css):
            if value.strip() not in {"0", "2px", "50%", "9999px"}:
                err(f"{name}: border-radius {value.strip()!r} is not 0, 2px, 50% or 9999px")

for v in ("dark", "light"):
    name = f"gtk-3.0/gtk-{v}.css"
    css = strip_comments((root / "gtk-3.0" / f"gtk-{v}.css").read_text(), name)
    for app in ("rustfm", "folnix"):
        for widget_id in ("location", "search", "sidebar", "statusbar", "status", "disk-status",
                          "disk-slider", "transfer"):
            if f"#{app}-{widget_id}" not in css:
                err(f"{name}: missing #{app}-{widget_id} rule ({app} compatibility)")

index_theme = configparser.ConfigParser(interpolation=None)
try:
    index_theme.read_string((root / "index.theme").read_text())
    gtk_theme = index_theme.get("X-GNOME-Metatheme", "GtkTheme")
    if gtk_theme != root.resolve().name:
        err(f"index.theme: GtkTheme={gtk_theme!r} does not match directory "
            f"{root.resolve().name!r}")
except (configparser.Error, KeyError) as exc:
    err(f"index.theme: {exc}")

if subprocess.run(["bash", "-n", str(root / "switch-mode.sh")]).returncode:
    err("switch-mode.sh: bash -n failed")

pkgbuild = root.parent / "PKGBUILD"
if pkgbuild.is_file() and subprocess.run(["bash", "-n", str(pkgbuild)]).returncode:
    err("PKGBUILD: bash -n failed")

print("FAILED" if errors else "all checks passed")
sys.exit(1 if errors else 0)
