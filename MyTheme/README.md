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

- Fluent-inspired states with square shapes: every corner is square (windows,
  buttons, entries, tabs, menus, tooltips, switches, sliders, scrollbar thumbs,
  progress bars) except radio buttons, which stay circular so they remain
  distinguishable from check boxes. Every rule sets `border-radius: 0`
  explicitly, so no toolkit default can round a corner again. GTK2 is flat on
  the same palette. GTK4 menu items are `button.model` nodes, so they are
  styled explicitly; there is no `GtkNotebook` in GTK4.
- Hover and pressed states are translucent tints (`my_hover`, `my_pressed`)
  layered over the control's own fill, so they work on any background and in
  both variants. Flat and header-bar buttons are transparent until hovered.
- Text entries keep a subtle outline and show a 2px accent underline when
  focused (the Fluent text box). In GTK3 the selected tab gets a 2px accent
  line on top (Chromium's tab strip is excluded), and the selected sidebar item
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
  background and line across the full pane width. (PCManFM Rs has neither
  classes nor a per-pane locbox; see "PCManFM Rs" below.)
- Row spacing: GTK3 rows use 6px/8px padding (sidebar rows 7px/8px); GTK4 rows
  use 8px/12px (sidebar rows 9px/12px). GTK2 tree views use `ythickness = 4`.
- Status bars are a surface-coloured bar with a 1px top border. The C PCManFM
  fork (GTK3) puts its free-space label in a `GtkFrame` inside the status bar;
  GTK3's `GtkStatusbar` has no `.statusbar` class, so the theme uses the
  element selector `statusbar frame > border` to remove that box. PCManFM Rs
  has no `GtkStatusbar` at all: its bar is a `GtkBox` named
  `#pcmanfm-rs-statusbar`, themed by ID instead.
- Brave/Chromium with GTK theming draws its tab strip through `GtkNotebook`, so
  adjacent tabs get a 1px `border-left` separator. The rule is scoped to
  `window.background.chromium notebook > header > tabs > tab`; native
  notebooks are unaffected. Restart the browser to apply.

## PCManFM Rs

[PCManFM Rs](https://codeberg.org/kafudz/pcmanfm-rs) is a GTK3-only PCManFM
rewrite; the theme rules for it live in the GTK3 sheet only (there is nothing
to theme in GTK4 — it never loads GTK4 CSS). Unlike the C fork it uses no
style classes for its chrome: every widget that matters is *named*
(`set_widget_name`), so the theme targets `#pcmanfm-rs-*` IDs:

| Widget (name) | What it is | Theme treatment |
| --- | --- | --- |
| `#pcmanfm-rs-location` | Location `GtkEntry` in the header bar's custom title | `my_addressbar` background |
| `#pcmanfm-rs-search` | Search `GtkSearchEntry` in the header-bar popover | `my_addressbar` background |
| `#pcmanfm-rs-sidebar` | Places pane `GtkBox` > scrolled window > `GtkTreeView` | surface background on box and treeview |
| `#pcmanfm-rs-statusbar` | Status `GtkBox` (not a `GtkStatusbar`) | surface background (its top border comes from the app) |
| `#pcmanfm-rs-status` | Status text label | dim foreground (per-user installs only, see below) |
| `#pcmanfm-rs-transfer` | Floating copy/paste progress card | square corners (per-user installs only) |
| `#pcmanfm-rs-notebook`, `#pcmanfm-rs-notebook2` | Main and dual-pane tab notebooks | generic `notebook` rules (tabs, accent line) |

There is no `GtkToolbar`/`.toolbar-row`, no `.pane-locbox` (both panes share
the one header-bar location entry) and no `GtkStatusbar`/`GtkFrame` in it, so
the fork rules above never match it; they are kept for the C fork.

Two bugs this fixes in a packaged (`/usr/share/themes`) install:

- The generic `.view { background: @my_base }` rule painted the sidebar
  treeview the same colour as the main pane (`#121314` dark), so the places
  sidebar was indistinguishable except for the paned divider. The ID rules
  above give it the intended surface colour.
- The status bar fell back to the window colour for the same reason (a
  `GtkBox` is not the `statusbar` node, and has no `.statusbar` class).

**Provider priority limits what a packaged theme can do.** PCManFM Rs loads
its own built-in stylesheet at `APPLICATION` priority (600), above the theme
provider (400). Properties it sets therefore win over `/usr/share/themes`
no matter the specificity — notably the sidebar-selected background
(`shade(@theme_bg_color, 0.5)`: a near-black band in dark, mid-grey in light),
the transfer card's `border-radius: 10px`, menuitem `border-radius: 6px`, and
a whole-sidebar hover wash (`alpha(@theme_fg_color, 0.06)` on the treeview).
Its stylesheet only uses named colours (`@theme_bg_color`, …), which this
theme aliases to the palette, so backgrounds still resolve correctly. The
per-user stylesheet `switch-mode.sh` installs into `~/.config/gtk-3.0` is
`USER` priority (800) and overrides all of those; use that install if the
sidebar selection or square menu/card corners matter. Properties the app
stylesheet leaves unset (location/search background, sidebar and status-bar
backgrounds, column headers, icon-view selection) apply in both installs.

The clean upstream fix would be for PCManFM Rs to use
`@theme_selected_bg_color` instead of `shade(@theme_bg_color, 0.5)` for the
sidebar selection; until then the packaged-mode band stays muddy.

Verified against pcmanfm-rs 0.1.4 in a live X11 session (icon/detailed/list
views, tabs, dual pane, search popover, sidebar/file selection) in both
install modes; the GTK3 sheet also gained generic treeview column-header
styling (`treeview.view header button`), which detailed-list views in other
GTK3 file managers use too.

## Palette

GTK2, GTK3 and GTK4 share one palette (`@define-color` names in GTK3/GTK4; GTK2 rc
files cannot use variables or alpha, so the translucent tints are pre-blended
over the colour they sit on):

| Role | Dark | Light |
| --- | --- | --- |
| `my_base` (window) | `#121314` | `#f7f7f7` |
| `my_surface` | `#1f1f1f` | `#f8f8f8` |
| `my_surface_hi` (GTK3: `my_surface_alt`) | `#232323` | `#f3f3f3` |
| `my_border` | `#282828` | `#dbdbdb` |
| `my_addressbar` (location entry background) | `#0c0d0e` | `#ffffff` |
| `my_hover` / `my_pressed` (translucent tints) | `rgba(255,255,255,0.06)` / `0.10` | `rgba(0,0,0,0.05)` / `0.09` |
| `my_scroll` / `my_scroll_hover` (scrollbar thumb) | `#3a3a3a` / `#5c5c5c` | `#b8bcc2` / `#8c9096` |
| `my_fg` | `#ededed` | `#171311` |
| `my_fg_dim` | `#a0a0a0` | `#6f6f6f` |
| `my_accent` | `#fab283` | `#c9a227` |
| `my_selected` | `rgba(250,178,131,0.20)` | `rgba(201,162,39,0.22)` |
| `my_success` / `my_warning` / `my_error` | `#12c905` / `#fcd53a` / `#fc533a` | `#0a8f00` / `#9a7400` / `#c0261a` |

GTK2 notes: the selection colour is `my_selected` pre-blended over the base
(`#40332a` dark, `#ede4c9` light); button/menu hover and pressed colours are the
`my_hover`/`my_pressed` tints pre-blended over their fill. Before this change
GTK2 dark used an older VS Code Dark+-style palette (`#101113`, `#d4d4d4`,
`#007acc`).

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
dark variant, that `border-radius` stays square (radio buttons excepted),
that the PCManFM Rs selectors are present in both GTK3 variants, that
`index.theme` names its directory, and that `switch-mode.sh` and `PKGBUILD`
parse. It does not render anything; check visual changes in a real GTK
session.
