# MyTheme

A minimal GTK2 / GTK3 / GTK4 theme with a dark and a light variant. Both
variants share the same widget rules; only colour values differ.

## Layout

| Path | Purpose |
| --- | --- |
| `gtk-2.0/gtkrc-dark`, `gtkrc-light` | GTK2 variants |
| `gtk-2.0/gtkrc` | GTK2 active copy (the only file GTK2 reads) |
| `gtk-3.0/gtk-dark.css`, `gtk-light.css` | GTK3 variants |
| `gtk-3.0/gtk.css` | GTK3 active copy |
| `gtk-4.0/gtk-dark.css`, `gtk-light.css` | GTK4 variants |
| `gtk-4.0/gtk.css` | GTK4 active copy |
| `index.theme` | Theme metadata |
| `switch-mode.sh` | Activates a variant and installs the per-user files |
| `user-config/` | Templates: `.gtkrc-2.0`, `gtk-3.0/settings.ini`, `gtk-4.0/settings.ini` |

`gtk.css` and `gtkrc` are copies of the active variant and are rewritten by
`switch-mode.sh`; edit the `-dark` / `-light` files instead. The committed
default is dark. GTK3/GTK4 also load `gtk-dark.css` on their own when
`gtk-application-prefer-dark-theme=1`.

## Install

1. Copy or symlink this directory to `~/.themes/MyTheme`.
2. Run `~/.themes/MyTheme/switch-mode.sh dark` (or `light`).
3. Optional: copy `user-config/.gtkrc-2.0` to `~/.gtkrc-2.0`. It is an
   `nwg-look` export; its `include` line points at the author's home directory
   and must be adapted.

`switch-mode.sh` copies the chosen variant to the theme's `gtk.css` / `gtkrc`,
installs `gtk.css` into `~/.config/gtk-3.0` and `~/.config/gtk-4.0` (libadwaita
apps ignore the theme name and read GTK4 CSS from there), creates
`settings.ini` from the templates if missing, and sets
`gtk-application-prefer-dark-theme`. It honours `XDG_CONFIG_HOME`, checks every
input before changing anything, and is safe to re-run.

**Re-run it after every theme update.** The per-user `gtk.css` is loaded on top
of the theme and silently overrides it, so a stale copy hides fixes.

Restart running GTK applications afterwards; GTK2/GTK3 do not hot-reload
`settings.ini`.

## Arch Linux

`PKGBUILD` (repository root) builds `mytheme-gtk-theme-git`:

```sh
makepkg -si
```

It installs two themes into `/usr/share/themes`: `MyTheme` (dark) and
`MyTheme-Light`. Select one by name (`gtk-theme-name=MyTheme-Light` in
`settings.ini`, or with `nwg-look`); no switching script is needed and the
package never writes into your home directory. libadwaita apps ignore the theme
name, so for those copy the stylesheet yourself, e.g.
`cp /usr/share/themes/MyTheme/gtk-4.0/gtk.css ~/.config/gtk-4.0/gtk.css`.
Settings templates are in `/usr/share/doc/mytheme-gtk-theme-git/examples/`.

`switch-mode.sh` is not packaged: it writes into the theme directory, which is
read-only under `/usr`. A copy in `~/.themes/MyTheme` takes precedence over the
system theme of the same name.

`makepkg` clones the GitHub repository, so it packages what has been pushed,
not local uncommitted changes.

## Design notes

- GTK3 and GTK4 share one look: neutral grey palette, flat bars, 2px corners
  on controls (buttons, tabs, selections, entries, menus and cards; pill
  scrollbars, scales and switches), tab strips as rounded chips, no accent
  underline on focus. The accent colour is kept only for progress, switches,
  checks and links. GTK2 gets the same palette and flatness, but corners stay
  square (GTK2 needs a theme engine for rounding). GTK4 menu items are
  `button.model` nodes, so they are styled explicitly; there is no
  `GtkNotebook` in GTK4.
- Hover and pressed states are translucent tints (`my_hover`, `my_pressed`)
  layered over the control's own fill, so they work on any background and in
  both variants. Flat and header-bar buttons are transparent until hovered.
- Chromium's tab strip is excluded), and the selected sidebar item
  gets a small accent indicator. GTK4 styles custom `.tab` strips the same way.
  Spinners use the accent colour in both toolkits.
- Scrollbars are thin (6px) square thumbs with a transparent trough and no
  arrow buttons.
- Paned handles are a single 1px line; the dotted grip is removed.
- Toolbars get a 1px line below them. The C PCManFM fork puts its toolbar and
  address bar in one row, which it tags with the `toolbar-row` style class, so
  the theme draws a single line across the whole row. With a PCManFM build
  that lacks the class, only the toolbar part gets the line. In the fork's
  dual-pane mode each pane's address bar (`.pane-locbox`) gets the same
  background and line across the full pane width. (RustFM has neither
  classes nor a per-pane locbox; see "RustFM" below.)
- Row spacing: GTK3 rows use 6px/8px padding (sidebar rows 7px/8px); GTK4 rows
  use 8px/12px (sidebar rows 9px/12px). GTK2 tree views use `ythickness = 4`.
- Status bars are a surface-coloured bar with a 1px top border. The C PCManFM
  fork (GTK3) puts its free-space label in a `GtkFrame` inside the status bar;
  GTK3's `GtkStatusbar` has no `.statusbar` class, so the theme uses the
  element selector `statusbar frame > border` to remove that box. RustFM
  has no `GtkStatusbar` at all: its bar is a `GtkBox` named
  `#rustfm-statusbar`, themed by ID instead.
- Brave/Chromium with GTK theming draws its tab strip through `GtkNotebook`, so
  adjacent tabs get a 1px `border-left` separator. The rule is scoped to
  `window.background.chromium notebook > header > tabs > tab`; native
  notebooks are unaffected. Restart the browser to apply.
- File choosers get a flat surface-coloured path bar and places sidebar (no
  frame outline around the sidebar). Tree-view cells stay square so a selected
  row is one continuous band rather than per-column rounded fragments; this is
  most visible in the GTK3 file chooser opened by browsers.

## RustFM and Folnix

[Folnix](https://github.com/kafudz/Folnix) is the successor of RustFM with the same widgets named `#folnix-*`; every rule below exists for both prefixes (Folnix additionally gets a pill-shaped search field). RustFM is described below; read `#rustfm-` as `#folnix-` for Folnix.

[RustFM](https://github.com/kafudz/RustFM) is a GTK3-only file manager written
in Rust, so its rules live in the GTK3 sheet only. Every widget that matters is
*named* (`set_widget_name`), so the theme targets `#rustfm-*` IDs:

| Widget (name) | What it is | Theme treatment |
| --- | --- | --- |
| `#rustfm-location` | Location `GtkEntry` in the header bar | `my_addressbar`, square, accent underline on focus |
| `#rustfm-search` | `GtkSearchEntry` at the top of the side pane | same as the location entry |
| `#rustfm-sidebar` | Places pane `GtkBox` > scrolled window > `GtkTreeView` | surface background, square selection |
| `#rustfm-notebook`, `#rustfm-notebook2` | Main and dual-pane tab notebooks | generic `notebook` rules, square file selection |
| `#rustfm-statusbar` | Status `GtkBox` (not a `GtkStatusbar`) | surface background, top border |
| `#rustfm-status`, `#rustfm-disk-status` | Status text labels | dim foreground |
| `#rustfm-disk-slider` | Disk usage `GtkLevelBar` | square |
| `#rustfm-transfer` | Floating copy/paste progress card | surface background, square |

**Use the per-user install.** RustFM loads its own stylesheet at `APPLICATION`
priority (600), above a packaged theme in `/usr/share/themes` (200), so no
selector there can override what it sets: pill-shaped location and search
entries, rounded tabs, buttons, menu items and selections, and a grey
selection colour. The per-user stylesheet `switch-mode.sh` installs into
`~/.config/gtk-3.0` is `USER` priority (800) and overrides all of those. With
the package alone, RustFM picks up the palette but keeps its rounded shapes.

## Palette

GTK2, GTK3 and GTK4 share one palette (`@define-color` names in GTK3/GTK4; GTK2 rc
files cannot use variables or alpha, so the translucent tints are pre-blended
over the colour they sit on):

| Role | Dark | Light |
| --- | --- | --- |
| `my_base` (window, file list) | `#121314` | `#ffffff` |
| `my_surface` (header, sidebar, status bar) | `#1a1c1e` | `#f4f6f8` |
| `my_surface_hi` (GTK3: `my_surface_alt`) | `#232629` | `#eaedf0` |
| `my_border` | `#2c3035` | `#e0e4e8` |
| `my_addressbar` (location and search entries) | `#1b1d20` | `#f1f3f5` |
| `my_hover` / `my_pressed` (translucent tints) | `rgba(150,175,215,0.07)` / `0.12` | `rgba(40,60,90,0.05)` / `0.10` |
| `my_scroll` / `my_scroll_hover` (scrollbar thumb) | `#30353b` / `#474e57` | `#c5cad1` / `#9aa1aa` |
| `my_fg` | `#e4e7eb` | `#1a1d21` |
| `my_fg_dim` | `#8a9199` | `#666d75` |
| `my_accent` | `#fab283` | `#c9a227` |
| `my_selected` (rows, tabs, sidebar) | `rgba(150,175,215,0.14)` | `rgba(40,60,90,0.09)` |
| `my_success` / `my_warning` / `my_error` | `#12c905` / `#fcd53a` / `#fc533a` | `#0a8f00` / `#9a7400` / `#c0261a` |

The dark palette is built around `#121314`: every other dark colour is the same
cool blue-grey hue (about 210 degrees) lifted in small lightness steps, with a
blue-tinted translucent overlay for hover and selection. The warm peach accent
sits opposite it on the colour wheel, so it stands out on the cool greys.

GTK2 notes: GTK2 rc files cannot use alpha, so the selection colour and the
button/menu hover and pressed colours are the translucent tints pre-blended over
the colour they sit on.

## Named colours

The sheets also define the standard GTK names (`theme_bg_color`,
`theme_fg_color`, `theme_base_color`, `theme_selected_bg_color`, `borders`, ...)
as aliases of the palette. Applications whose own CSS uses them, such as
PCManFM's built-in rules, then resolve to this palette instead of to nothing.
`theme_bg_color` is the bar/surface colour (`my_surface`) and `theme_base_color`
the view colour (`my_base`).

## Checks

```sh
scripts/check.py        # from the repository root
```

Verifies CSS/rc syntax (well-formed declarations, known property names, no
colour literals outside the palette), that every `@colour` is defined, that
dark and light stay structurally identical, that the active copies match the
dark variant, that `border-radius` values are 0, 2px or intentional
pill/circle values (9999px, 50%), that the RustFM selectors are present in both
GTK3 variants, that `index.theme` names its directory, and that
`switch-mode.sh` and `PKGBUILD` parse. It does not render anything; check
visual changes in a real GTK session.
